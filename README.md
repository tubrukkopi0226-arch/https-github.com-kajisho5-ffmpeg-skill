# FFmpeg Creator Skill 🇮🇩

Toolkit and agent instructions for editing short-form videos locally with FFmpeg. Optimized for Indonesian TikTok, Instagram Reels, and YouTube Shorts creators.

## Features
- Vertical 9:16 export (1080×1920), horizontal 16:9, square 1:1
- Trim clips, resize/crop, encode H.264 + AAC
- Optional subtitle burn-in (SRT/ASS)
- Optional music/audio replacement or mix workflows
- Loudness normalization and quality verification
- Safe local processing: no upload, no API key

## Requirements
- FFmpeg and FFprobe installed and available in PATH
- Python 3.9+ (only for helper script)

## Quick export
```bash
python scripts/export_short.py input.mp4 output.mp4 --preset vertical
python scripts/export_short.py input.mp4 output.mp4 --preset vertical --start 2.5 --duration 18
python scripts/export_short.py input.mp4 output.mp4 --preset vertical --subtitles captions.srt
python scripts/export_short.py input.mp4 output.mp4 --preset landscape
```

## Agent Skill
Read [SKILL.md](SKILL.md) for natural-language editing workflow, presets, Indonesian short-video conventions, and verification checklist.

## Disclaimer
This project provides FFmpeg command recipes and a helper script. It does not automatically generate speech recognition captions; caption files must be supplied unless the agent has a transcription tool available.


## Stage 2: Plan-based edits
Create a JSON edit plan and execute it with the new renderer:
```bash
python scripts/edit_video.py footage.mp4 reels.mp4 --plan examples/reels_plan.json
```
Plan example: [examples/reels_plan.json](examples/reels_plan.json). Details: [SKILL.md](SKILL.md).


## Stage 3: Silence trimming & auto captions
Optional local speech recognition is powered by faster-whisper:
```bash
pip install -r requirements-optional.txt
python scripts/transcribe_srt.py input.mp4 captions.srt --language id --model small
```
Remove long quiet gaps:
```bash
python scripts/auto_cut_silence.py input.mp4 output_cut.mp4 --min-silence 0.65 --padding 0.12
```
Review cuts and caption text before publishing. Silence detection can misclassify breaths or intentional pauses.
