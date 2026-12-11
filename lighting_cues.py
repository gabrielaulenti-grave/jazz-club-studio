"""Set E2 cue levels from Blender Python, or animate Scene custom properties.
All master and circuit levels are linear intensity fractions, not exposure.
"""
CUES={
    "last_dance":{"house":.32,"stage":.80},
    "doors_open":{"house":.80,"stage":.15},
    "intermission":{"house":.65,"stage":.10},
    "closing":{"house":.90,"stage":0.0},
    "house_only":{"house":.80,"stage":0.0},
    "stage_only":{"house":0.0,"stage":.80},
    "blackout":{"house":0.0,"stage":0.0},
}
CIRCUITS=("house","stage","ceiling","tables","sconces","bar","ambient","key","band","rim")
def set_levels(scene,**levels):
    import bpy
    for key,value in levels.items():
        if key not in CIRCUITS:raise ValueError("Unknown circuit: "+key)
        if not 0<=float(value)<=1:raise ValueError("Dimmer must be 0..1")
        if "dim_"+key not in scene:raise ValueError("Scene has no E2 dimmer: "+key)
    for key,value in levels.items():scene["dim_"+key]=float(value)
    scene.update_tag()
    bpy.context.view_layer.update()
    scene.frame_set(scene.frame_current)
    bpy.context.view_layer.update()
def apply_cue(scene,name):
    set_levels(scene,**CUES[name])
