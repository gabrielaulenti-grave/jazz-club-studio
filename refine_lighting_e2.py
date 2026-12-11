"""Pass E2 — reusable venue lighting, independent of approved E1 geometry."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin,cos,pi
out=Path("lighting-e2-output").resolve();out.mkdir(exist_ok=True)
scene=bpy.context.scene
def family(o):return o.name.split(".")[0]
def protected(o):return o.type in {"MESH","CAMERA"} 
def fingerprint(o):
    d=[o.type,[list(r) for r in o.matrix_world]]
    if o.type=="MESH":
        d += [[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],[(m.name,m.type,m.show_render,[(k,getattr(m,k)) for k in ("width","segments","thickness","offset","keep_sharp") if hasattr(m,k)]) for m in o.modifiers]]
    if o.type=="CAMERA":d += [o.data.lens,o.data.sensor_width,o.data.sensor_height,o.data.shift_x,o.data.shift_y]
    if o.type=="LIGHT":d += [o.data.energy,list(o.data.color),o.data.type]
    return hashlib.sha256(json.dumps(d).encode()).hexdigest()
bpy.context.view_layer.update()
before={o.name:fingerprint(o) for o in scene.objects if protected(o)}
# Independent master dimmers plus subordinate circuit trims. All values are
# normalized intensity (0..1), not perceived brightness or exposure.
import sys
sys.path.insert(0,str(Path.cwd()))
from lighting_cues import CUES,apply_cue
DEFAULT="last_dance"
controls={"house":.32,"stage":.80,"ceiling":.50,"tables":1.0,"sconces":.85,"bar":.90,"ambient":.25,"key":1.0,"band":.72,"rim":.65}
for key,value in controls.items():
    prop="dim_"+key
    scene[prop]=value
    scene.id_properties_ui(prop).update(min=0.0,max=1.0,soft_min=0.0,soft_max=1.0,description="E2 "+key+" dimmer; 0 off, 1 full")
def bind(owner,path,base,master,trim):
    fc=owner.driver_add(path);d=fc.driver;d.type="SCRIPTED"
    for label,key in (("master",master),("trim",trim)):
        v=d.variables.new();v.name=label;v.type="SINGLE_PROP";v.targets[0].id_type="SCENE";v.targets[0].id=scene;v.targets[0].data_path='["dim_'+key+'"]'
    d.expression=f"{base:.9g}*master*trim"
    return fc
def snapshot(m,skip_emission=False):
    n=m.node_tree
    def val(s):
        v=s.default_value
        return list(v) if hasattr(v,"__len__") and not isinstance(v,str) else v
    return {"diffuse":list(m.diffuse_color),"nodes":sorted([(a.name,a.bl_idname,[(s.identifier,val(s)) for s in a.inputs if hasattr(s,"default_value") and not(skip_emission and a.type=="BSDF_PRINCIPLED" and s.name=="Emission Strength")],[(e.position,list(e.color)) for e in a.color_ramp.elements] if a.type=="VALTORGB" else []) for a in n.nodes],key=lambda x:x[0]),"links":sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in n.links)}
materials={m.name:m for o in scene.objects if o.type=="MESH" for m in o.data.materials if m}
material_before={k:snapshot(m,True) for k,m in materials.items()}
assign_before={o.name:[m.name for m in o.data.materials] for o in scene.objects if o.type=="MESH"}
def render_settings():
    return (scene.render.engine,scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage,scene.cycles.samples,scene.cycles.use_denoising,scene.cycles.device,scene.cycles.max_bounces,scene.cycles.diffuse_bounces,scene.cycles.glossy_bounces,scene.cycles.transmission_bounces,scene.view_settings.view_transform,scene.view_settings.look,scene.view_settings.exposure,scene.view_settings.gamma)
rs=render_settings()
# Replace the provisional lights; all new fixtures are classified into exactly one master.
for o in list(scene.objects):
    if o.type=="LIGHT":bpy.data.objects.remove(o,do_unlink=True)
rig=bpy.data.collections.new("E2 Venue lighting");scene.collection.children.link(rig)
groups={k:bpy.data.collections.new("E2 "+k.title()+" circuit") for k in ("ceiling","tables","sconces","bar","key","band","rim")}
for c in groups.values():rig.children.link(c)
manifest={}
def light(name,circuit,kind,pos,power,color,target=None,size=.20,angle=45,blend=.5,rect=None):
    master="stage" if circuit in ("key","band","rim") else "house"
    d=bpy.data.lights.new(name,kind);d.energy=power;d.color=color
    if kind=="AREA":
        if rect:d.shape="RECTANGLE";d.size=rect[0];d.size_y=rect[1]
        else:d.shape="DISK";d.size=size
    elif kind=="POINT":d.shadow_soft_size=size
    elif kind=="SPOT":d.shadow_soft_size=size;d.spot_size=math.radians(angle);d.spot_blend=blend
    o=bpy.data.objects.new(name,d);groups[circuit].objects.link(o);o.location=pos
    if target is not None:o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    bind(d,"energy",power,master,circuit)
    manifest[o.name]={"master":master,"circuit":circuit,"full_power_w":power}
    return o
# Ceiling fixtures run on the house circuit, dimmed separately from table lamps.
for y in (-10,0,10):
    light("E2 Ceiling practical","ceiling","AREA",(0,y,11.35),600,(1,.75,.50),(0,y,0),2.6)
# Existing shade meshes have baked world coordinates; recover the table centers
# from the original tabletops instead of relying on mesh origins.
tables=sorted([o for o in scene.objects if o.name.startswith("Refined Tabletop")],key=lambda o:o.name)
assert len(tables)==11
for o in tables:
    x,y,_=o.location
    light("E2 Table practical","tables","POINT",(x,y,2.94),100,(1,.64,.31),size=.10)
for sign in (-1,1):
    for y in (-16,-8,0,8,16):
        x=sign*(16.725-.43);yy=y+1.82
        # Light immediately above and below the shade, with the opaque fixture
        # kept unchanged. The up/down pools highlight the wood and brass.
        light("E2 Sconce upper","sconces","POINT",(x-sign*.09,yy,5.86),65,(1,.60,.27),size=.12)
        light("E2 Sconce lower","sconces","POINT",(x-sign*.09,yy,5.08),35,(1,.62,.30),size=.09)
for level,z in enumerate((3.05,4.55,6.05)):
    for x in (8.85,12,15.15):
        light("E2 Shelf wash","bar","AREA",(x,-17.86,z+1.26),55,(1,.70,.40),(x,-18.30,z+.42),rect=(2.30,.12))
# Performance position remains free of portable geometry; central key aimed
# at face height, with a slightly cooler opposing fill and warm rim.
light("E2 Lilly key","key","SPOT",(-2.8,7.0,10.85),1800,(1,.82,.64),(0,12.1,4.65),size=.25,angle=40,blend=.65)
light("E2 Lilly fill","key","SPOT",(3.8,8.1,10.4),550,(1,.91,.80),(0,12.1,4.6),size=.35,angle=43,blend=.80)
for x in (-7.5,8.5):
    light("E2 Band wash","band","AREA",(x,10.3,10.7),600,(1,.74,.47),(x,15,3.4),2.3)
light("E2 Stage rim","rim","SPOT",(0,18.4,10.65),850,(1,.66,.33),(0,12.2,4.5),size=.25,angle=48,blend=.70)
# The world and emissive surfaces must dim too, otherwise house blackout is false.
bg=scene.world.node_tree.nodes.get("Background")
bind(bg.inputs["Strength"],"default_value",.12,"house","ambient")
def emission(m,base,trim):
    p=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    bind(p.inputs["Emission Strength"],"default_value",base,"house",trim)
emission(materials["Amber shade"],.85,"tables")
emission(materials["Ceiling diffuser"],.90,"ceiling")
# Sconce shades previously reused Ivory (also piano keys); a dedicated copy
# permits practical glow without making the piano emissive. Only this material
# assignment changes; its original BSDF is otherwise identical.
sconce_mat=materials["Ivory"].copy();sconce_mat.name="E2 Sconce shade"
p=next(n for n in sconce_mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
p.inputs["Emission Color"].default_value=(1,.52,.18,1)
emission(sconce_mat,.80,"sconces")
sconce_objs=[o for o in scene.objects if o.type=="MESH" and o.name.startswith("Decor D Sconce amber fluted shade")]
assert len(sconce_objs)==10
for o in sconce_objs:o.data.materials[0]=sconce_mat
# Validate non-light geometry, original material definitions (except driven
# emission strength), assignment exception, and fixed camera/render settings.
bpy.context.view_layer.update()
assert before=={o.name:fingerprint(o) for o in scene.objects if protected(o)}
assert rs==render_settings()
assert all(snapshot(m,True)==material_before[k] for k,m in materials.items())
assert all([m.name for m in bpy.data.objects[name].data.materials]==slots for name,slots in assign_before.items() if name not in {o.name for o in sconce_objs})
assert len(manifest)==48 and all(o.data.animation_data and len(o.data.animation_data.drivers)==1 for o in scene.objects if o.type=="LIGHT")
def verify_cue(name):
    apply_cue(scene,name)
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    energies={}
    for n,info in manifest.items():
        o=bpy.data.objects[n];actual=o.evaluated_get(dg).data.energy
        expected=info["full_power_w"]*scene["dim_"+info["master"]]*scene["dim_"+info["circuit"]]
        assert abs(actual-expected)<.001,(name,n,actual,expected)
        energies[n]=actual
    # Ensure independent blackouts extinguish the proper circuit only.
    if name=="house_only":
        assert all(e==0 for n,e in energies.items() if manifest[n]["master"]=="stage")
        assert any(e>0 for n,e in energies.items() if manifest[n]["master"]=="house")
    if name=="stage_only":
        assert all(e==0 for n,e in energies.items() if manifest[n]["master"]=="house")
        assert any(e>0 for n,e in energies.items() if manifest[n]["master"]=="stage")
    if name=="blackout":assert all(e==0 for e in energies.values())
    return {"house_w":sum(e for n,e in energies.items() if manifest[n]["master"]=="house"),"stage_w":sum(e for n,e in energies.items() if manifest[n]["master"]=="stage")}
cue_checks={name:verify_cue(name) for name in CUES}
# Ensure drivers also exist on the world and emitting shades.
assert len(scene.world.node_tree.animation_data.drivers)==1
assert all(len(m.node_tree.animation_data.drivers)==1 for m in (materials["Amber shade"],materials["Ceiling diffuser"],sconce_mat))
meshes=[o for o in scene.objects if o.type=="MESH"]
assert all(o.data.materials and all(m is not None for m in o.data.materials) for o in meshes)
apply_cue(scene,DEFAULT)
report={"pass":"E2","baseline_run":48873763371,"mesh_count":len(meshes),"protected_count":len(before),"protected_unchanged":True,"non_emission_materials_unchanged":True,"render_settings_unchanged":True,"sconce_material_exceptions":len(sconce_objs),"material_coverage":len(meshes),"lights":manifest,"cue_checks":cue_checks,"cues":CUES,"default_cue":DEFAULT,"renders":{}}
scene.camera=bpy.data.objects["front"]
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-E2.blend"))
(out/"report.json").write_text(json.dumps(report,indent=2))
def render(name,camera,cue):
    apply_cue(scene,cue);scene.camera=bpy.data.objects[camera];scene.render.filepath=str(out/(name+".png"))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    report["renders"][name]={"cue":cue,"camera":camera,"seconds":time.monotonic()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (out/"report.json").write_text(json.dumps(report,indent=2))
for name in ("front","reverse","bar_overview","stage_medium"):render(name,name,DEFAULT)
for cue in ("house_only","stage_only"):render(cue,"front",cue)
