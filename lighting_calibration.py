"""E2b cue API. All values are fractions of configured full output.
Table practicals are independent of both masters; explicit blackout cues turn them off.
Use this module with E2b and later native files, not the original E2 cue API.
"""
from lighting_cues import set_levels
BASE={"house":.32,"stage":.80,"ceiling":.50,"tables":.32,"sconces":.85,"bar":.90,"ambient":.25,"key":1.0,"band":.72,"rim":.65}
A={**BASE,"house":.50,"ceiling":.65,"tables":.45,"sconces":1.0,"bar":1.0,"ambient":.40,"band":.85}
CUES={
    "original":BASE,
    "candidate_a":A,
    "candidate_b":{**A,"house":.55},
    "tables_low":{**A,"tables":.30},
    "tables_high":{**A,"tables":.60},
    "doors_open":{**A,"house":.80,"stage":.15},
    "intermission":{**A,"house":.65,"stage":.10},
    "closing":{**A,"house":.90,"stage":0},
    "house_only":{**A,"house":.80,"stage":0},
    "stage_only":{**A,"house":0,"tables":0,"stage":.80},
    "blackout":{**A,"house":0,"tables":0,"stage":0},
}
def apply_cue(scene,name):
    set_levels(scene,**CUES[name])
