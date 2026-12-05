# Storyboard guidance

Every scene needs a stable ID, start and end timestamps, duration, spoken dialogue, presenter treatment, visual concept, animation requirements, code/UI demonstration requirements, transition, audio treatment, and asset requirements.

## Timing and dialogue

- Derive timing from source media or an explicitly supplied transcript with timecodes. If timing is estimated, mark it as estimated and ask for confirmation.
- Use contiguous ranges unless the edit intentionally includes a gap, overlap, or removed section; explain those choices.
- When a scene creates an intentional gap or overlap, add a non-empty `edit_decision` to that scene (or the adjoining scene) explaining why.
- Keep dialogue verbatim unless the user requests a rewrite. Mark proposed edits separately from source speech.
- Preserve meaningful pauses, emphasis, and breathing room where they support comprehension.

## Visual design

- Give each visual a teaching purpose tied to the spoken point.
- Use code only when syntax and behavior are checked against supplied material or a reliable available source. Mark unknown details; never invent APIs, product UI, metrics, or technical claims.
- Label recreated UI as a recreation. Use real product interfaces only when provided or inspectable in the current environment.
- Design for the target aspect ratio and readable mobile text. Avoid covering the presenter's face or important controls.
- Specify camera framing, layout, motion, on-screen copy, asset provenance, and transitions concretely enough to implement.

## Required scene record

`scene_id`, `start`, `end`, `duration_seconds`, `spoken_dialogue`, `presenter_treatment`, `visual_concept`, `animation_requirements`, `code_or_ui_demonstration`, `transition`, `audio_treatment`, `asset_requirements`, and `status`.

`edit_decision` is optional for continuous edits and required to explain a detected gap or overlap. Run `scripts/validate_production.py storyboard.json --state production-state.json` after editing a project to check required fields, timestamp/duration agreement, continuity exceptions, scene statuses, and state references.
