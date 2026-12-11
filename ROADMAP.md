# Jazz Club Studio
- [x] Verify headless Blender build and downloadable artifacts
- [ ] Approve architecture against original frontal and reverse references
- [ ] Refine curved stage, bar, instruments and furniture
- [ ] Add calibrated camera presets and depth, edge and segmentation outputs
- [ ] Add mobile scene preview
- [ ] Validate geometry-conditioned generative rendering
Coordinates: feet, +Y toward stage, +X audience right. Bar is +X near entrance. Dimensions are provisional.

Structural map implementation passed output-existence checks in workflow #4 (48699594664); pixel quality and registration still require inspection. Depth PNG uses 16-bit linear near-white encoding (0–60 ft); object PNG stores integer IDs, not display colors. Edge PNG marks depth discontinuities and object boundaries. See manifest.json for camera transforms and object IDs.

## Geometry-first reference revision
- [x] Define aesthetic-versus-spatial authority and regeneration acceptance criteria (STYLE_GUIDE.md)
- [x] Implement proposed v0.2 curved stage, border, bar, seating and instrument silhouettes
- [x] Verify NumPy dependency fix and all structural maps in CI
- [x] Inspect v0.2 render package; identify corrections (workflow #5)
- [ ] Approve v0.3 corrected architecture and camera framing
- [ ] Regenerate consistent empty-club reference views using structural conditioning

The initial structural build failed on missing NumPy; the workflow now installs python3-numpy. No new images have been approved yet.

## v0.3 review and style preparation
- [x] Download and visually inspect 20 v0.2 maps; confirm nonconstant depth and object IDs, visible alignment
- [x] Reframe reverse camera, close doorway, brighten flat render, add bar and stage camera presets
- [x] Add review.py for pixel-level QA and color/depth/edge/ID contact sheet
- [x] Verify v0.3 workflow #8 passed pixel QA
- [x] Inspect v0.4 contact sheet (supersedes v0.3 stage layout)
- [x] Implement optional dual-ControlNet style_test.py with reproducible conditioning and metadata
- [ ] Run first GPU candidate and review against geometry (no GPU environment provisioned)

Style preparation: python style_test.py --source output --camera front --prepare-only. Optional GPU generation uses PyTorch, Diffusers, Transformers, Accelerate, Pillow and NumPy; install compatible CUDA PyTorch for the execution environment. The initial model choices and conditioning scales are experimental. Source maps are hashed; generated candidates require visual review, not automatic approval. No paid provider or model downloads triggered by ordinary CI.

## v0.4 and first inference experiment
- [x] Remove microphone, upright bass and music stand from master set; retain piano and drum kit
- [x] Update style prompts and add portable-prop regression checks
- [x] Add automatic model-free conditioning preparation for seven cameras
- [x] Verify v0.4 full render and conditioning artifact (workflow #12)
- [x] Add one-shot CPU depth-only style smoke test (512x288, 10 steps, 18-minute job cap)
- [x] Inspect actual smoke-test output: perspective and foreground promising; stage and instruments replaced by sofa, reject as canonical
- [ ] Compare dual depth/edge GPU conditioning after a suitable environment is available

CPU test is an intentionally limited feasibility experiment. GitHub hosted runner minutes count against the account's allowance; no separate paid provider or Pika usage. It runs when its workflow is changed or manually dispatched, not on ordinary scene commits. Architecture approval remains pending.


## v0.5 controlled identity-preservation experiments
- [x] Preserve v0.4 architecture and exact baseline source maps; validate hashes and flat-color pixel equivalence
- [x] Add optional stage-focused prompt, retaining unchanged baseline prompt for controlled comparisons
- [x] Enable bounded CPU dual-ControlNet trial at 512x288, 10 steps
- [x] Implement object-region crops, edge alignment diagnostics and explicit human semantic-review checklist
- [x] Submit edge-only (0.85), dual (0.85/0.65), dual with stage prompt (0.85/0.65)
- [x] Verify comparison workflow #2 (48787805272) and inspect four candidates; balanced dual with stage prompt is provisional visual winner
- [x] Submit strong dual (1.0/1.0) and edge-biased dual (0.75/1.0) experiments; results pending
- [ ] Approve one frontal candidate: raised curved stage, piano audience-left, drums audience-right, curtains, clear center, no sofa on stage, no displaced architecture or portable props
- [ ] Generate reverse and other cameras with selected configuration; evaluate cross-view consistency
- [ ] Increase inference quality and resolution only after acceptance

All v0.5 candidates use the same seed 28461, 512x288, 10 steps, identical source maps and baseline model family; stage-prompt variant changes prompt profile only relative to balanced dual. Comparison downloads the prior private repository artifacts (7-day retention); use workflow inputs to supply a matching newer render/baseline if necessary. CPU dual may fail on memory/time. A 35-minute job cap and sequential variant limits bound runner usage; no Pika credits or separate provider. Numeric edge and luminance measurements are diagnostic proxies, not proof of object identity. A human must approve semantic criteria. Model repository revisions and some dependencies remain unpinned; exact future bitwise reproducibility is not guaranteed.


## v0.6 — Strength tuning and cross-camera pilot
- [x] Record v0.5 result: refined stage prompt plus dual conditioning removes sofa, preserves recognizable stage and piano; drum kit still only fair. Not canonical approval.
- [x] Extend style_review.py to dance floor, bar, entrance and columns, with reverse-specific human review criteria.
- [x] Add reverse/bar prompt describing established geometry rather than stage-facing objects.
- [x] Submit style-refine.yml: reuse archived balanced dual candidate, compare strong and edge-biased front variants and generate reverse pilot with existing balanced configuration.
- [x] Verify v0.6 workflow #1 (48791771310) and review candidates; strong and edge-biased improved instrument edge alignment.
- [x] Evaluate reverse pilot: correct bar side and broadly consistent floor/furniture, but door and ceiling identity still imperfect.
- [x] Select provisional frontal edge-biased configuration (.75/1.0); no final semantic approval.
- [x] Implement separate v0.7 geometry revision and submit controlled geometry-only comparisons before changing inference resolution.
- [ ] Run a limited higher-quality experiment after geometry acceptance; 768x432 / 28 steps requires GPU or a separately benchmarked CPU configuration.
- [ ] Validate remaining cameras with selected configuration; approve replacement references only after cross-view review.

The v0.6 workflow is capped at 35 minutes and downloads existing v0.4/v0.5 artifacts rather than rendering geometry again. Frontal prompt and input hashes are held constant; reverse is a pilot (not a claim that the winning v0.6 strength is known). All candidates remain pending semantic approval. No Pika or separately paid generation service.

## v0.7 — Detailed permanent set and geometry ablation
- [x] Preserve scene.json dimensions and camera definitions; add fixed basketweave parquet, ceiling trim and three fixtures, decorative doors and paneled bar.
- [x] Improve recognizable piano and drum geometry; keep portable props excluded.
- [x] Extend QA to require new mesh families and enforce prop exclusions across geometry versions; include ceiling and new detail regions in candidate diagnostics.
- [x] Submit combined structural rendering and geometry-only inference workflow; validate seven camera transforms against archived v0.4.
- [ ] Verify v0.7 structural output, inspect contact sheet and native scene.
- [ ] Inspect front and reverse geometry-only candidates against v0.6 archived outputs.
- [ ] Verify no unacceptable visual changes; decide whether to tune edge preprocessing or meshes before raising resolution.
- [ ] Benchmark higher-quality inference (first modest CPU step-count increase, then higher resolution if memory/runtime permits); only then expand remaining cameras.
- [ ] Approve consistent seven-view canonical photographic references; mobile preview and Pika integration remain pending.

The v0.7 comparison holds inference settings fixed per view: front uses v0.6 edge-biased (.75/1), reverse uses v0.6 balanced (.85/.65), both seed 28461, 512x288, 10 steps, unchanged prompts. The only intended independent variable is geometry (including resulting conditioning maps). Model revisions and some dependencies are not pinned; exact bitwise repeatability is not guaranteed. The rendering job is capped at 20 minutes; the optional comparison job at 30 minutes, and uses archived v0.4 and v0.6 artifacts with seven-day retention. No separate GPU service or Pika usage. New permanent details are provisional artistic decisions, not measured from the original generated references.

## v0.8 — Master photographic reference and material conditioning
- [x] v0.7 render and paired inference workflow #17 (48794859579) passed camera and recipe checks; photographic approval remains pending.
- [x] Implement optional IP-Adapter SD1.5 reference conditioning with reference SHA256, strength and model metadata.
- [x] Implement CPU reference embedding precomputation and release image encoder before denoising; runtime validation pending.
- [x] Record peak RSS, system RAM/swap snapshots and elapsed inference time; enable VAE tiling.
- [x] Submit bounded 512x288 10/28-step and conditional 640x360 10-step master reference profiling workflow.
- [ ] Inspect actual memory and visual quality results; test 768x432 only if measured headroom permits.
- [ ] Approve frontal master image and preserve exact bytes/hash.
- [ ] Run reverse baseline and IP-Adapter strength ablation with same geometry, seed, prompt and resolution; validate memory and semantic identity.
- [ ] Consider reverse master for surfaces absent from front; avoid chaining generated views.
- [ ] Approve seven-view canonical set before Pika production.

Profiling job cap 50 minutes. Intermediate resolution is skipped if peak process RSS exceeds 75% of reported physical RAM; this is a heuristic, not a guarantee against OOM. Reference conditioning remains opt-in and unverified. CPU higher-resolution runs are limited to 10 steps until benchmarked. No Pika usage. Archived v0.7 render expires after seven days; regenerate or update artifact source when needed.

### Reference pilot compatibility retest
- [x] Diagnose run 48815171505: IP-Adapter loader incompatible with SlicedAttnProcessor; no OOM established.
- [x] Preserve native UNet attention, slice ControlNets separately, record initialization memory snapshots and validate shortened reverse prompts.
- [x] Submit matched baseline/reference retest at 512x288, 10 steps, reference scale .45.
- [ ] Verify runtime compatibility, memory headroom and visual comparison; no production approval yet.

## v0.9 — Physical rendering pivot
- [x] Implement procedural PBR library and deterministic exhaustive mesh classification, with no fallback for unknown meshes.
- [x] Implement provisional warm practical lighting and CPU Cycles preview at 960x540, 24 samples, adaptive sampling and denoising.
- [x] Submit front/reverse preview workflow, native material-assigned blend, per-object assignment manifest and transform invariance checks.
- [ ] Verify workflow and inspect actual material/lighting appearance against original photograph.
- [ ] Refine shader scale, lighting and geometry as needed; benchmark 1920x1080.
- [ ] Render seven approved views; evaluate optional generative enhancement only if needed.
Existing geometry v0.7 and structural/generative pipelines remain unchanged. Material and lighting values are provisional artistic choices. Preview uses archived v0.7 artifact, which expires; regenerate or update source if unavailable. No Pika usage.
