"""Pass C — instrument geometry refinement, preserving approved Pass B scene."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin,cos,pi
out=Path("instrument-output").resolve();out.mkdir(exist_ok=True)
scene=bpy.context.scene
def family(o):return o.name.split(".")[0]
def target(o):return o.type=="MESH" and family(o).startswith(("Grand piano","Piano ","Bench leg","Bass drum","Tom drum","Cymbal"))
def protected(o):return o.type in {"CAMERA","LIGHT"} or (o.type=="MESH" and not target(o) and not o.name.startswith("Instrument C "))
def fingerprint(o):
    d=[o.type,[list(r) for r in o.matrix_world]]
    if o.type=="MESH":
        d += [[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type,m.show_render,[(k,getattr(m,k)) for k in ("width","segments","thickness","offset","keep_sharp") if hasattr(m,k)]) for m in o.modifiers]]
    if o.type=="CAMERA":d += [o.data.lens,o.data.sensor_width,o.data.sensor_height,o.data.shift_x,o.data.shift_y]
    if o.type=="LIGHT":d += [o.data.energy,list(o.data.color),o.data.type]
    return hashlib.sha256(json.dumps(d).encode()).hexdigest()
bpy.context.view_layer.update()
before={o.name:fingerprint(o) for o in scene.objects if protected(o)}
old=[o for o in scene.objects if target(o)]
assert sum(family(o)=="Piano keyboard white key" for o in old)==52
assert sum(family(o)=="Bass drum" for o in old)==1
assert sum(family(o)=="Cymbal" for o in old)==3
mat=bpy.data.materials
wood=mat["Walnut"];leather=mat["Dark leather"];brass=mat["Antique brass"];velvet=mat["Burgundy velvet"];amber=mat["Amber shade"]
created=Counter(); groups=[]
def finish(o,kind,material):
    o.name="Instrument C "+o.name;o.data.materials.append(material)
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
# Stage height and all anchor positions follow build.py v0.7.
z=1.54
black=mat["Piano lacquer"];ivory=mat["Ivory"];chrome=mat["Chrome"]
spruce=mat["Soundboard"];shell=mat["Champagne sparkle"];head=mat["Drum head"];bronze=mat["Cymbal bronze"]
def box(name,kind,loc,size,material,r=.02):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    finish(o,kind,material)
    for p in o.data.polygons:p.use_smooth=False
    if r:
        m=o.modifiers.new("Edge radius","BEVEL");m.width=r;m.segments=3
        m=o.modifiers.new("Weighted normals","WEIGHTED_NORMAL");m.keep_sharp=True
    return o
def rod(name,kind,a,b,r,material,r2=None):
    return tube(name,kind,[a,b],[r,r if r2 is None else r2],material,n=16)
def ring(name,kind,center,axis,r,thick,material):
    a=Vector(axis).normalized();u=a.cross(Vector((1,0,0)) if abs(a.x)<.9 else Vector((0,1,0))).normalized();v=a.cross(u)
    p=Vector(center);pts=[p+r*(cos(2*pi*i/64)*u+sin(2*pi*i/64)*v) for i in range(64)]
    return tube(name,kind,pts,[thick]*64,material,True)
# Keep the straight keyboard edge, interpolate only the curved tail.
base=[(-5,13),(-5,14.6),(-5.25,15.4),(-5.6,16),(-5.55,16.7),(-5.8,17.45),(-6.35,17.9),(-7.15,18),(-8.05,17.9),(-8.85,17.55),(-9.45,16.95),(-9.8,16.1),(-10,15),(-10,13)]
outline=[]
for i in range(len(base)-1):
    p0=Vector(base[max(0,i-1)]);p1=Vector(base[i]);p2=Vector(base[i+1]);p3=Vector(base[min(len(base)-1,i+2)])
    for k in range(6):
        t=k/6
        p=.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)
        outline.append((max(-10,min(-5,p.x)),max(13,min(18,p.y))))
outline.append(base[-1])
# Solid base and thin rim around an actual open cavity, rather than a filled block.
def piano_plate(name,points,low,high,material,slope=0):
    n=len(points);verts=[(x,y,z+h+slope*(x+10)) for h in (low,high) for x,y in points]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=mesh(name,"piano",verts,faces,material)
    for p in o.data.polygons:p.use_smooth=False
    m=o.modifiers.new("Rounded case edge","BEVEL");m.width=.035;m.segments=3
    return o
def inset(scale):return [(-7.5+(x+7.5)*scale,15.5+(y-15.5)*scale) for x,y in outline]
piano_plate("Piano bottom case",outline,2.13,2.30,black)
piano_plate("Piano spruce soundboard",inset(.91),2.30,2.36,spruce)
n=len(outline);inner=inset(.92)
verts=[(x,y,z+h) for h,pts in ((2.30,outline),(2.90,outline),(2.90,inner),(2.30,inner)) for x,y in pts]
faces=[(j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i) for j in range(4) for i in range(n)]
o=mesh("Piano curved cabinet rim","piano",verts,faces,black)
m=o.modifiers.new("Rolled lacquer edge","BEVEL");m.width=.025;m.segments=3
piano_plate("Piano raised lid",outline,3.00,3.10,black,.36)
rod("Piano lid prop","piano",(-5.9,15.35,z+2.38),(-5.9,15.35,z+3.00+4.1*.36),.043,black)
# Visible cast frame braces, bridge and simplified grouped strings (not a full action).
for a,b in [((-9.45,13.48),(-9.15,16.5)),((-9.15,16.5),(-7.15,17.52)),((-7.15,17.52),(-5.72,14.75)),((-9.45,13.48),(-5.72,14.75))]:
    rod("Piano cast frame","piano",(*a,z+2.45),(*b,z+2.45),.065,brass)
rod("Piano bridge","piano",(-9.25,15.35,z+2.42),(-6.1,15.75,z+2.42),.045,spruce)
for i in range(36):
    t=i/35;x=-9.35+3.7*t
    yend=16.3+1.12*sin(pi*t)
    rod("Piano visible string","piano",(x,13.48,z+2.48),(-8.98+2.85*t,yend,z+2.48),.009,brass if i<9 else chrome)
# 88-key keyboard in A0–C8 pattern: 52 white, 36 black.
box("Piano keybed","piano",(-7.5,12.78,z+2.55),(4.93,.70,.20),black,.035)
box("Piano fallboard","piano",(-7.5,13.15,z+2.80),(4.82,.15,.30),black,.025)
for x in (-9.88,-5.12):box("Piano cheek block","piano",(x,12.78,z+2.69),(.15,.66,.24),black,.025)
for i in range(52):
    x=-9.79+i*4.58/52
    box("Piano white key","piano",(x,12.76,z+2.68),(4.58/52-.006,.52,.075),ivory,.004)
    if i%7 in (0,2,3,5,6) and i<51:
        box("Piano black key","piano",(x+4.58/104,12.89,z+2.75),(.048,.32,.065),black,.006)
for x,y in [(-9.5,13.5),(-5.5,13.5),(-7,17.3)]:
    lathe("Piano tapered leg","piano",(x,y,z),[(.13,.16),(.15,.23),(.12,.38),(.16,1.58),(.24,1.91),(.28,2.13)],black)
    lathe("Piano brass caster","piano",(x,y,z),[(.14,.025),(.18,.06),(.18,.13),(.12,.18)],brass)
for x in (-7.8,-7.2):
    rod("Piano pedal lyre","piano",(x,13.20,z+.24),(x,13.20,z+2.10),.085,black,.11)
box("Piano pedal box","piano",(-7.5,13.20,z+.28),(.88,.29,.20),black,.05)
for x in (-7.8,-7.5,-7.2):box("Piano brass pedal","piano",(x,12.99,z+.16),(.115,.44,.075),brass,.022)
box("Piano bench apron","piano",(-7.5,11.65,z+1.30),(2.34,1.12,.23),black,.05)
box("Piano bench leather cushion","piano",(-7.5,11.65,z+1.49),(2.4,1.15,.22),leather,.10)
for x in (-8.4,-6.6):
    for y in (11.25,12.05):
        rod("Piano bench tapered leg","piano",(x,y,z+.02),(x,y,z+1.25),.06,black,.095)
# Drum components use an oriented solid of revolution; separate shell, heads, hoops and lugs.
def axial(name,center,axis,profile,material,n=64):
    a=Vector(axis).normalized();u=a.cross(Vector((1,0,0)) if abs(a.x)<.9 else Vector((0,1,0))).normalized();v=a.cross(u);p=Vector(center)
    verts=[tuple(p+h*a+r*(cos(2*pi*i/n)*u+sin(2*pi*i/n)*v)) for r,h in profile for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    faces += [tuple(reversed(range(n))),tuple(range((len(profile)-1)*n,len(profile)*n))]
    return mesh(name,"drums",verts,faces,material)
def drum(label,center,axis,r,depth,finish_mat,lugs):
    p=Vector(center);a=Vector(axis).normalized();u=a.cross(Vector((1,0,0)) if abs(a.x)<.9 else Vector((0,1,0))).normalized();v=a.cross(u);d=depth/2
    axial(label+" shell",p,a,[(r*.98,-d),(r,-d+.045),(r,d-.045),(r*.98,d)],finish_mat)
    for s in (-1,1):
        end=p+s*d*a
        axial(label+" resonant head",end,a,[(r*.92,-.016),(r*.92,.016)],head)
        ring(label+" metal hoop","drums",end,a,r*.98,.035,chrome)
        for i in range(lugs):
            angle=2*pi*i/lugs;rad=cos(angle)*u+sin(angle)*v
            rod(label+" tension bolt","drums",end+rad*r*1.015,end-s*a*.19+rad*r*1.015,.018,chrome)
            rod(label+" lug casing","drums",end-s*a*.11+rad*r,end-s*a*.25+rad*r,.035,chrome)
drum("Bass drum",(8.5,14.9,z+1.045),(0,1,0),1.0,1.18,shell,10)
for x in (7.78,9.22):rod("Bass drum spur","drums",(x,14.5,z+.47),(x,14.14,z+.045),.043,chrome)
# A conventional 1940s four-piece layout: bass, two rack toms, floor tom and snare.
for label,x,y,r,h,d,ax in [("Floor tom",9.7,15.4,.68,1.49,.79,(0,0,1)),("Rack tom left",7.8,15.3,.52,2.23,.60,(0,-.18,.984)),("Rack tom right",9,15.8,.49,2.36,.56,(0,-.18,.984)),("Snare",7.1,16.3,.55,1.75,.32,(0,0,1))]:
    drum(label,(x,y,z+h),ax,r,d,chrome if label=="Snare" else shell,8)
    if label=="Floor tom":
        for i in range(3):
            a=2*pi*i/3
            rod("Floor tom leg","drums",(x+r*cos(a),y+r*sin(a),z+h-.1),(x+(r+.12)*cos(a),y+(r+.12)*sin(a),z+.04),.037,chrome)
    elif label.startswith("Rack"):
        rod("Rack tom mount","drums",(8.5,15.05,z+1.75),(x,y,z+h-.28),.055,chrome)
    else:
        rod("Snare stand","drums",(x,y,z+.06),(x,y,z+h-.17),.047,chrome)
        for i in range(3):
            a=2*pi*i/3
            rod("Snare tripod","drums",(x,y,z+.45),(x+.35*cos(a),y+.35*sin(a),z+.04),.035,chrome)
# Lathed bronze profiles: thin, curved cymbal bow, raised bell, underside.
for label,x,y,h,r in [("Crash",7,15,3.3,.78),("Ride",10.8,15.6,3.5,.85),("Hi hat",7.2,16.8,2.75,.54)]:
    rod(label+" stand","drums",(x,y,z+.06),(x,y,z+h+.08),.038,chrome)
    for i in range(3):
        a=2*pi*i/3
        rod(label+" tripod","drums",(x,y,z+.55),(x+.43*cos(a),y+.43*sin(a),z+.04),.036,chrome)
    for offset in ([0,-.09] if label=="Hi hat" else [0]):
        prof=[(.025,.12),(.11,.105),(.18,.06),(r*.56,.016),(r,.0),(r,-.015),(r*.56,.001),(.18,.045),(.11,.09),(.025,.105)]
        # Orient profile from inside to outside and back; capped central hole is hidden by fastener.
        axial(label+" bronze cymbal",(x,y,z+h+offset),(0,0,1),prof,bronze)
    lathe(label+" wing fastener","drums",(x,y,z+h+.11),[(.045,0),(.055,.025),(.04,.055)],chrome)
box("Hi hat pedal","drums",(7.2,17.06,z+.08),(.17,.42,.10),chrome,.025)
box("Bass pedal","drums",(8.5,15.73,z+.08),(.19,.42,.09),chrome,.02)
lathe("Drummer padded throne","drums",(8.5,17,z+1.57),[(.47,-.06),(.57,-.02),(.59,.045),(.54,.14),(.04,.16)],leather)
lathe("Drummer throne spindle","drums",(8.5,17,z),[(.09,.06),(.11,.40),(.085,1.31),(.15,1.51)],chrome)
for i in range(3):
    a=2*pi*i/3
    rod("Throne tripod","drums",(8.5,17,z+.43),(8.5+.40*cos(a),17+.40*sin(a),z+.04),.04,chrome)
removed=Counter(family(o) for o in old)
for o in old:bpy.data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
assert before=={o.name:fingerprint(o) for o in scene.objects if protected(o)},"Protected geometry changed"
assert not any(target(o) for o in scene.objects)
meshes=[o for o in scene.objects if o.type=="MESH"]
new=[o for o in meshes if o.name.startswith("Instrument C ")]
assert all(o.data.materials and len(o.data.vertices)>0 for o in meshes)
assert sum(o.name.startswith("Instrument C Piano white key") for o in new)==52
assert sum(o.name.startswith("Instrument C Piano black key") for o in new)==36
# Check actual new vertices against the curved stage boundary and rear curtain.
min_front=100;min_rear=100;min_side=100;min_z=100
for o in new:
    for v in o.data.vertices:
        x,y,h=o.matrix_world@v.co
        assert all(math.isfinite(c) for c in (x,y,h))
        min_front=min(min_front,y-(10+2*(x/12)**2))
        min_rear=min(min_rear,19.05-y);min_side=min(min_side,12-abs(x));min_z=min(min_z,h-z)
assert min(min_front,min_rear,min_side)>0 and min_z>=-.01,(min_front,min_rear,min_side,min_z)
assert scene.render.engine=="CYCLES" and scene.cycles.samples==24 and scene.cycles.use_denoising
assert (scene.render.resolution_x,scene.render.resolution_y)==(960,540)
report={"pass":"C","baseline_run":48858855415,"removed":dict(removed),"created":dict(created),"mesh_count":len(meshes),"protected_count":len(before),"protected_unchanged":True,"material_coverage":len(meshes),"keys":{"white":52,"black":36},"stage_clearance_ft":{"front":min_front,"rear_curtain":min_rear,"side":min_side,"deck":min_z},"clearance_method":"Raw vertex envelope relative to curved stage and conservative curtain plane; not a general collision or musician ergonomics test","renders":{}}
scene.camera=bpy.data.objects["front"]
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-C.blend"))
(out/"report.json").write_text(json.dumps(report,indent=2))
for name in ("front","reverse","stage_medium"):
    scene.camera=bpy.data.objects[name];scene.render.filepath=str(out/(name+".png"))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    report["renders"][name]={"seconds":time.monotonic()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (out/"report.json").write_text(json.dumps(report,indent=2))
