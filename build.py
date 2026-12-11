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
# Set geometry v0.7. Fixed architecture; all cameras share these meshes.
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
# Basketweave blocks: all planks remain within the existing brass boundary.
pw,pd=dw-.39,dd-.39
nx,ny=10,6
sx,sy=pw/nx,pd/ny
palette=[(.48,.28,.12),(.55,.33,.15),(.42,.24,.105),(.51,.30,.13)]
for ix in range(nx):
    for iy in range(ny):
        x=dx-pw/2+(ix+.5)*sx; y=dy-pd/2+(iy+.5)*sy
        for j in range(3):
            c=palette[(ix*7+iy*3+j)%len(palette)]
            if (ix+iy)%2:
                box("Dance floor parquet plank",(x+(j-1)*sx/3,y,.085),(sx/3-.025,sy-.025,.012),c)
            else:
                box("Dance floor parquet plank",(x,y+(j-1)*sy/3,.085),(sx-.025,sy/3-.025,.012),c)
# Fixed stepped Art Deco ceiling trim and three repeated ceiling fixtures.
ceiling_cream=(.46,.35,.24)
for offset in [.6,1.0,1.4]:
    for x in [-w/2+offset,w/2-offset]:
        box("Ceiling stepped cornice",(x,0,h-.13),(.16,l-2*offset,.24),gold if offset==1.0 else wood)
    for y in [-l/2+offset,l/2-offset]:
        box("Ceiling stepped cornice",(0,y,h-.13),(w-2*offset,.16,.24),gold if offset==1.0 else wood)
for y in [-10,0,10]:
    cyl("Ceiling medallion",(0,y,h-.11),2.2,.18,wood)
    cyl("Ceiling medallion brass ring",(0,y,h-.23),1.85,.10,gold)
    cyl("Ceiling fixture diffuser",(0,y,h-.34),1.55,.18,ceiling_cream)
    cyl("Ceiling fixture center",(0,y,h-.47),.72,.12,(.95,.75,.40))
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
# Recessed panel rhythm and a fixed brass foot rail.
for x in [8,10,12,14,16]:
    box("Bar counter raised panel",(x,by+bd/2+.035,1.8),(1.65,.10,2.45),(.20,.095,.045))
    for xx in [x-.77,x+.77]:
        box("Bar counter panel trim",(xx,by+bd/2+.10,1.8),(.065,.06,2.4),gold)
    for zz in [.62,2.98]:
        box("Bar counter panel trim",(x,by+bd/2+.10,zz),(1.6,.06,.065),gold)
rod("Bar counter foot rail",(7.2,by+bd/2+.48,.6),(16.8,by+bd/2+.48,.6),.075,gold)
for x in [7.5,12,16.5]:
    rod("Bar counter rail bracket",(x,by+bd/2,.6),(x,by+bd/2+.48,.6),.055,gold)
for x in [7.3,10.4,13.6,16.7]:
    box("Back bar pilaster",(x,-18.30,4.6),(.13,.15,5.8),gold)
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
    # Distinctive paired stepped panels and long brass pull handles.
    for zz,hh in [(1.65,2.1),(5.35,3.65)]:
        box("Door raised panel",(x,-19.73,zz),(2.15,.07,hh),(.25,.125,.065))
        for xx in [x-.98,x+.98]:
            box("Door panel brass trim",(xx,-19.67,zz),(.045,.04,hh-.14),gold)
        for zedge in [zz-hh/2+.09,zz+hh/2-.09]:
            box("Door panel brass trim",(x,-19.67,zedge),(1.98,.04,.045),gold)
    hx=x+(.99 if x<0 else -.99)
    rod("Door pull handle",(hx,-19.55,3.1),(hx,-19.55,4.15),.07,gold)
    for zz in [3.1,4.15]:
        rod("Door handle mount",(hx,-19.72,zz),(hx,-19.55,zz),.055,gold)
box("Door central seam",(0,-19.72,3.95),(.055,.025,7.8),(.045,.025,.015))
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
# Recognizable instruments, still within their original stage footprints.
z=s["height"]+.04
black=(.035,.035,.04); ivory=(.91,.88,.78); chrome=(.55,.58,.60)
# Rounded grand piano case: keyboard at audience-facing end, curved tail.
outline=[(-10,13),(-5,13),(-5,14.6),(-5.25,15.4),(-5.6,16.0),(-5.55,16.7),(-5.8,17.45),(-6.35,17.9),(-7.15,18),(-8.05,17.9),(-8.85,17.55),(-9.45,16.95),(-9.8,16.1),(-10,15)]
prism("Grand piano body",outline,z+2.13,.77,black)
prism("Grand piano soundboard",[(x*.95-.375,y*.95+.76) for x,y in outline],z+2.91,.05,(.52,.31,.13))
# Raised lid hinged along the straight bass-side edge, modeled as a solid thin mesh.
def piano_lid(points):
    n=len(points)
    verts=[(x,y,z+3.02+(x+10)*.36+t) for t in (0,.10) for x,y in points]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh=bpy.data.meshes.new("Grand piano lid");mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new("Grand piano lid",mesh);bpy.context.collection.objects.link(obj);obj.color=(*black,1)
