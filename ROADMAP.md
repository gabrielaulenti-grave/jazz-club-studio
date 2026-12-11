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
- [ ] Inspect v0.2 render package; approve or refine layout
- [ ] Regenerate consistent empty-club reference views using structural conditioning

The initial structural build failed on missing NumPy; the workflow now installs python3-numpy. No new images have been approved yet.
