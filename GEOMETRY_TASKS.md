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
- [x] Confirm runtime checks and review independent cue renders (48877470286). Physical rig approved by user; default brightness needs calibration.
- [x] Approve lighting system; defer artistic cue approval to E2b.

## Pass E2b — lighting calibration
- [x] Keep all 11 table practicals on one adjustable independent circuit, unaffected by house/stage master levels; drive shade emission from same circuit.
- [x] Add complete deterministic cue presets including explicit table off for stage-only and blackout.
- [x] Test candidate A house 50%, stage 80%, tables 45%; candidate B house 55% at same table brightness; isolate table brightness at 30% and 60%.
- [x] Implement evaluated-light independence checks, fixture position and geometry invariants, four matched camera renders, temporary neutral stand-in comparison and rendered blackout test.
- [x] Inspect successful E2b results (48880760121); adopt candidate B provisionally (house 55%, stage 80%, independent tables 45%). User requested dedicated performer lighting before E3.

## Pass E2c — performance lighting
- [x] Define provisional face-height anchors and orientations for Lilly and four musicians.
- [x] Replace five stage lights with fifteen: Lilly key/fill/rim, four musician key/fill pairs, two shared band backlights and two curtain accents.
- [x] Add thirteen separately adjustable stage trims subordinate to the stage master; preserve all 43 house/table fixtures and emission drivers.
- [x] Implement matched ensemble and Lilly proxy tests, four individual musician test views, three empty-set views, and blackout verification.
- [x] Keep temporary proxy geometry and cameras out of the production blend; preserve original cameras and mesh assignments.
- [ ] Verify workflow results and visually approve performance lighting before E3. Confirm instrument-playing poses and final blocking separately; proxy figures are not character likenesses.

## Pass E3 — cinematography
- [x] Implement E3a exposure (+0.5/+1 EV) and AgX medium-low/medium-high contrast comparison against the approved stage baseline.
- [ ] Review E3a exposure and look renders; approve a common grade across shots.
- [x] Implement optional bounded haze and matched clear-air/haze stage and front previews.
- [x] Implement two optional shot cameras, matched Lilly deep/shallow focus, and corrected pianist cutaway with face-ray clearance diagnostics.
- [ ] Review haze, optical focus, pianist cutaway and stage visibility; choose final look.
- [ ] E3b: benchmark higher sample counts and 1920x1080 CPU rendering after E3a artistic approval.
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

E2 system approved following successful run 48877470286. E2b calibration module `lighting_calibration.py` (2b865fb8), script `calibrate_lighting_e2b.py` (b501e47b), workflow `.github/workflows/calibrate-lighting-e2b.yml` (5001125d). Table lamps now use independent direct brightness; old E2 baseline reproduced at 32% table output. Candidate A uses 45% output (45 W per modeled point light, not actual bulb wattage), unchanged fixture positions and non-table driver expressions. Explicit new cue API for E2b and later files; old E2 cue API is not compatible with independent table blackout. Native saved model excludes temporary stand-in. Default candidate A provisional. Runtime and visual checks pending; 35-minute cap, no Pika usage.

E2c implementation: `performance_cues.py` (4cf11041), `refine_performance_e2c.py` (f2144989), workflow `.github/workflows/refine-performance-e2c.yml` (05d1a36a). Twelve previews at 960x540, 24 samples; 35-minute cap. Provisional performance cue uses candidate B house/table levels. Old E2b stage-only trims are replaced with individual performer controls; use the new cue module for E2c and later files. Tests check each channel independently, preserve house rig and emission drivers, and verify rendered blackout. Standing bass/trumpet anchors are provisional; proxy proportions, colors and poses are lighting test approximations, not final characters. E3 is gated on visual review. No Pika usage.

E2c initial workflow 48884292360 completed successfully: 15 stage lights, 43 preserved house/table lights, 13 independent stage trim checks, 1,857 protected meshes/cameras, 12 previews; rendered blackout maximum RGB 1. Visual review of downloaded artifact shows improved performer separation but darker stage floor/curtain and a rear-biased pianist close-up. E2c-B adds provisional balanced, bright, close-up and ensemble cues (`performance_calibration.py`, d4a650bf), calibration script (`calibrate_performance_e2cb.py`, 8592b9f0) and workflow (`.github/workflows/calibrate-performance-e2cb.yml`, c4e1c966). Nine previews including corrected matched pianist camera, solo cue, bar overview and blackout. No permanent fixture transforms, geometry or camera changes; independent tables remain at 45% in performance cues. E2c-B runtime and artistic approval pending; E3 remains gated. No Pika use; 30-minute cap.

