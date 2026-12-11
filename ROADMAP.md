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
- [ ] Verify all three new candidates and recipe checks; compare region crops, edge precision AND recall, and visual object identity.
- [ ] Evaluate reverse pilot for centered doors, bar to viewer-left, dance floor proportions and consistency of materials versus front.
- [ ] Select configuration after visual review, not on edge metrics alone.
- [ ] If retained instrument details remain weak, refine Blender meshes as separate geometry version and rerun controlled baseline before changing inference resolution.
- [ ] Run a limited higher-quality experiment after geometry acceptance; 768x432 / 28 steps requires GPU or a separately benchmarked CPU configuration.
- [ ] Validate remaining cameras with selected configuration; approve replacement references only after cross-view review.

The v0.6 workflow is capped at 35 minutes and downloads existing v0.4/v0.5 artifacts rather than rendering geometry again. Frontal prompt and input hashes are held constant; reverse is a pilot (not a claim that the winning v0.6 strength is known). All candidates remain pending semantic approval. No Pika or separately paid generation service.
