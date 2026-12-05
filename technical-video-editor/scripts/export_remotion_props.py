#!/usr/bin/env python3
"""Export approved storyboard timing as JSON props for the optional Remotion starter."""

import argparse
import json
import math
import re
import sys
from pathlib import Path, PurePosixPath

from validate_production import load_json, validate_state, validate_storyboard, timestamp_seconds

CAPTION_TIME = re.compile(r"^(?:(\d+):)?(\d{1,2}):([0-5]\d)[,.](\d{1,3})$")


def parse_caption_time(value):
    match = CAPTION_TIME.fullmatch(value.strip())
    if not match:
        raise ValueError(f"invalid caption timestamp {value!r}")
    hours, minutes, seconds, millis = match.groups()
    if int(minutes) > 59:
        raise ValueError(f"caption timestamp minutes must be 00-59: {value!r}")
    millis = int(millis.ljust(3, "0"))
    return int(hours or 0) * 3600 + int(minutes) * 60 + int(seconds) + millis / 1000


def parse_caption_file(path):
    if path.suffix.lower() not in {".srt", ".vtt"}:
        raise ValueError("captions file must use .srt or .vtt")
    content = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    cues = []
    for block in re.split(r"\n\s*\n", content.strip()):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        timing_index = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if timing_index is None:
            continue
        timing = lines[timing_index].split("-->", 1)
        start_text = timing[0].strip()
        end_text = timing[1].strip().split()[0]
        start, end = parse_caption_time(start_text), parse_caption_time(end_text)
        caption_text = " ".join(lines[timing_index + 1:]).strip()
        if not caption_text or end <= start:
            raise ValueError(f"caption cue {len(cues) + 1} must have text and a positive time range")
        cues.append({"start": start, "end": end, "text": caption_text})
    if not cues:
        raise ValueError("captions file contains no timed text cues")
    return cues


