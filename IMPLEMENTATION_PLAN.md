# Implementation plan

This roadmap tracks coding completeness for the reusable Claude Skill described in the product brief. The repository owner manages feature branches and merges; implementation continues on the user-selected checkout. Once coding is complete, provide a dependency-aware branch merge sequence. Publishing and `main` promotion remain owner-managed.

## 1. Skill architecture — `wip_ms_skill_architecture`

**Foundation implemented in this checkout.** Establish the installable package, progressive-disclosure layout, core production/approval instructions, capability report, templates, safety notes, marketplace/plugin manifests, and a versioned Custom Skill ZIP builder. Package and Claude plugin validation pass.

## 2. Source analysis — `wip_ms_video_analysis`

**Local technical analysis implemented; editorial analysis remains partial.** Local ffprobe metadata, sparse contact sheets, FFmpeg scene-change candidates, and objective audio-level/silence measurements are available. Speech transcription, listening-based quality review, and presenter-framing assessment remain dependent on available tools or user-supplied annotations. A separate timed transcript-to-storyboard checker measures text coverage without claiming speech recognition.

## 3. Storyboard and state — `wip_ms_storyboard`

**Validation foundation implemented.** Required scene fields, timestamp/duration arithmetic, ordering, continuity exceptions, statuses, production-state scene references, and timed transcript text coverage are checked. Editorial review is still needed for intentional edits and boundary cues; approval is enforced by workflow instructions, not an immutable approval-history log.

## 4. Visual proof of concept — `wip_ms_visual_design`

**Design resources implemented.** Added visual-system tokens, scene-pattern guidance, and an accessible self-contained HTML design sample. Project-specific rendered proof and asset provenance still happen during a user project.

## 5. Adaptive render pipeline — `wip_ms_render_pipeline`

**Starter and first-pass project export implemented; full runtime rendering remains open.** Capability reporting distinguishes Remotion readiness, media-processing-only, and artifact-only. The optional local Remotion starter accepts an approval-gated props export, including supplied SRT/WebVTT captions. This checkout currently has FFmpeg but no confirmed Remotion project/browser, so an MP4 render path is not ready here.

## 6. Quality assurance — `wip_ms_quality_assurance`

**Core automated checks implemented; visual QA remains manual.** Added a read-only credential/shell-use audit and MP4 metadata/full-decode verifier. Audio synchronization, captions, crop, visual quality, missing assets, and storyboard match still require review evidence.

## 7. Distribution and release — `wip_ms_documentation`

**Documentation and automated release preflight implemented; distribution validation remains open.** The ZIP builder now derives its filename from the plugin version; validation checks marketplace/plugin version agreement, and `scripts/check_release.py` reports automated checks plus manual gates. Claude CLI checks pass. The current preflight correctly blocks publication while `Unreleased` notes remain. Interactive Claude.ai upload, clean-client marketplace installation, and maintainer branch review still need completion.
