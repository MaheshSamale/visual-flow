#!/usr/bin/env python3
"""Validate storyboard timing and production-state references without dependencies."""

import argparse
import json
import math
import re
import sys
from pathlib import Path

TIMESTAMP = re.compile(r"^(\d{2,}):(\d{2}):(\d{2})\.(\d{3})$")
SCENE_FIELDS = (
    "scene_id", "start", "end", "duration_seconds", "spoken_dialogue",
    "presenter_treatment", "visual_concept", "animation_requirements",
    "code_or_ui_demonstration", "transition", "audio_treatment",
    "asset_requirements", "status",
)
SCENE_TEXT_FIELDS = (
    "scene_id", "start", "end", "spoken_dialogue", "presenter_treatment",
    "visual_concept", "transition", "audio_treatment",
)
SCENE_STATUSES = {"pending", "approved", "rejected"}
STATE_STATUSES = {
    "source_analysis_status": {"pending", "in_progress", "complete", "unavailable"},
    "storyboard_status": {"pending_approval", "approved", "rejected", "in_progress"},
    "visual_proof_status": {"pending_approval", "approved", "rejected", "complete"},
    "final_render_status": {"not_started", "awaiting_approval", "approved", "rendering", "complete", "failed"},
}
TOLERANCE_SECONDS = 0.05


def timestamp_seconds(value):
    match = TIMESTAMP.fullmatch(value) if isinstance(value, str) else None
    if not match:
        raise ValueError("must use HH:MM:SS.mmm timestamp format")
    hours, minutes, seconds, millis = map(int, match.groups())
    if minutes > 59 or seconds > 59:
        raise ValueError("minutes and seconds must be between 00 and 59")
    return hours * 3600 + minutes * 60 + seconds + millis / 1000


def load_json(path, errors):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{path}: could not read JSON: {exc}")
        return None


def validate_storyboard(path, data, errors):
    if not isinstance(data, dict):
        errors.append(f"{path}: storyboard root must be an object")
        return set()
    if data.get("version") != 1:
        errors.append(f"{path}: version must be 1")
    confidence = data.get("timing_confidence")
    if not isinstance(confidence, str) or confidence not in {"exact", "estimated", "unknown"}:
        errors.append(f"{path}: timing_confidence must be exact, estimated, or unknown")

    source_duration = data.get("source_duration_seconds")
    if source_duration is not None and (
        isinstance(source_duration, bool) or not isinstance(source_duration, (int, float))
        or not math.isfinite(source_duration) or source_duration <= 0
    ):
        errors.append(f"{path}: source_duration_seconds must be null or a positive finite number")
        source_duration = None

    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append(f"{path}: scenes must be a non-empty array")
        return set()

    ids = set()
    parsed = []
    for index, scene in enumerate(scenes, 1):
        label = f"{path}: scenes[{index - 1}]"
        if not isinstance(scene, dict):
            errors.append(f"{label} must be an object")
            continue
        for field in SCENE_FIELDS:
            if field not in scene:
                errors.append(f"{label} is missing required field {field!r}")
        for field in SCENE_TEXT_FIELDS:
            if field in scene and not isinstance(scene[field], str):
                errors.append(f"{label}.{field} must be a string")
        scene_id = scene.get("scene_id")
        if isinstance(scene_id, str) and scene_id:
            if scene_id in ids:
                errors.append(f"{label}: duplicate scene_id {scene_id!r}")
            ids.add(scene_id)
        else:
            errors.append(f"{label}.scene_id must be a non-empty string")

        for field in ("animation_requirements", "asset_requirements"):
            value = scene.get(field)
            if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
                errors.append(f"{label}.{field} must be an array of strings")
        demo = scene.get("code_or_ui_demonstration")
        if demo is not None and not isinstance(demo, str):
            errors.append(f"{label}.code_or_ui_demonstration must be a string or null")
        status = scene.get("status")
        if not isinstance(status, str) or status not in SCENE_STATUSES:
            errors.append(f"{label}.status must be pending, approved, or rejected")

        try:
            start = timestamp_seconds(scene.get("start"))
            end = timestamp_seconds(scene.get("end"))
        except ValueError as exc:
            errors.append(f"{label}: invalid timestamp: {exc}")
            continue
        if end <= start:
            errors.append(f"{label}: end must be later than start")
        duration = scene.get("duration_seconds")
        if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not math.isfinite(duration) or duration <= 0:
            errors.append(f"{label}.duration_seconds must be a positive finite number")
        elif abs((end - start) - duration) > TOLERANCE_SECONDS:
            errors.append(f"{label}: duration_seconds does not match start/end timestamps")
        if source_duration is not None and end > source_duration + TOLERANCE_SECONDS:
            errors.append(f"{label}: end exceeds source_duration_seconds")
        parsed.append((index, start, end, scene))

    if parsed != sorted(parsed, key=lambda item: (item[1], item[0])):
        errors.append(f"{path}: scenes must be ordered by start timestamp")
    parsed.sort(key=lambda item: (item[1], item[0]))
    for current, following in zip(parsed, parsed[1:]):
        _, _, previous_end, previous_scene = current
        next_index, next_start, _, next_scene = following
        delta = next_start - previous_end
        if abs(delta) > TOLERANCE_SECONDS:
            decision = next_scene.get("edit_decision") or previous_scene.get("edit_decision")
            kind = "gap" if delta > 0 else "overlap"
            if not isinstance(decision, str) or not decision.strip():
                errors.append(f"{path}: scenes[{next_index - 1}] creates an unexplained {kind}; add an edit_decision")
    return {scene["scene_id"]: scene.get("status") for scene in scenes if isinstance(scene, dict) and isinstance(scene.get("scene_id"), str)}