def build_props(storyboard, state, config, presenter_video, caption_cues, errors):
    scene_statuses = validate_storyboard(Path("storyboard.json"), storyboard, errors)
    validate_state(Path("production-state.json"), state, scene_statuses, errors)
    if not isinstance(state, dict):
        return None
    if state.get("storyboard_status") != "approved":
        errors.append("production state must record storyboard_status='approved'")
    if state.get("visual_proof_status") != "approved":
        errors.append("production state must record visual_proof_status='approved'")
    if any(status != "approved" for status in scene_statuses.values()):
        errors.append("every storyboard scene must have status='approved'")
    if not isinstance(config, dict):
        errors.append("production config root must be an object")
        return None

    resolution = config.get("resolution")
    fps = config.get("frame_rate")
    if not isinstance(resolution, dict):
        errors.append("production config resolution must be an object")
        return None
    width, height = resolution.get("width"), resolution.get("height")
    if isinstance(width, bool) or not isinstance(width, int) or width < 1 or isinstance(height, bool) or not isinstance(height, int) or height < 1:
        errors.append("production config resolution width and height must be positive integers")
    if isinstance(fps, bool) or not isinstance(fps, (int, float)) or not math.isfinite(fps) or fps <= 0:
        errors.append("production config frame_rate must be a positive finite number")
        return None
    if not errors and config.get("duration_policy") == "preserve_source" and isinstance(storyboard, dict):
        source_duration = storyboard.get("source_duration_seconds")
        if isinstance(source_duration, (int, float)) and not isinstance(source_duration, bool) and math.isfinite(source_duration):
            last_end = max((timestamp_seconds(scene["end"]) for scene in storyboard.get("scenes", []) if isinstance(scene, dict) and isinstance(scene.get("end"), str)), default=0)
            if abs(last_end - source_duration) > 0.05:
                errors.append("last storyboard scene must end at source_duration_seconds when duration_policy is preserve_source")

    scenes = []
    mapped_cues = set()
    for index, scene in enumerate(storyboard.get("scenes", []) if isinstance(storyboard, dict) else []):
        if not isinstance(scene, dict):
            continue
        try:
            start = round(timestamp_seconds(scene["start"]) * fps)
            end = round(timestamp_seconds(scene["end"]) * fps)
        except (KeyError, ValueError, TypeError):
            continue
        if end <= start:
            errors.append(f"scene {scene.get('scene_id', index + 1)!r} is shorter than one output frame at {fps} fps")
            continue
        visual = scene.get("visual_concept", "")
        if not isinstance(visual, str) or not visual.strip():
            errors.append(f"scene {scene.get('scene_id', index + 1)!r} needs a visual_concept before export")
        scene_captions = []
        for cue_index, cue in enumerate(caption_cues):
            clip_start = max(timestamp_seconds(scene["start"]), cue["start"])
            clip_end = min(timestamp_seconds(scene["end"]), cue["end"])
            if clip_end <= clip_start:
                continue
            cue_start = round((clip_start - timestamp_seconds(scene["start"])) * fps)
            cue_end = round((clip_end - timestamp_seconds(scene["start"])) * fps)
            if cue_end > cue_start:
                scene_captions.append({"startFrame": cue_start, "endFrame": cue_end, "text": cue["text"]})
                mapped_cues.add(cue_index)
        scenes.append({
            "id": scene.get("scene_id", f"S{index + 1:02d}"),
            "startFrame": start,
            "durationFrames": end - start,
            "eyebrow": scene.get("scene_id", f"S{index + 1:02d}"),
            "title": visual,
            "body": "",
            "codeLines": [],
            "steps": [],
            "caption": "",
            "captionCues": scene_captions,
            "sourceScene": scene,
        })
    if not scenes:
        errors.append("storyboard must contain at least one exportable scene")
    if errors:
        return None
    unmapped_cues = len(caption_cues) - len(mapped_cues)
    caption_note = "Timed caption cues came only from the supplied subtitle file; no speech transcription or caption timing was generated." if caption_cues else "No caption file was supplied; captions were left empty."
    if unmapped_cues:
        caption_note += f" {unmapped_cues} cue(s) fell outside storyboard scene ranges and were omitted from playback."
    return {
        "width": width,
        "height": height,
        "fps": fps,
        "presenterVideo": presenter_video,
        "presenterPosition": "50% 30%",
        "scenes": scenes,
        "mappingNotes": [
            "Scene time ranges and visual concepts were copied from the approved storyboard.",
            "The original scene record is retained under sourceScene for manual editing.",
            "Code highlights, UI recreation, diagrams, transitions, and animation timing were not inferred; implement and review them before rendering.",
            caption_note,
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("storyboard", type=Path, help="approved storyboard JSON")
    parser.add_argument("state", type=Path, help="matching production-state JSON")
    parser.add_argument("config", type=Path, help="approved production-config JSON")
    parser.add_argument("--presenter-video", default="", help="optional video path relative to the Remotion project's public/ directory")
    parser.add_argument("--captions", type=Path, help="optional timed .srt or .vtt captions file")
    parser.add_argument("--output", type=Path, help="write props JSON to a new file; stdout is the default")
    args = parser.parse_args()

    if args.presenter_video:
        media_path = PurePosixPath(args.presenter_video)
        if media_path.is_absolute() or ".." in media_path.parts or "\\" in args.presenter_video or ":" in args.presenter_video:
            parser.error("presenter-video must be a safe relative path inside public/")
    errors = []
    storyboard = load_json(args.storyboard, errors)
    state = load_json(args.state, errors)
    config = load_json(args.config, errors)
    caption_cues = []
    if args.captions:
        try:
            caption_cues = parse_caption_file(args.captions)
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            errors.append(f"could not read captions: {exc}")
    props = build_props(storyboard, state, config, args.presenter_video, caption_cues, errors) if not errors else None
    if errors:
        print("Remotion props export failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    encoded = json.dumps(props, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        if args.output.exists():
            print(f"Output already exists: {args.output}", file=sys.stderr)
            return 2
        try:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(encoded, encoding="utf-8")
        except OSError as exc:
            print(f"Could not write props JSON: {exc}", file=sys.stderr)
            return 2
    else:
        print(encoded, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
