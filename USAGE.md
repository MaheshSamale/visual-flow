# Usage

## Start a project

Provide the source video and matching script, then describe the audience, goal, desired style, and any required scenes. The default output preferences are 9:16, 1080×1920, 30 FPS, MP4, and source-duration preservation. You may change any of these.

The Skill first checks what the current environment can actually inspect and render. It records unavailable or unknown capabilities instead of assuming them. It then analyzes the media and script using only available tools. If speech recognition or media inspection is unavailable, it asks for a transcript, timestamps, or user observations and labels those inputs accordingly.

## Approval flow

1. Review the source-analysis report and correct misunderstandings.
2. Review the timestamped storyboard. Explicitly approve it before scene production.
3. Review a visual proof of concept and explicitly approve the visual direction.
4. Review scene status and revisions during production.
5. Explicitly approve the final render configuration before rendering.
6. Review the QA report and deliverables.

Approval is specific to the artifact reviewed. A material change to timing, style, source footage, or render settings returns the affected stage to review.

## Scene revisions

Refer to a scene ID and state what should change, for example: “Reject S04; keep the dialogue and timing, but show a data-flow animation with labels. Keep all labels readable on mobile.” The Skill records status as `pending`, `approved`, or `rejected` and carries approved changes into the project state.

## Output claims

An MP4 is reported as complete only after file existence, nonzero size, metadata, audio presence, and playback/decoding checks have succeeded. If the runtime cannot render or verify an MP4, the Skill reports that clearly and supplies the artifacts it did produce, such as an editable project, scene JSON, storyboard, or QA checklist.
