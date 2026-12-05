# Release process

Releases are prepared from reviewed integration code. Do not publish a GitHub release, tag a public version, or promote to `main` without the maintainer's explicit approval.

## Before release

1. Review the feature diff and confirm approved work is integrated on `stable`.
2. Run `python3 scripts/audit_security.py` and resolve findings.
3. Run `python3 scripts/validate_package.py` and `python3 scripts/build_skill_zip.py`.
4. Inspect the ZIP root and confirm it contains the required references, templates, workflows, assets, and scripts without caches or user media.
5. Run `claude plugin validate ./technical-video-editor` and `claude plugin validate .` when Claude Code is available.
6. Verify installation instructions and the selected version against the actual package.
7. Update `CHANGELOG.md`, version metadata, and release notes together.

## Versioning

Use semantic versioning: patch for compatible fixes, minor for compatible features, and major for breaking changes. The Custom Skill ZIP filename and plugin manifest version must agree. The current development ZIP is `technical-video-editor-v0.1.0.zip`; it is a development artifact, not a public release.

## Publish

After explicit approval, create a version tag and GitHub release containing the validated ZIP and concise release notes. Keep `stable` as the integration branch; promote to `main` only after release approval. Never force-push or delete maintained branches as part of this process.
