# Zero-Cost Execution Plan

## Hard rules

1. No paid API/model, paid runner, paid GPU, paid storage, paid add-on, or automatic upgrade.
2. No scheduled or recurring GitHub Actions workflow.
3. No secret, token, private URL, customer data, or private character reference in this public repository.
4. No automated YouTube upload in this repository.
5. Never silently fall back to a paid provider.
6. If the free compute allowance is exhausted or the billing terms are uncertain, do not dispatch a job.

## GitHub Actions warning

A public repository does not mean unlimited free compute. GitHub-hosted runner eligibility, usage limits, fair-use conditions, and artifact limits can change. The prototype workflow is manual-dispatch only to avoid unattended use. Before each run, the owner must verify the current account's Actions billing and policy eligibility. If this cannot be verified as zero-charge, do not run it.

## Prototype limitations

- Current Piko is an original procedural primitive blockout from a written design description, not a recreation of any private reference image and not a production-quality rig.
- No skeletal rig, facial blendshapes, lip sync or reusable animation library yet.
- Current output is a short MP4 technical test.
- QC is an initial automated gate, not a substitute for visual review.
- No cloud job dispatch, D1 integration, YouTube OAuth, or publishing implementation yet.

## Path to production

1. Prove the headless Blender render and QC workflow.
2. Benchmark render time and runner use; do not infer capacity from one successful test.
3. Replace the blockout with an approved rigged character asset supplied through a private, authenticated channel.
4. Add reusable character motion, facial animation and timing.
5. Add locally-run TTS using a properly licensed model and voice.
6. Design a private-to-public job handoff. Never expose credentials to this repository or to untrusted pull-request workflows.
7. Add upload in the private orchestrator, gated on QC pass and a verified zero-cost operational path.

## Production promise

A continuous 3-videos-per-day cloud rendering target is not claimed until a free, policy-compliant compute source is verified, benchmarked and shown to have sufficient capacity without requiring a paid plan or a personal laptop.
