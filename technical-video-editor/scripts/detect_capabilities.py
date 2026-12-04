#!/usr/bin/env python3
"""Report locally observable media-rendering capabilities without side effects."""

import json
import platform
import shutil
import sys
from pathlib import Path


def command_info(name):
    path = shutil.which(name)
    return {"available": path is not None, "path": path}


def main():
    root = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.cwd()
    try:
        disk = shutil.disk_usage(root)
        free_disk = {"available": True, "free_bytes": disk.free, "total_bytes": disk.total}
    except OSError as exc:
        free_disk = {"available": False, "error": str(exc)}

    report = {
        "platform": platform.platform(),
        "python": {"available": True, "version": platform.python_version(), "path": sys.executable},
        "node": command_info("node"),
        "npm": command_info("npm"),
        "ffmpeg": command_info("ffmpeg"),
        "ffprobe": command_info("ffprobe"),
        "browsers": {name: command_info(name) for name in ("chromium", "chromium-browser", "google-chrome", "chrome")},
        "remotion_cli": command_info("remotion"),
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
