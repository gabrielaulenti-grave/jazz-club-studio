"""E2c lighting controls; values are fractions of configured light output."""
from lighting_calibration import CUES as E2B
STAGE_TRIMS={"lilly_key":1.0,"lilly_fill":.65,"lilly_rim":.85,
             "pianist_key":.72,"pianist_fill":.65,
             "trumpeter_key":.72,"trumpeter_fill":.65,
             "bassist_key":.80,"bassist_fill":.75,
             "drummer_key":.72,"drummer_fill":.65,
             "band_back":.70,"curtain":.55}
LEGACY=("key","band","rim")
# World coordinates in feet, head centers, heading (0 faces audience/-Y).
# Seated musicians use the existing bench/throne; bass/trumpet are provisional blocking.
PERFORMERS={
    "lilly":{"head":[0,12.1,6.42],"heading":0,"seated":False,"skin":[.66,.46,.36],"hair":[.72,.65,.48]},
    "pianist":{"head":[-7.5,11.65,5.45],"heading":180,"seated":True,"skin":[.53,.32,.22],"hair":[.13,.035,.015]},
    "trumpeter":{"head":[-3.15,15.25,6.65],"heading":12,"seated":False,"skin":[.40,.23,.15],"hair":[.035,.02,.012]},
    "bassist":{"head":[3.35,15.35,7.05],"heading":-12,"seated":False,"skin":[.15,.065,.034],"hair":[.018,.012,.009]},
    "drummer":{"head":[8.5,17,5.60],"heading":0,"seated":True,"skin":[.46,.27,.17],"hair":[.045,.025,.015]},
}
CUES={name:{**{k:v for k,v in cue.items() if k not in LEGACY},**STAGE_TRIMS}
      for name,cue in E2B.items()}
CUES["performance"] = dict(CUES["candidate_b"])
def set_levels(scene,**levels):
    import bpy
    for k,v in levels.items():
        if k not in CUES["performance"] or "dim_"+k not in scene:raise ValueError("Unknown dimmer: "+k)
        if not 0<=float(v)<=1:raise ValueError("Dimmer outside 0..1")
    for k,v in levels.items():scene["dim_"+k]=float(v)
    scene.update_tag();bpy.context.view_layer.update();scene.frame_set(scene.frame_current);bpy.context.view_layer.update()
def apply_cue(scene,name):
    set_levels(scene,**CUES[name])
