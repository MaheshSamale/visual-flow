#!/usr/bin/env python3
"""Dependency-free structural checks for the Skill package and marketplace."""

import json
import posixpath
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "technical-video-editor"
REQUIRED = ["SKILL.md", "README.md", "LICENSE", "CHANGELOG.md", "CONTRIBUTING.md", "references", "templates", "workflows", "scripts", "assets"]
REQUIRED_FILES = [
    "USAGE.md", "ARCHITECTURE.md", "DEVELOPMENT.md", "RELEASE.md", "SECURITY.md",
    "references/visual-design.md", "templates/visual-system.json", "templates/visual-proof-of-concept.html",
]


def add_error(errors, message):
    errors.append(message)


def parse_frontmatter(path, errors):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        add_error(errors, f"{path}: YAML frontmatter must start on line 1")
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        add_error(errors, f"{path}: closing frontmatter delimiter not found")
        return {}
    fields = {}
    for number, line in enumerate(text[4:end].splitlines(), start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith((" ", "\t")) or ":" not in line:
            add_error(errors, f"{path}:{number}: expected a simple top-level YAML key/value")
            continue
        key, value = line.split(":", 1)
        key, value = key.strip(), value.strip()
        if key in fields:
            add_error(errors, f"{path}:{number}: duplicate frontmatter key {key!r}")
        fields[key] = value
    allowed = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
    unknown = set(fields) - allowed
    if unknown:
        add_error(errors, f"{path}: unsupported claude.ai frontmatter field(s): {', '.join(sorted(unknown))}")
    for key in ("name", "description"):
        if not fields.get(key):
            add_error(errors, f"{path}: missing required field {key!r}")
    name = fields.get("name", "")
    if name and not re.fullmatch(r"[a-z0-9-]{1,64}", name):
        add_error(errors, f"{path}: skill name must be lowercase alphanumeric/hyphen and at most 64 characters")
    if len(fields.get("description", "")) > 1024:
        add_error(errors, f"{path}: description exceeds the 1024-character packaging limit")
    return fields


def check_links(path, errors):
    text = path.read_text(encoding="utf-8")
    for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", text):
        if re.match(r"(?:https?://|mailto:|#)", target):
            continue
        local = (path.parent / target.split("#", 1)[0]).resolve()
        if not local.exists():
            add_error(errors, f"{path}: broken local Markdown link {target!r}")


def main():
    errors = []
    for item in REQUIRED:
        if not (PACKAGE / item).exists():
            add_error(errors, f"missing package item: {item}")
    for item in REQUIRED_FILES:
        if not (PACKAGE / item).is_file():
            add_error(errors, f"missing package file: {item}")
    for script in ("detect_capabilities.py", "analyze_video.py", "prepare_source_analysis.py", "validate_production.py", "verify_render.py", "audit_security.py", "export_remotion_props.py", "check_dialogue_coverage.py"):
        package_script = PACKAGE / "scripts" / script
        source_script = ROOT / "scripts" / script
        if not package_script.is_file():
            add_error(errors, f"missing package script: scripts/{script}")
        elif source_script.is_file() and package_script.read_bytes() != source_script.read_bytes():
            add_error(errors, f"packaged script differs from development copy: scripts/{script}")
    remotion_project = PACKAGE / "templates/remotion-project"
    for item in ("package.json", "tsconfig.json", "README.md", ".gitignore", "public/README.md", "src/index.tsx", "src/Root.tsx", "src/TechnicalExplainer.tsx"):
        if not (remotion_project / item).is_file():
            add_error(errors, f"missing Remotion starter file: templates/remotion-project/{item}")
    skills = [PACKAGE / "SKILL.md", PACKAGE / "skills/technical-video-editor/SKILL.md"]
    for skill in skills:
        if skill.is_file():
            parse_frontmatter(skill, errors)
        else:
            add_error(errors, f"missing skill file: {skill.relative_to(ROOT)}")
    if all(path.is_file() for path in skills):
        canonical_text = skills[0].read_text(encoding="utf-8")
        plugin_text = skills[1].read_text(encoding="utf-8")
        for folder in ("workflows", "references", "templates", "scripts"):
            plugin_text = plugin_text.replace(f"../../{folder}/", f"{folder}/")
        plugin_text = plugin_text.replace("../../SECURITY.md", "SECURITY.md")
        if canonical_text != plugin_text:
            add_error(errors, "standalone and plugin SKILL.md copies differ beyond relative path adjustments")

    json_data = {}
    for path in ROOT.rglob("*.json"):
        if ".git" in path.parts or "dist" in path.parts:
            continue
        try:
            json_data[path] = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            add_error(errors, f"invalid JSON {path.relative_to(ROOT)}: {exc}")

    markdown = list(PACKAGE.rglob("*.md")) + list(ROOT.glob("*.md"))
    for path in markdown:
        check_links(path, errors)

    marketplace = ROOT / ".claude-plugin/marketplace.json"
    plugin_manifest = PACKAGE / ".claude-plugin/plugin.json"
    if marketplace.is_file() and marketplace in json_data:
        catalog = json_data[marketplace]
        if not isinstance(catalog, dict):
            add_error(errors, "marketplace manifest root must be an object")
        else:
            if not plugin_manifest.is_file():
                add_error(errors, "marketplace source package lacks .claude-plugin/plugin.json")
            entries = catalog.get("plugins", [])
            if not isinstance(entries, list) or not any(isinstance(entry, dict) and entry.get("name") == "technical-video-editor" and entry.get("source") == "./technical-video-editor" for entry in entries):
                add_error(errors, "marketplace must reference the local technical-video-editor plugin")

    if plugin_manifest.is_file() and plugin_manifest in json_data:
        plugin = json_data[plugin_manifest]
        if not isinstance(plugin, dict):
            add_error(errors, "plugin manifest root must be an object")
            plugin = {}
        if plugin.get("name") != "technical-video-editor":
            add_error(errors, "plugin manifest name must be technical-video-editor")
        marketplace_versions = []
        if marketplace in json_data:
            catalog = json_data[marketplace]
            if isinstance(catalog, dict):
                metadata = catalog.get("metadata", {})
                marketplace_versions.append(metadata.get("version") if isinstance(metadata, dict) else None)
                entries = catalog.get("plugins", [])
                if isinstance(entries, list):
                    marketplace_versions.extend(item.get("version") for item in entries if isinstance(item, dict) and item.get("name") == "technical-video-editor")
        versions = [plugin.get("version"), *marketplace_versions]
        if not all(isinstance(version, str) and re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", version) for version in versions):
            add_error(errors, "plugin and marketplace versions must use semantic version X.Y.Z (optional prerelease suffix)")
        elif len(set(versions)) != 1:
            add_error(errors, f"plugin and marketplace versions differ: {', '.join(versions)}")

    dist = ROOT / "dist"
    for archive in dist.glob("technical-video-editor-*.zip") if dist.exists() else []:
        try:
            with zipfile.ZipFile(archive) as zf:
                names = zf.namelist()
                if not names or any(not name.startswith("technical-video-editor/") for name in names):
                    add_error(errors, f"{archive.name}: ZIP root must be technical-video-editor/")
                if "technical-video-editor/SKILL.md" not in names:
                    add_error(errors, f"{archive.name}: missing top-level SKILL.md")
                for name in names:
                    if not name.endswith(".md"):
                        continue
                    content = zf.read(name).decode("utf-8")
                    for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", content):
                        if re.match(r"(?:https?://|mailto:|#)", target):
                            continue
                        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(name), target.split("#", 1)[0]))
                        if resolved not in names and not any(member.startswith(resolved.rstrip("/") + "/") for member in names):
                            add_error(errors, f"{archive.name}: broken internal link {name} → {target}")
        except (OSError, zipfile.BadZipFile) as exc:
            add_error(errors, f"invalid ZIP {archive}: {exc}")

    if errors:
        print("Validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Validation passed: Skill structure, frontmatter, JSON, links, plugin references, and available ZIPs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
