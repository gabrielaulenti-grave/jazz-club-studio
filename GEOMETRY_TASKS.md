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
- [x] Confirm runtime results (48860906127) and review instrument detail; user approved Pass C. All-angle intersections and musician ergonomics remain pending.

## Pass D — environmental detail (after C review)
- [x] Populate back bar with period bottles and glassware, without changing shelving footprint.
- [x] Add restrained roses/vases and table glassware with placement clearance.
- [x] Add framed artwork, stepped panel molding and decorative wall sconce geometry.
- [x] Add stepped brass ceiling ornament outside existing light apertures; preserve architecture.
- [x] Implement shelf-slot, tabletop-radius, room-bound and protected-object checks.
- [x] Confirm runtime checks (48870729654); visual review completed. Comprehensive all-angle intersection audit remains pending.
- [x] Submit matched front, reverse and bar-overview render comparison.
- [x] Inspect results and approve before Pass E (user approved).

## Pass E1 — photographic materials (geometry and lighting held fixed)
- [x] Darken walnut and burgundy fabrics, reduce broad specular reflections, vary parquet roughness, and add fine world-space microtexture.
- [x] Refine leather, brass, piano lacquer and decorative glass without changing emissions.
- [x] Implement unchanged object/material assignment, lights, world, exposure and render settings checks; compare three matched views.
- [x] Verify runtime (48873763371) and inspect E1 against D and original artistic reference; user approved E1.

## Pass E2 — cinematic lighting (E1 non-emissive shaders held fixed)
- [x] Implement warm localized sconces, back-bar lighting and table practicals.
- [x] Implement independent 0–1 house and stage master dimmers and eight circuit trims; drive actual lights, world strength and fixture emissions.
- [x] Implement reusable cue presets and evaluated-light independence/blackout checks.
- [x] Replace broad ambient washes with controlled ceiling, stage key/fill, band and rim circuits.
- [x] Implement protected geometry, non-emissive shader and fixed render-setting checks; submit four matched camera views plus house-only and stage-only front previews.
- [ ] Confirm runtime checks, driven emission appearance, and visual cue results.
- [ ] Approve lighting; track any necessary minor material correction separately.

## Pass E3 — cinematography
- [ ] Test exposure and AgX contrast/look against reference; avoid crushing important stage details.
- [ ] Evaluate optional restrained atmospheric effects and image quality at matched camera positions.
- [ ] Benchmark higher sample counts and 1920x1080 CPU rendering.
- [ ] Approve final physical look; consider generative enhancement only if justified by comparison.
- [ ] Optional decorative proscenium arch and artwork variation require a separate geometry review, not part of E1.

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

Pass C approved by user following successful run 48860906127. Pass D source `refine_environment.py` (5e433880); workflow `.github/workflows/refine-environment.yml` (295f3444). Additive-only geometry: 48 generic period bottles, six shelf glasses, 11 single-rose arrangements and table tumblers, ten framed original abstract geometric artworks and ten decorative sconces, panel trim and ceiling ornament. Deterministic seed 1947. New materials are scoped to decor; existing shaders, light objects and camera transforms remain unchanged. Sconces are decorative only until Pass E; no new light sources. Shelf and tabletop checks are local bounds, not comprehensive collision detection. Workflow renders the exact Pass C bar-overview baseline, then three matched views. 30-minute cap and seven-day artifact retention. No generative rendering or Pika use. Pass E remains pending visual review.

Pass D approved after successful run 48870729654. Pass E1 source `refine_materials_e1.py` (db09853c); workflow `.github/workflows/refine-materials-e1.yml` (2128b506). Twenty existing material datablocks are targeted; mesh assignment, existing emissions, light objects, world, exposure and preview settings held fixed. Proposed shader values are provisional scene-linear artistic choices; glass geometry is not changed (solid bottle geometry may still limit realism). No generative rendering or Pika usage. 30-minute cap, baseline artifact retained seven days. E2 and E3 pending E1 review.

E1 approved by user after successful run 48873763371. E2 implementation `refine_lighting_e2.py` (7c96ff84), cue module `lighting_cues.py` (a7e957a7), workflow `.github/workflows/refine-lighting-e2.yml` (2064f7b2). House and stage master dimmers and eight subordinate circuit trims are Blender Scene custom properties with native drivers; no external plugin needed. Presets are provisional intensity fractions, not perceptually linear brightness. House also controls ambient/world and fixture emission. Ten sconce shades receive a dedicated copy of Ivory so piano keys stay non-emissive; existing non-emission shaders otherwise unchanged. Preview default last_dance house 32%, stage 80%; house-only and stage-only previews test independence. Runtime verification pending. Workflow cap 35 minutes; no generative/Pika usage. Optional arch remains a separate geometry decision.
