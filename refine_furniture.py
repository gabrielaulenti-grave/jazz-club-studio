"""Pass B — geometry-only refinement of the approved Pass A physical scene."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin,cos,pi
out=Path("furniture-output").resolve();out.mkdir(exist_ok=True)
scene=bpy.context.scene
def family(o):return o.name.split(".")[0]
targets={"Chair seat","Chair leg","Chair back post","Chair back rail","Bar stool seat","Bar stool pedestal","Lamp stem","Table lamp shade"}
def protected(o):return o.type in {"CAMERA","LIGHT"} or (o.type=="MESH" and family(o) not in targets and not o.name.startswith("Furniture B "))
def fingerprint(o):
    d=[o.type,[list(r) for r in o.matrix_world]]
    if o.type=="MESH":
        d += [[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type,m.show_render,[(k,getattr(m,k)) for k in ("width","segments","thickness","offset","keep_sharp") if hasattr(m,k)]) for m in o.modifiers]]
    if o.type=="CAMERA":d += [o.data.lens,o.data.sensor_width,o.data.sensor_height,o.data.shift_x,o.data.shift_y]
    if o.type=="LIGHT":d += [o.data.energy,list(o.data.color),o.data.type]
    return hashlib.sha256(json.dumps(d).encode()).hexdigest()
bpy.context.view_layer.update()
before={o.name:fingerprint(o) for o in scene.objects if protected(o)}
old={k:sorted([o for o in scene.objects if o.type=="MESH" and family(o)==k],key=lambda o:o.name) for k in targets}
assert {k:len(v) for k,v in old.items()}=={"Chair seat":22,"Chair leg":88,"Chair back post":44,"Chair back rail":22,"Bar stool seat":3,"Bar stool pedestal":3,"Lamp stem":11,"Table lamp shade":11}
mat=bpy.data.materials
wood=mat["Walnut"];leather=mat["Dark leather"];brass=mat["Antique brass"];velvet=mat["Burgundy velvet"];amber=mat["Amber shade"]
created=Counter(); groups=[]
def finish(o,kind,material):
    o.name="Furniture B "+o.name;o.data.materials.append(material)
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
# Generate all chairs using original centers and orientation; no randomized placement.
for o in old["Chair seat"]:
    x,y,z=o.location;angle=o.rotation_euler.z;c=cos(angle);s=sin(angle)
    def p(a,b,h):return (x+a*c-b*s,y+a*s+b*c,h)
    parts=[]
    parts.append(lathe("Chair seat frame","chair",(x,y,1.43),[(.48,-.07),(.60,-.04),(.65,0),(.65,.055),(.60,.08)],wood))
    parts.append(lathe("Chair padded seat","chair",(x,y,1.50),[(.57,-.015),(.62,.015),(.63,.07),(.58,.11),(.40,.13),(.04,.135)],leather))
    for a in (-1,1):
        for b in (-1,1):
            pts=[p(a*(.48+.045*(1-t)),b*(.48+.045*(1-t)),.06+1.38*t) for t in [i/12 for i in range(13)]]
            parts.append(tube("Chair tapered leg","chair",pts,[.035+.027*i/12 for i in range(13)],wood))
    # Smooth outer horseshoe and nested inner curved splat, bentwood style.
    pts=[p(.52*cos(pi*i/48),.52+.08*sin(pi*i/48),1.49+1.57*sin(pi*i/48)) for i in range(49)]
    parts.append(tube("Chair bentwood outer loop","chair",pts,[.063]*len(pts),wood))
    pts=[p(.30*cos(pi*i/32),.56+.045*sin(pi*i/32),1.53+1.16*sin(pi*i/32)) for i in range(33)]
    parts.append(tube("Chair curved inner splat","chair",pts,[.049]*len(pts),wood))
    pts=[p(.50*cos(2*pi*i/48),.50*sin(2*pi*i/48),.73) for i in range(48)]
    parts.append(tube("Chair stretcher ring","chair",pts,[.043]*48,wood,True))
    groups.append((x,y,parts))
# Three stools: contoured seat, brass turned pedestal, weighted base and ring footrest.
for o in old["Bar stool seat"]:
    x,y,z=o.location
    lathe("Stool padded velvet","stool",(x,y,2.4),[(.51,-.105),(.61,-.07),(.65,0),(.61,.09),(.47,.13),(.03,.145)],velvet)
    lathe("Stool seat rim","stool",(x,y,2.29),[(.47,-.055),(.61,-.02),(.62,.03),(.51,.055)],brass)
    lathe("Stool turned pedestal","stool",(x,y,0),[(.44,.015),(.49,.055),(.44,.11),(.25,.16),(.14,.27),(.10,.40),(.095,1.92),(.14,2.12),(.25,2.25)],brass)
    pts=[(x+.40*cos(2*pi*i/48),y+.40*sin(2*pi*i/48),.80) for i in range(48)]
    tube("Stool footrest","stool",pts,[.045]*48,brass,True)
    for a in (0,2*pi/3,4*pi/3):
        tube("Stool footrest brace","stool",[(x,y,.80),(x+.40*cos(a),y+.40*sin(a),.80)],[.035,.035],brass)
# Lamps: same centers, height and POINT positions; open pleated shades with trim.
for o in old["Table lamp shade"]:
    x,y,z=o.location
    lathe("Lamp stepped brass base","lamp",(x,y,2.63),[(.17,0),(.19,.025),(.16,.05),(.10,.075),(.065,.12),(.045,.20),(.042,.30),(.08,.34)],brass)
    lathe("Lamp decorative stem","lamp",(x,y,2.90),[(.055,-.08),(.065,-.03),(.04,.02),(.045,.13),(.07,.17)],brass)
    n=64;m=12;verts=[]
    for j in range(m+1):
        t=j/m
        for i in range(n):
            a=2*pi*i/n;r=.30-.13*t+.012*sin(pi*t)*cos(16*a)
            verts.append((x+r*cos(a),y+r*sin(a),2.99+.38*t))
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m) for i in range(n)]
    sh=mesh("Lamp pleated amber shade","lamp",verts,faces,amber);mod=sh.modifiers.new("Shade thickness","SOLIDIFY");mod.thickness=.012
    for r,h in ((.30,2.99),(.17,3.37)):
        pts=[(x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n),h) for i in range(n)]
        tube("Lamp shade brass trim","lamp",pts,[.012]*n,brass,True)
    lathe("Lamp finial","lamp",(x,y,3.37),[(.035,0),(.045,.025),(.03,.055),(.012,.07)],brass)
# Check chair geometry against actual nearest tablecloth geometry at overlapping heights.
# At each table skirt radius, require a positive horizontal gap from the chair.
cloth=[o for o in scene.objects if o.name.startswith("Refined Tablecloth drape")]
assert len(cloth)==11
cloth_bounds=[]
for o in cloth:
    vs=[o.matrix_world@v.co for v in o.data.vertices]
    xx=(min(v.x for v in vs)+max(v.x for v in vs))/2;yy=(min(v.y for v in vs)+max(v.y for v in vs))/2
    rr=max(math.hypot(v.x-xx,v.y-yy) for v in vs)+.008
    cloth_bounds.append((xx,yy,rr,min(v.z for v in vs)-.008,max(v.z for v in vs)+.008))
bpy.context.view_layer.update()
gaps=[]
for x,y,parts in groups:
    xx,yy,rr,lo,hi=min(cloth_bounds,key=lambda c:math.hypot(c[0]-x,c[1]-y))
    gap=min((math.hypot(v.x-xx,v.y-yy)-rr for o in parts for v in (o.matrix_world@p.co for p in o.data.vertices) if lo-.03<=v.z<=hi+.03),default=10)
    gaps.append(gap)
assert min(gaps)>0,("chair/tablecloth clearance",min(gaps))
removed={k:len(v) for k,v in old.items()}
for arr in old.values():
    for o in arr:bpy.data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
after={o.name:fingerprint(o) for o in scene.objects if protected(o)}
assert before==after,"Protected geometry or lighting changed"
assert not any(family(o) in targets for o in scene.objects)
meshes=[o for o in scene.objects if o.type=="MESH"]
assert all(o.data.materials and len(o.data.vertices)>0 for o in meshes)
assert all(math.isfinite(c) for o in meshes if o.name.startswith("Furniture B ") for v in o.data.vertices for c in v.co)
assert scene.render.engine=="CYCLES" and scene.cycles.samples==24 and scene.cycles.use_denoising
assert (scene.render.resolution_x,scene.render.resolution_y)==(960,540)
report={"pass":"B","baseline_run":48856991491,"removed":removed,"created":dict(created),"mesh_count":len(meshes),"protected_count":len(before),"protected_unchanged":True,"material_coverage":len(meshes),"min_chair_tablecloth_horizontal_gap_ft":min(gaps),"clearance_method":"Conservative skirt radius and chair vertices at overlapping heights; not general collision proof","renders":{}}
scene.camera=bpy.data.objects["front"]
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-B.blend"))
(out/"report.json").write_text(json.dumps(report,indent=2))
for name in ("front","reverse","elevated"):
    scene.camera=bpy.data.objects[name];scene.render.filepath=str(out/(name+".png"))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    report["renders"][name]={"seconds":time.monotonic()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (out/"report.json").write_text(json.dumps(report,indent=2))
