# After the Last Dance — set continuity
## Authority
The versioned Blender scene is the spatial authority. Earlier generated club illustrations are aesthetic inspiration only, not geometry references. No independent reimagining of room layout.
## Fixed layout (v0.7 proposal)
36 x 40 ft room; ceiling 12 ft; central 20 x 12 ft dance floor, wider than deep. Stage on +Y wall; entrance centered on -Y. Bar on +X near entrance (right facing stage, left looking from stage). Grand piano on -X stage and drums on +X. Center stage stays clear. Microphones, microphone stands, upright bass, trumpet, and music stands are portable performance props, not part of the canonical reference set; add only per shot after their designs are approved. Geometry is provisional until rendered views are reviewed.
## Visual direction
Intimate vintage Art Deco jazz club, dark polished wood, warm amber table lamps, brass trim, burgundy velvet curtains and banquettes, red tablecloths, parquet dance floor, small lamps. Quiet near-closing atmosphere. No musicians or patrons in canonical set references.
## Reference regeneration
1. Produce aligned color, depth, edge and object ID maps per camera from the approved scene.
2. Generate a frontal style master using explicit structural conditioning; inspect it against the corresponding maps.
3. Reuse style master, prompt, palette and geometry conditioning for reverse, left, right and elevated views. Record model, seed, conditioning strengths, resolution and scene version.
4. Reject any moved/missing door, bar, dance floor, column, stage or retained piano/drum kit, any extra architecture, or portable performance props in empty-club references.
5. Use approved references for Pika shots. Do not use unconditioned image generation to redesign geometry.
## Production gate
Do not spend Pika credits before structural map verification, architectural review and one successful conditioned style test. Prefer no paid or persistent service. Original style references are not yet archived in this repository.

## Permanent detail vocabulary (v0.7)
Alternating basketweave parquet inside the existing brass floor boundary; three centerline circular stepped ceiling fixtures at Y=-10,0,10; stepped perimeter cornices; symmetrical walnut double doors with paired raised panels and brass pull handles; paneled bar counter with brass foot rail; raised-lid black grand piano and detailed gold/champagne drum kit. These are new proposed design choices, not measured details of the original images. Preserve them across views once approved. Existing v0.4 camera transforms and layout remain the comparison anchors. No portable performance props.
