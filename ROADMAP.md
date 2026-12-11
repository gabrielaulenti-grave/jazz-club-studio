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
- [ ] Verify v0.3 workflow #8 and inspect contact sheet
- [x] Implement optional dual-ControlNet style_test.py with reproducible conditioning and metadata
- [ ] Run first GPU candidate and review against geometry (no GPU environment provisioned)

Style preparation: python style_test.py --source output --camera front --prepare-only. Optional GPU generation uses PyTorch, Diffusers, Transformers, Accelerate, Pillow and NumPy; install compatible CUDA PyTorch for the execution environment. The initial model choices and conditioning scales are experimental. Source maps are hashed; generated candidates require visual review, not automatic approval. No paid provider or model downloads triggered by ordinary CI.
