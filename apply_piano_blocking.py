"""Single approved piano staging correction on the calibrated E2c-B native scene."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin,cos,pi
out=Path("piano-blocking-output").resolve();out.mkdir(exist_ok=True)
scene=bpy.context.scene
def family(o):return o.name.split(".")[0]
def protected(o):return o.type in {"MESH","CAMERA"} 
def fingerprint(o):
    d=[o.type,[list(r) for r in o.matrix_world]]
    if o.type=="MESH":
        d += [[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type,m.show_render,[(k,getattr(m,k)) for k in ("width","segments","thickness","offset","keep_sharp") if hasattr(m,k)]) for m in o.modifiers]]
    if o.type=="CAMERA":d += [o.data.lens,o.data.sensor_width,o.data.sensor_height,o.data.shift_x,o.data.shift_y]
    if o.type=="LIGHT":d += [o.data.energy,list(o.data.color),o.data.type]
    return hashlib.sha256(json.dumps(d).encode()).hexdigest()
bpy.context.view_layer.update()
before={o.name:fingerprint(o) for o in scene.objects if protected(o)}
import sys
sys.path.insert(0,str(Path.cwd()))
from mathutils import Matrix
from stage_blocking import PIANO_PIVOT,PIANO_ROTATION_DEG,PERFORMERS,PIANO_LIGHTS,SHOT_POLICY
from performance_calibration import CUES,apply_cue,set_levels
baseline=json.loads(Path("baseline/report.json").read_text())
manifest=baseline["stage_lights"]
def driver_sig(fc):
    return (fc.data_path,fc.driver.expression,tuple((v.name,v.targets[0].data_path) for v in fc.driver.variables))
def light_sig(o):
    d=o.data
    return ([list(row) for row in o.matrix_world],d.type,list(d.color),getattr(d,"size",None),getattr(d,"size_y",None),getattr(d,"shadow_soft_size",None),getattr(d,"spot_size",None),getattr(d,"spot_blend",None),[driver_sig(fc) for fc in d.animation_data.drivers])
def settings():
    return (scene.render.engine,scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage,scene.cycles.samples,scene.cycles.use_denoising,scene.cycles.device,scene.cycles.max_bounces,scene.cycles.diffuse_bounces,scene.cycles.glossy_bounces,scene.cycles.transmission_bounces,scene.view_settings.view_transform,scene.view_settings.look,scene.view_settings.exposure,scene.view_settings.gamma)
rs=settings()
piano=[o for o in scene.objects if o.type=="MESH" and o.name.startswith("Instrument C Piano ")]
assert piano and sum(o.name.startswith("Instrument C Piano white key") for o in piano)==52
assert sum(o.name.startswith("Instrument C Piano black key") for o in piano)==36
assert any(o.name.startswith("Instrument C Piano bench leather cushion") for o in piano)
names={o.name for o in piano}
assert all(o.parent is None for o in piano)
def mesh_signature(o):
    return ([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],[m.name for m in o.data.materials])
data_before={o.name:mesh_signature(o) for o in piano}
lights={o.name:o for o in scene.objects if o.type=="LIGHT"}
assert len(lights)==58
rig_before={n:light_sig(o) for n,o in lights.items()}
moving={n for n,i in manifest.items() if i["circuit"] in PIANO_LIGHTS}
assert len(moving)==2
pivot=Vector((*PIANO_PIVOT,0))
transform=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(PIANO_ROTATION_DEG),4,"Z")@Matrix.Translation(-pivot)
for o in piano:o.matrix_world=transform@o.matrix_world
for n in moving:
    i=manifest[n];a=PIANO_LIGHTS[i["circuit"]];o=lights[n]
    o.location=a["position"];o.rotation_euler=(Vector(a["target"])-o.location).to_track_quat("-Z","Y").to_euler()
    i.update(a)
bpy.context.view_layer.update()
# Check raw mesh vertices against the existing stage envelope. No angle sweep.
verts=[o.matrix_world@v.co for o in piano for v in o.data.vertices]
margin=min(v.y-(10+2*(v.x/12)**2) for v in verts)
assert margin>=-.015,("stage front clearance",margin)
assert min(v.z for v in verts)>=1.53 and max(v.y for v in verts)<19.05 and max(abs(v.x) for v in verts)<12
assert all(mesh_signature(o)==data_before[o.name] for o in piano)
assert {n:v for n,v in before.items() if n not in names}=={o.name:fingerprint(o) for o in scene.objects if protected(o) and o.name not in names}
assert set(before)=={o.name for o in scene.objects if protected(o)}
assert all(light_sig(o)==rig_before[n] for n,o in lights.items() if n not in moving)
assert all(light_sig(lights[n])[1:]==rig_before[n][1:] for n in moving)
assert rs==settings()
def energy():
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    return {n:o.evaluated_get(dg).data.energy for n,o in lights.items()}
checks={}
for cue in ("performance_default","house_only","stage_only","blackout"):
    apply_cue(scene,cue);e=energy()
    for n,i in manifest.items():
        assert abs(e[n]-i["full_power_w"]*scene["dim_stage"]*scene["dim_"+i["circuit"]])<.002
    table=[v for n,v in e.items() if n.startswith("E2 Table practical")]
    assert len(table)==11 and all(abs(v-100*scene["dim_tables"])<.002 for v in table)
    if cue=="blackout":assert all(v==0 for v in e.values())
    if cue=="house_only":assert all(e[n]==0 for n in manifest)
    if cue=="stage_only":assert all(e[n]==0 for n in e if n not in manifest)
    checks[cue]={"stage_w":sum(e[n] for n in manifest),"table_w":sum(table)}
apply_cue(scene,"performance_default")
scene["stage_blocking_api"]="stage_blocking.py"
scene["pianist_head"]=PERFORMERS["pianist"]["head"]
scene["pianist_heading"]=PERFORMERS["pianist"]["heading"]
scene.camera=bpy.data.objects["front"]
report={"pass":"piano-blocking","baseline_run":48896624073,"rotation_deg":PIANO_ROTATION_DEG,"pivot":PIANO_PIVOT,"piano_meshes":len(piano),"mesh_count":baseline["mesh_count"],"total_lights":58,"moved_lights":sorted(moving),"stage_front_clearance":margin,"stage_bounds":{"x":[min(v.x for v in verts),max(v.x for v in verts)],"y":[min(v.y for v in verts),max(v.y for v in verts)],"z":[min(v.z for v in verts),max(v.z for v in verts)]},"unrelated_objects_unchanged":True,"piano_mesh_data_unchanged":True,"unrelated_lights_unchanged":True,"render_settings_unchanged":True,"stage_lights":manifest,"performers":PERFORMERS,"shot_policy":SHOT_POLICY,"cue_checks":checks,"renders":{}}
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-blocking.blend"))
(out/"report.json").write_text(json.dumps(report,indent=2))
# One ordinary stage-medium preview for the chosen orientation, no experiment.
scene.camera=bpy.data.objects["stage_medium"];scene.render.filepath=str(out/"stage_medium.png")
t=time.monotonic();bpy.ops.render.render(write_still=True)
report["renders"]["stage_medium"]={"seconds":time.monotonic()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
(out/"report.json").write_text(json.dumps(report,indent=2))
