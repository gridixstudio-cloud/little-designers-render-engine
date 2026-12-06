# Piko Character V1 — Modeling Brief

## Source of truth
The approved Piko master reference is stored only in the private orchestrator repository:
`apps/dashboard/public/assets/assets/piko-master.jpg`.
It shows front, three-quarter/side, and rear views. This public renderer repository must never contain that private source image.

## Character identity to preserve
- Childlike/chibi proportions with an oversized rounded head and compact body.
- Warm peach skin, large deep-brown eyes, soft rosy cheeks, small nose and gentle smile.
- Chestnut-brown voluminous swept fringe with distinct curved locks and visible side/back silhouette.
- Pale aqua short-sleeved collared shirt.
- Warm ivory apron with bib, shoulder straps, buttons, two front pockets and visible seams.
- Charcoal shorts and black shoes.

## Current V1 preview
`blender/create_piko_master_v1.py` builds a procedural sculptural blockout and saves an editable .blend plus a front-view PNG. It is intentionally a first review model, not yet an exact production match, retopologized mesh, or rigged asset.

## Required review gates before production
1. Compare front silhouette, head-to-body ratio, eye placement, fringe shape and apron silhouette against the private master.
2. Add side and rear cameras; correct hair volume and apron/garment geometry from those views.
3. Replace primitive intersections with clean sculpted topology and retopology.
4. UV unwrap and create production materials.
5. Add deformation-ready body rig and facial controls.
6. Run expression, walk-cycle, turntable and lip-sync tests.
7. Approve the character before episode rendering.

## Privacy and cost
No private image, token, credential or project database is stored in this public repository. Workflow is manual only and must not run unless GitHub confirms the runner usage will be zero-charge.
