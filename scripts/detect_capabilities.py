#!/usr/bin/env python3
"""Report locally observable media-rendering capabilities without side effects."""

import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def command_info(name):
    path = shutil.which(name)
    return {"available": path is not None, "path": path}


def node_project_info(node_path):
    if not node_path:
        return {"available": False, "modules": {}, "reason": "Node.js is not on PATH"}
    probe = (
        "const names=['remotion','@remotion/cli','react','react-dom'];"
        "const result={};"
        "for (const name of names) { try { result[name]=require.resolve(name); }"
        " catch (_) { result[name]=null; } }"
        "process.stdout.write(JSON.stringify(result));"
    )
    try:
        result = subprocess.run([node_path, "-e", probe], capture_output=True, text=True, timeout=10, check=False)
    except subprocess.TimeoutExpired:
        return {"available": False, "modules": {}, "reason": "Node.js dependency check timed out"}
    if result.returncode:
        return {"available": False, "modules": {}, "reason": result.stderr.strip()[:500] or "Node.js dependency check failed"}
    try:
        modules = json.loads(result.stdout)
    except json.JSONDecodeError:
        return {"available": False, "modules": {}, "reason": "Node.js dependency check returned invalid JSON"}
    return {"available": all(modules.values()), "modules": modules, "checked_from": str(Path.cwd())}


def main():
    root = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.cwd()
    try:
        disk = shutil.disk_usage(root)
        free_disk = {"available": True, "free_bytes": disk.free, "total_bytes": disk.total}
    except OSError as exc:
        free_disk = {"available": False, "error": str(exc)}

    node = command_info("node")
    remotion_project = node_project_info(node["path"])
    browsers = {name: command_info(name) for name in ("chromium", "chromium-browser", "google-chrome", "chrome")}
    browser_available = any(item["available"] for item in browsers.values())
    ffmpeg = command_info("ffmpeg")
    if remotion_project["available"] and browser_available:
        render_readiness = {
            "candidate": "remotion_local",
            "ready_to_attempt": True,
            "reason": "Node dependencies and a browser executable are detectable; verify platform compatibility, binaries, disk, and input sizes before rendering.",
        }
    elif ffmpeg["available"]:
        render_readiness = {
            "candidate": "media_processing_only",
            "ready_to_attempt": False,
            "reason": "FFmpeg is available, but a compatible Remotion project/browser was not confirmed. Media tools alone do not establish a complete scene renderer.",
        }
    else:
        render_readiness = {
            "candidate": "artifact_only",
            "ready_to_attempt": False,
            "reason": "No complete render path was observed; prepare project artifacts and explain that MP4 rendering is unavailable here.",
        }

    report = {
        "platform": platform.platform(),
        "python": {"available": True, "version": platform.python_version(), "path": sys.executable},
        "node": node,
        "npm": command_info("npm"),
        "ffmpeg": ffmpeg,
        "ffprobe": command_info("ffprobe"),
        "browsers": browsers,
        "remotion_cli": command_info("remotion"),
        "remotion_project_dependencies": remotion_project,
        "render_readiness": render_readiness,
        "disk_space": free_disk,
        "package_installation": "not tested; ask the user/runtime policy",
        "network_access": "not tested; no network request made",
        "file_upload_download": "unknown; inspect the active Claude client",
        "video_audio_inspection_tools": "unknown; inspect tools available in the active session",
        "limits": "unknown; inspect client and runtime constraints",
        "note": "Tool presence alone does not prove a compatible renderer is ready.",
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