User-approved direct staging correction: rotate piano and bench together 155° about (-7.5,14.9), making the keyboard face generally away from the audience and the pianist face generally toward it. `stage_blocking.py` defines the revised pianist anchor, heading and key/fill aims; `apply_piano_blocking.py` preserves 88 keys, mesh data, all unrelated objects/cameras and light drivers. `.github/workflows/apply-piano-blocking.yml` applies the change to successful E2c-B run 48896624073, with one stage-medium preview and routine envelope/dimmer checks, not an orientation experiment. If baseline fails, resolve that before applying. E3 shot policy: use narrow composition plus actual shallow depth of field (focus on Lilly's eyes), avoiding sharply resolved background fingers, valve movements or strikes; favor pianist face/shoulders and omit exposed keyboard from wide shots. No final camera change in this staging patch. Clearance checks are local envelope checks, not full intersection/sightline proof. Runtime pending; no Pika use.

E2c-B run 48896624073 and piano correction run 48898934196 both completed successfully; user approved both and progression to E3. E3a source `refine_cinematography_e3a.py` (754ca4d2), cue module `cinema_cues.py` (3918f819; updated b7f000c0), workflow `.github/workflows/refine-cinematography-e3a.yml` (dced8b46). Loads approved `piano-blocking` native artifact 16582720144. Ten 960x540/24 sample previews; 40-minute cap. Tests +0.5/+1 EV, AgX contrast looks, optional 0.0035 inverse-scene-unit scatter, two optional shot cameras (Lilly 85 mm f/1.4 deep versus shallow, pianist 70 mm f/2 with face-ray screening). Haze is a separate volume-only mesh, off by default; use look API to toggle or enable volume and set density manually. Existing seven cameras, scene geometry/materials, 58 lights and independent table circuit at .45 protected. Temporary proxies are deleted from saved native model. Provisional default +0.5 EV, original AgX contrast, clear air; actual grade and shot framing require review. Ray clearance and key center projection are diagnostic, not proof of final face/hand visibility. E3b higher sample/Full HD benchmark deferred until look approval. No generative rendering or Pika usage.


### E3a results and mandatory render-efficiency policy
E3a run 48900363653 succeeded (artifact 16584439229): all ten previews, protected geometry/cameras/materials/light checks passed. 58 original lights, 1,850 original meshes, two new shot cameras and one disabled-by-default volume-only haze object. User requested OpenEXR for future passes.

- [ ] Before E3b implement a reusable scene-linear OpenEXR master pipeline (prefer lossless ZIP-compressed half float unless precision testing requires 32-bit float). Record camera, cue, physical atmosphere, focus, sampling, resolution, scene revision and OCIO/AgX configuration in a manifest.
- [ ] Render once per unique physical setup; generate exposure, AgX look and other display-grade PNG variants from the same EXR using Blender/OCIO, not new Cycles renders or gamma-space PNG edits. Validate one regraded PNG against a direct Blender render at matched settings, allowing quantization tolerance; benchmark grading time and artifact sizes.
- [ ] Retain EXR masters for approved references and deliver display-ready PNGs for Pika; do not bake a display look into the only master. Changes to lighting, geometry, physical haze, lens focus/aperture, resolution or sampling still require new renders.
- [ ] Benchmark one representative Full HD frame at 24 samples first; use measured timings and visual quality to decide if 64/128 samples are warranted. Avoid unnecessary full-library rerenders. Keep previews small; use finite workflow caps and report per-render timings.
- [ ] Review E3a visual candidates before E3b. Suggested grade +1 EV or +0.5 EV medium-low contrast; reject medium-high contrast as excessively dark. Full-room haze at 0.0035 visibly veils the scene; consider lower density (0.001–0.0015) or clear air. Lilly's 85mm f/1.4 test gives moderate background softening, not yet proof of concealed realistic fingering. Pianist cutaway contains zero projected key centers but foreground trumpeter proxy obstructs composition and face angle is near profile; refine camera placement using all performer proxies (not only empty-scene face ray). Retain approved piano geometry. All aesthetic choices pending user approval.

E3a look-development recommendations approved by user. E3b implementation: `exr_pipeline.py` (4633dd26), `refine_cinematography_e3b.py` (1a1097c7; shader validation fix cc80abc9), workflow `.github/workflows/refine-cinematography-e3b.yml` (7abee21a). Baseline is E3a artifact 16584439229. Five unique physical renders: clear stage, low-density 0.00125 haze stage, tighter 85mm f/1.4 Lilly, revised 85mm f/2 pianist cutaway screened against all proxies and key bounding boxes, and one 1920x1080/24-sample stage benchmark at candidate haze density. EXR masters are scene-linear RGB half float lossless ZIP; direct PNG and EXR-derived PNG comparison uses the same Render Result with no extra raytrace. Roundtrip thresholds mean absolute channel difference <=0.5 code and >=99.5% within two codes. Three grades from clear-stage EXR; +1 EV baseline AgX for other outputs. Timing, sizes, hashes, camera, cue, sampling, haze and color-config manifest recorded. Original seven cameras, all set meshes, materials and 58 lights protected; only two shot cameras adjusted, existing haze density changed, proxies deleted. Native file retains preview resolution, EXR output and provisional low haze. Projection/ray screening is approximate and cannot guarantee final character visibility. 35-minute workflow cap; no 64/128 sample renders or complete library until review. Runtime and visual validation pending; no Pika usage.

### E3b recovery — no redundant rendering
Original run 48904657863 failed only at final protected-object fingerprint assertion (line 196), after all five masters and eight PNGs had been generated and uploaded as artifact 16586263068. Cause not yet confirmed; hidden optional haze world-matrix evaluation is the leading hypothesis. Recovery source `recover_cinematography_e3b.py` (1bf0f9cd), workflow `.github/workflows/recover-cinematography-e3b.yml` (ec2f389f), run 49067307856. Downloads original E3a blend and failed E3b artifact, verifies master hashes, reconstructs two cameras from exact recorded world matrices and optics, applies existing low haze/grade, records raw and visibility-normalized per-object diagnostics, compares all unrelated objects including the haze geometry in the same evaluated state, verifies lighting and material signatures, writes native scene and runs original image fidelity/quality comparisons without any new ray tracing. Record recovery Blender OCIO configuration SHA-256 separately from original-run missing checksum. Original failed run remains historical; don't rerun its expensive workflow for recovery. No automatic transition to full reference library until recovered model and artistic review are accepted. Use normalized visibility-state comparison and explicit authored transforms in future preservation checks. 12-minute cap, no Pika use.

E3b recovery run 49067307856 succeeded; artifact 16656104749 contains recovered native model, five original EXR masters, PNGs, comparison sheets and report. Confirmed sole legacy mismatch: hidden E3 Optional haze had identity evaluated world matrix until activated, while authored location/scale/basis were unchanged. Visibility-normalized comparison and material checks report zero differences; canonical geometry/cameras and lighting preserved. EXR round-trip mean absolute channel difference 0.0023116 codes, 100% within two codes. No additional ray traces. Recovery OCIO checksum recorded separately. Next proposed gate: reference library at 1920x1080/24 samples using approved E3b candidate +1 EV / original AgX / 0.00125 haze, reuse exact matching stage_medium Full HD master and render six remaining canonical camera views in budgeted batches; preserve per-view EXR and PNG, metadata and hashes, review all views before Pika. Full HD benchmark 519.25 seconds; six new images at that rate would be ~52 minutes of rendering, excluding setup, with view-dependent variation. Keep test proxies out of architectural references. Final character/storyboard shots require separate composition and visual review. No library run launched yet.

### Pass F — approved reference library
User approved proceeding. Implementation: `render_reference_library.py` (df2e1a27), `assemble_reference_library.py` (41f00768), `.github/workflows/render-reference-library.yml` (20735651). Run 49158931087. Seven independent matrix jobs (max two parallel, 25-minute cap per job, fail-fast disabled) load recovered E3b artifact 16656104749. Six new 1920x1080/24-sample CPU renders, one reused stage_medium Full HD EXR with exact camera/settings/hash checks; all seven PNGs derived from scene-linear EXR using validated grading pipeline. Preserve geometry, cameras, materials, 58 lights, dimmer levels and haze; compare visibility consistently. Verify Blender and OCIO checksum against recovery. Each view uploads separately even on failure; aggregation requires all seven validation passes, validates hashes/dimensions/common settings, produces reference_contact_sheet.jpg, report.json and native club-reference-library.blend. Artifact retention 30 days. No temporary proxies or Pika usage. Runtime and artistic review pending. No production storyboard/character animation until reference review.

### Virtual production suite — Set editor v1
Pass F finished (artifact 16713432063); user approved spatial layout, noted entrance approach obstruction and requested interactive editing before AI beauty passes. Preserve Pass F as immutable baseline. Added `studio/layout.py` (f9c277b8, 183a453f), `studio/editor.html` (db28af75), workflow `.github/workflows/studio-set-editor.yml` (056636dd). Build run 49205184398. Export actual table/chair/decor/lamp/light group membership and floor-plan bounds from verified Pass F native model. Expected 11 groups of 48 objects each (47 meshes + 1 light), with exact ownership assertions. Browser supports drag, numeric position/rotation, hide/restore, undo/redo, baseline-bound JSON export/import and conservative new-overlap checks; existing entrance blockage highlighted. No changes to production model during export: smoke test only in memory. Commit exported patch as studio/layout_patch.json to apply in separate Blender process and save revised native file, retaining original. No rendering in initial build. Not a live 3D viewport, no deployed service, no direct browser-to-GitHub mutation; runtime verification pending. Future: camera/lighting controls, quick preview render and EXR production shot queue, geometry-conditioned AI beauty pass with original/beauty comparison and shot continuity checks. Preserve baseline blend locally before artifact expiration (Jan 13 2027). No Pika credits consumed.
