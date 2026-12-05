# Technical Video Editor

Technical Video Editor is an installable Claude Skill for planning and producing technical educational videos from presenter footage and a script. It guides source analysis, storyboard review, visual approval, production, scene review, rendering, and delivery. It does not promise that a particular Claude runtime can render video; the workflow checks available capabilities before choosing outputs.

## Who it is for

Creators making programming lessons, product walkthroughs, technical explainers, and educational videos who want a repeatable editing plan that preserves their presenter and voice.

## Features

- Structured source analysis and timestamped storyboard planning.
- Required approval gates before visual production and final rendering.
- Runtime capability report and render strategy selection.
- Reusable scene state, transcript-to-storyboard coverage, visual templates, render QA, and release checks.
- Privacy-first guidance: media stays in the current environment unless the user explicitly consents to a transfer.

## Install

For Claude.ai, upload `dist/technical-video-editor-v<version>.zip` through **Customize → Skills → Create skill → Upload a skill**. The ZIP builder uses the plugin manifest version. See [INSTALLATION.md](INSTALLATION.md). For Claude Code, add this repository as a marketplace and install `technical-video-editor`; see [INSTALLATION.md](INSTALLATION.md).

## Example prompts

- “Turn this face-camera recording and script into a technical explainer. First analyze them and propose a storyboard; wait for my approval.”
- “Use a 9:16 format, 30 FPS, preserve my voice, and show a clear animated explanation of this code.”
- “Revise scene 4: keep me visible on the left and replace the generic diagram with a data-flow animation.”

The Skill asks for missing source materials or preferences, reports runtime limits, and pauses at the specified review gates. It never labels an unrendered project as a finished MP4.

## Outputs and runtime limits

Depending on available tools, outputs may include analysis, storyboard, editable scene metadata, SVG/HTML assets, a project source tree, or a verified MP4. FFmpeg, browser renderers, package installation, and upload/download support are not assumed. Review [USAGE.md](USAGE.md) and [SECURITY.md](SECURITY.md) before using sensitive media.

## Project structure

- [`technical-video-editor/`](technical-video-editor/): standalone Claude Skill package and Claude Code plugin.
- [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json): repository marketplace catalog.
- [`scripts/`](scripts/): dependency-light package checks and ZIP builder.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [DEVELOPMENT.md](DEVELOPMENT.md). Work from `stable` through a `wip_ms_*` feature branch and open a pull request into `stable`. Production releases require explicit approval.

See [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) for the feature roadmap.

## License

MIT. See [LICENSE](LICENSE).
