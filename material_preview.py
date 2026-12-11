import bpy, json, time, resource, sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()))
from materials import assign
out=Path("material-output").resolve();out.mkdir(exist_ok=True)
scene=bpy.context.scene
before={o.name:[list(row) for row in o.matrix_world] for o in scene.objects if o.type in {"MESH","CAMERA"}}
report=assign()
def light(name,kind,pos,power,color,target=None,size=1):
    d=bpy.data.lights.new(name,kind);d.energy=power;d.color=color
    if kind=="AREA": d.shape="DISK";d.size=size
    if kind=="POINT": d.shadow_soft_size=size
    o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos
    if target is not None:o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
for o in list(scene.objects):
    if o.type=="MESH" and o.name.startswith("Table lamp shade"):
        light("Warm table practical","POINT",(o.location.x,o.location.y,o.location.z-.24),32,(1,.57,.25),size=.13)
for y in [-10,0,10]:
    light("Ceiling practical","AREA",(0,y,11.35),650,(1,.69,.38),(0,y,0),2.8)
for x in [-8,0,8]:
    light("Stage wash","AREA",(x,9,10.8),750,(1,.68,.40),(x,15,2),3)
for x in [-15,15]:
    for y in [-15,-5,5,15]:
        light("Wall bounce","AREA",(x*.85,y,8.5),180,(1,.57,.28),(x,y,4),1.5)
scene.world=bpy.data.worlds.new("Dim warm ambient");scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get("Background");bg.inputs[0].default_value=(.12,.08,.045,1);bg.inputs[1].default_value=.12
scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=24
scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.05;scene.cycles.use_denoising=True
scene.cycles.max_bounces=6;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=3
scene.use_nodes=False
scene.view_settings.view_transform="AgX";scene.view_settings.exposure=0
scene.render.resolution_x=960;scene.render.resolution_y=540;scene.render.resolution_percentage=100
scene.render.threads_mode="FIXED";scene.render.threads=2
scene.render.image_settings.file_format="PNG"
bpy.context.view_layer.update()
after={o.name:[list(row) for row in o.matrix_world] for o in scene.objects if o.type in {"MESH","CAMERA"}}
assert before==after,"Geometry or camera transform changed"
report["transforms_unchanged"]=True;report["lights"]=sum(o.type=="LIGHT" for o in scene.objects);report["renders"]={}
scene.camera=bpy.data.objects["front"]
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-materials.blend"))
(out/"materials.json").write_text(json.dumps(report,indent=2))
for name in ("front","reverse"):
    scene.camera=bpy.data.objects[name];scene.render.filepath=str(out/(name+".png"))
    start=time.monotonic();bpy.ops.render.render(write_still=True)
    report["renders"][name]={"seconds":time.monotonic()-start,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (out/"materials.json").write_text(json.dumps(report,indent=2))
