#!/usr/bin/env python3
"""Create a private local metadata report and contact sheet for video review."""

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

from analyze_video import inspect_video

MAX_FRAMES = 60
MAX_COLUMNS = 8


def prepare(video, output_dir, requested_interval, max_frames, columns):
    ffprobe = shutil.which("ffprobe")
    ffmpeg = shutil.which("ffmpeg")
    if not ffprobe:
        return {"status": "unavailable", "error": "ffprobe is not available on PATH"}, 2
    if not ffmpeg:
        return {"status": "unavailable", "error": "ffmpeg is not available on PATH"}, 2

    report = inspect_video(video, ffprobe)
    if report.get("status") != "inspected":
        return report, 1
    if not report.get("has_video"):
        return {"status": "error", "error": "input has no video stream"}, 1

    try:
        duration = float(report.get("format", {}).get("duration"))
    except (TypeError, ValueError):
        return {"status": "error", "error": "video duration is missing or invalid"}, 1
    if not math.isfinite(duration) or duration <= 0:
        return {"status": "error", "error": "video duration must be greater than zero"}, 1

    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return {"status": "error", "error": f"could not create output directory: {exc}"}, 2
    contact_sheet = output_dir / "contact-sheet.jpg"
    report_path = output_dir / "source-analysis.json"
    if contact_sheet.exists() or report_path.exists():
        return {"status": "error", "error": "output files already exist; choose a new output directory"}, 2

    interval = max(requested_interval, duration / max_frames)
    estimated_frames = min(max_frames, max(1, math.ceil(duration / interval)))
    rows = math.ceil(estimated_frames / columns)
    filter_graph = (
        f"fps=1/{interval:.6f},"
        "scale=480:480:force_original_aspect_ratio=decrease,"
        "pad=480:480:(ow-iw)/2:(oh-ih)/2:color=black,"
        f"tile={columns}x{rows}:padding=8:margin=8"
    )
    command = [
        ffmpeg,
        "-hide_banner", "-loglevel", "error",
        "-i", str(video.resolve()),
        "-vf", filter_graph,
        "-frames:v", "1",
        str(contact_sheet),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=180, check=False)
    except subprocess.TimeoutExpired:
        return {"status": "error", "error": "frame sampling exceeded the 180-second limit"}, 1
    if result.returncode != 0 or not contact_sheet.is_file() or contact_sheet.stat().st_size == 0:
        contact_sheet.unlink(missing_ok=True)
        return {
            "status": "error",
            "error": result.stderr.strip()[:1000] or "ffmpeg did not create the contact sheet",
        }, 1

    sampled_times = [round(index * interval, 3) for index in range(estimated_frames)]
    report.update({
        "source_name": video.name,
        "source_size_bytes": video.stat().st_size,
        "metadata_status": "observed",
        "contact_sheet": contact_sheet.name,
        "sampled_timestamps_seconds_approx": sampled_times,
        "requested_sample_interval_seconds": requested_interval,
        "actual_sample_interval_seconds_approx": round(interval, 3),
        "visual_content_review": "pending; review the contact sheet with an image-capable tool",
        "speech_transcription": "not performed",
        "scene_change_detection": "not performed",
        "analysis_note": "The contact sheet is a sparse sample; it may miss brief events and is not a full visual review.",
    })
    try:
        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except OSError as exc:
        contact_sheet.unlink(missing_ok=True)
        return {"status": "error", "error": f"could not write source report: {exc}"}, 2
    return {
        "status": "prepared",
        "report": str(report_path),
        "contact_sheet": str(contact_sheet),
        "sample_count": estimated_frames,
        "duration_seconds": duration,
    }, 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path, help="local video file to inspect")
    parser.add_argument("output_dir", type=Path, help="new or empty project output directory")
    parser.add_argument("--interval", type=float, default=15.0, help="requested sample spacing in seconds (default: 15)")
    parser.add_argument("--max-frames", type=int, default=36, help="maximum contact-sheet samples (1-60, default: 36)")
    parser.add_argument("--columns", type=int, default=4, help="contact-sheet columns (1-8, default: 4)")
    args = parser.parse_args()

    if not args.video.is_file():
        result, code = {"status": "error", "error": "input file does not exist or is not a regular file"}, 2
    elif not math.isfinite(args.interval) or args.interval < 0.5 or args.interval > 3600:
        result, code = {"status": "error", "error": "interval must be between 0.5 and 3600 seconds"}, 2
    elif not 1 <= args.max_frames <= MAX_FRAMES:
        result, code = {"status": "error", "error": f"max-frames must be between 1 and {MAX_FRAMES}"}, 2
    elif not 1 <= args.columns <= MAX_COLUMNS:
        result, code = {"status": "error", "error": f"columns must be between 1 and {MAX_COLUMNS}"}, 2
    else:
        result, code = prepare(args.video, args.output_dir, args.interval, args.max_frames, args.columns)

    print(json.dumps(result, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
