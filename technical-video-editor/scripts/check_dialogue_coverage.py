#!/usr/bin/env python3
"""Compare storyboard dialogue with a supplied timed SRT/WebVTT transcript."""

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

from export_remotion_props import parse_caption_file
from validate_production import load_json, timestamp_seconds, validate_storyboard

WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)?", re.UNICODE)


def words(text):
    return [item.casefold().replace("’", "'") for item in WORD.findall(text)]


def compare_scene(scene_words, transcript_words):
    if not scene_words:
        return {"dialogue_word_count": 0, "transcript_word_count": len(transcript_words), "matched_word_count": 0, "matched_transcript_word_count": 0, "coverage_percent": None, "transcript_coverage_percent": 0.0 if transcript_words else None, "status": "no_storyboard_dialogue", "unmatched_word_samples": []}
    if not transcript_words:
        return {"dialogue_word_count": len(scene_words), "transcript_word_count": 0, "matched_word_count": 0, "matched_transcript_word_count": 0, "coverage_percent": 0.0, "transcript_coverage_percent": None, "status": "no_assigned_transcript", "unmatched_word_samples": scene_words[:12], "unmatched_transcript_word_samples": []}
    matcher = difflib.SequenceMatcher(None, scene_words, transcript_words, autojunk=True)
    matched_dialogue = set()
    matched_transcript = set()
    for block in matcher.get_matching_blocks():
        matched_dialogue.update(range(block.a, block.a + block.size))
        matched_transcript.update(range(block.b, block.b + block.size))
    unmatched = [word for index, word in enumerate(scene_words) if index not in matched_dialogue]
    unmatched_transcript = [word for index, word in enumerate(transcript_words) if index not in matched_transcript]
    matched_count = len(matched_dialogue)
    transcript_match_count = len(matched_transcript)
    coverage = round(matched_count / len(scene_words) * 100, 2)
    transcript_coverage = round(transcript_match_count / len(transcript_words) * 100, 2)
    if matched_count == len(scene_words) and transcript_match_count == len(transcript_words):
        status = "full_text_match"
    elif matched_count:
        status = "partial_text_match"
    else:
        status = "no_text_match"
    return {
        "dialogue_word_count": len(scene_words),
        "transcript_word_count": len(transcript_words),
        "matched_word_count": matched_count,
        "matched_transcript_word_count": transcript_match_count,
        "coverage_percent": coverage,
        "transcript_coverage_percent": transcript_coverage,
        "status": status,
        "unmatched_word_samples": unmatched[:12],
        "unmatched_transcript_word_samples": unmatched_transcript[:12],
    }


def analyze(storyboard_path, transcript_path):
    errors = []
    storyboard = load_json(storyboard_path, errors)
    if errors:
        return None, errors
    validate_storyboard(storyboard_path, storyboard, errors)
    if errors:
        return None, errors
    try:
        cues = parse_caption_file(transcript_path)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        return None, [f"could not read timed transcript: {exc}"]

    scenes = []
    scene_intervals = [
        (scene, timestamp_seconds(scene["start"]), timestamp_seconds(scene["end"]))
        for scene in storyboard["scenes"]
    ]
    cues_by_scene = [[] for _ in scene_intervals]
    assigned_cues = set()
    boundary_cues = []
    for cue_index, cue in enumerate(cues):
        overlaps = []
        for scene_index, (scene, start, end) in enumerate(scene_intervals):
            overlap = min(cue["end"], end) - max(cue["start"], start)
            if overlap > 0:
                overlaps.append((overlap, scene_index, scene, start, end))
        if not overlaps:
            continue
        overlaps.sort(key=lambda item: (-item[0], item[1]))
        _, owner_index, owner_scene, owner_start, owner_end = overlaps[0]
        cues_by_scene[owner_index].append(cue)
        assigned_cues.add(cue_index)
        if cue["start"] < owner_start or cue["end"] > owner_end or len(overlaps) > 1:
            boundary_cues.append({
                "cue_index": cue_index + 1,
                "assigned_scene_id": owner_scene["scene_id"],
                "overlapping_scene_ids": [item[2]["scene_id"] for item in overlaps],
                "start_seconds": cue["start"],
                "end_seconds": cue["end"],
            })

    total_words = 0
    matched_words = 0
    total_transcript_words = 0
    matched_transcript_words = 0
    for scene_index, (scene, _, _) in enumerate(scene_intervals):
        assigned = cues_by_scene[scene_index]
        storyboard_words = words(scene.get("spoken_dialogue", ""))
        transcript_words = words(" ".join(cue["text"] for cue in assigned))
        result = compare_scene(storyboard_words, transcript_words)
        result.update({
            "scene_id": scene["scene_id"],
            "start": scene["start"],
            "end": scene["end"],
            "assigned_transcript_cue_count": len(assigned),
        })
        total_words += result["dialogue_word_count"]
        matched_words += result["matched_word_count"]
        total_transcript_words += result.get("transcript_word_count", 0)
        matched_transcript_words += result.get("matched_transcript_word_count", 0)
        scenes.append(result)

    unassigned = [
        {"cue_index": index + 1, "start_seconds": cue["start"], "end_seconds": cue["end"]}
        for index, cue in enumerate(cues) if index not in assigned_cues
    ]
    report = {
        "status": "text_alignment_complete",
        "storyboard": storyboard_path.name,
        "timed_transcript": transcript_path.name,
        "matching_method": "case-insensitive word-token alignment; punctuation ignored",
        "overall_dialogue_word_count": total_words,
        "overall_matched_word_count": matched_words,
        "overall_coverage_percent": round(matched_words / total_words * 100, 2) if total_words else None,
        "overall_transcript_word_count": total_transcript_words,
        "overall_transcript_coverage_percent": round(matched_transcript_words / total_transcript_words * 100, 2) if total_transcript_words else None,
        "unassigned_transcript_cues": unassigned,
        "transcript_cues_crossing_scene_boundaries": boundary_cues,
        "scenes": scenes,
        "limitation": "This compares text and time ranges only. It does not transcribe audio, verify that the speaker said these words, assess timing within a cue, or decide whether an omission is editorially intentional.",
    }
    return report, []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("storyboard", type=Path, help="storyboard JSON")
    parser.add_argument("transcript", type=Path, help="timed .srt or .vtt transcript/caption file")
    parser.add_argument("--output", type=Path, help="write JSON report to a new file; stdout is the default")
    args = parser.parse_args()
    report, errors = analyze(args.storyboard, args.transcript)
    if errors:
        print("Dialogue coverage check failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    encoded = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        if args.output.exists():
            print(f"Output already exists: {args.output}", file=sys.stderr)
            return 2
        try:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(encoded, encoding="utf-8")
        except OSError as exc:
            print(f"Could not write report: {exc}", file=sys.stderr)
            return 2
    else:
        print(encoded, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
