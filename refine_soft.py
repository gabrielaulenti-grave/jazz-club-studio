"""Pass A: non-destructive relative to the archived physical baseline."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin, cos, pi, exp
out=Path("refined-output").resolve();out.mkdir(exist_ok=True)
scene=bpy.context.scene
def family(o):
    return o.name.split(".")[0]
targets={"Banquette seat","Banquette back","Curtain fold","Tablecloth"}
def protected(o):
    return o.type=="CAMERA" or o.type=="LIGHT" or (o.type=="MESH" and family(o) not in targets and not o.name.startswith("Refined "))
def fingerprint(o):
    data=[o.type,[list(r) for r in o.matrix_world]]
    if o.type=="MESH":
        data += [[list(v.co) for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons], [m.name if m else None for m in o.data.materials]]
    if o.type=="CAMERA":data += [o.data.lens,o.data.sensor_width,o.data.sensor_height,o.data.shift_x,o.data.shift_y]
    if o.type=="LIGHT":data += [o.data.energy,list(o.data.color)]
    return hashlib.sha256(json.dumps(data).encode()).hexdigest()
bpy.context.view_layer.update()
before={o.name:fingerprint(o) for o in scene.objects if protected(o)}
old={k:sorted([o for o in scene.objects if o.type=="MESH" and family(o)==k],key=lambda o:o.name) for k in targets}
assert {k:len(v) for k,v in old.items()}=={"Banquette seat":2,"Banquette back":2,"Curtain fold":25,"Tablecloth":11}
velvet=old["Banquette seat"][0].data.materials[0];linen=old["Tablecloth"][0].data.materials[0]
wood=bpy.data.materials["Walnut horizontal"]
created=Counter()
def finish(o,kind,mat,smooth=False):
    o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=smooth
    created[kind]+=1
    return o
def mesh(name,kind,verts,faces,mat,thick=0):
    m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces)
    assert not m.validate(verbose=True),name+" invalid topology"
    m.update();o=bpy.data.objects.new("Refined "+name,m);scene.collection.objects.link(o)
    finish(o,kind,mat,True)
    if thick:
        mod=o.modifiers.new("Fabric thickness","SOLIDIFY");mod.thickness=thick;mod.offset=0
    return o
def rounded(name,kind,loc,size,mat,radius):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name="Refined "+name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    finish(o,kind,mat)
    b=o.modifiers.new("Soft rounded edges","BEVEL");b.width=radius;b.segments=5
    b=o.modifiers.new("Weighted normals","WEIGHTED_NORMAL");b.keep_sharp=True
    return o
def ball(name,kind,loc,size,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=loc)
    o=bpy.context.object;o.name="Refined "+name;o.dimensions=size
    return finish(o,kind,mat,True)
def grid_faces(n,m):
    return [(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)]
# Seats retain the exact original footprint and height. Separate plinth and cushion.
for o in old["Banquette seat"]:
    x,y,z=o.location;w,l,h=o.dimensions
    rounded("Banquette plinth","banquette",(x,y,.48),(w-.16,l-.12,.96),wood,.12)
    rounded("Banquette seat cushion","banquette",(x,y,1.28),(w,l,.64),velvet,.23)
# Padded back: front-facing surface with recessed diamond tuft points and covered buttons.
for o in old["Banquette back"]:
    x,y,z=o.location;w,l,h=o.dimensions;sgn=1 if x>0 else -1
    rounded("Banquette back core","banquette",(x+sgn*.065,y,z),(w-.13,l,h),velvet,.12)
    lo=y-l/2+.10;hi=y+l/2-.10;bottom=z-h/2+.10;top=z+h/2-.10
    pitch=(hi-lo)/round((hi-lo)/.85)
    pts=[(lo+pitch*(i+.5+(j%2)*.5),bottom+(j+1)*(top-bottom)/4) for j in range(3) for i in range(round((hi-lo)/.85)) if lo+pitch*(i+.5+(j%2)*.5)<hi-.10]
    def face_x(yy,zz):
        # Recessed buttons return to the original backrest plane; padded cells project inward.
        dent=max((exp(-((yy-a)**2+(zz-b)**2)/.023) for a,b in pts),default=0)
        edge=min(1,(yy-lo)/.15,(hi-yy)/.15,(zz-bottom)/.15,(top-zz)/.15)
        return x-sgn*(w/2+.035+.13*max(0,edge)*(1-dent))
    n=round(l/.075);m=32
    verts=[(face_x(lo+(hi-lo)*i/n,bottom+(top-bottom)*j/m),lo+(hi-lo)*i/n,bottom+(top-bottom)*j/m) for j in range(m+1) for i in range(n+1)]
    faces=grid_faces(n,m)
    if sgn>0:faces=[tuple(reversed(f)) for f in faces]
    mesh("Banquette tufted back","banquette",verts,faces,velvet,.055)
    for yy,zz in pts:
        ball("Banquette covered button","banquette",(face_x(yy,zz)-sgn*.018,yy,zz),(.065,.115,.115),velvet)
# Backdrop remains inside the former curtain envelope (x +/-11.74, y approx 19.31–19.79).
n=480;m=40;verts=[]
for j in range(m+1):
    t=j/m
    for i in range(n+1):
        u=i/n;x=-11.70+23.40*u
        phase=2*pi*(24*u+.12*sin(pi*t)+.04*sin(6*pi*u))
        y=19.55+.17*cos(phase)+.035*cos(2*phase+.4)
        z=1.42+10.32*t+.025*sin(phase)*(1-t)
        verts.append((x,y,z))
mesh("Curtain continuous pleats","curtain",verts,grid_faces(n,m),velvet,.035)
# Scalloped valance and gathered sides remain within the stage's rear strip.
n=240;m=14;verts=[]
for j in range(m+1):
    t=j/m
    for i in range(n+1):
        u=i/n;x=-11.70+23.40*u
        hem=10.45-.47*(.5-.5*cos(2*pi*5*u))
        verts.append((x,19.20+.045*sin(2*pi*32*u)+.07*sin(pi*t),hem+(11.72-hem)*t))
mesh("Curtain scalloped valance","curtain",verts,grid_faces(n,m),velvet,.035)
for sign in (-1,1):
    n=40;m=38;verts=[]
    for j in range(m+1):
        t=j/m; width=.55+.43*abs(2*t-1)
        for i in range(n+1):
            u=i/n;x=sign*(11.65-width*u)
            verts.append((x,19.15+.075*cos(2*pi*5*u+.5*sin(pi*t)),1.45+10.25*t))
    mesh("Curtain side gather","curtain",verts,grid_faces(n,m),velvet,.035)
# Fabric surface: planar top, rounded shoulder and a folded hem.
# Max radius 1.32 ft, below the nominal 1.375 ft chair-seat clearance.
for idx,o in enumerate(old["Tablecloth"]):
    x,y,z=o.location;radius=o.dimensions.x/2;top=z+o.dimensions.z/2
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=radius-.025,depth=.16,location=(x,y,top-.085))
    obj=bpy.context.object;obj.name="Refined Tabletop";finish(obj,"tablecloth",wood)
    n=96;rings=20;verts=[(x,y,top+.015)]
    for j in range(1,rings+1):
        t=j/rings
        for i in range(n):
            a=2*pi*i/n
            if t<=.6:r=radius*t/.6;zz=top+.015
            else:
                q=(t-.6)/.4;fold=.5+.5*sin(10*a+idx*.71+.45*q)+.18*sin(17*a+idx)
                r=radius+.055*sin(pi*q/2)*fold;zz=top+.015-.68*q+.035*q*q*sin(10*a+idx)
            verts.append((x+r*cos(a),y+r*sin(a),zz))
    faces=[(0,1+i,1+(i+1)%n) for i in range(n)]
    for j in range(rings-1):
        a=1+j*n;b=a+n
        faces.extend((a+i,b+i,b+(i+1)%n,a+(i+1)%n) for i in range(n))
    mesh("Tablecloth drape","tablecloth",verts,faces,linen,.014)
for group in old.values():
    for o in group:bpy.data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
after={o.name:fingerprint(o) for o in scene.objects if protected(o)}
assert before==after,"Protected geometry, camera or light changed"
assert not any(family(o) in targets for o in scene.objects)
assert created["curtain"]==4 and created["tablecloth"]==22
meshes=[o for o in scene.objects if o.type=="MESH"]
assert all(o.data.materials and len(o.data.vertices)>0 for o in meshes)
assert all(math.isfinite(c) for o in meshes if o.name.startswith("Refined ") for v in o.data.vertices for c in v.co)
report={"pass":"A","baseline_run":48854428963,"removed":{k:len(v) for k,v in old.items()},"created":dict(created),"mesh_count":len(meshes),"protected_count":len(before),"protected_unchanged":True,"material_coverage":len(meshes),"renders":{}}
scene.camera=bpy.data.objects["front"]
# Preserve baseline render settings and lights.
assert scene.render.engine=="CYCLES" and scene.cycles.samples==24 and scene.cycles.use_denoising
assert (scene.render.resolution_x,scene.render.resolution_y)==(960,540)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-A.blend"))
(out/"report.json").write_text(json.dumps(report,indent=2))
for name in ("front","reverse"):
    scene.camera=bpy.data.objects[name];scene.render.filepath=str(out/(name+".png"))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    report["renders"][name]={"seconds":time.monotonic()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (out/"report.json").write_text(json.dumps(report,indent=2))
