# Remotion editable project starter

This optional local template demonstrates a vertical presenter-backed composition with editable scene cards, code snippets, simple process diagrams, and caption slots. It is a starter, not a finished edit. Replace all sample copy and tune layout, framing, timing, and assets against the approved storyboard.

The scaffold pins Remotion packages to `4.0.548` and keeps the `remotion` and `@remotion/cli` versions aligned. Before using it, review Remotion's current [render CLI documentation](https://www.remotion.dev/docs/render), [composition API](https://www.remotion.dev/docs/composition), and [license and terms](https://www.remotion.dev/docs/license). This Skill and its MIT license do not grant a license to Remotion.

## Local use

1. Copy this directory to a project working folder outside the Skill package.
2. Add the approved presenter video under `public/` and set `presenterVideo` in `src/Root.tsx` to its filename. Leave it empty for a graphics-only preview.
3. For an approved project, generate a first-pass props file from the storyboard, matching production state, and render config with `python3 <skill-path>/scripts/export_remotion_props.py storyboard.json production-state.json production-config.json --presenter-video presenter.mp4 --captions captions.vtt --output props.json`. Both media arguments are optional. The exporter requires explicit storyboard and visual-proof approvals. It maps scene timing and visual concepts while preserving source scene records. If an SRT or WebVTT file is supplied, its cues are clipped to scene ranges and played at those times; no speech transcription or timing is generated. It does not translate animation notes into diagrams; edit and review the composition before rendering.
4. Adjust `presenterPosition` in the props file or component after reviewing the actual footage so overlays avoid the presenter's face. Confirm scene frame ranges match the approved timing and source duration.
5. Review the project and install the exact dependencies only in an approved local environment: `npm install`.
6. Open the editable timeline with `npm run studio`. Render only after explicit approval: `npm run render -- --props=./props.json`.
7. Verify the resulting file with `python3 <skill-path>/scripts/verify_render.py out/final.mp4 --config <production-config.json> --expected-duration <seconds> --expect-audio yes`.

Dependency installation and the first Remotion render may download software. Capability detection does not install packages or contact the network. Keep the user's footage local, do not add it to source control, and do not run install/render steps without confirming that the active environment and user have authorized them. Remotion renders from an entry point and composition ID; the project scripts use explicit values rather than relying on an interactive picker.

The presenter video is played as a full-frame background with its audio enabled. This generic composition does not automatically perform face tracking, crop selection, speech transcription, code validation, or synchronization to dialogue. Review and adapt those aspects manually before production.
