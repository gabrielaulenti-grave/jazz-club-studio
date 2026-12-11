# Geometry refinement — v1.0
Baseline: physical material preview #2 (48854428963), geometry v0.7, material library v1.0. Coordinates in feet. Preserve room, stage, floor, bar, entrance and all seven camera transforms. Do not change lighting, materials, exposure or render settings in geometry comparisons.

## Pass A — soft furnishings
- [x] Replace Banquette seat/back with rounded cushion, recessed plinth and padded tufted back; retain original extents and seating anchors.
- [x] Replace Curtain fold objects with continuous pleated velvet mesh, side gathers and scalloped valance; retain stage footprint and keep clear of instruments.
- [x] Replace Tablecloth disks with solid tabletop and folded continuous cloth drape; preserve lamp positions and tabletop height; use nominal chair clearance; visually verify actual clearance.
- [x] Implement protected geometry, camera and light fingerprints; material coverage, topology and replacement count checks.
- [x] Confirm runtime checks (run 48856991491); no major clipping identified in preview review. General all-angle intersection audit remains pending.
- [x] Render front and reverse at baseline 960x540, 24 samples, CPU OIDN.
- [x] Review before/after contact sheet for believable cushions, drapery, hem and clipping. Human approval required before Pass B.

## Pass B — furniture (after A review)
- [x] Chair seat/leg/back post/back rail: bentwood loop back, rounded seat, slender legs; retain chair positions.
- [x] Bar stool seat/pedestal: padded top, footrest and detailed base.
- [x] Lamp stem/Table lamp shade: decorative base and period shade silhouette, keep practical light anchors.
- [x] Implement conservative nearest-table skirt clearance check and three-view rendering workflow.
- [x] Verify runtime results (48858855415); user approved Pass B. General all-angle collision audit remains pending.

## Pass C — instruments (after B review)
- [x] Grand piano body/lid/keyboard/bench/pedal assembly: curved open cabinet, simplified visible soundboard/frame/strings, 88 keys, refined legs and bench.
- [x] Bass drum/Tom drum/Cymbal families: distinct shells and heads, hoops, lugs, mounts, five-piece kit, thin cymbal profiles, paired hi-hat, pedals and throne.
- [x] Implement stage envelope and 88-key validation; matched three-view rendering workflow.
- [ ] Confirm runtime results; review instrument detail, intersections and ergonomics; approve before Pass D.

## Pass D — environmental detail (after C review)
- [ ] Populate back bar with period bottles and glassware, without changing shelving footprint.
- [ ] Add restrained roses/vases and table glassware with placement clearance.
- [ ] Add framed artwork, stepped panel molding and decorative wall sconce geometry.
- [ ] Refine ceiling fixture geometry and check sightlines, preserve architecture.
- [ ] Render and inspect front, reverse and detail views before changing lighting.

## Final gate
- [ ] Review geometry and lighting together; refine shader parameters separately.
- [ ] Benchmark 1920x1080; render seven approved views.
- [ ] Regenerate structural maps for refined geometry if generative enhancement is needed. Do not mix v0.7 maps with v1.0 renders.
- [ ] Preserve reproducible build and native blend; approve photographic references before Pika.

No Pika use. Automated checks do not establish photorealism or absence of all visual intersections. Archive dependencies have seven-day retention; regenerate baseline when needed.

### Implementation status
Pass A source: `refine_soft.py` (4cf34ca3). Comparison workflow: `.github/workflows/refine-soft.yml` (f91896c6). Uses unchanged v0.9 native scene, material slots, lighting and render settings; replacement meshes are produced in a separate native blend. Runtime and artistic review pending. Side gathers, cushion padding, and tablecloth overhang are small deliberate local shape changes. No later passes started.

Pass A workflow completed successfully; user approved progression to B. Pass B source `refine_furniture.py` (510edea7); workflow `.github/workflows/refine-furniture.yml` (840a83a2). Reuses successful A artifact and existing materials and lights. Pass B clearance check is conservative radial clearance at overlapping heights for nearest table, not a universal collision proof. Pass D added at user approval. Final separate material/lighting pass should address excessive floor/wall gloss, pale velvet, and flat illumination. Generative rendering deferred until physical rendering reaches a practical visual limit. No Pika use.

Pass B approved by user after successful run 48858855415. Pass C source `refine_instruments.py` (371139c5), workflow `.github/workflows/refine-instruments.yml` (55124068). The baseline stage-medium view is rendered from the exact Pass B scene for comparison. Existing piano and drum positions, all camera transforms, lighting, material library and non-instrument meshes are protected. The stage envelope check is based on raw vertices, not a universal collision test; strings and mechanical hardware are visual approximations, not playable mechanisms. Portable performance props remain excluded. No Pika usage; workflow capped at 30 minutes. Pass D/E remain pending review.
