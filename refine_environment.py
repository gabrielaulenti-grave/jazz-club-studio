"""Pass D — additive environmental detailing on approved Pass C."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin,cos,pi
out=Path("environment-output").resolve();out.mkdir(exist_ok=True)
scene=bpy.context.scene
def family(o):return o.name.split(".")[0]
def protected(o):return o.type in {"MESH","CAMERA","LIGHT"} and not o.name.startswith("Decor D ")
def fingerprint(o):
    d=[o.type,[list(r) for r in o.matrix_world]]
    if o.type=="MESH":
        d += [[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type,m.show_render,[(k,getattr(m,k)) for k in ("width","segments","thickness","offset","keep_sharp") if hasattr(m,k)]) for m in o.modifiers]]
    if o.type=="CAMERA":d += [o.data.lens,o.data.sensor_width,o.data.sensor_height,o.data.shift_x,o.data.shift_y]
    if o.type=="LIGHT":d += [o.data.energy,list(o.data.color),o.data.type]
    return hashlib.sha256(json.dumps(d).encode()).hexdigest()
bpy.context.view_layer.update()
before={o.name:fingerprint(o) for o in scene.objects if protected(o)}
mat=bpy.data.materials
wood=mat["Walnut"];leather=mat["Dark leather"];brass=mat["Antique brass"];velvet=mat["Burgundy velvet"];amber=mat["Amber shade"]
created=Counter(); groups=[]
def finish(o,kind,material):
    o.name="Decor D "+o.name;o.data.materials.append(material)
    for p in o.data.polygons:p.use_smooth=True
    created[kind]+=1
    return o
def mesh(name,kind,verts,faces,material):
    m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces)
    assert not m.validate(verbose=True),name+" invalid topology"
    m.update();o=bpy.data.objects.new(name,m);scene.collection.objects.link(o)
    return finish(o,kind,material)
def lathe(name,kind,center,profile,material,n=48,cap=True):
    x,y,z=center;verts=[(x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n),z+h) for r,h in profile for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    if cap:faces += [tuple(reversed(range(n))),tuple(range((len(profile)-1)*n,len(profile)*n))]
    return mesh(name,kind,verts,faces,material)
def tube(name,kind,points,radii,material,closed=False,n=12):
    pts=[Vector(p) for p in points];verts=[]
    for i,p in enumerate(pts):
        a=pts[(i-1)%len(pts)] if closed or i else pts[0]
        b=pts[(i+1)%len(pts)] if closed or i<len(pts)-1 else pts[-1]
        t=(b-a).normalized();ref=Vector((0,0,1)) if abs(t.z)<.93 else Vector((1,0,0))
        u=t.cross(ref).normalized();v=t.cross(u).normalized()
        for j in range(n):
            angle=2*pi*j/n;verts.append(tuple(p+radii[i]*(cos(angle)*u+sin(angle)*v)))
    faces=[(i*n+j,i*n+(j+1)%n,((i+1)%len(pts))*n+(j+1)%n,((i+1)%len(pts))*n+j) for i in range(len(pts) if closed else len(pts)-1) for j in range(n)]
    if not closed:faces += [tuple(reversed(range(n))),tuple(range((len(pts)-1)*n,len(pts)*n))]
    return mesh(name,kind,verts,faces,material)
# Add only decorative objects; existing materials, fixtures and all lights remain intact.
import random
rng=random.Random(1947)
def newmat(name,color,rough=.4,metal=0,trans=0):
    m=bpy.data.materials.new("Decor D "+name);m.use_nodes=True;m.diffuse_color=(*color,1)
    n=m.node_tree.nodes.get("Principled BSDF")
    for k,v in {"Base Color":(*color,1),"Roughness":rough,"Metallic":metal,"Transmission Weight":trans,"IOR":1.46}.items():n.inputs[k].default_value=v
    return m
glass=newmat("Clear glass",(.94,.98,1),.12,trans=1)
bottle_mats=[newmat("Amber bottle",(.29,.105,.023),.19,trans=.65),newmat("Olive bottle",(.08,.19,.055),.18,trans=.65),newmat("Dark bottle",(.055,.025,.014),.24,trans=.25),newmat("Clear bottle",(.80,.88,.86),.14,trans=.72)]
paper=newmat("Cream label",(.65,.50,.28),.68)
ink=newmat("Black ink",(.024,.014,.009),.68)
red=newmat("Rose petals",(.26,.006,.021),.56)
leaf=newmat("Rose leaves",(.027,.12,.035),.65)
cream=newmat("Art parchment",(.59,.43,.23),.8)
art_blue=newmat("Art muted teal",(.045,.14,.15),.73)
art_red=newmat("Art oxblood",(.23,.025,.032),.73)
art_gold=newmat("Art ochre",(.48,.24,.055),.7)
ivory=mat["Ivory"];black=mat["Piano lacquer"]
def box(name,kind,loc,size,material,r=.012):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);finish(o,kind,material)
    for f in o.data.polygons:f.use_smooth=False
    if r:
        mod=o.modifiers.new("Edge rounding","BEVEL");mod.width=r;mod.segments=3
        mod=o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o
def rod(name,kind,a,b,r,m,r2=None):return tube(name,kind,[a,b],[r,r if r2 is None else r2],m,n=12)
def bounds(objects):
    vs=[o.matrix_world@v.co for o in objects for v in o.data.vertices]
    return [(min(v[i] for v in vs),max(v[i] for v in vs)) for i in range(3)]
def group_since(names):return [o for o in scene.objects if o.name not in names and o.type=="MESH"]
def names():return set(o.name for o in scene.objects)
def ellipsoid(name,kind,loc,size,m,rotation=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;o.rotation_euler=rotation
    return finish(o,kind,m)
def ring(name,kind,x,y,z,r,thick,m):
    pts=[(x+r*cos(2*pi*i/48),y+r*sin(2*pi*i/48),z) for i in range(48)]
    return tube(name,kind,pts,[thick]*48,m,True)
def tumbler(kind,x,y,z,r=.11,h=.30):
    # Closed profile with thick base and hollow interior.
    return lathe("Cut glass tumbler",kind,(x,y,z),[(.02,0),(r*.76,0),(r*.95,.035),(r,h),(r-.016,h),(r-.018,.045),(.02,.045)],glass,n=32)
# Shelf face at y=-18.45, usable shelf extends to -18.10. Keep decorative
# pieces between those planes and out of pilaster strips; no bar footprint changes.
shelf_groups=[];bottle_count=0;bar_glasses=0
for level,base in enumerate((3.05,4.55,6.05)):
    for bay,(left,right) in enumerate(((7.48,10.22),(10.58,13.42),(13.78,16.52))):
        for i in range(6):
            x=left+.23+(right-left-.46)*i/5;y=-18.275+rng.uniform(-.012,.012)
            r=rng.uniform(.085,.125);h=rng.uniform(.68,1.10);neck=r*rng.uniform(.40,.50)
            start=names()
            if level==0 and (i+bay)%3==0:
                tumbler("bar",x,y,base,r*.92,.27);bar_glasses+=1
            else:
                # Varied shoulder silhouettes and height; deliberately generic labels.
                shoulder=h*(.64+.09*((i+bay)%2))
                lathe("Bottle body","bar",(x,y,base),[(r*.76,0),(r,.035),(r,shoulder-.07),(r*.85,shoulder),(neck,shoulder+.09),(neck,h-.065),(neck*.92,h)],bottle_mats[(i+bay+level)%4],n=32)
                lathe("Bottle closure","bar",(x,y,base+h-.065),[(neck*1.05,0),(neck*1.08,.064),(neck*.85,.074)],brass if (i+level)%3==0 else ink,n=24)
                # Partial front-facing paper label, not a painted band around the glass.
                n=16;ang=[pi*.16+pi*.68*j/n for j in range(n+1)]
                z0=base+h*.22;z1=base+h*.51
                verts=[(x+(r+.002)*cos(a),y+(r+.002)*sin(a),zz) for zz in (z0,z1) for a in ang]
                faces=[(j,j+1,j+1+n+1,j+n+1) for j in range(n)]
                mesh("Bottle paper label","bar",verts,faces,paper)
                bottle_count+=1
            bpy.context.view_layer.update()
            bb=bounds(group_since(start))
            assert bb[0][0]>=left and bb[0][1]<=right and bb[1][0]>=-18.445 and bb[1][1]<=-18.105 and bb[2][0]>=base-.001 and bb[2][1]<base+1.44,("shelf clearance",bb)
            shelf_groups.append(bb)
# Tables: each arrangement within the outer tabletop radius, away from the
# central existing lamp. No glassware on the floor or added stage props.
tables=sorted([o for o in scene.objects if o.name.startswith("Refined Tabletop")],key=lambda o:o.name)
assert len(tables)==11
table_groups=[]
for i,o in enumerate(tables):
    x,y,_=o.location;z=2.63
    a=.75+i*2.399963;vx=x+.59*cos(a);vy=y+.59*sin(a)
    start=names()
    lathe("Bud vase","table",(vx,vy,z),[(.075,0),(.11,.045),(.12,.12),(.085,.22),(.045,.33),(.058,.36),(.045,.36),(.033,.32),(.065,.20),(.09,.07),(.025,.035)],glass,n=32)
    tip=(vx+.035*cos(a),vy+.035*sin(a),z+.65)
    rod("Rose stem","table",(vx,vy,z+.045),tip,.012,leaf)
    for j in range(2):
        q=a+j*pi;zz=z+.38+j*.075
        ellipsoid("Rose leaf","table",(vx+.078*cos(q),vy+.078*sin(q),zz),(.16,.065,.025),leaf,(0,.20,q))
    # Overlapping cupped petal ellipsoids, with smaller inner petals.
    for k,(rr,sz,count) in enumerate(((.068,.09,7),(.034,.07,5),(.008,.05,3))):
        for j in range(count):
            q=2*pi*j/count+k*.55
            ellipsoid("Rose petal","table",(tip[0]+rr*cos(q),tip[1]+rr*sin(q),tip[2]+k*.024),(.085,sz,.12),red,(.35*cos(q),.35*sin(q),q))
    gx=x+.72*cos(a+pi);gy=y+.72*sin(a+pi)
    tumbler("table",gx,gy,z,.105,.30)
    bpy.context.view_layer.update();bb=bounds(group_since(start))
    assert max(math.hypot(v[0]-x,v[1]-y) for v in [(xx,yy) for xx in bb[0] for yy in bb[1]])<1.25 or all(math.hypot(v.x-x,v.y-y)<1.20 for obj in group_since(start) for v in (obj.matrix_world@p.co for p in obj.data.vertices))
    assert bb[2][0]>=z-.002 and bb[2][1]<z+.90
    table_groups.append(bb)
# Art Deco moldings applied to existing side wall panels, no panel moved.
# x=16.725 is the original panel's inward face.
for sign in (-1,1):
    x=sign*16.725
    def px(depth):return x-sign*depth
    for y in (-16,-8,0,8,16):
        for yy in (y-2.62,y+2.62):
            box("Panel stepped vertical molding","architecture",(px(.04),yy,4),(.09,.075,5.20),wood)
            box("Panel brass pinstripe","architecture",(px(.095),yy,4),(.025,.021,5.15),brass,.004)
        for zz in (1.43,6.57):
            box("Panel stepped horizontal molding","architecture",(px(.04),y,zz),(.09,5.25,.075),wood)
            box("Panel brass pinstripe","architecture",(px(.095),y,zz),(.025,5.20,.021),brass,.004)
        # Sconce on every panel, mounted on the room-facing side.
        sy=y+1.82
        box("Sconce brass backplate","architecture",(px(.08),sy,5.35),(.14,.46,.98),brass,.045)
        rod("Sconce support arm","architecture",(px(.12),sy,5.00),(px(.41),sy,5.12),.047,brass)
        lathe("Sconce amber fluted shade","architecture",(px(.43),sy,5.13),[(.12,0),(.17,.07),(.19,.35),(.25,.65),(.19,.69)],ivory,n=32)
        ring("Sconce brass upper rim","architecture",px(.43),sy,5.78,.25,.022,brass)
        # Original abstract Art Deco relief in a frame (no downloaded artwork).
        ay=y-.62;az=5.12;hw=.78;hh=1.04
        box("Artwork walnut frame backing","architecture",(px(.05),ay,az),(.10,1.72,2.25),black,.035)
        box("Artwork cream mount","architecture",(px(.11),ay,az),(.025,1.51,2.04),cream,.006)
        for yy in (ay-hw,ay+hw):box("Artwork brass vertical frame","architecture",(px(.14),yy,az),(.07,.075,2.15),brass)
        for zz in (az-hh,az+hh):box("Artwork brass horizontal frame","architecture",(px(.14),ay,zz),(.07,1.60,.075),brass)
        def artpoly(points,m):
            mesh("Artwork geometric inlay","architecture",[(px(.132),ay+u,az+v) for u,v in points],[tuple(range(len(points)))],m)
        artpoly([(-.70,-.94),(.70,-.94),(.70,-.35),(-.70,.18)],art_blue)
        artpoly([(-.64,-.62),(.58,.92),(.68,.75),(-.37,-.94)],art_red)
        pts=[(.12+.34*cos(2*pi*k/32),.36+.34*sin(2*pi*k/32)) for k in range(32)]
        mesh("Artwork golden sun","architecture",[(px(.145),ay+u,az+v) for u,v in pts],[tuple(range(32))],art_gold)
        for k in range(3):
            box("Artwork stepped gold accent","architecture",(px(.155),ay-.51+k*.12,az-.38+k*.11),(.012,.065,.50),art_gold,.002)
# Add stepped rings and patterned trim OUTSIDE the central light-emitting
# area (radius 1.4); do not put opaque geometry across the existing area lights.
for y in (-10,0,10):
    for r,zz,thick in ((1.77,11.69,.045),(2.03,11.76,.043),(2.15,11.80,.035)):
        ring("Ceiling stepped brass band","ceiling",0,y,zz,r,thick,brass)
    for i in range(12):
        a=2*pi*i/12
        rod("Ceiling radial ornament","ceiling",(1.73*cos(a),y+1.73*sin(a),11.64),(2.05*cos(a),y+2.05*sin(a),11.79),.037,brass)
    for i in range(8):
        a=2*pi*i/8
        ellipsoid("Ceiling amber inset","ceiling",(1.92*cos(a),y+1.92*sin(a),11.65),(.13,.13,.09),ivory)
bpy.context.view_layer.update()
assert before=={o.name:fingerprint(o) for o in scene.objects if protected(o)},"Original geometry or light modified"
meshes=[o for o in scene.objects if o.type=="MESH"];new=[o for o in meshes if o.name.startswith("Decor D ")]
assert all(o.data.materials and len(o.data.vertices)>0 for o in meshes)
assert len(new)==sum(created.values()) and len(shelf_groups)==54 and len(table_groups)==11
for o in new:
    for v in o.data.vertices:
        x,y,z=o.matrix_world@v.co
        assert all(math.isfinite(c) for c in (x,y,z)) and abs(x)<18 and abs(y)<20 and 0<=z<=12
assert scene.render.engine=="CYCLES" and scene.cycles.samples==24 and scene.cycles.use_denoising
assert (scene.render.resolution_x,scene.render.resolution_y)==(960,540)
report={"pass":"D","baseline_run":48860906127,"created":dict(created),"mesh_count":len(meshes),"protected_count":len(before),"protected_unchanged":True,"material_coverage":len(meshes),"bottles":bottle_count,"bar_glasses":bar_glasses,"decorated_tables":len(table_groups),"shelf_slots":len(shelf_groups),"clearance_method":"Per-slot shelf bounds, tabletop radius and room bounds; not comprehensive collision/sightline proof","new_materials":[m.name for m in bpy.data.materials if m.name.startswith("Decor D ")],"renders":{}}
scene.camera=bpy.data.objects["front"]
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-D.blend"))
(out/"report.json").write_text(json.dumps(report,indent=2))
for name in ("front","reverse","bar_overview"):
    scene.camera=bpy.data.objects[name];scene.render.filepath=str(out/(name+".png"))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    report["renders"][name]={"seconds":time.monotonic()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (out/"report.json").write_text(json.dumps(report,indent=2))
