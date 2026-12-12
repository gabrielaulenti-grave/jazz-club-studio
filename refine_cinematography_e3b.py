"""E3b: efficient EXR pipeline, selected grade, restrained haze and shot refinements."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin,cos,pi
out=Path("cinema-e3b-output").resolve();out.mkdir(exist_ok=True)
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
from performance_calibration import apply_cue
from exr_pipeline import save_master,export_png,grade_master,color_config
from bpy_extras.object_utils import world_to_camera_view
import os
baseline=json.loads(Path("baseline/report.json").read_text())
assert baseline["pass"]=="E3a" and baseline["total_lights"]==58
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
def energy():
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    return {n:o.evaluated_get(dg).data.energy for n,o in lights.items()}
energy_before=energy()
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

haze=bpy.data.objects["E3 Optional haze"]
lilly=bpy.data.objects["E3 Lilly closeup"]
piano=bpy.data.objects["E3 Pianist cutaway"]
stage=bpy.data.objects["stage_medium"]
front=bpy.data.objects["front"]
look=scene["e3_baseline_look"]
density=.00125
def set_haze(value):
    scene["haze_density"]=value
    haze.hide_render=value==0;haze.hide_viewport=value==0
    scene.update_tag();bpy.context.view_layer.update()
    scene.frame_set(scene.frame_current);bpy.context.view_layer.update()
def set_camera(o,pos,target,focus,lens,fstop):
    o.location=pos;forward=(Vector(target)-o.location).normalized()
    o.rotation_euler=forward.to_track_quat("-Z","Y").to_euler()
    o.data.lens=lens;o.data.dof.use_dof=True
    o.data.dof.focus_distance=(Vector(focus)-o.location).dot(forward)
    assert o.data.dof.focus_distance>0
    o.data.dof.aperture_fstop=fstop
    bpy.context.view_layer.update()
report={"pass":"E3b","baseline_run":48900363653,"baseline_artifact":16584439229,"scene_revision":os.environ.get("GITHUB_SHA","local"),"color_config":color_config(scene),"grade":{"exposure":1.0,"look":look},"candidate_haze":density,"dim_levels":dim_before,"total_lights":58,"masters":{},"raytrace_count":0}
variants={"default":(1.0,look),"half_stop":(.5,look),"soft_contrast":(.5,"AgX - Medium Low Contrast")}
def checkpoint():
    (out/"report.json").write_text(json.dumps(report,indent=2))
def render(name,cam,haze_value,res=(960,540),validate=False,proxy=False):
    set_haze(haze_value);scene.camera=cam
    scene.render.resolution_x,scene.render.resolution_y=res
    scene.render.resolution_percentage=100;scene.cycles.samples=24
    scene.view_settings.exposure=1;scene.view_settings.look=look
    t=time.monotonic();bpy.ops.render.render()
    seconds=time.monotonic()-t;report["raytrace_count"]+=1
    master=out/(name+".exr")
    meta=save_master(scene,master)
    if validate:
        # Direct reference from the SAME Render Result (no additional raytrace).
        report["direct_reference"]=export_png(scene,bpy.data.images["Render Result"],out/(name+"_direct.png"),1,look)
    grades=grade_master(scene,master,{name+"_"+k:v for k,v in (variants if validate else {"default":variants["default"]}).items()},out)
    report["masters"][name]={"master":meta,"grades":grades,"render_seconds":seconds,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"resolution":list(res),"samples":scene.cycles.samples,"adaptive_sampling":scene.cycles.use_adaptive_sampling,"adaptive_threshold":scene.cycles.adaptive_threshold,"denoise":scene.cycles.use_denoising,"camera":cam.name,"camera_matrix":[list(row) for row in cam.matrix_world],"lens_mm":cam.data.lens,"dof":cam.data.dof.use_dof,"fstop":cam.data.dof.aperture_fstop,"focus_distance":cam.data.dof.focus_distance,"haze":haze_value,"cue":"performance_default","temporary_proxies":proxy}
    checkpoint()
# Compare only two physical stage setups; exposure variants are from one master.
render("stage_clear",stage,0,validate=True)
render("stage_low_haze",stage,density)
set_haze(0)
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


# Tighten Lilly composition while keeping eye-plane focus and the same aperture.
set_camera(lilly,(3.65,6.95,6.60),(0,12.1,6.13),(0,11.85,6.48),85,1.4)
# Evaluate possible pianist camera positions with every performer present.
# Screen for foreground obstructions, key corners and face angle.
p=PERFORMERS["pianist"];head=Vector(p["head"]);a=math.radians(p["heading"])
forward=Vector((sin(a),-cos(a),0));right=Vector((cos(a),sin(a),0))
face=head+forward*.25+Vector((0,0,.05))
keys=[o for o in scene.objects if o.name.startswith(("Instrument C Piano white key","Instrument C Piano black key"))]
others=[o for o in temp if not o.name.startswith("E3 TEST pianist ")]
def in_frame(o,cam):
    points=[world_to_camera_view(scene,cam,o.matrix_world@Vector(c)) for c in o.bound_box]
    positive=[v for v in points if v.z>0]
    return bool(positive) and min(v.x for v in positive)<=1 and max(v.x for v in positive)>=0 and min(v.y for v in positive)<=1 and max(v.y for v in positive)>=0
candidates=[]
for side in (-1,1):
    for ahead,lateral,height in ((3.0,2.4,.9),(4.0,2.5,1.1),(3.0,3.2,1.4),(4.5,3.3,1.6),(2.5,2.5,1.7),(3.3,1.5,1.9)):
        loc=head+forward*ahead+right*(side*lateral)+Vector((0,0,height))
        if abs(loc.x)>17 or not -19<loc.y<19:continue
        set_camera(piano,loc,head+Vector((0,0,-.13)),face,85,2)
        dg=bpy.context.evaluated_depsgraph_get()
        clear=0;blockers=[]
        for target in (face,face+right*.13,face-right*.13,head+Vector((0,0,-.42))):
            ray=target-loc
            hit,_,_,_,obj,_=scene.ray_cast(dg,loc,ray.normalized(),distance=ray.length+.02)
            if not hit or (obj and obj.name.startswith("E3 TEST pianist ")):clear+=1
            elif obj:blockers.append(obj.name)
        projected=sum(in_frame(o,piano) for o in keys)
        # Count projected non-target proxies only if closer than the target face.
        dist=(face-loc).length
        foreground=sum(in_frame(o,piano) and (o.location-loc).length<dist for o in others)
        angle=math.degrees(math.atan2(lateral,ahead))
        score=(4-clear,foreground,projected,abs(angle-32),abs(height-1.1))
        candidates.append({"position":list(loc),"clear_target_rays":clear,"blockers":blockers,"foreground_proxy_bounds":foreground,"projected_key_bounds":projected,"face_angle_degrees":angle,"score":score})
assert candidates
choice=min(candidates,key=lambda x:tuple(x["score"]))
set_camera(piano,choice["position"],head+Vector((0,0,-.13)),face,85,2)
report["pianist_camera_choice"]=choice;report["pianist_camera_candidates"]=candidates
render("lilly_closeup",lilly,density,proxy=True)
render("pianist_cutaway",piano,density,proxy=True)
# Remove all temporary performers. Full HD benchmark on representative empty stage.
scene.camera=front
for o in temp:
    data=o.data;bpy.data.objects.remove(o,do_unlink=True)
    if data.users==0:bpy.data.meshes.remove(data)
for m in temp_materials:
    if m.users==0:bpy.data.materials.remove(m)
render("stage_fullhd",stage,density,(1920,1080))
# Save reusable native model at preview resolution, selected grade and candidate haze.
scene.camera=front;scene.render.resolution_x=960;scene.render.resolution_y=540
scene.cycles.samples=24;set_haze(density)
scene.view_settings.exposure=1;scene.view_settings.look=look
scene["cinema_default"]="E3b +1 EV, standard AgX, low haze (provisional)"
scene["exr_pipeline_api"]="exr_pipeline.py"
scene["cinema_look_api"]="cinema_cues.py (historical E3a presets); E3b candidate stored in native scene"
scene.render.image_settings.file_format="OPEN_EXR";scene.render.image_settings.color_depth="16";scene.render.image_settings.color_mode="RGB";scene.render.image_settings.exr_codec="ZIP"
bpy.context.view_layer.update()
changed={lilly.name,piano.name}
assert before.keys()=={o.name for o in scene.objects if protected(o)}
assert {n:v for n,v in before.items() if n not in changed}=={o.name:fingerprint(o) for o in scene.objects if protected(o) and o.name not in changed}
assert rig_before=={n:light_sig(o) for n,o in lights.items()}
assert energy_before==energy()
assert dim_before=={k:scene[k] for k in scene.keys() if k.startswith("dim_")}
set_haze(0)  # Compare the driven haze shader at its original baseline density.
assert all(mat_signature(m)==material_before[n] for n,m in materials.items())
set_haze(density)
assert world==scene.world and world_driver_before==[driver_sig(fc) for fc in world.node_tree.animation_data.drivers]
assert not any(o.name.startswith("E3 TEST ") for o in scene.objects)
assert report["raytrace_count"]==5
report.update({"original_geometry_and_canonical_cameras_unchanged":True,"original_materials_unchanged":True,"lighting_unchanged":True,"temporary_proxies_removed":True,"native_preview_resolution":[960,540]})
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-E3b.blend"))
checkpoint()
