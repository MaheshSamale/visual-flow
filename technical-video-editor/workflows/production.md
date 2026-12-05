# Production workflow

## Stage 0: capabilities

Follow [capability detection](capability-detection.md). Do not promise unsupported inspection or export.

## Stage 1: source analysis

Inspect available footage and script; report source duration, dimensions, frame rate, audio presence/quality, scene changes, presenter placement/background, dialogue coverage, timing confidence, technical concepts, and candidate visuals. When local execution and FFmpeg/ffprobe are available, `scripts/prepare_source_analysis.py` creates a metadata JSON report, sparse local contact sheet, heuristic scene-change candidates, and objective audio level/silence estimates when filters are supported. Review scene candidates against the source; they are not editorial scene labels. Audio measurements are not a subjective quality assessment. The helper does not transcribe speech. For metadata alone, `scripts/analyze_video.py` avoids rendering. Distinguish observations from inference and unknowns. If tools cannot inspect an item, request a transcript, timecodes, or user notes. Use [the source-analysis template](../templates/source-analysis.md) and retain source media unchanged.

## Stage 2: storyboard approval

Create one scene record per segment using every field in [storyboard guidance](../references/storyboard.md). Run `scripts/validate_production.py <storyboard.json> --state <production-state.json>` to check scene fields, timing arithmetic, unexplained gaps/overlaps, statuses, and state references. When a timed transcript is available, run `scripts/check_dialogue_coverage.py <storyboard.json> <transcript.srt-or-vtt>` to compare scene dialogue with timed subtitle text. Treat it as text alignment, then review omissions and boundary cues editorially. Present the report and storyboard; stop until the user explicitly approves the storyboard.

## Stage 3: visual proof of concept

Use [visual design guidance](../references/visual-design.md) and adapt [the visual-system template](../templates/visual-system.json) to the approved project direction. Create one representative scene or visual sample showing typography, colors, motion, presenter layout, code/UI treatment, and a transition. The [self-contained HTML preview](../templates/visual-proof-of-concept.html) is a design reference and fallback artifact; label it as a template, not a rendered scene. Identify any placeholder assets. Stop for explicit visual approval before applying the look to full production. If the environment cannot render a sample, provide the closest verifiable preview artifact and describe its limits.

## Stage 4: production

Implement approved scenes using the selected runtime strategy. When Remotion is supported and authorized, adapt the optional [Remotion starter project](../templates/remotion-project/README.md). After storyboard and visual-proof approvals, `scripts/export_remotion_props.py` can create first-pass timing and visual-concept props while retaining each source scene. It can map cues from a supplied SRT or WebVTT file, but does not transcribe speech or infer caption timing, code, diagrams, or transitions. Keep content, scene metadata, visual configuration, assets, and rendering logic separate. Keep an asset log with source/license/provenance. Use supplied technical material; ask about unresolved factual claims. Update production state as scenes become pending, approved, or rejected.

## Stage 5: scene review

Show scene previews or the best available review artifact in scene-ID order. Accept targeted revisions to timing, layout, typography, animation, assets, captions, and transitions. A rejected scene returns to pending after edits. Do not treat silence as approval.

## Stage 6: final render and QA

Show the render settings and request explicit approval before rendering. Follow [render and QA](render-and-qa.md); when available, run `scripts/verify_render.py` against the produced file and report every check as pass, fail, or not available.

## Stage 7: delivery

Deliver only artifacts that exist and have been verified. Include final MP4 if verified, editable project, reusable assets, storyboard, production configuration, usage notes, and QA report as available. Clearly label missing or unrendered deliverables.
