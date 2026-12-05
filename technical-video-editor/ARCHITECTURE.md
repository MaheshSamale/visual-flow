# Architecture

## Package layers

- `SKILL.md` contains the short entry point and directs the model to focused references, workflows, and templates.
- `workflows/` defines production order and approval checkpoints.
- `references/` contains privacy, storyboard, and visual-design constraints.
- `templates/` contains project JSON, reports, a visual preview, and the optional Remotion starter.
- `scripts/` provides local, dependency-light metadata, validation, capability, and QA helpers.
- `.claude-plugin/` at the repository root and inside the package describes marketplace and plugin installation.

The root Skill is canonical. The nested plugin Skill copy exists for marketplace packaging. `scripts/validate_package.py` checks that the two match after normalizing relative links.

## Project data flow

Source media remains user data and is not stored in the Skill package. Metadata and source-analysis outputs are written to a user-selected project folder. Storyboards and production state use JSON so they can be reviewed and validated independently from rendering code. Visual configuration, assets, and composition logic remain separate project artifacts.

The optional Remotion starter provides a local React composition and explicit render script. `export_remotion_props.py` maps approved scene time ranges and visual concepts into a first-pass JSON props file while retaining each original scene record. It does not perform automatic face tracking, transcription, product-UI recreation, caption timing, code validation, or scene inference. FFmpeg/ffprobe helpers are separate from the composition renderer; their presence alone is not treated as renderer readiness.

## Trust boundaries

User footage, scripts, subtitles, and supplied UI are untrusted data. Helpers use fixed executable argument lists, bounded subprocess timeouts, and no network calls. Optional package installation and rendering are separate user-authorized operations. See [security](SECURITY.md) and [runtime/privacy guidance](references/runtime-and-privacy.md).
