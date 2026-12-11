"""E2c — performer lighting on the calibrated venue scene."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin,cos,pi
out=Path("performance-e2c-output").resolve();out.mkdir(exist_ok=True)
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
from performance_cues import PERFORMERS,STAGE_TRIMS,CUES,apply_cue,set_levels,LEGACY
from lighting_calibration import apply_cue as old_cue
baseline=json.loads(Path("baseline/report.json").read_text())
def driver_sig(fc):
    return (fc.data_path,fc.driver.expression,tuple((v.name,v.targets[0].data_path) for v in fc.driver.variables))
def light_sig(o):
    d=o.data
    return ([list(row) for row in o.matrix_world],d.type,list(d.color),getattr(d,"size",None),getattr(d,"size_y",None),getattr(d,"shadow_soft_size",None),getattr(d,"spot_size",None),getattr(d,"spot_blend",None),[driver_sig(fc) for fc in d.animation_data.drivers])
def settings():
    return (scene.render.engine,scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage,scene.cycles.samples,scene.cycles.use_denoising,scene.cycles.device,scene.cycles.max_bounces,scene.cycles.diffuse_bounces,scene.cycles.glossy_bounces,scene.cycles.transmission_bounces,scene.view_settings.view_transform,scene.view_settings.look,scene.view_settings.exposure,scene.view_settings.gamma)
rs=settings()
old_stage=[o for o in scene.objects if o.type=="LIGHT" and any(v.targets[0].data_path=='["dim_stage"]' for fc in o.data.animation_data.drivers for v in fc.driver.variables)]
assert len(old_stage)==5
house={o.name:o for o in scene.objects if o.type=="LIGHT" and o not in old_stage}
assert len(house)==43
house_before={n:light_sig(o) for n,o in house.items()}
def emission_sig():
    trees=[scene.world.node_tree]+[bpy.data.materials[n].node_tree for n in ("Amber shade","Ceiling diffuser","E2 Sconce shade")]
    return [[driver_sig(fc) for fc in t.animation_data.drivers] for t in trees]
emission_before=emission_sig()
report={"pass":"E2c","baseline_run":48880760121,"performers":PERFORMERS,"cues":CUES,"default_cue":"performance","renders":{}}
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
    if n=="pianist":loc=(x+3.6,y-1.8,z+.2)
    else:loc=(x+1.15,y-4.1,z+.2)
    close[n]=camera(n,loc,(x,y,z-.4),45)
old_cue(scene,"candidate_b")
render("ensemble_before",ensemble)
render("lilly_before",close["lilly"])
# Replace only the original five stage sources. Keep all house drivers intact.
for o in old_stage:bpy.data.objects.remove(o,do_unlink=True)
for k in LEGACY:
    if "dim_"+k in scene:del scene["dim_"+k]
for k,v in STAGE_TRIMS.items():
    prop="dim_"+k;scene[prop]=v
    scene.id_properties_ui(prop).update(min=0.,max=1.,soft_min=0.,soft_max=1.,description="Stage master x "+k+" trim")
rig=bpy.data.collections.new("E2c Performance lighting");scene.collection.children.link(rig)
manifest={}
def spot(name,circuit,pos,target,power,color,angle,blend=.75,size=.24):
    d=bpy.data.lights.new("E2c "+name,"SPOT");d.energy=power;d.color=color;d.spot_size=math.radians(angle);d.spot_blend=blend;d.shadow_soft_size=size
    o=bpy.data.objects.new(d.name,d);rig.objects.link(o);o.location=pos
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    fc=d.driver_add("energy");dr=fc.driver;dr.type="SCRIPTED"
    for label,key in (("master","stage"),("trim",circuit)):
        v=dr.variables.new();v.name=label;v.type="SINGLE_PROP";v.targets[0].id_type="SCENE";v.targets[0].id=scene;v.targets[0].data_path='["dim_'+key+'"]'
    dr.expression=f"{power:.9g}*master*trim"
    manifest[o.name]={"circuit":circuit,"full_power_w":power,"position":pos,"target":target,"angle_degrees":angle,"color":color}
# Face-height aim, soft sources, warmer key and less warm fill.
x,y,z=PERFORMERS["lilly"]["head"]
spot("Lilly key","lilly_key",(-3.7,7.4,10.6),(x,y,z-.12),1800,(1,.83,.68),36,.72,.35)
spot("Lilly fill","lilly_fill",(4.0,8.3,9.7),(x,y,z-.12),850,(1,.94,.87),40,.82,.45)
spot("Lilly rim","lilly_rim",(1.2,16.7,10.9),(x,y,z-.18),1100,(1,.78,.47),32,.72,.25)
for n in ("pianist","trumpeter","bassist","drummer"):
    x,y,z=PERFORMERS[n]["head"]
    # Piano player's face points toward +Y; side key and fill avoid rear-only lighting.
    if n=="pianist":
        key=(x+3.8,y+2.0,10.2);fill=(x-3.0,y+.7,9.6)
    else:
        key=(x-2.7,y-3.6,10.5);fill=(x+2.9,y-2.7,9.8)
    power=1050 if n=="bassist" else 900
    spot(n.title()+" key",n+"_key",key,(x,y,z-.20),power,(1,.80,.62),40,.80,.32)
    spot(n.title()+" fill",n+"_fill",fill,(x,y,z-.15),460,(1,.93,.85),43,.85,.40)
for side in (-1,1):
    spot("Band back "+str(side),"band_back",(side*6.0,18.0,10.8),(side*5.3,14.5,5.0),750,(1,.70,.40),58,.85,.28)
    spot("Curtain accent "+str(side),"curtain",(side*8.0,16.5,10.8),(side*7.8,19.4,7.3),360,(1,.57,.26),55,.85,.22)
assert len(manifest)==15
def energy():
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    return {o.name:o.evaluated_get(dg).data.energy for o in scene.objects if o.type=="LIGHT"}
def verify(name):
    apply_cue(scene,name);e=energy()
    for n,i in manifest.items():
        want=i["full_power_w"]*scene["dim_stage"]*scene["dim_"+i["circuit"]]
        assert abs(e[n]-want)<.002,(name,n,e[n],want)
    table=[v for n,v in e.items() if n.startswith("E2 Table practical")]
    assert len(table)==11 and all(abs(v-100*scene["dim_tables"])<.002 for v in table)
    if name=="blackout":assert all(v==0 for v in e.values())
    if name=="house_only":assert all(e[n]==0 for n in manifest)
    if name=="stage_only":assert all(e[n]==0 for n in house)
    return {"stage_w":sum(e[n] for n in manifest),"table_w":sum(table),"house_w":sum(e[n] for n in house if not n.startswith("E2 Table practical"))}
checks={n:verify(n) for n in CUES}
apply_cue(scene,"performance");base_energy=energy()
# Perturb each individual channel and check all other light outputs stay fixed.
for circuit in STAGE_TRIMS:
    set_levels(scene,**{circuit:0.0});e=energy()
    assert all(e[n]==0 for n,i in manifest.items() if i["circuit"]==circuit)
    assert all(abs(e[n]-base_energy[n])<.002 for n in e if n not in manifest or manifest[n]["circuit"]!=circuit)
    set_levels(scene,**{circuit:STAGE_TRIMS[circuit]})
set_levels(scene,house=0,stage=0)
e=energy();assert all(abs(e[n]-45)<.002 for n in house if n.startswith("E2 Table practical"))
assert all(v==0 for n,v in e.items() if not n.startswith("E2 Table practical"))
apply_cue(scene,"performance")
bpy.context.view_layer.update()
assert house_before=={n:light_sig(o) for n,o in house.items()}
assert emission_before==emission_sig()
assert rs==settings()
report.update({"stage_lights":manifest,"stage_light_count":len(manifest),"house_and_table_light_count":len(house),"total_lights":len(manifest)+len(house),"cue_checks":checks,"individual_trim_tests":len(STAGE_TRIMS),"house_drivers_unchanged":True,"emission_drivers_unchanged":True,"independent_table_test":True})
render("ensemble_after",ensemble)
for name,cam in close.items():render(name+"_after",cam)
# Remove temporary geometry/cameras before any production output. Canonical
# camera transforms and mesh material slots must be identical to E2b.
scene.camera=bpy.data.objects["front"]
for o in temp:bpy.data.objects.remove(o,do_unlink=True)
for m in temp_materials:
    if m.users==0:bpy.data.materials.remove(m)
bpy.context.view_layer.update()
assert before=={o.name:fingerprint(o) for o in scene.objects if protected(o)}
assert not any(o.name.startswith("E2c TEST ") for o in scene.objects)
assert rs==settings()
assert len([o for o in scene.objects if o.type=="MESH"])==baseline["mesh_count"]
scene["lighting_cue_api"]="performance_cues.py";scene["lighting_default"]="performance (provisional)"
report.update({"mesh_count":baseline["mesh_count"],"protected_count":len(before),"protected_unchanged":True,"render_settings_unchanged":True,"temporary_proxies_removed":True})
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-E2c.blend"))
(out/"report.json").write_text(json.dumps(report,indent=2))
for n in ("front","reverse","stage_medium"):render(n,n)
apply_cue(scene,"blackout");render("blackout","front");apply_cue(scene,"performance")
