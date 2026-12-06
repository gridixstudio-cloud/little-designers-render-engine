#!/usr/bin/env python3
"""Basic fail-closed QC for rendered MP4 files; requires ffprobe and ffmpeg."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--min-seconds", type=float, default=5.0)
    p.add_argument("--max-seconds", type=float, default=60.0)
    p.add_argument("--width", type=int, default=720)
    p.add_argument("--height", type=int, default=1280)
    args = p.parse_args()

    errors = []
    path = Path(args.video)
    if not path.is_file() or path.stat().st_size < 100_000:
        errors.append("Video file missing or suspiciously small.")
    if not shutil.which("ffprobe"):
        errors.append("ffprobe not found.")
    if errors:
        print(json.dumps({"status": "QC_FAILED", "errors": errors}, indent=2))
        return 1

    try:
        info = json.loads(run([
            "ffprobe", "-v", "error", "-show_streams", "-show_format",
            "-of", "json", str(path)
        ]).stdout)
    except Exception as exc:
        print(json.dumps({"status": "QC_FAILED", "errors": [f"ffprobe failed: {exc}"]}, indent=2))
        return 1

    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(info.get("format", {}).get("duration", 0) or 0)

    if not video:
        errors.append("No video stream.")
    else:
        if int(video.get("width", 0)) != args.width or int(video.get("height", 0)) != args.height:
            errors.append(f"Unexpected dimensions: {video.get('width')}x{video.get('height')}.")
        rate = video.get("avg_frame_rate", "0/1")
        try:
            numerator, denominator = rate.split("/")
            fps = float(numerator) / max(float(denominator), 1)
            if fps < 12:
                errors.append(f"Frame rate too low: {fps:.2f} fps.")
        except Exception:
            errors.append("Invalid frame rate metadata.")

    if duration < args.min_seconds or duration > args.max_seconds:
        errors.append(f"Duration out of range: {duration:.2f}s.")
    if not audio:
        errors.append("Audio stream missing.")

    # Detect frozen video by sampling thumbnails and comparing perceptual pixel change.
    if video and duration > 1:
        try:
            probe = subprocess.run([
                "ffmpeg", "-v", "error", "-i", str(path),
                "-vf", "fps=1,scale=64:64,format=gray",
                "-frames:v", "8", "-f", "rawvideo", "-"
            ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            frame_size = 64 * 64
            raw = probe.stdout
            frames = [raw[i:i + frame_size] for i in range(0, len(raw), frame_size) if len(raw[i:i + frame_size]) == frame_size]
            if len(frames) >= 2:
                diffs = []
                for a, b in zip(frames, frames[1:]):
                    diffs.append(sum(abs(x - y) for x, y in zip(a, b)) / frame_size)
                if max(diffs, default=0) < 0.5:
                    errors.append("Video appears frozen; sampled frame differences are too small.")
            else:
                errors.append("Not enough frames for motion QC.")
        except Exception as exc:
            errors.append(f"Motion QC could not run: {exc}")

    status = "QC_PASSED" if not errors else "QC_FAILED"
    print(json.dumps({
        "status": status,
        "file": str(path),
        "bytes": path.stat().st_size,
        "duration_seconds": duration,
        "video_codec": video.get("codec_name") if video else None,
        "audio_codec": audio.get("codec_name") if audio else None,
        "errors": errors
    }, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
