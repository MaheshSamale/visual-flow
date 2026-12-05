# Implementation plan

This roadmap tracks coding completeness for the reusable Claude Skill described in the product brief. The repository owner manages feature branches and merges; implementation continues on the user-selected checkout. Once coding is complete, provide a dependency-aware branch merge sequence. Publishing and `main` promotion remain owner-managed.

## 1. Skill architecture — `wip_ms_skill_architecture`

**Foundation implemented in this checkout.** Establish the installable package, progressive-disclosure layout, core production/approval instructions, capability report, templates, safety notes, marketplace/plugin manifests, and a versioned Custom Skill ZIP builder. Package and Claude plugin validation pass.

## 2. Source analysis — `wip_ms_video_analysis`

**Foundation implemented; analysis remains partial.** Local ffprobe metadata and sparse contact-sheet preparation are available. Speech transcription, automated scene-change detection, audio-quality listening, and source/script coverage analysis remain dependent on available tools or user-supplied annotations.

## 3. Storyboard and state — `wip_ms_storyboard`

**Validation foundation implemented.** Required scene fields, timestamp/duration arithmetic, ordering, continuity exceptions, statuses, and production-state scene references are checked. Dialogue coverage remains an editorial review; approval is enforced by workflow instructions, not an immutable approval-history log.

## 4. Visual proof of concept — `wip_ms_visual_design`

**Design resources implemented.** Added visual-system tokens, scene-pattern guidance, and an accessible self-contained HTML design sample. Project-specific rendered proof and asset provenance still happen during a user project.

## 5. Adaptive render pipeline — `wip_ms_render_pipeline`

**Starter and first-pass project export implemented; full runtime rendering remains open.** Capability reporting distinguishes Remotion readiness, media-processing-only, and artifact-only. The optional local Remotion starter accepts an approval-gated props export, including supplied SRT/WebVTT captions. This checkout currently has FFmpeg but no confirmed Remotion project/browser, so an MP4 render path is not ready here.

## 6. Quality assurance — `wip_ms_quality_assurance`

**Core automated checks implemented; visual QA remains manual.** Added a read-only credential/shell-use audit and MP4 metadata/full-decode verifier. Audio synchronization, captions, crop, visual quality, missing assets, and storyboard match still require review evidence.

## 7. Distribution and release — `wip_ms_documentation`

**Documentation and local packaging implemented; distribution validation remains open.** Usage, architecture, development, release, security, and installation docs plus a validated development ZIP are present. Claude CLI manifest checks pass; interactive Claude.ai upload and marketplace installation still need maintainer validation. Do not publish or promote to `main` without explicit approval.
