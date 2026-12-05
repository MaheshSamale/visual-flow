# Development

## Branches

`main` is production, `stable` is integration, and features use `wip_ms_<feature_name>`. Start feature work from `stable`; do not work directly on either protected branch. Integrate with a pull request into `stable`. Promote `stable` to `main` only after production-release approval. Do not force-push or delete branches.

## Local checks

Requires Python 3.9 or newer. The package scripts use only the Python standard library:

```sh
python3 scripts/validate_package.py
python3 scripts/audit_security.py
python3 scripts/build_skill_zip.py
python3 scripts/check_release.py
```

The validator checks package layout, YAML frontmatter keys, JSON syntax, internal Markdown links, plugin skill consistency, aligned manifest versions, and ZIP layout when a ZIP is present. `build_skill_zip.py` validates before writing a ZIP to `dist/`, deriving its filename from the plugin manifest. `check_release.py` is a read-only readiness check; it intentionally blocks while the changelog still has `Unreleased` entries.

If installed, `claude plugin validate ./technical-video-editor` provides an additional official validation step. It is not required by the dependency-free validator.

## Scope

This project is a reusable Claude Skill and Claude Code plugin. Do not add a hosted video-editing service or require users to install local software as the default experience. Document optional render dependencies and provide a useful artifact-only fallback.
