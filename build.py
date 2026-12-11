import bpy, json, math, os
from mathutils import Vector
from pathlib import Path
cfg=json.loads(Path("scene.json").read_text())
out=Path("output").resolve(); out.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def box(name,loc,size,color):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=size; o.color=(*color,1)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return o
def cyl(name,loc,r,h,color):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=h,location=loc)
    o=bpy.context.object; o.name=name; o.color=(*color,1); return o
wood=(.30,.16,.08); red=(.35,.04,.08); gold=(.65,.42,.16)
w=cfg["room"]["width"]; l=cfg["room"]["length"]; h=cfg["room"]["height"]
box("Floor",(0,0,-.15),(w,l,.3),wood)
for x in [-w/2,w/2]: box("Side wall",(x,0,h/2),(.3,l,h),wood)
box("Stage wall",(0,l/2,h/2),(w,.3,h),red)
for x in [-10.5,10.5]: box("Entrance wall",(x,-l/2,h/2),(15,.3,h),wood)
box("Entrance lintel",(0,-l/2,10),(6,.3,4),wood)
box("Ceiling",(0,0,h+.15),(w,l,.3),wood)
# Set geometry v0.2. Fixed architecture; all cameras share these meshes.
def prism(name, points, z, height, color):
    n=len(points)
    verts=[(x,y,z+t) for t in (0,height) for x,y in points]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.update()
    o=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(o); o.color=(*color,1)
    return o
def ellipsoid(name, loc, size, color):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=size; o.color=(*color,1); return o
def rod(name, a, b, r, color):
    a,b=Vector(a),Vector(b)
    o=cyl(name,(a+b)/2,r,(b-a).length,color)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); return o
d=cfg["dance_floor"]; dx,dy=d["center"]; dw,dd=d["width"],d["depth"]
box("Dance floor brass border",(dx,dy,.025),(dw,dd,.05),gold)
box("Dance floor parquet",(dx,dy,.053),(dw-.35,dd-.35,.055),(.48,.28,.12))
s=cfg["stage"]; sw=s["width"]/2; back=l/2-.16; front=l/2-s["depth"]
# Bowed front: center projects two feet farther than shoulders.
curve=[(sw*(2*i/32-1),front+2*(2*i/32-1)**2) for i in range(33)]
prism("Curved stage",curve+[(sw,back),(-sw,back)],0,s["height"],wood)
prism("Stage brass nosing",curve+[(sw,back),(-sw,back)],s["height"]-.08,.08,gold)
prism("Stage deck",[(x*.994,y+.035) for x,y in curve]+[(sw*.994,back-.03),(-sw*.994,back-.03)],s["height"],.04,wood)
# Curtains and fixed wall trim.
for i in range(25):
    x=-11.5+i*23/24
    cyl("Curtain fold",(x,19.55,6.6),.24,10.4,red)
for x in [-16.8,16.8]:
    for y in [-16,-8,0,8,16]:
        box("Wall panel",(x,y,4),(.15,5.5,5.5),(.22,.105,.06))
    for z in [1,8.9,11.5]: box("Wall brass rail",(x,0,z),(.2,39.5,.1),gold)
# Bar at audience-right of entry. Rounded return toward the room.
b=cfg["bar"]; bx,by=b["center"]; bw,bd,bh=b["size"]
box("Bar counter base",(bx,by,bh/2),(bw,bd,bh),wood)
box("Bar counter top",(bx,by,bh+.08),(bw+.25,bd+.25,.16),gold)
box("Bar return",(16,-12.5,bh/2),(2.4,4,bh),wood)
box("Bar return top",(16,-12.5,bh+.08),(2.65,4.15,.16),gold)
box("Back bar shelving",(12,-19,3.8),(10,1.1,7.6),wood)
for z in [3,4.5,6]: box("Bottle shelf",(12,-18.35,z),(9.6,.5,.1),gold)
for x in [8.5,11.5,14.5]:
    cyl("Bar stool seat",(x,-12.3,2.4),.65,.2,red)
    cyl("Bar stool pedestal",(x,-12.3,1.15),.12,2.3,gold)
# Central entrance and jambs; door stays on centerline.
for x in [-3.05,3.05]: box("Door jamb",(x,-19.75,4),(.16,.4,8),gold)
box("Door header",(0,-19.75,8),(6.2,.4,.16),gold)
# Closed double doors preserve the entrance silhouette and eliminate undefined depth.
for x in [-1.5,1.5]:
    box("Entrance door",(x,-19.95,3.95),(2.96,.18,7.9),wood)
    box("Door inset",(x,-19.83,4.7),(2.4,.07,4.5),(.18,.12,.08))
    box("Door push plate",(x+(.95 if x<0 else -.95),-19.76,3.4),(.18,.1,.65),gold)
