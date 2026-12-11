"""E3a photographic candidates; no changes to light cues or material shaders.
Exposure is in stops; haze density uses inverse Blender scene units (feet-like).
"""
LOOKS={
    "original":{"exposure":0.0,"look":None,"haze":0.0},
    "half_stop":{"exposure":0.5,"look":None,"haze":0.0},
    "one_stop":{"exposure":1.0,"look":None,"haze":0.0},
    "soft_contrast":{"exposure":0.5,"look":"AgX - Medium Low Contrast","haze":0.0},
    "rich_contrast":{"exposure":0.5,"look":"AgX - Medium High Contrast","haze":0.0},
    "subtle_haze":{"exposure":0.5,"look":None,"haze":0.0035},
}
DEFAULT="half_stop"
def apply_look(scene,name):
    import bpy
    cfg=LOOKS[name]
    scene.view_settings.exposure=cfg["exposure"]
    scene.view_settings.look=cfg["look"] or scene["e3_baseline_look"]
    scene["haze_density"]=cfg["haze"]
    volume=bpy.data.objects.get("E3 Optional haze")
    if volume:
        volume.hide_render=cfg["haze"]==0
        volume.hide_viewport=cfg["haze"]==0
    scene.update_tag()
    bpy.context.view_layer.update()
    scene.frame_set(scene.frame_current)
    bpy.context.view_layer.update()
# Shot policy: hold one consistent color treatment across a cut; use actual
# optical DOF, not a flat background blur. Never remove keys to hide fingering.
LILLY={"position":[4.8,5.4,6.65],"target":[0,12.1,6.14],
       "focus":[0,11.85,6.48],"lens_mm":85,"fstop":1.4}
PIANIST={"lens_mm":70,"fstop":2.0}
