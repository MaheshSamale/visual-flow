#!/usr/bin/env python3
"""Verify an existing render with local ffprobe/ffmpeg; this script never renders."""

import argparse
import json
import math
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def run_probe(path, ffprobe):
    command = [
        ffprobe, "-v", "error", "-show_entries",
        "format=duration,format_name,size:stream=codec_type,codec_name,width,height,avg_frame_rate,duration",
        "-of", "json", str(path),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=60, check=False)
    except subprocess.TimeoutExpired:
        return None, "ffprobe exceeded the 60-second limit"
    if result.returncode:
        return None, result.stderr.strip()[:1000] or "ffprobe failed"
    try:
        return json.loads(result.stdout), None
    except json.JSONDecodeError as exc:
        return None, f"ffprobe returned invalid JSON: {exc}"


def check(name, status, evidence):
    return {"check": name, "status": status, "evidence": evidence}


def verify(path, config_path=None, expected_duration=None, duration_tolerance=0.25, expect_audio="unknown", decode_timeout=1800):
    checks = []
    if not path.is_file():
        return {"status": "failed", "output": str(path), "checks": [check("file exists and is non-empty", "fail", "output is missing or is not a regular file")]}
    size = path.stat().st_size
    if size <= 0:
        return {"status": "failed", "output": str(path), "checks": [check("file exists and is non-empty", "fail", "output has zero bytes")]}
    checks.append(check("file exists and is non-empty", "pass", f"{size} bytes"))

    config = {}
    if config_path:
        try:
            config = json.loads(config_path.read_text(encoding="utf-8"))
            if not isinstance(config, dict):
                raise ValueError("configuration root must be an object")
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            checks.append(check("render configuration", "fail", str(exc)))
            return {"status": "failed", "output": str(path), "checks": checks}

    resolution = config.get("resolution", {})
    if not isinstance(resolution, dict):
        checks.append(check("render configuration", "fail", "resolution must be an object"))
        return {"status": "failed", "output": str(path), "checks": checks}
    expected_width = resolution.get("width")
    expected_height = resolution.get("height")
    expected_fps = config.get("frame_rate")
    has_any_dimensions = expected_width is not None or expected_height is not None
    if has_any_dimensions and (
        isinstance(expected_width, bool) or not isinstance(expected_width, int) or expected_width <= 0
        or isinstance(expected_height, bool) or not isinstance(expected_height, int) or expected_height <= 0
    ):
        checks.append(check("render configuration", "fail", "resolution width and height must both be positive integers"))
        return {"status": "failed", "output": str(path), "checks": checks}
    if expected_fps is not None and (
        isinstance(expected_fps, bool) or not isinstance(expected_fps, (int, float))
        or not math.isfinite(expected_fps) or expected_fps <= 0
    ):
        checks.append(check("render configuration", "fail", "frame_rate must be a positive finite number"))
        return {"status": "failed", "output": str(path), "checks": checks}
    ffprobe = shutil.which("ffprobe")
    ffmpeg = shutil.which("ffmpeg")
    if not ffprobe:
        checks.append(check("metadata probe", "not available", "ffprobe is not on PATH"))
    else:
        metadata, error = run_probe(path, ffprobe)
        if error:
            checks.append(check("metadata probe", "fail", error))
        else:
            streams = metadata.get("streams", [])
            videos = [stream for stream in streams if stream.get("codec_type") == "video"]
            audios = [stream for stream in streams if stream.get("codec_type") == "audio"]
            if not videos:
                checks.append(check("video stream", "fail", "no video stream found"))
            else:
                checks.append(check("video stream", "pass", ", ".join(f"{v.get('codec_name', 'unknown')} {v.get('width', '?')}x{v.get('height', '?')}" for v in videos)))

            duration_text = metadata.get("format", {}).get("duration")
            try:
                actual_duration = float(duration_text)
                valid_duration = math.isfinite(actual_duration) and actual_duration > 0
            except (TypeError, ValueError):
                actual_duration, valid_duration = None, False
            checks.append(check("duration is readable", "pass" if valid_duration else "fail", f"{actual_duration:.3f} seconds" if valid_duration else "missing or invalid duration"))
            if expected_duration is not None:
                duration_ok = valid_duration and abs(actual_duration - expected_duration) <= duration_tolerance
                checks.append(check("duration matches target", "pass" if duration_ok else "fail", f"expected {expected_duration:.3f}s ± {duration_tolerance:.3f}s; got {actual_duration if valid_duration else 'unavailable'}"))
            else:
                checks.append(check("duration matches target", "not available", "no expected duration was supplied"))

            if expected_width is not None and expected_height is not None:
                dimension_ok = bool(videos) and all(v.get("width") == expected_width and v.get("height") == expected_height for v in videos)
                checks.append(check("resolution", "pass" if dimension_ok else "fail", f"expected {expected_width}x{expected_height}; observed " + (", ".join(f"{v.get('width')}x{v.get('height')}" for v in videos) or "no video stream")))
            else:
                checks.append(check("resolution", "not available", "render config did not specify width and height"))

            if expected_fps is not None:
                fps_values = []
                for stream in videos:
                    try:
                        fps_values.append(float(Fraction(stream.get("avg_frame_rate", "0/0"))))
                    except (ValueError, ZeroDivisionError):
                        fps_values.append(None)
                fps_ok = bool(fps_values) and all(value is not None and abs(value - float(expected_fps)) <= 0.05 for value in fps_values)
                checks.append(check("frame rate", "pass" if fps_ok else "fail", f"expected {expected_fps} fps; observed {fps_values}"))
            else:
                checks.append(check("frame rate", "not available", "render config did not specify frame_rate"))

            if expect_audio == "unknown":
                checks.append(check("audio stream", "not available", f"found {len(audios)} audio stream(s); whether one is required was not specified"))
            else:
                has_expected_audio = bool(audios) == (expect_audio == "yes")
                checks.append(check("audio stream", "pass" if has_expected_audio else "fail", f"expected audio={expect_audio}; found {len(audios)} audio stream(s)"))

    if not ffmpeg:
        checks.append(check("full decode", "not available", "ffmpeg is not on PATH"))
    else:
        command = [ffmpeg, "-hide_banner", "-v", "error", "-xerror", "-i", str(path), "-map", "0:v?", "-map", "0:a?", "-f", "null", "-"]
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=decode_timeout, check=False)
            if result.returncode == 0:
                checks.append(check("full decode", "pass", "ffmpeg decoded mapped audio/video streams without reported errors"))
            else:
                checks.append(check("full decode", "fail", result.stderr.strip()[-2000:] or f"ffmpeg exited {result.returncode}"))
        except subprocess.TimeoutExpired:
            checks.append(check("full decode", "not available", f"decode exceeded {decode_timeout}-second limit"))

    checks.extend([
        check("audio synchronization", "not available", "automated stream probing does not establish lip-sync or edit sync"),
        check("visual quality and captions", "not available", "requires visual playback/review"),
    ])
    status = "failed" if any(item["status"] == "fail" for item in checks) else "verified_with_limits"
    return {"status": status, "output": str(path), "size_bytes": size, "checks": checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path, help="existing output video; never modified")
    parser.add_argument("--config", type=Path, help="approved production-config JSON")
    parser.add_argument("--expected-duration", type=float, help="expected duration in seconds")
    parser.add_argument("--duration-tolerance", type=float, default=0.25, help="allowed duration difference in seconds")
    parser.add_argument("--expect-audio", choices=("yes", "no", "unknown"), default="unknown")
    parser.add_argument("--decode-timeout", type=int, default=1800, help="maximum full-decode duration in seconds")
    args = parser.parse_args()
    if (args.expected_duration is not None and (not math.isfinite(args.expected_duration) or args.expected_duration <= 0)) or not math.isfinite(args.duration_tolerance) or args.duration_tolerance < 0 or args.decode_timeout <= 0:
        parser.error("duration values must be positive (tolerance may be zero), and decode timeout must be positive")
    report = verify(args.video, args.config, args.expected_duration, args.duration_tolerance, args.expect_audio, args.decode_timeout)
    print(json.dumps(report, indent=2))
    return 1 if report["status"] == "failed" else 0


if __name__ == "__main__":
    sys.exit(main())
