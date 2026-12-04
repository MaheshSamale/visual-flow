#!/usr/bin/env python3
"""Build a clean versioned Claude.ai Skill ZIP."""

import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "technical-video-editor"
VERSION = "0.1.0"
OUTPUT = ROOT / "dist" / f"technical-video-editor-v{VERSION}.zip"
EXCLUDED_PARTS = {"__pycache__", ".DS_Store", ".claude-plugin", "skills"}


def main():
    result = subprocess.run([sys.executable, str(ROOT / "scripts/validate_package.py")], check=False)
    if result.returncode:
        return result.returncode
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(PACKAGE.rglob("*")):
            if not path.is_file() or any(part in EXCLUDED_PARTS for part in path.relative_to(PACKAGE).parts):
                continue
            if path.suffix in {".pyc", ".pyo"}:
                continue
            archive.write(path, path.relative_to(ROOT))
    print(f"Built {OUTPUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
