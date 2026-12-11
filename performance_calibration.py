"""E2c-B candidate cues. Original E2c rig unchanged; all values provisional."""
from performance_cues import CUES as E2C, set_levels, PERFORMERS
BASE=dict(E2C["performance"])
BALANCED={**BASE,"stage":.85,"lilly_fill":.72,"lilly_rim":1.0,"pianist_fill":.80,"bassist_fill":.90,"drummer_fill":.80,"band_back":.90,"curtain":.90}
CUES={**E2C,"performance_original":BASE,"performance_default":BALANCED,
      "performance_bright":{**BALANCED,"stage":1.0},
      "lilly_closeup":{**BALANCED,"pianist_key":.36,"pianist_fill":.32,"bassist_key":.40,"bassist_fill":.36,"trumpeter_key":.36,"trumpeter_fill":.32,"drummer_key":.36,"drummer_fill":.32,"band_back":.65},
      "ensemble":{**BALANCED,"lilly_key":.88,"pianist_key":.85,"bassist_key":.90,"trumpeter_key":.85,"drummer_key":.85},
      "house_only":{**BALANCED,"house":.80,"stage":0.0},
      "stage_only":{**BALANCED,"house":0.0,"tables":0.0},
      "blackout":{**BALANCED,"house":0.0,"stage":0.0,"tables":0.0}}
def apply_cue(scene,name):
    set_levels(scene,**CUES[name])
