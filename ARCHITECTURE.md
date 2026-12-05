# Architecture

The repository keeps the installable Skill self-contained in `technical-video-editor/`. Its root `SKILL.md` is the canonical standalone entry point. The Claude Code plugin exposes the same instructions from `technical-video-editor/skills/technical-video-editor/SKILL.md`; the package validator checks that the copies match.

## Progressive disclosure

`SKILL.md` contains core behavior and a resource map. Detailed procedures live in `workflows/`, domain guidance in `references/`, and editable starting points in `templates/`. Runtime capability inspection, metadata-only video inspection, and package validation are small Python scripts with no third-party runtime dependency.

## Production state

`templates/production-state.json` is the source of truth for preferences, source-analysis status, approval gates, scene records, and deliverable verification. Scene content and timing belong in storyboard data; presentation and render settings belong in production configuration; source media remains outside the Skill package.

## Render strategy

Capability discovery precedes any output promise. The workflow prefers a renderer already available in the environment; it may use Remotion only when Node.js, dependencies, browser support, and execution permissions are confirmed. FFmpeg is used for media processing only when present. When a compatible renderer is unavailable, the workflow supplies the artifacts it can create and states what remains unrendered.
