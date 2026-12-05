#!/usr/bin/env python3
"""Create a private local metadata report and contact sheet for video review."""

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

from analyze_video import inspect_video

MAX_FRAMES = 60
MAX_COLUMNS = 8
SCENE_EVENT = re.compile(r"lavfi\.scd\.score:\s*([0-9]+(?:\.[0-9]+)?),\s*lavfi\.scd\.time:\s*([0-9]+(?:\.[0-9]+)?)")
VOLUME_EVENT = re.compile(r"\b(mean_volume|max_volume):\s*(-?(?:[0-9]+(?:\.[0-9]+)?|inf))\s*dB", re.IGNORECASE)
SILENCE_START = re.compile(r"silence_start:\s*([0-9]+(?:\.[0-9]+)?)")
SILENCE_END = re.compile(r"silence_end:\s*([0-9]+(?:\.[0-9]+)?)")


def detect_scene_changes(video, ffmpeg, threshold, max_scenes):
    command = [
        ffmpeg,
        "-hide_banner", "-nostats", "-loglevel", "info",
        "-i", str(video.resolve()),
        "-vf", f"scdet=threshold={threshold:.3f}:sc_pass=1",
        "-frames:v", str(max_scenes + 1),
        "-an", "-f", "null", "-",
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=300, check=False)
    except subprocess.TimeoutExpired:
        return {"status": "unavailable", "error": "scene-change estimation exceeded the 300-second limit"}
    points = [
        {"timestamp_seconds_approx": float(match.group(2)), "score": float(match.group(1))}
        for match in SCENE_EVENT.finditer(result.stderr)
    ]
    if result.returncode != 0:
        return {
            "status": "unavailable",
            "error": result.stderr.strip()[-1000:] or "FFmpeg scene-change filter failed",
        }
    truncated = len(points) > max_scenes
    return {
        "status": "estimated",
        "threshold": threshold,
        "threshold_scale": "FFmpeg scdet percentage (0-100)",
        "scene_change_points": points[:max_scenes],
        "truncated": truncated,
        "limitation": "Heuristic cut candidates only; fades, motion, flashes, or similar frames may be missed or misclassified. Review against the video and contact sheet.",
    }


def analyze_audio_signal(video, ffmpeg, has_audio, silence_threshold_db, silence_duration):
    if not has_audio:
        return {"status": "not_applicable", "note": "No audio stream was detected."}
    command = [
        ffmpeg,
        "-hide_banner", "-nostats", "-loglevel", "info",
        "-i", str(video.resolve()),
        "-vn", "-af", f"volumedetect,silencedetect=noise={silence_threshold_db:.1f}dB:duration={silence_duration:.3f}",
        "-f", "null", "-",
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=300, check=False)
    except subprocess.TimeoutExpired:
        return {"status": "unavailable", "error": "audio signal analysis exceeded the 300-second limit"}
    if result.returncode != 0:
        return {"status": "unavailable", "error": result.stderr.strip()[-1000:] or "FFmpeg audio filters failed"}

    levels = {}
    for name, value in VOLUME_EVENT.findall(result.stderr):
        try:
            numeric = float(value)
        except ValueError:
            numeric = None
        levels[name] = numeric if numeric is not None and math.isfinite(numeric) else None
    if "mean_volume" not in levels or "max_volume" not in levels:
        return {"status": "unavailable", "error": "FFmpeg did not report volume measurements"}

    silences = []
    open_silence = None
    for line in result.stderr.splitlines():
        start_match = SILENCE_START.search(line)
        end_match = SILENCE_END.search(line)
        if start_match:
            open_silence = float(start_match.group(1))
        if end_match and open_silence is not None:
            end = float(end_match.group(1))
            silences.append({"start_seconds_approx": open_silence, "end_seconds_approx": end, "duration_seconds_approx": round(max(0, end - open_silence), 3)})
            open_silence = None
    if open_silence is not None:
        silences.append({"start_seconds_approx": open_silence, "end_seconds_approx": None, "duration_seconds_approx": None})

    return {
        "status": "estimated",
        "mean_volume_db": levels["mean_volume"],
        "max_sample_volume_db": levels["max_volume"],
        "detected_silence_segments": silences,
        "silence_threshold_db": silence_threshold_db,
        "minimum_silence_duration_seconds": silence_duration,
        "limitation": "Signal levels and thresholded silence only; this does not assess intelligibility, background noise, clipping audibility, voice quality, or synchronization. Listen to the audio before making editorial claims.",
    }


def prepare(video, output_dir, requested_interval, max_frames, columns, scene_threshold, max_scenes, silence_threshold_db, silence_duration):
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

    interval = min(duration, max(requested_interval, duration / max_frames))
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
        "-pix_fmt", "yuvj420p",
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

    scene_changes = detect_scene_changes(video, ffmpeg, scene_threshold, max_scenes)
    audio_signal = analyze_audio_signal(video, ffmpeg, report.get("has_audio", False), silence_threshold_db, silence_duration)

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
        "scene_change_detection": scene_changes,
        "audio_signal_analysis": audio_signal,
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
    parser.add_argument("--scene-threshold", type=float, default=10.0, help="FFmpeg scdet threshold (0-100, default: 10)")
    parser.add_argument("--max-scenes", type=int, default=200, help="maximum scene-change candidates to report (1-500, default: 200)")
    parser.add_argument("--silence-threshold-db", type=float, default=-50.0, help="audio silence threshold in dB (default: -50)")
    parser.add_argument("--silence-duration", type=float, default=0.5, help="minimum silence length in seconds (default: 0.5)")
    args = parser.parse_args()

    if not args.video.is_file():
        result, code = {"status": "error", "error": "input file does not exist or is not a regular file"}, 2
    elif not math.isfinite(args.interval) or args.interval < 0.5 or args.interval > 3600:
        result, code = {"status": "error", "error": "interval must be between 0.5 and 3600 seconds"}, 2
    elif not 1 <= args.max_frames <= MAX_FRAMES:
        result, code = {"status": "error", "error": f"max-frames must be between 1 and {MAX_FRAMES}"}, 2
    elif not 1 <= args.columns <= MAX_COLUMNS:
        result, code = {"status": "error", "error": f"columns must be between 1 and {MAX_COLUMNS}"}, 2
    elif not math.isfinite(args.scene_threshold) or not 0 <= args.scene_threshold <= 100:
        result, code = {"status": "error", "error": "scene-threshold must be between 0 and 100"}, 2
    elif not 1 <= args.max_scenes <= 500:
        result, code = {"status": "error", "error": "max-scenes must be between 1 and 500"}, 2
    elif not math.isfinite(args.silence_threshold_db) or not -80 <= args.silence_threshold_db <= 0:
        result, code = {"status": "error", "error": "silence-threshold-db must be between -80 and 0"}, 2
    elif not math.isfinite(args.silence_duration) or not 0.1 <= args.silence_duration <= 30:
        result, code = {"status": "error", "error": "silence-duration must be between 0.1 and 30 seconds"}, 2
    else:
        result, code = prepare(args.video, args.output_dir, args.interval, args.max_frames, args.columns, args.scene_threshold, args.max_scenes, args.silence_threshold_db, args.silence_duration)

    print(json.dumps(result, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
