# Release process

Use semantic versioning. A major release changes the user-facing Skill contract incompatibly; a minor release adds backward-compatible workflow capability; a patch release fixes defects or documentation.

Before proposing a release:

1. Complete feature work on `wip_ms_*` and merge it into `stable` through review.
2. Run `python3 scripts/audit_security.py`, `python3 scripts/validate_package.py`, build the Custom Skill ZIP, and run `python3 scripts/check_release.py` plus the available official Claude plugin validators.
3. Review install instructions, security notes, and the release notes.
4. Verify ZIP contents and test installation in a supported Claude client.
5. Request explicit production release approval before promoting `stable` to `main` or publishing a GitHub Release.

Attach the generated versioned ZIP and concise release notes to every GitHub Release. Never publish automatically from a feature branch.
