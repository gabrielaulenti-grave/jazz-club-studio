"""E2c-B: calibrate existing performer rig without moving lights or permanent objects."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin,cos,pi
out=Path("performance-e2cb-output").resolve();out.mkdir(exist_ok=True)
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
from performance_calibration import CUES,apply_cue,set_levels,PERFORMERS,BASE,BALANCED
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
lights={o.name:o for o in scene.objects if o.type=="LIGHT"}
assert len(lights)==58 and len(manifest)==15
rig_before={n:light_sig(o) for n,o in lights.items()}
def energy():
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    return {n:o.evaluated_get(dg).data.energy for n,o in lights.items()}
def check(name):
    apply_cue(scene,name);e=energy()
    for n,i in manifest.items():
        expected=i["full_power_w"]*scene["dim_stage"]*scene["dim_"+i["circuit"]]
        assert abs(e[n]-expected)<.002,(n,e[n],expected)
    table=[v for n,v in e.items() if n.startswith("E2 Table practical")]
    assert len(table)==11 and all(abs(v-100*scene["dim_tables"])<.002 for v in table)
    if name=="blackout":assert all(v==0 for v in e.values())
    if name=="house_only":assert all(e[n]==0 for n in manifest)
    if name=="stage_only":assert all(e[n]==0 for n in lights if n not in manifest)
    return {"stage_w":sum(e[n] for n in manifest),"table_w":sum(table),"house_w":sum(e[n] for n in lights if n not in manifest and not n.startswith("E2 Table practical"))}
checks={name:check(name) for name in CUES}
apply_cue(scene,"performance_default")
set_levels(scene,house=0,stage=0)
e=energy()
assert all(abs(v-45)<.002 if n.startswith("E2 Table practical") else v==0 for n,v in e.items())
apply_cue(scene,"performance_default")
assert rig_before=={n:light_sig(o) for n,o in lights.items()}
assert before=={o.name:fingerprint(o) for o in scene.objects if protected(o)}
assert rs==settings()
report={"pass":"E2c-B","baseline_run":48884292360,"cues":CUES,"cue_checks":checks,"default_cue":"performance_default","stage_lights":manifest,"total_lights":len(lights),"mesh_count":baseline["mesh_count"],"protected_count":len(before),"independent_table_test":True,"rig_unchanged":True,"renders":{}}
def render(name,camera):
    scene.camera=bpy.data.objects[camera];scene.render.filepath=str(out/(name+".png"))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    report["renders"][name]={"camera":camera,"seconds":time.monotonic()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (out/"report.json").write_text(json.dumps(report,indent=2))
# Temporary lighting proxies: not likenesses or final characters. Seated anchors
# use actual piano bench/throne; standing band positions remain provisional.
temp=[];temp_materials=[]
def mat(name,color,rough=.55):
    m=bpy.data.materials.new("E2c TEST "+name);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1);p.inputs["Roughness"].default_value=rough
    temp_materials.append(m);return m
cloth=mat("black fabric",(.018,.016,.021),.72)
shirt=mat("white shirt",(.72,.68,.60),.75)
def ellipsoid(name,loc,scale,m,heading):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc)
    o=bpy.context.object;o.name="E2c TEST "+name;o.scale=scale;o.rotation_euler.z=math.radians(heading);o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    temp.append(o);return o
for name,info in PERFORMERS.items():
    x,y,z=info["head"];angle=info["heading"];a=math.radians(angle)
    def pos(dx,dy,dz):return (x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a),z+dz)
    skin=mat(name+" skin",info["skin"]);hair=mat(name+" hair",info["hair"],.43)
    female=name in ("lilly","pianist");width=.44 if female else .57
    ellipsoid(name+" head",pos(0,0,0),(.30,.26,.39),skin,angle)
    ellipsoid(name+" hair",pos(0,.055,.17),(.315,.285,.265),hair,angle)
    ellipsoid(name+" nose",pos(0,-.24,-.025),(.063,.093,.083),skin,angle)
    ellipsoid(name+" neck",pos(0,0,-.42),(.13,.13,.20),skin,angle)
    ellipsoid(name+" torso",pos(0,0,-.98),(width,.25,.54),cloth,angle)
    if name in ("bassist","trumpeter","drummer"):
        ellipsoid(name+" shirtfront",pos(0,-.22,-.91),(.17,.04,.37),shirt,angle)
    ellipsoid(name+" pelvis",pos(0,0,-1.60),(.40,.24,.29),cloth,angle)
    for side in (-1,1):
        ellipsoid(name+" upper arm",pos(side*(width+.09),0,-.99),(.12,.13,.40),cloth,angle)
        ellipsoid(name+" hand",pos(side*(width+.10),-.10,-1.48),(.09,.11,.17),skin,angle)
        if info["seated"]:
            ellipsoid(name+" thigh",pos(side*.17,-.33,-1.76),(.17,.41,.16),cloth,angle)
            ellipsoid(name+" shin",pos(side*.17,-.66,-2.35),(.14,.15,.61),cloth,angle)
        else:
            # Standing legs end at the stage deck rather than extending below it.
            top=z-1.72;bottom=1.60;mid=(top+bottom)/2
            ellipsoid(name+" leg",pos(side*.17,0,mid-z),(.16,.17,(top-bottom)/2),cloth,angle)
# Test-only cameras, held identical across baseline and new lighting.
def camera(name,loc,target,lens):
    d=bpy.data.cameras.new("E2c TEST "+name);d.lens=lens
    o=bpy.data.objects.new("E2c TEST "+name,d);scene.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler();temp.append(o);return o.name
ensemble=camera("ensemble",(0,3.4,6.3),(0,14.4,4.6),18)
close={}
for n,i in PERFORMERS.items():
    x,y,z=i["head"];a=math.radians(i["heading"])
    # Front three-quarter test view; pianist is viewed from aisle side.
    if n=="pianist":loc=(x+3.6,y+1.1,z+.2)
    else:loc=(x+1.15,y-4.1,z+.2)
    close[n]=camera(n,loc,(x,y,z-.4),45)

apply_cue(scene,"performance_original")
render("pianist_before",close["pianist"])
apply_cue(scene,"performance_default")
render("ensemble_after",ensemble)
render("lilly_after",close["lilly"])
render("pianist_after",close["pianist"])
render("bassist_after",close["bassist"])
# Test close-up cue on the same ensemble camera, without changing the rig.
apply_cue(scene,"lilly_closeup");render("solo_cue",ensemble)
scene.camera=bpy.data.objects["front"]
for o in temp:bpy.data.objects.remove(o,do_unlink=True)
for m in temp_materials:
    if m.users==0:bpy.data.materials.remove(m)
bpy.context.view_layer.update()
assert before=={o.name:fingerprint(o) for o in scene.objects if protected(o)}
assert not any(o.name.startswith("E2c TEST ") for o in scene.objects)
assert rs==settings()
assert rig_before=={n:light_sig(o) for n,o in lights.items()}
apply_cue(scene,"performance_default")
scene["lighting_cue_api"]="performance_calibration.py";scene["lighting_default"]="performance_default (provisional)"
report.update({"protected_unchanged":True,"render_settings_unchanged":True,"temporary_proxies_removed":True})
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-E2cb.blend"))
for n in ("front","bar_overview"):render(n,n)
apply_cue(scene,"blackout");render("blackout","front");apply_cue(scene,"performance_default")
