# Technical Video Editor Skill

Technical Video Editor is an installable Claude Skill for planning and producing technically accurate educational videos from presenter footage and a script. It guides source analysis, storyboards, visual proofs of concept, scene review, rendering when supported, and final QA.

## Features

- A staged production workflow with explicit storyboard, visual, and final-render approval gates.
- Local video metadata and contact-sheet helpers when FFmpeg/ffprobe are available.
- Optional heuristic scene-change candidates to guide source review.
- Objective audio level and thresholded-silence estimates when the source contains audio.
- Storyboard and production-state validation.
- Timed transcript-to-storyboard dialogue coverage reports.
- Reusable visual-system and proof-of-concept templates.
- An optional Remotion project starter for compatible, authorized local environments.
- A gated exporter that maps approved storyboard timing into Remotion props while retaining the source scene records.
- MP4 verification and a static security audit.

The Skill preserves original presenter audio by default, avoids invented technical claims or product UI, and adapts to the active runtime. See [usage](USAGE.md), [runtime and privacy](references/runtime-and-privacy.md), and [security](SECURITY.md).

## Install

- **Claude.ai:** Upload the generated `dist/technical-video-editor-v<version>.zip` through **Customize → Skills → Create skill → Upload a skill**.
- **Claude Code:** Follow [installation instructions](INSTALLATION.md) to add the repository marketplace or load a local development copy.

In Claude Code, install directly with `/plugin install technical-video-editor --marketplace MaheshSamale/visual-flow`.

## Supported outputs

The Skill can prepare analysis reports, storyboards, visual-system specs, proof-of-concept previews, editable project source, assets, and QA reports. MP4 rendering is only available when a compatible renderer and its dependencies are confirmed in the active environment. FFmpeg by itself is reported as media-processing capability, not a complete scene renderer. See [capability detection](workflows/capability-detection.md).

## Example prompts

- “Help me turn this recording and transcript into a short vertical lesson. Start with source analysis and stop for storyboard approval.”
- “Review this storyboard for timing, dialogue coverage, technical accuracy, and mobile readability.”
- “Create one proof-of-concept scene using the approved style, and list any placeholder assets.”
- “Check whether this environment can render the approved project. Do not install anything.”

## Troubleshooting

- If metadata or contact-sheet preparation is unavailable, check that `ffprobe` and `ffmpeg` are on PATH; the original source is not changed.
- If render verification is partial, review each JSON check and complete visual or synchronization checks manually.
- If Remotion is unavailable, do not auto-install it. Deliver supported editable artifacts and report rendering as unavailable.
- For install and update issues, see [installation](INSTALLATION.md).

## Contributing

See [contributing](CONTRIBUTING.md), [development](DEVELOPMENT.md), and [security](SECURITY.md). Do not include private source footage, credentials, or generated user deliverables in contributions.
