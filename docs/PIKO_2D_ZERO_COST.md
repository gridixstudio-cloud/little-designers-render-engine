# Piko 2D Cartoon — Zero-Cost Prototype

## Goal
Create a simple, repeatable 2D cartoon animation pipeline without AI video credits, paid APIs, paid storage, paid runners, or local laptop rendering.

## Current prototype
- Procedural vector-like Piko illustration generated with Python Pillow.
- 9:16 video, 720x1280, 12 fps, 5–10 seconds.
- Simple idle bob and waving motion.
- FFmpeg creates MP4 and a silent audio stream.
- Existing QC script validates dimensions, duration, frame rate, audio stream, file integrity and motion.
- Artifact upload occurs only after QC passes.
- Workflow is manual-dispatch only; no scheduled jobs or automatic YouTube publishing.

## Important visual limitation
This first 2D prototype is a fresh procedural interpretation of the written Piko description. It is not an exact conversion of the private Piko master image. The private reference must remain in the private repository and must not be copied into this public render repository. Once the user approves the visual style, a clean 2D character sheet can replace the procedural drawing.

## Run locally (optional)
Requirements: Python 3, Pillow, FFmpeg.

```bash
python3 -m pip install --user pillow
python3 scripts/render_piko_2d.py --output-dir renders/piko-2d-frames --seconds 8 --fps 12
ffmpeg -y -framerate 12 -i renders/piko-2d-frames/frame_%04d.png -f lavfi -i anullsrc=channel_layout=stereo:sample_rate=44100 -shortest -c:v libx264 -preset ultrafast -crf 25 -pix_fmt yuv420p -c:a aac -b:a 96k renders/piko-2d-cartoon.mp4
python3 scripts/qc_video.py renders/piko-2d-cartoon.mp4 --min-seconds 5 --max-seconds 10 --width 720 --height 1280
```

## Run on GitHub
Open Actions → Piko 2D Cartoon Preview → Run workflow. This is manual only. Confirm the repository's current GitHub Actions allowance and artifact limits before dispatch. If zero-charge eligibility is uncertain, do not run.

## Next
1. Review and approve Piko's 2D appearance.
2. Add reusable scene templates and animation actions.
3. Add captions and voice only through verified zero-cost, properly licensed tools.
4. Integrate the private orchestrator only after a secure handoff is designed.
5. Keep YouTube upload in the private repository and gated on QC pass.
