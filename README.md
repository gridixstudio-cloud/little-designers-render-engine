# Little Designer's Render Engine

A public, secret-free rendering engine for Little Designer's World.

## Cost policy

- No paid API, paid model, paid storage, paid runner, or automatic upgrade.
- No credentials or private project data in this repository.
- GitHub Actions is **manual-dispatch only**. No scheduled rendering.
- Run only when the repository owner has verified that the selected runner and usage are free under the account's current terms. Public visibility alone is not a guarantee of unlimited compute.
- The first pipeline is a technical prototype. It does not promise three finished episodes per day.

## Current capabilities

- Headless Blender scene generation from Python.
- Procedural placeholder character named Piko (a primitive blockout, not the approved final character design).
- MP4 encoding with FFmpeg.
- Automated QC for file integrity, dimensions, frame rate, duration, audio presence, and motion.
- QC failure blocks the upload stage. This repository intentionally contains no YouTube credentials or upload workflow.

## Run locally

Requirements: Blender 4.x and FFmpeg available on PATH.

```bash
blender --background --python blender/create_piko_prototype.py -- --output /tmp/piko-prototype.mp4 --seconds 8
python scripts/qc_video.py /tmp/piko-prototype.mp4 --min-seconds 5 --max-seconds 10
```

Rendering locally is optional for development and validation; it is not the intended production host.

## GitHub Actions

Open Actions → Renderer Prototype → Run workflow. The workflow uses `workflow_dispatch` only. Inspect the workflow's actual runner billing eligibility before triggering it. No recurring or automatic jobs are configured.

## Architecture

```
Private orchestrator (separate repository)
        |
        | authenticated job dispatch (future integration; not implemented)
        v
Public render engine (this repository)
        |
        v
Blender -> FFmpeg -> QC -> artifact
```

The private orchestrator integration is intentionally not connected yet. Do not add secrets to this public repository.

## Next milestones

1. Replace the procedural Piko blockout with an approved, rigged GLB/FBX model.
2. Add reusable body and facial animation clips and viseme controls.
3. Integrate voice generation using a properly licensed offline voice model.
4. Benchmark render speed and artifact size with a free, policy-compliant compute path.
5. Implement secure handoff to the private orchestrator only after authentication and cost controls are designed.
