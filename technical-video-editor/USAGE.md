# Usage

## Start a project

Provide the presenter recording, its script or transcript, the intended audience, the teaching goal, the target platform, and any requested changes. Include timecodes when known. The Skill checks the available tools before it commits to a type of analysis or export.

## Review stages

1. **Source analysis:** Record observed metadata, visual review evidence, dialogue coverage, inferences, and unknowns. Keep source media unchanged.
2. **Storyboard:** Create one timestamped record per scene. Review timing and technical claims; run the production validator. The Skill waits for explicit approval.
3. **Visual proof:** Present one sample of typography, color, presenter treatment, code/UI design, motion, and transition. Identify placeholders and wait for approval.
4. **Production and scene review:** Build approved scenes, record asset provenance, and show review artifacts in scene order. Rejected scenes return to pending after changes.
5. **Render and QA:** Show the settings and wait for final-render approval. Render only if supported. Verify the result and label unavailable checks honestly.
6. **Delivery:** Provide only files that exist and have been checked. Label source projects and previews separately from a verified final MP4.

Silence does not count as approval. A user may change the default vertical format, resolution, frame rate, duration policy, audio handling, and visual style.

## Local helper examples

Run these from a local clone when Python and the stated tools are available:

```text
python3 scripts/detect_capabilities.py
python3 scripts/analyze_video.py /path/to/source.mp4
python3 scripts/prepare_source_analysis.py /path/to/source.mp4 /path/to/project/source-analysis --scene-threshold 10 --max-scenes 200 --silence-threshold-db -50 --silence-duration 0.5
python3 scripts/validate_production.py /path/to/project/storyboard.json --state /path/to/project/production-state.json
python3 scripts/check_dialogue_coverage.py /path/to/project/storyboard.json /path/to/project/transcript.vtt
python3 scripts/export_remotion_props.py /path/to/project/storyboard.json /path/to/project/production-state.json /path/to/project/production-config.json --captions /path/to/project/captions.vtt --output /path/to/project/props.json
python3 scripts/verify_render.py /path/to/project/final.mp4 --config /path/to/project/production-config.json --expected-duration 60 --expect-audio yes
python3 scripts/audit_security.py
```

The contact sheet is a sparse sample, not a full visual review. The MP4 verifier checks technical metadata and decoding; it cannot assess lip-sync, caption legibility, or editorial quality. Consult each workflow and helper's `--help` output before use.

The Remotion props exporter additionally requires `storyboard_status` and `visual_proof_status` to be approved and all scene states to match. It does not create synchronized captions or scene animations automatically.
