# Geometry refinement — v1.0
Baseline: physical material preview #2 (48854428963), geometry v0.7, material library v1.0. Coordinates in feet. Preserve room, stage, floor, bar, entrance and all seven camera transforms. Do not change lighting, materials, exposure or render settings in geometry comparisons.

## Pass A — soft furnishings
- [x] Replace Banquette seat/back with rounded cushion, recessed plinth and padded tufted back; retain original extents and seating anchors.
- [x] Replace Curtain fold objects with continuous pleated velvet mesh, side gathers and scalloped valance; retain stage footprint and keep clear of instruments.
- [x] Replace Tablecloth disks with solid tabletop and folded continuous cloth drape; preserve lamp positions and tabletop height; use nominal chair clearance; visually verify actual clearance.
- [x] Implement protected geometry, camera and light fingerprints; material coverage, topology and replacement count checks.
- [ ] Confirm runtime checks and inspect actual extents and intersections.
- [ ] Render front and reverse at baseline 960x540, 24 samples, CPU OIDN.
- [ ] Review before/after contact sheet for believable cushions, drapery, hem and clipping. Human approval required before Pass B.

## Pass B — furniture (after A review)
- [ ] Chair seat/leg/back post/back rail: bentwood loop back, rounded seat, slender legs; retain chair positions.
- [ ] Bar stool seat/pedestal: padded top, footrest and detailed base.
- [ ] Lamp stem/Table lamp shade: decorative base and period shade silhouette, keep practical light anchors.
- [ ] Check furniture clearances and render front, reverse, elevated.

## Pass C — instruments (after B review)
- [ ] Grand piano body/lid/keyboard/bench/pedal assembly: smooth transitions and realistic housing.
- [ ] Bass drum/Tom drum/Cymbal families: shell/head distinction, cymbal profiles, hardware and throne.
- [ ] Check stage clearances and render front, reverse, stage_medium.

## Final gate
- [ ] Review geometry and lighting together; refine shader parameters separately.
- [ ] Benchmark 1920x1080; render seven approved views.
- [ ] Regenerate structural maps for refined geometry if generative enhancement is needed. Do not mix v0.7 maps with v1.0 renders.
- [ ] Preserve reproducible build and native blend; approve photographic references before Pika.

No Pika use. Automated checks do not establish photorealism or absence of all visual intersections. Archive dependencies have seven-day retention; regenerate baseline when needed.

### Implementation status
Pass A source: `refine_soft.py` (4cf34ca3). Comparison workflow: `.github/workflows/refine-soft.yml` (f91896c6). Uses unchanged v0.9 native scene, material slots, lighting and render settings; replacement meshes are produced in a separate native blend. Runtime and artistic review pending. Side gathers, cushion padding, and tablecloth overhang are small deliberate local shape changes. No later passes started.
