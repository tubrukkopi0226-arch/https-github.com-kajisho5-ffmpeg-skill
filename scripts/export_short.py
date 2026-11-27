#!/usr/bin/env python3
"""Simple safe FFmpeg export helper for short-form creators."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

PRESETS = {
    "vertical": (1080, 1920),
    "landscape": (1920, 1080),
    "square": (1080, 1080),
}

def main():
    parser = argparse.ArgumentParser(description="Export a video using creator-friendly FFmpeg presets.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--preset", choices=PRESETS, default="vertical")
    parser.add_argument("--start", type=float, default=0.0, help="Start time in seconds")
    parser.add_argument("--duration", type=float, help="Duration in seconds")
    parser.add_argument("--crf", type=int, default=21, help="Quality: lower is better (18-23 recommended)")
    parser.add_argument("--subtitles", type=Path, help="SRT/ASS caption file to burn in")
    args = parser.parse_args()

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("Error: FFmpeg and FFprobe must be installed and available in PATH.")
    if not args.input.is_file():
        sys.exit(f"Error: input file not found: {args.input}")
    if args.input.resolve() == args.output.resolve():
        sys.exit("Error: output must not overwrite the source.")
    if args.output.exists():
        sys.exit(f"Error: output already exists; choose another filename: {args.output}")
    if args.start < 0 or (args.duration is not None and args.duration <= 0):
        sys.exit("Error: start must be >= 0 and duration must be > 0.")
    if not 0 <= args.crf <= 51:
        sys.exit("Error: CRF must be in the range 0-51.")
    if args.subtitles and not args.subtitles.is_file():
        sys.exit(f"Error: subtitle file not found: {args.subtitles}")

    width, height = PRESETS[args.preset]
    vf = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1"
    if args.subtitles:
        # Use FFmpeg's subtitles filter. Simple paths are supported; paths with special
        # filter syntax characters may need to be renamed for portability.
        vf += f",subtitles={args.subtitles.as_posix()}"

    cmd = ["ffmpeg", "-hide_banner", "-y", "-ss", str(args.start), "-i", str(args.input)]
    if args.duration is not None:
        cmd += ["-t", str(args.duration)]
    cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart", str(args.output)]
    print("Running FFmpeg export…")
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as exc:
        sys.exit(f"FFmpeg failed with exit code {exc.returncode}")
    probe = ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-show_entries", "stream=codec_type,width,height", "-of", "json", str(args.output)]
    subprocess.run(probe, check=True)
    print(f"Done: {args.output}")

if __name__ == "__main__":
    main()
