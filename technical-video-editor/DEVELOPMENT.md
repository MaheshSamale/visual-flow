# Development

## Requirements

- Python 3.9 or later for standard-library helpers.
- FFmpeg and ffprobe only for media inspection, contact sheets, or render verification.
- Claude Code CLI only for official plugin validation.
- Node.js/npm and a compatible browser only for deliberately using the optional Remotion project.

No packages are required for Skill structure, JSON, markdown-link, and ZIP checks.

## Local workflow

From the repository root:

```text
python3 scripts/audit_security.py
python3 scripts/validate_package.py
python3 scripts/build_skill_zip.py
python3 scripts/check_release.py
claude plugin validate ./technical-video-editor
claude plugin validate .
```

For an approved storyboard, validate the project state before exporting Remotion props. The exporter and renderer starter intentionally preserve source scene records while requiring manual visual, caption, and animation implementation.

The Claude commands are optional when the CLI is unavailable. The ZIP builder runs the package validator first and excludes caches, bytecode, marketplace-only files, and the nested plugin copy from the Custom Skill archive.

The root `technical-video-editor/SKILL.md` is canonical. After changing it, regenerate the plugin copy and rerun validation:

```text
sed -e 's|(workflows/|(../../workflows/|g' \
    -e 's|(references/|(../../references/|g' \
    -e 's|(templates/|(../../templates/|g' \
    -e 's|(scripts/|(../../scripts/|g' \
    -e 's|`scripts/|`../../scripts/|g' \
    technical-video-editor/SKILL.md > technical-video-editor/skills/technical-video-editor/SKILL.md
```

Do not run dependency installation or render user footage as part of a package-only change. For Remotion template changes, check TSX syntax and package alignment; a full compile/render requires locally installed dependencies and an approved test asset.

## Change scope

Keep code focused, dependency-light, and honest about what it observes. Update the corresponding workflow and reference when a helper's limits or behavior changes. Do not commit generated media, caches, or credentials. Branching and integration are managed by the repository owner.