def chair(x,y,angle):
    c=math.cos(angle); q=math.sin(angle)
    def p(a,b,z): return (x+a*c-b*q,y+a*q+b*c,z)
    o=box("Chair seat",p(0,0,1.5),(1.35,1.35,.15),red); o.rotation_euler.z=angle
    for a in [-.5,.5]:
        for b in [-.5,.5]: rod("Chair leg",p(a,b,.08),p(a,b,1.5),.055,wood)
        rod("Chair back post",p(a,.56,1.5),p(a,.56,3.05),.06,wood)
    rod("Chair back rail",p(-.55,.56,2.9),p(.55,.56,2.9),.08,wood)
def table(x,y,angles):
    cyl("Tablecloth",(x,y,2.5),1.25,.23,red)
    cyl("Table pedestal",(x,y,1.2),.16,2.4,wood)
    cyl("Lamp stem",(x,y,2.85),.045,.55,gold)
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=.3,radius2=.17,depth=.38,location=(x,y,3.18))
    o=bpy.context.object; o.name="Table lamp shade"; o.color=(.95,.7,.3,1)
    for a in angles: chair(x+2.05*math.cos(a),y+2.05*math.sin(a),a-math.pi/2)
for x in [-15,15]:
    y0=-10 if x<0 else -7
    y1=11
    box("Banquette seat",(x,(y0+y1)/2,.8),(2,y1-y0,1.6),red)
    box("Banquette back",(x+(.8 if x>0 else -.8),(y0+y1)/2,2),( .4,y1-y0,2.4),red)
    for y in ([-8,-2,4,9] if x<0 else [-5,1,7]):
        table(x*.83,y,[math.pi/2,-math.pi/2])
    for y in [-11,11]:
        cyl("Column",(x,y,h/2),.65,h,wood)
        for z in [.2,h-.25]: cyl("Column brass collar",(x,y,z),.82,.3,gold)
for x,y in [(-9,-14),(-5,-10),(0,-10),(5,-9)]:
    table(x,y,[0,math.pi] if x==-9 else [math.pi/2,-math.pi/2])
# Instrument silhouettes, with distinct stable positions.
z=s["height"]+.04
black=(.04,.04,.04)
prism("Grand piano body",[(-10,13),(-5,13),(-5,16),(-6,18),(-8,18),(-10,16)],z+2.2,.85,black)
box("Piano keyboard",(-7.5,12.75,z+2.6),(4.6,.6,.14),(.88,.86,.78))
for x,y in [(-9.5,13.5),(-5.5,13.5),(-7,17.3)]: cyl("Piano leg",(x,y,z+1.1),.13,2.2,black)
box("Piano bench",(-7.5,11.1,z+1.4),(2.4,1.2,.25),black)
for x in [-8.4,-6.6]:
    for y in [10.7,11.5]: rod("Bench leg",(x,y,z),(x,y,z+1.4),.07,black)
cyl("Microphone base",(0,11.3,z+.07),.65,.14,black)
rod("Microphone stand",(0,11.3,z),(0,11.3,z+4.7),.055,black)
ellipsoid("Microphone head",(0,11.3,z+4.85),(.24,.24,.42),gold)
ellipsoid("Upright bass lower bout",(4.8,15.3,z+1.65),(1.75,.75,2.4),(.57,.24,.08))
ellipsoid("Upright bass upper bout",(4.8,15.3,z+2.85),(1.3,.65,1.4),(.57,.24,.08))
rod("Bass neck",(4.8,15.3,z+2.5),(4.8,15.3,z+5.75),.12,wood)
rod("Bass endpin",(4.8,15.3,z),(4.8,15.3,z+.7),.055,gold)
rod("Bass drum",(8.5,14.3,z+1),(8.5,15.5,z+1),1,gold)
for x,y,rr,zz in [(9.7,15.4,.7,1.5),(7.8,15.3,.55,2.2),(9,15.8,.5,2.3)]:
    cyl("Tom drum",(x,y,z+zz),rr,.65,gold); cyl("Drum head",(x,y,z+zz+.34),rr,.04,(.8,.78,.65))
for x,y,zz in [(7,15,3.3),(10.8,15.6,3.5)]:
    rod("Cymbal stand",(x,y,z),(x,y,z+zz),.045,black); cyl("Cymbal",(x,y,z+zz),.68,.065,gold)
