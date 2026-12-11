"""Pass E2b — controlled intensity calibration of the approved E2 rig."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin,cos,pi
out=Path("calibration-e2b-output").resolve();out.mkdir(exist_ok=True)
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
from lighting_calibration import CUES,apply_cue
from lighting_cues import set_levels
baseline=json.loads(Path("baseline/report.json").read_text())
manifest=baseline["lights"]
lights={o.name:o for o in scene.objects if o.type=="LIGHT"}
assert set(lights)==set(manifest) and len(lights)==48
def driver_signature(fc):
    return (fc.data_path,fc.driver.expression,tuple((v.name,v.targets[0].data_path) for v in fc.driver.variables))
def rig_signature():
    return {n:([list(row) for row in o.matrix_world],o.data.type,list(o.data.color),getattr(o.data,"size",None),getattr(o.data,"size_y",None),getattr(o.data,"shadow_soft_size",None),getattr(o.data,"spot_size",None),getattr(o.data,"spot_blend",None),[driver_signature(fc) for fc in o.data.animation_data.drivers]) for n,o in lights.items()}
rig_before=rig_signature()
def settings():
    return (scene.render.engine,scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage,scene.cycles.samples,scene.cycles.use_denoising,scene.cycles.device,scene.cycles.max_bounces,scene.cycles.diffuse_bounces,scene.cycles.glossy_bounces,scene.cycles.transmission_bounces,scene.view_settings.view_transform,scene.view_settings.look,scene.view_settings.exposure,scene.view_settings.gamma)
rs=settings()
def independent(fc,base):
    d=fc.driver
    assert any(v.name=="master" and v.targets[0].data_path=='["dim_house"]' for v in d.variables)
    assert any(v.name=="trim" and v.targets[0].data_path=='["dim_tables"]' for v in d.variables)
    d.expression=f"{base:.9g}*trim"
    for v in list(d.variables):
        if v.name=="master":d.variables.remove(v)
table_names=[n for n,i in manifest.items() if i["circuit"]=="tables"]
assert len(table_names)==11
for n in table_names:
    fc=lights[n].data.animation_data.drivers[0]
    independent(fc,manifest[n]["full_power_w"])
shade=bpy.data.materials["Amber shade"]
fc=shade.node_tree.animation_data.drivers[0]
independent(fc,.85)
scene.id_properties_ui("dim_tables").update(description="Independent shared table practical brightness, 0 off, 1 full; unaffected by house or stage masters.")
def energy():
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    return {n:o.evaluated_get(dg).data.energy for n,o in lights.items()}
def verify(name):
    apply_cue(scene,name);actual=energy()
    for n,i in manifest.items():
        expected=i["full_power_w"]*scene["dim_"+i["circuit"]]
        if i["circuit"]!="tables":expected*=scene["dim_"+i["master"]]
        assert abs(actual[n]-expected)<.002,(name,n,actual[n],expected)
    return {"table_w":sum(actual[n] for n in table_names),"house_non_table_w":sum(v for n,v in actual.items() if manifest[n]["master"]=="house" and n not in table_names),"stage_w":sum(v for n,v in actual.items() if manifest[n]["master"]=="stage")}
checks={name:verify(name) for name in CUES}
assert checks["blackout"]=={"table_w":0,"house_non_table_w":0,"stage_w":0}
assert checks["stage_only"]["table_w"]==checks["stage_only"]["house_non_table_w"]==0
assert checks["house_only"]["stage_w"]==0
assert abs(checks["candidate_a"]["table_w"]-checks["candidate_b"]["table_w"])<.001
apply_cue(scene,"candidate_a")
set_levels(scene,house=0,stage=0);zero_masters=energy()
assert all(abs(zero_masters[n]-45)<.002 for n in table_names)
assert all(v==0 for n,v in zero_masters.items() if n not in table_names)
set_levels(scene,tables=0);assert all(v==0 for v in energy().values())
apply_cue(scene,"candidate_a")
assert before=={o.name:fingerprint(o) for o in scene.objects if protected(o)}
assert settings()==rs
after=rig_signature()
assert all(rig_before[n]==after[n] for n in lights if n not in table_names)
assert all(rig_before[n][:-1]==after[n][:-1] for n in table_names)
assert len([o for o in scene.objects if o.type=="MESH"])==baseline["mesh_count"]
scene["lighting_cue_api"]="lighting_calibration.py"
scene["lighting_default"]="candidate_a (provisional)"
report={"pass":"E2b","baseline_run":48877470286,"mesh_count":baseline["mesh_count"],"protected_count":len(before),"protected_unchanged":True,"render_settings_unchanged":True,"fixture_positions_unchanged":True,"independent_table_test":True,"table_fixture_count":len(table_names),"cues":CUES,"cue_checks":checks,"default_cue":"candidate_a","renders":{}}
scene.camera=bpy.data.objects["front"]
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-E2b.blend"))
(out/"report.json").write_text(json.dumps(report,indent=2))
def render(name,camera,cue):
    apply_cue(scene,cue);scene.camera=bpy.data.objects[camera];scene.render.filepath=str(out/(name+".png"))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    report["renders"][name]={"cue":cue,"camera":camera,"seconds":time.monotonic()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (out/"report.json").write_text(json.dumps(report,indent=2))
for name in ("front","reverse","bar_overview","stage_medium"):render(name,name,"candidate_a")
for cue in ("candidate_b","tables_low","tables_high"):render(cue,"front",cue)
# Neutral temporary bust for a matched stage key/fill check. Not part of saved set.
def ellipsoid(name,loc,scale,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc)
    o=bpy.context.object;o.name="Lighting test "+name;o.scale=scale
    o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
m=bpy.data.materials.new("Temporary neutral stand-in");m.use_nodes=True
p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(.32,.27,.23,1);p.inputs["Roughness"].default_value=.6
# Adult-height stylized head and shoulders, aimed at front; not a likeness.
temp=[ellipsoid("head",(0,12.1,6.25),(.32,.34,.43),m),ellipsoid("neck",(0,12.1,5.82),(.14,.14,.26),m),ellipsoid("torso",(0,12.1,5.25),(.57,.29,.65),m),ellipsoid("hips",(0,12.1,4.42),(.43,.27,.38),m)]
# Face aim in E2 is z=4.65; a 5.5-foot tall singer on a 1.54-foot stage
# has head center around z=6.6. Use test at plausible standing height.
# Add nose and lower body for shadow/shape cues.
temp.append(ellipsoid("nose",(0,11.78,6.23),(.085,.11,.10),m))
for x in (-.19,.19):temp.append(ellipsoid("leg",(x,12.1,2.99),(.18,.22,1.44),m))
render("standin_original","stage_medium","original")
render("standin_candidate","stage_medium","candidate_a")
for o in temp:bpy.data.objects.remove(o,do_unlink=True)
# Verify all lights off with actual image at the original preview settings.
render("blackout","front","blackout")
apply_cue(scene,"candidate_a")
assert before=={o.name:fingerprint(o) for o in scene.objects if protected(o)}
