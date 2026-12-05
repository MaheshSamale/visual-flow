# Contributing

Contributions should improve the reusable Claude Skill, its workflows, validation, or documentation. Keep changes focused and avoid adding a separate application or unrequested external service.

1. Branch from `stable` using `wip_ms_<feature_name>`.
2. Make a focused change and update relevant docs/templates.
3. Run the security audit, package validator, and relevant checks; describe what was and was not verified. Do not expect release preflight to pass while work remains under `Unreleased`.
4. Use a Conventional Commit message, such as `feat: add storyboard workflow` or `docs: clarify installation`.
5. Open a pull request into `stable` and wait for review. Do not merge your own unfinished work into `main`.

Never force-push to `main` or `stable`, remove branches without approval, publish releases without approval, or add real user media, secrets, or credentials.
