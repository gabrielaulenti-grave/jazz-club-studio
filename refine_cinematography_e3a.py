"""E3a: exposure/contrast, optional haze and optical focus on approved staging."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin,cos,pi
out=Path("cinema-e3a-output").resolve();out.mkdir(exist_ok=True)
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
from stage_blocking import PERFORMERS,SHOT_POLICY
from performance_calibration import apply_cue,CUES
from cinema_cues import LOOKS,DEFAULT,apply_look,LILLY,PIANIST
from bpy_extras.object_utils import world_to_camera_view
baseline=json.loads(Path("baseline/report.json").read_text())
assert baseline["rotation_deg"]==155 and baseline["total_lights"]==58
assert scene.view_settings.view_transform=="AgX"
assert scene.view_settings.exposure==0
scene["e3_baseline_look"]=scene.view_settings.look
def driver_sig(fc):
    return (fc.data_path,fc.driver.expression,tuple((v.name,v.targets[0].data_path) for v in fc.driver.variables))
def light_sig(o):
    d=o.data
    return ([list(row) for row in o.matrix_world],d.type,list(d.color),getattr(d,"size",None),getattr(d,"size_y",None),getattr(d,"shadow_soft_size",None),getattr(d,"spot_size",None),getattr(d,"spot_blend",None),[driver_sig(fc) for fc in d.animation_data.drivers])
lights={o.name:o for o in scene.objects if o.type=="LIGHT"}
assert len(lights)==58
apply_cue(scene,"performance_default")
bpy.context.view_layer.update()
rig_before={n:light_sig(o) for n,o in lights.items()}
dim_before={k:scene[k] for k in scene.keys() if k.startswith("dim_")}
assert abs(dim_before["dim_tables"]-.45)<1e-6
def energy():
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    return {n:o.evaluated_get(dg).data.energy for n,o in lights.items()}
energy_before=energy()
def fixed_render_settings():
    return (scene.render.engine,scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage,scene.cycles.samples,scene.cycles.use_denoising,scene.cycles.device,scene.cycles.max_bounces,scene.cycles.diffuse_bounces,scene.cycles.glossy_bounces,scene.cycles.transmission_bounces,scene.view_settings.view_transform,scene.view_settings.gamma)
rs=fixed_render_settings()
def mat_signature(m):
    def val(s):
        v=s.default_value
        return list(v) if hasattr(v,"__len__") and not isinstance(v,str) else v
    if not m.use_nodes:return [list(m.diffuse_color)]
    t=m.node_tree
    return [list(m.diffuse_color),[(n.name,n.bl_idname,[(s.identifier,val(s)) for s in n.inputs if hasattr(s,"default_value")],[(e.position,list(e.color)) for e in n.color_ramp.elements] if n.type=="VALTORGB" else []) for n in t.nodes],sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in t.links),[driver_sig(fc) for fc in t.animation_data.drivers] if t.animation_data else []]
materials={m.name:m for o in scene.objects if o.type=="MESH" for m in o.data.materials if m}
material_before={n:mat_signature(m) for n,m in materials.items()}
world=scene.world
world_driver_before=[driver_sig(fc) for fc in world.node_tree.animation_data.drivers]
# Optional volume ONLY, no surface shader. A bounded volume stays inside the room
# and is disabled completely when density is zero. Separate from set geometry.
scene["haze_density"]=0.0
scene.id_properties_ui("haze_density").update(min=0.,max=.025,soft_min=0.,soft_max=.008,description="E3 atmospheric scattering per scene unit; 0 = clear air")
atmo=bpy.data.collections.new("E3 Optional atmosphere");scene.collection.children.link(atmo)
bpy.ops.mesh.primitive_cube_add(size=2,location=(0,0,6.0))
haze=bpy.context.object;haze.name="E3 Optional haze";haze.scale=(17.8,19.8,5.8)
for c in list(haze.users_collection):c.objects.unlink(haze)
atmo.objects.link(haze);haze.display_type="WIRE";haze.hide_select=True
m=bpy.data.materials.new("E3 Atmospheric scatter");m.use_nodes=True
nodes=m.node_tree.nodes;nodes.clear()
scatter=nodes.new("ShaderNodeVolumeScatter");scatter.inputs["Color"].default_value=(.94,.94,.94,1);scatter.inputs["Anisotropy"].default_value=.25
output=nodes.new("ShaderNodeOutputMaterial");m.node_tree.links.new(scatter.outputs[0],output.inputs["Volume"])
fc=scatter.inputs["Density"].driver_add("default_value");d=fc.driver;d.type="SCRIPTED";d.expression="density"
v=d.variables.new();v.name="density";v.type="SINGLE_PROP";v.targets[0].id_type="SCENE";v.targets[0].id=scene;v.targets[0].data_path='["haze_density"]'
haze.data.materials.append(m)
# Keep seven canonical cameras unmodified; add two named optional shot cameras.
cams=bpy.data.collections.new("E3 Shot cameras");scene.collection.children.link(cams)
def camera(name,loc,target,focus,lens,fstop):
    d=bpy.data.cameras.new(name);d.lens=lens;d.sensor_fit="HORIZONTAL";d.sensor_width=36
    o=bpy.data.objects.new(name,d);cams.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    d.dof.use_dof=True
    forward=(Vector(target)-Vector(loc)).normalized()
    d.dof.focus_distance=(Vector(focus)-Vector(loc)).dot(forward)
    assert d.dof.focus_distance>0
    d.dof.aperture_fstop=fstop;d.dof.aperture_blades=9
    return o
lilly=camera("E3 Lilly closeup",LILLY["position"],LILLY["target"],LILLY["focus"],LILLY["lens_mm"],LILLY["fstop"])
# Select a clear audience-side three-quarter sightline to the corrected pianist
# anchor. This is camera placement only, not a rotation or lighting experiment.
p=PERFORMERS["pianist"];head=Vector(p["head"]);a=math.radians(p["heading"])
forward=Vector((sin(a),-cos(a),0));right=Vector((cos(a),sin(a),0))
face=head+forward*.25+Vector((0,0,.05))
haze.hide_render=True;haze.hide_viewport=True
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
candidates=[]
for side in (1,-1):
    for ahead,lateral,height in ((2.4,4.6,.85),(1.5,5.2,1.1),(3.8,3.6,1.4)):
        loc=head+forward*ahead+right*(side*lateral)+Vector((0,0,height))
        ray=face-loc
        hit,_,_,_,obj,_=scene.ray_cast(dg,loc,ray.normalized(),distance=ray.length-.04)
        candidates.append({"position":list(loc),"clear_face_ray":not hit,"obstruction":obj.name if hit and obj else None})
choice=next((v for v in candidates if v["clear_face_ray"]),candidates[0])
piano=camera("E3 Pianist cutaway",choice["position"],head+Vector((0,0,-.19)),face,PIANIST["lens_mm"],PIANIST["fstop"])
bpy.context.view_layer.update()
# Projection count is conservative (does not imply actual unobscured key visibility).
key_centers=[]
for o in scene.objects:
    if o.type=="MESH" and o.name.startswith(("Instrument C Piano white key","Instrument C Piano black key")):
        center=sum((o.matrix_world@Vector(c) for c in o.bound_box),Vector())/8
        uv=world_to_camera_view(scene,piano,center)
        if uv.z>0 and 0<=uv.x<=1 and 0<=uv.y<=1:key_centers.append(o.name)
report={"pass":"E3a","baseline_run":48898934196,"baseline_artifact":16582720144,"baseline_look":scene["e3_baseline_look"],"looks":LOOKS,"default_look":DEFAULT,"cue":"performance_default","dim_levels":dim_before,"total_lights":len(lights),"mesh_count":baseline["mesh_count"],"performers":PERFORMERS,"shot_policy":SHOT_POLICY,"pianist_camera_candidates":candidates,"pianist_camera_choice":choice,"pianist_projected_key_centers":len(key_centers),"shot_cameras":{},"renders":{}}
for o in (lilly,piano):
    report["shot_cameras"][o.name]={"matrix_world":[list(row) for row in o.matrix_world],"lens_mm":o.data.lens,"fstop":o.data.dof.aperture_fstop,"focus_distance_scene_units":o.data.dof.focus_distance}
def look(name):
    apply_look(scene,name)
    active=LOOKS[name]["haze"]>0
    haze.hide_render=not active;haze.hide_viewport=not active
    bpy.context.view_layer.update()
def render(name,cam,grade,dof=None):
    look(grade);scene.camera=cam
    if dof is not None:cam.data.dof.use_dof=dof
    scene.render.filepath=str(out/(name+".png"))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    report["renders"][name]={"camera":cam.name,"look":grade,"dof":cam.data.dof.use_dof,"seconds":time.monotonic()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (out/"report.json").write_text(json.dumps(report,indent=2))
stage=bpy.data.objects["stage_medium"];front=bpy.data.objects["front"]
# Reuse exact approved stage-medium baseline PNG; render only new look variants.
for name in ("half_stop","one_stop","soft_contrast","rich_contrast","subtle_haze"):
    render("stage_"+name,stage,name)
render("front_half_stop",front,"half_stop")
render("front_subtle_haze",front,"subtle_haze")
# Temporary lighting proxies: not likenesses or final characters. Seated anchors
# use actual piano bench/throne; standing band positions remain provisional.
temp=[];temp_materials=[]
def mat(name,color,rough=.55):
    m=bpy.data.materials.new("E3 TEST "+name);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1);p.inputs["Roughness"].default_value=rough
    temp_materials.append(m);return m
cloth=mat("black fabric",(.018,.016,.021),.72)
shirt=mat("white shirt",(.72,.68,.60),.75)
def ellipsoid(name,loc,scale,m,heading):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc)
    o=bpy.context.object;o.name="E3 TEST "+name;o.scale=scale;o.rotation_euler.z=math.radians(heading);o.data.materials.append(m)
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

render("lilly_deep_focus",lilly,"half_stop",False)
render("lilly_shallow_focus",lilly,"half_stop",True)
render("pianist_cutaway",piano,"half_stop",True)
# Stand-ins are never saved in the native stage file.
scene.camera=front
for o in temp:
    data=o.data;bpy.data.objects.remove(o,do_unlink=True)
    if data.users==0:bpy.data.meshes.remove(data)
for m in temp_materials:
    if m.users==0:bpy.data.materials.remove(m)
look(DEFAULT)
lilly.data.dof.use_dof=True;piano.data.dof.use_dof=True
bpy.context.view_layer.update()
extra={haze.name,lilly.name,piano.name}
assert before=={o.name:fingerprint(o) for o in scene.objects if protected(o) and o.name not in extra}
assert {o.name for o in scene.objects if protected(o)}==set(before)|extra
assert all(mat_signature(m)==material_before[n] for n,m in materials.items())
assert world==scene.world and world_driver_before==[driver_sig(fc) for fc in world.node_tree.animation_data.drivers]
assert rig_before=={n:light_sig(o) for n,o in lights.items()}
assert energy_before==energy()
assert dim_before=={k:scene[k] for k in scene.keys() if k.startswith("dim_")}
assert fixed_render_settings()==rs
assert not any(o.name.startswith("E3 TEST ") for o in scene.objects)
assert scene["haze_density"]==0 and haze.hide_render
scene["cinema_look_api"]="cinema_cues.py";scene["cinema_default"]="half_stop (provisional)"
report.update({"original_geometry_and_cameras_unchanged":True,"original_materials_unchanged":True,"lighting_unchanged":True,"render_quality_unchanged":True,"temporary_proxies_removed":True,"added_shot_camera_count":2,"optional_volume_count":1})
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-E3a.blend"))
(out/"report.json").write_text(json.dumps(report,indent=2))
