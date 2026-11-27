# Export Presets

| Preset | Dimensions | Recommended use |
|---|---:|---|
| vertical | 1080×1920 | TikTok, Reels, Shorts |
| landscape | 1920×1080 | YouTube, presentations |
| square | 1080×1080 | Instagram feed |

## Quality
- CRF 21: default balance of quality/size
- CRF 18: higher quality / larger file
- CRF 23: smaller file
- AAC 192 kbps audio, 48 kHz

Always verify final platform limits and current upload recommendations before publishing; platform policies may change.


## JSON edit plans
A reusable edit plan can be executed with the helper:
```bash
python scripts/edit_video.py input.mp4 output.mp4 --plan examples/reels_plan.json
```
Edit the JSON plan's duration, subtitle path, and settings to suit your clip. The runner preserves the source, refuses to overwrite an existing output, and verifies the output with FFprobe plus a decode pass.