def validate_state(path, data, storyboard_statuses, errors):
    if not isinstance(data, dict):
        errors.append(f"{path}: production state root must be an object")
        return
    for field, allowed in STATE_STATUSES.items():
        value = data.get(field)
        if not isinstance(value, str) or value not in allowed:
            errors.append(f"{path}: {field} must be one of {', '.join(sorted(allowed))}")
    state_scenes = data.get("scenes")
    if not isinstance(state_scenes, list):
        errors.append(f"{path}: scenes must be an array")
        return
    state_ids = set()
    for index, scene in enumerate(state_scenes, 1):
        label = f"{path}: scenes[{index - 1}]"
        if not isinstance(scene, dict):
            errors.append(f"{label} must be an object with scene_id and status")
            continue
        scene_id, status = scene.get("scene_id"), scene.get("status")
        if not isinstance(scene_id, str) or not scene_id:
            errors.append(f"{label}.scene_id must be a non-empty string")
        elif scene_id in state_ids:
            errors.append(f"{label}: duplicate scene_id {scene_id!r}")
        else:
            state_ids.add(scene_id)
        if not isinstance(status, str) or status not in SCENE_STATUSES:
            errors.append(f"{label}.status must be pending, approved, or rejected")
    storyboard_ids = set(storyboard_statuses)
    if storyboard_ids != state_ids:
        missing = sorted(storyboard_ids - state_ids)
        extra = sorted(state_ids - storyboard_ids)
        if missing:
            errors.append(f"{path}: missing state for storyboard scene(s): {', '.join(missing)}")
        if extra:
            errors.append(f"{path}: state references unknown storyboard scene(s): {', '.join(extra)}")
    for scene in state_scenes:
        if not isinstance(scene, dict):
            continue
        scene_id = scene.get("scene_id")
        if isinstance(scene_id, str) and scene_id in storyboard_statuses and scene.get("status") != storyboard_statuses[scene_id]:
            errors.append(f"{path}: status for scene {scene_id!r} differs from the storyboard")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("storyboard", type=Path, help="storyboard JSON file")
    parser.add_argument("--state", type=Path, help="optional production-state JSON file")
    args = parser.parse_args()

    errors = []
    storyboard = load_json(args.storyboard, errors)
    statuses = validate_storyboard(args.storyboard, storyboard, errors) if storyboard is not None else {}
    if args.state:
        state = load_json(args.state, errors)
        if state is not None:
            validate_state(args.state, state, statuses, errors)
    if errors:
        print("Production validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Production validation passed: storyboard fields, timing, continuity, and supplied state references are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
