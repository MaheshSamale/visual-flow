# Implementation plan

This roadmap turns the initial repository into the reusable Claude Skill described in the product brief. Each feature starts from `stable` in its own `wip_ms_*` branch and is integrated through a pull request into `stable`. Release and `main` promotion remain approval-gated.

## 1. Skill architecture — `wip_ms_skill_architecture`

Current branch. Establish the installable package, progressive-disclosure layout, core production/approval instructions, initial capability report, templates, safety notes, marketplace/plugin manifests, and a versioned Custom Skill ZIP builder. Before integration, run the package validator, review the ZIP contents, and run Anthropic's `claude plugin validate` when Claude Code is available.

## 2. Source analysis — `wip_ms_video_analysis`

Extend the initial metadata-only ffprobe helper into repeatable analysis artifacts for footage, script coverage, dialogue timing, scene boundaries, framing, background, and audio. Record evidence and confidence, use available tools only, and request source annotations when inspection is unsupported.

## 3. Storyboard and state — `wip_ms_storyboard`

Define and validate scene metadata, timestamps, dialogue coverage, approval states, edit decisions, and source references. Add checks for required scene fields, duration continuity, and explicit approval transitions.

## 4. Visual proof of concept — `wip_ms_visual_design`

Add reusable visual-system guidance and representative scene templates for presenter layouts, captions, code/terminal/UI demonstrations, diagrams, data flows, and transitions. Keep factual grounding and asset provenance visible.

## 5. Adaptive render pipeline — `wip_ms_render_pipeline`

Implement render-source scaffolding and media processing only for confirmed runtime capabilities. Prefer available local tools, make dependency requirements explicit, and provide a useful artifact-only path when MP4 rendering cannot run.

## 6. Quality assurance — `wip_ms_quality_assurance`

Expand checks for project integrity, missing assets, untrusted-input handling, output metadata, audio/video synchronization, playback, safe command use, and truthful delivery claims. Record checks as pass, fail, or unavailable.

## 7. Distribution and release — `wip_ms_documentation`

Validate Claude.ai package upload and Claude Code marketplace installation on supported clients. Finalize installation/troubleshooting docs, changelog, release ZIP, and release notes. Do not publish or promote to `main` without explicit approval.
