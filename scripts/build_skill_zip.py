#!/usr/bin/env python3
"""Build a clean versioned Claude.ai Skill ZIP."""

import subprocess
import sys
import zipfile
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "technical-video-editor"
PLUGIN_MANIFEST = PACKAGE / ".claude-plugin/plugin.json"
EXCLUDED_PARTS = {"__pycache__", ".DS_Store", ".claude-plugin", "skills"}


def main():
    result = subprocess.run([sys.executable, str(ROOT / "scripts/validate_package.py")], check=False)
    if result.returncode:
        return result.returncode
    try:
        plugin = json.loads(PLUGIN_MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Could not read plugin version: {exc}", file=sys.stderr)
        return 1
    version = plugin.get("version", "")
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", version):
        print("Plugin manifest version must be semantic version X.Y.Z (optional prerelease suffix)", file=sys.stderr)
        return 1
    output = ROOT / "dist" / f"technical-video-editor-v{version}.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(PACKAGE.rglob("*")):
            if not path.is_file() or any(part in EXCLUDED_PARTS for part in path.relative_to(PACKAGE).parts):
                continue
            if path.suffix in {".pyc", ".pyo"}:
                continue
            archive.write(path, path.relative_to(ROOT))
    print(f"Built {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
