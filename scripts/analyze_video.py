#!/usr/bin/env python3
"""Inspect basic video-container metadata with ffprobe; never uploads or renders."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

SHOW_ENTRIES = (
    "format=duration,size,format_name,bit_rate:"
    "stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,"
    "channels,channel_layout,sample_rate,duration"
)


def inspect_video(path, ffprobe):
    command = [
        ffprobe,
        "-v", "error",
        "-show_entries", SHOW_ENTRIES,
        "-of", "json",
        str(path),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
    except subprocess.TimeoutExpired:
        return {"status": "error", "error": "ffprobe exceeded the 30-second limit"}
    if result.returncode != 0:
        return {"status": "error", "error": result.stderr.strip()[:1000] or "ffprobe failed"}
    try:
        metadata = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        return {"status": "error", "error": f"ffprobe returned invalid JSON: {exc}"}

    streams = metadata.get("streams", [])
    video_streams = [stream for stream in streams if stream.get("codec_type") == "video"]
    audio_streams = [stream for stream in streams if stream.get("codec_type") == "audio"]
    return {
        "status": "inspected",
        "format": metadata.get("format", {}),
        "video_streams": video_streams,
        "audio_streams": audio_streams,
        "has_video": bool(video_streams),
        "has_audio": bool(audio_streams),
        "visual_content_review": "not performed",
        "speech_transcription": "not performed",
        "scene_change_detection": "not performed",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path, help="path to a video file already available in this environment")
    parser.add_argument("--output", type=Path, help="optional JSON report destination; stdout is the default")
    args = parser.parse_args()

    if not args.video.is_file():
        report = {"status": "error", "error": "input file does not exist or is not a regular file"}
        exit_code = 2
    else:
        ffprobe = shutil.which("ffprobe")
        if not ffprobe:
            report = {"status": "unavailable", "error": "ffprobe is not available on PATH"}
            exit_code = 2
        else:
            report = inspect_video(args.video, ffprobe)
            report["source_name"] = args.video.name
            report["source_size_bytes"] = args.video.stat().st_size
            exit_code = 0 if report["status"] == "inspected" else 1

    encoded = json.dumps(report, indent=2)
    if args.output:
        try:
            args.output.write_text(encoded + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"Could not write report: {exc}", file=sys.stderr)
            return 2
    else:
        print(encoded)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