piano_lid([(x,y) for x,y in outline])
rod("Piano lid prop",(-5.9,15.35,z+2.95),(-5.9,15.35,z+3.02+4.1*.36),.06,black)
box("Piano keyboard bed",(-7.5,12.78,z+2.55),(4.9,.64,.18),black)
for i in range(52):
    x=-9.79+i*4.58/52
    box("Piano keyboard white key",(x,12.76,z+2.68),(4.58/52-.006,.52,.07),ivory)
    if i%7 in (0,1,3,4,5) and i<51:
        box("Piano keyboard black key",(x+4.58/104,12.89,z+2.75),(.048,.32,.065),black)
for x,y in [(-9.5,13.5),(-5.5,13.5),(-7,17.3)]:
    rod("Piano leg",(x,y,z+.12),(x,y,z+2.15),.15,black)
    cyl("Piano leg caster",(x,y,z+.08),.19,.14,gold)
rod("Piano pedal lyre",(-7.8,13.2,z+.25),(-7.8,13.2,z+2.1),.09,black)
rod("Piano pedal lyre",(-7.2,13.2,z+.25),(-7.2,13.2,z+2.1),.09,black)
for x in [-7.8,-7.5,-7.2]: box("Piano pedal",(x,12.99,z+.16),(.12,.46,.08),gold)
box("Piano bench",(-7.5,11.65,z+1.4),(2.4,1.15,.25),black)
for x in [-8.4,-6.6]:
    for y in [11.25,12.05]: rod("Bench leg",(x,y,z),(x,y,z+1.4),.07,black)
# Portable performance props deliberately omitted.
# Drum shell, resonant heads, rims and tension rods.
def drum(name,a,b,r):
    a,b=Vector(a),Vector(b); axis=(b-a).normalized()
    u=axis.cross(Vector((0,0,1))) if abs(axis.z)<.95 else axis.cross(Vector((1,0,0)))
    u.normalize();v=axis.cross(u).normalized()
    rod(name,a,b,r,gold)
    for end,sign in [(a,-1),(b,1)]:
        rod(name+" head",end,end+axis*.045*sign,r*.92,ivory)
        rod(name+" rim",end+axis*.012*sign,end+axis*.055*sign,r*1.035,chrome)
        rod(name+" head surface",end+axis*.058*sign,end+axis*.073*sign,r*.92,ivory)
    for j in range(8):
        t=j*math.tau/8; radial=(u*math.cos(t)+v*math.sin(t))*r*1.015
        rod(name+" tension lug",a+radial+axis*.08,b+radial-axis*.08,.025,chrome)
drum("Bass drum",(8.5,14.3,z+1),(8.5,15.5,z+1),1)
for x,y,r,zz,dep in [(9.7,15.4,.7,1.5,.8),(7.8,15.3,.55,2.2,.65),(9,15.8,.5,2.3,.6),(7.1,16.3,.55,1.75,.35)]:
    drum("Tom drum" if x!=7.1 else "Tom drum snare",(x,y,z+zz-dep/2),(x,y,z+zz+dep/2),r)
    rod("Tom drum support",(x,y,z),(x,y,z+zz-dep/2),.055,chrome)
for x,y,zz,rr in [(7,15,3.3,.78),(10.8,15.6,3.5,.85),(7.2,16.8,2.75,.54)]:
    rod("Cymbal stand",(x,y,z),(x,y,z+zz),.045,chrome)
    for j in range(3):
        t=j*math.tau/3;rod("Cymbal stand tripod",(x,y,z+.55),(x+.45*math.cos(t),y+.45*math.sin(t),z+.06),.04,chrome)
    bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=rr,radius2=.18,depth=.12,location=(x,y,z+zz))
    obj=bpy.context.object;obj.name="Cymbal";obj.color=(*gold,1)
    cyl("Cymbal bell",(x,y,z+zz+.08),.18,.10,gold)
    cyl("Cymbal fastener",(x,y,z+zz+.15),.055,.07,chrome)
# Drum throne belongs to the retained kit.
cyl("Tom drum throne",(8.5,17,z+1.65),.59,.18,black)
rod("Tom drum throne pedestal",(8.5,17,z),(8.5,17,z+1.55),.10,chrome)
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
bpy.context.view_layer.update()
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
manifest={"geometry_version":"0.7","layout":cfg,"depth_near_ft":0,"depth_far_ft":60,"depth_encoding":"white near, black far; linear ray distance","objects":{str(o.pass_index):o.name for o in objects},"cameras":{}}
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
