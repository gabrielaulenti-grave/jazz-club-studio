"""Approved staging correction for the calibrated E2c-B native scene.
Coordinates follow the existing feet-like scene units. Keep historical anchors
in performance_cues.py unchanged for reproducibility of earlier passes.
"""
import math
from performance_calibration import PERFORMERS as ORIGINAL
PIANO_ROTATION_DEG=155.0
PIANO_PIVOT=(-7.5,14.9)  # Leave clearance behind the rotated bench.
def rotate_xy(x,y):
    a=math.radians(PIANO_ROTATION_DEG);px,py=PIANO_PIVOT
    return (px+(x-px)*math.cos(a)-(y-py)*math.sin(a),
            py+(x-px)*math.sin(a)+(y-py)*math.cos(a))
PERFORMERS={k:{**v,"head":list(v["head"])} for k,v in ORIGINAL.items()}
p=PERFORMERS["pianist"]
x,y,z=p["head"];p["head"]=[*rotate_xy(x,y),z]
p["heading"]=(p["heading"]+PIANO_ROTATION_DEG)%360
# The pianist faces front-left; audience-center side offers a three-quarter view.
x,y,z=p["head"]
PIANO_LIGHTS={
    "pianist_key":{"position":[x-2.8,y-3.6,10.2],"target":[x,y,z-.20]},
    "pianist_fill":{"position":[x+3.0,y-2.7,9.6],"target":[x,y,z-.15]},
}
SHOT_POLICY={
    "wide":"Keep keyboard behind piano body; avoid elevated or rear angles that expose hands.",
    "pianist":"Favor face and shoulders from audience side; exclude keyboard and fingers.",
    "lilly_closeup":"Use tight composition, eye-plane focus and shallow depth of field; background musicians' fingers must be outside the sharp focus region. Focal length, aperture and distance determined per shot.",
    "music_continuity":"Retain all instrument geometry. Do not rely on generated exact notes, fingering or stick strikes."
}
