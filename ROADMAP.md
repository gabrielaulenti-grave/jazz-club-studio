# Jazz Club Studio
- [x] Verify headless Blender build and downloadable artifacts
- [ ] Approve architecture against original frontal and reverse references
- [ ] Refine curved stage, bar, instruments and furniture
- [ ] Add calibrated camera presets and depth, edge and segmentation outputs
- [ ] Add mobile scene preview
- [ ] Validate geometry-conditioned generative rendering
Coordinates: feet, +Y toward stage, +X audience right. Bar is +X near entrance. Dimensions are provisional.

Structural map implementation committed; pending CI verification. Depth PNG uses 16-bit linear near-white encoding (0–60 ft); object PNG stores integer IDs, not display colors. Edge PNG marks depth discontinuities and object boundaries. See manifest.json for camera transforms and object IDs.
