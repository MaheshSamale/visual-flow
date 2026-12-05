#!/usr/bin/env python3
"""Read-only release preflight; never tags, publishes, installs, or renders."""

import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "technical-video-editor"


def check(name, status, evidence):
    return {"check": name, "status": status, "evidence": evidence}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def run_local(command, label):
    try:
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=120, check=False)
    except subprocess.TimeoutExpired:
        return check(label, "fail", "command exceeded the 120-second limit")
    if result.returncode:
        detail = (result.stdout + "\n" + result.stderr).strip()[-2000:]
        return check(label, "fail", detail or f"exited with status {result.returncode}")
    return check(label, "pass", result.stdout.strip().splitlines()[-1] if result.stdout.strip() else "completed successfully")


def main():
    checks = []
    plugin_path = PACKAGE / ".claude-plugin/plugin.json"
    marketplace_path = ROOT / ".claude-plugin/marketplace.json"
    changelog_path = PACKAGE / "CHANGELOG.md"
    try:
        plugin = read_json(plugin_path)
        marketplace = read_json(marketplace_path)
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "not_ready", "checks": [check("release manifests", "fail", str(exc))]}, indent=2))
        return 1

    version = plugin.get("version") if isinstance(plugin, dict) else None
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", version):
        checks.append(check("semantic version", "fail", "plugin manifest version is not valid X.Y.Z"))
        version = ""
    else:
        checks.append(check("semantic version", "pass", version))

    versions = []
    if isinstance(marketplace, dict):
        metadata = marketplace.get("metadata", {})
        if isinstance(metadata, dict):
            versions.append(metadata.get("version"))
        plugins = marketplace.get("plugins", [])
        if isinstance(plugins, list):
            versions.extend(item.get("version") for item in plugins if isinstance(item, dict) and item.get("name") == "technical-video-editor")
    coherent = bool(version) and len(versions) == 2 and all(item == version for item in versions)
    checks.append(check("manifest versions agree", "pass" if coherent else "fail", f"plugin={version or 'invalid'}, marketplace={versions}"))

    try:
        changelog = changelog_path.read_text(encoding="utf-8")
        has_release_entry = bool(version) and re.search(rf"^##[ \t]+\[?{re.escape(version)}\]?[ \t]*$", changelog, re.MULTILINE)
        unreleased = re.search(r"^##[ \t]+Unreleased[ \t]*$(.*?)(?=^##[ \t]+|\Z)", changelog, re.MULTILINE | re.DOTALL | re.IGNORECASE)
        unreleased_items = bool(unreleased and re.search(r"^\s*[-*+]\s+", unreleased.group(1), re.MULTILINE))
        checks.append(check("versioned changelog entry", "pass" if has_release_entry else "fail", f"entry for {version or 'invalid version'} {'found' if has_release_entry else 'missing'}"))
        checks.append(check("Unreleased changes cleared", "fail" if unreleased_items else "pass", "Unreleased section still contains entries" if unreleased_items else "no unversioned entries"))
    except OSError as exc:
        checks.append(check("changelog", "fail", str(exc)))

    archive = ROOT / "dist" / f"technical-video-editor-v{version}.zip" if version else None
    if archive and archive.is_file():
        try:
            with zipfile.ZipFile(archive) as zf:
                names = zf.namelist()
                valid_root = bool(names) and all(name.startswith("technical-video-editor/") for name in names)
                forbidden = [name for name in names if "__pycache__" in name or name.endswith((".pyc", ".pyo", ".mp4", ".mov", ".mkv", ".wav", ".mp3"))]
                required = "technical-video-editor/SKILL.md" in names
                ok = valid_root and required and not forbidden
                detail = f"{archive.name}: {len(names)} entries; root={'valid' if valid_root else 'invalid'}; skill={'present' if required else 'missing'}; forbidden entries={len(forbidden)}"
                checks.append(check("versioned Custom Skill ZIP", "pass" if ok else "fail", detail))
        except (OSError, zipfile.BadZipFile) as exc:
            checks.append(check("versioned Custom Skill ZIP", "fail", str(exc)))
    else:
        checks.append(check("versioned Custom Skill ZIP", "fail", "build the current version ZIP before release preflight"))

    checks.append(run_local([sys.executable, str(ROOT / "scripts/audit_security.py")], "security audit"))
    checks.append(run_local([sys.executable, str(ROOT / "scripts/validate_package.py")], "package validation"))
    claude = shutil.which("claude")
    if claude:
        checks.append(run_local([claude, "plugin", "validate", "./technical-video-editor"], "Claude plugin validation"))
        checks.append(run_local([claude, "plugin", "validate", "."], "Claude marketplace validation"))
    else:
        checks.append(check("Claude CLI validations", "not available", "claude executable is not on PATH"))

    manual = [
        "Upload and test the ZIP in Claude.ai.",
        "Install the marketplace in a clean supported Claude Code client.",
        "Run a full Remotion compile/render on an authorized compatible runtime if claiming MP4 rendering support.",
        "Complete maintainer branch review and approve publication separately.",
    ]
    failed = any(item["status"] == "fail" for item in checks)
    report = {
        "version": version or None,
        "status": "not_ready" if failed else "automated_checks_passed_manual_validation_required",
        "checks": checks,
        "manual_release_gates": manual,
        "note": "This preflight is read-only. It does not change versions, create tags, publish releases, install dependencies, or render media.",
    }
    print(json.dumps(report, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