box("Trumpeter music stand",(3,12.5,z+3.4),(1.5,.15,1),black)
rod("Music stand stem",(3,12.5,z),(3,12.5,z+3.3),.05,black)
scene=bpy.context.scene
scene.unit_settings.system='IMPERIAL'; scene.unit_settings.scale_length=.3048
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'; scene.display.shading.color_type='OBJECT'
scene.display.shading.show_shadows=False; scene.display.shading.show_cavity=True
scene.view_settings.view_transform='Standard'; scene.view_settings.exposure=.5
scene.render.resolution_x=960; scene.render.resolution_y=540; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
cameras={}
for name,(pos,target) in cfg["cameras"].items():
    bpy.ops.object.camera_add(location=pos)
    cam=bpy.context.object; cam.name=name; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=24; cameras[name]=cam
scene.camera=cameras["front"]
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club.blend"))
for name,cam in cameras.items():
    scene.camera=cam; scene.render.filepath=str(out/(name+".png")); bpy.ops.render.render(write_still=True)

# Structural maps from the exact same camera rays. Ray distance in feet.
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import struct, zlib
def png(path, arr):
    arr=np.ascontiguousarray(arr)
    height,width=arr.shape[:2]
    channels=1 if arr.ndim==2 else arr.shape[2]
    bits=16 if arr.dtype==np.uint16 else 8
    if bits==16: arr=arr.astype(">u2")
    def chunk(tag,data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
    raw=b"".join(b"\0"+row.tobytes() for row in arr)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",width,height,bits,0 if channels==1 else 2,0,0,0))+chunk(b"IDAT",zlib.compress(raw))+chunk(b"IEND",b""))
# Render depth and object index with one-sample Cycles geometry passes.
scene.render.engine='CYCLES'
scene.cycles.samples=1
scene.cycles.use_denoising=False
layer=scene.view_layers[0]; layer.use_pass_z=True; layer.use_pass_object_index=True
objects=sorted([o for o in scene.objects if o.type=='MESH'],key=lambda o:o.name)
for i,o in enumerate(objects,1): o.pass_index=i
scene.use_nodes=True
nodes=scene.node_tree.nodes; nodes.clear()
rl=nodes.new('CompositorNodeRLayers')
fo=nodes.new('CompositorNodeOutputFile'); fo.base_path=str(out/"raw")
fo.format.file_format='OPEN_EXR'; fo.format.color_depth='32'; fo.file_slots.clear()
for key in ['Depth','IndexOB']:
    fo.file_slots.new(key); scene.node_tree.links.new(rl.outputs[key],fo.inputs[key])
manifest={"geometry_version":"0.3","depth_near_ft":0,"depth_far_ft":60,"depth_encoding":"white near, black far; linear ray distance","objects":{str(o.pass_index):o.name for o in objects},"cameras":{}}
for name,cam in cameras.items():
    scene.camera=cam
    for slot,key in zip(fo.file_slots,['Depth','IndexOB']): slot.path=name+"_"+key+"_"
    bpy.ops.render.render()
    arrays=[]
    for key in ['Depth','IndexOB']:
        p=next((out/"raw").glob(name+"_"+key+"_*.exr"))
        im=bpy.data.images.load(str(p),check_existing=False)
        a=np.empty(len(im.pixels),dtype=np.float32); im.pixels.foreach_get(a)
        arrays.append(a.reshape(im.size[1],im.size[0],4)[::-1,:,0].copy())
        bpy.data.images.remove(im)
    depth,idx=arrays
    assert depth.shape==idx.shape==(540,960), name+" unexpected pass dimensions"
    depth=np.nan_to_num(depth,nan=60,posinf=60,neginf=0)
    idx=np.rint(np.nan_to_num(idx)).clip(0,65535).astype(np.uint16)
    png(out/(name+"_depth.png"),np.rint((1-np.clip(depth/60,0,1))*65535).astype(np.uint16))
    png(out/(name+"_objects.png"),idx)
    edge=np.zeros(idx.shape,dtype=bool)
    edge[:,1:] |= (idx[:,1:]!=idx[:,:-1]) | (np.abs(depth[:,1:]-depth[:,:-1])>.4)
    edge[1:,:] |= (idx[1:,:]!=idx[:-1,:]) | (np.abs(depth[1:,:]-depth[:-1,:])>.4)
    assert np.unique(idx).size>8 and idx.max()<=len(objects), name+" invalid object map"
    assert np.mean(idx>0)>.98, name+" excessive missing geometry"
    assert np.ptp(depth[idx>0])>1, name+" degenerate depth"
    assert .001<np.mean(edge)<.5, name+" degenerate edges"
    png(out/(name+"_edges.png"),edge.astype(np.uint8)*255)
    manifest["cameras"][name]={"matrix_world":[list(row) for row in cam.matrix_world],"lens_mm":cam.data.lens,"resolution":[960,540]}
(out/"manifest.json").write_text(json.dumps(manifest,indent=2))
import shutil
shutil.rmtree(out/"raw")
