"""Render one requested storyboard frame; never modify the native baseline."""
import bpy, json, math, time, sys, hashlib
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()))
sys.path.insert(0,str(Path.cwd()/"studio"))
from layout import catalog, apply
from performance_cues import set_levels
from stage_blocking import PERFORMERS
from performance_calibration import BALANCED
from microphone import add_microphone

def exact(obj,keys):
    if not isinstance(obj,dict) or set(obj)!=set(keys):raise ValueError("Unexpected shot fields")
def number(v,lo,hi):
    if type(v) not in (int,float) or not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Invalid numeric setting")
def validate(p):
    exact(p,["schema","id","name","layout","camera","lights","exposure","haze","standins"])
    if p["schema"]!=1 or not isinstance(p["id"],str) or not __import__("re").fullmatch(r"[a-zA-Z0-9-]{8,64}",p["id"]):raise ValueError("Invalid shot ID")
    if not isinstance(p["name"],str) or not 1<=len(p["name"])<=100:raise ValueError("Invalid shot name")
    if type(p["standins"]) is not bool:raise ValueError("Invalid stand-in setting")
    c=p["camera"];exact(c,["position","yaw","pitch","lens","dof","fstop","focus"])
    if not isinstance(c["position"],list) or len(c["position"])!=3:raise ValueError("Invalid camera position")
    for v,lo,hi in zip(c["position"],[-17.5,-19.5,.2],[17.5,19.5,11.8]):number(v,lo,hi)
    for k,lo,hi in [("yaw",-180,180),("pitch",-89,89),("lens",12,200),("fstop",.7,32),("focus",.2,80)]:number(c[k],lo,hi)
    if type(c["dof"]) is not bool:raise ValueError("Invalid depth of field")
    exact(p["lights"],BALANCED)
    for v in p["lights"].values():number(v,0,1)
    number(p["exposure"],-3,3);number(p["haze"],0,.005)

def proxies(blocking=None):
    blocking=blocking or {}
    # Simple neutral performers for scale, eye line and light only, not final likenesses.
    def mat(n,color):
        m=bpy.data.materials.new("Shot proxy "+n);m.use_nodes=True
        q=m.node_tree.nodes.get("Principled BSDF")
        q.inputs["Base Color"].default_value=(*color,1);q.inputs["Roughness"].default_value=.65
        return m
    fabric=mat("fabric",(.025,.023,.028))
    def ellipsoid(name,loc,scale,m,heading):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc)
        o=bpy.context.object;o.name="Shot proxy "+name;o.scale=scale;o.rotation_euler.z=heading;o.data.materials.append(m)
        for poly in o.data.polygons:poly.use_smooth=True
    for n,v in PERFORMERS.items():
        if n in blocking and blocking[n] is None:continue
        x,y,z=blocking.get(n,v["head"]);a=math.radians(v["heading"])
        def pos(dx,dy,dz):return (x+dx*math.cos(a)-dy*math.sin(a),y+dx*math.sin(a)+dy*math.cos(a),z+dz)
        skin=mat(n+" skin",v["skin"]);hair=mat(n+" hair",v["hair"])
        w=.44 if n in ("lilly","pianist") else .57
        for label,offset,scale,m in [("head",(0,0,0),(.30,.26,.39),skin),("hair",(0,.055,.17),(.315,.285,.265),hair),("nose",(0,-.24,-.025),(.063,.093,.083),skin),("neck",(0,0,-.42),(.13,.13,.2),skin),("torso",(0,0,-.98),(w,.25,.54),fabric),("hips",(0,0,-1.6),(.4,.24,.29),fabric)]:
            ellipsoid(n+" "+label,pos(*offset),scale,m,a)
        for side in (-1,1):
            ellipsoid(n+" arm",pos(side*(w+.09),0,-.99),(.12,.13,.40),fabric,a)
            if v["seated"]:
                ellipsoid(n+" thigh",pos(side*.17,-.33,-1.76),(.17,.41,.16),fabric,a)
                ellipsoid(n+" shin",pos(side*.17,-.66,-2.35),(.14,.15,.61),fabric,a)
            else:
                top=z-1.72;bottom=1.60
                ellipsoid(n+" leg",pos(side*.17,0,(top+bottom)/2-z),(.16,.17,(top-bottom)/2),fabric,a)

def main():
    args=sys.argv[sys.argv.index("--")+1:]
    p=json.loads(Path(args[0]).read_text());validate(p)
    out=Path(args[1]).resolve();out.mkdir(parents=True,exist_ok=True)
    scene=bpy.context.scene
    result=apply(catalog(),p["layout"])
    mic=add_microphone()
    c=p["camera"];yaw,pitch=map(math.radians,[c["yaw"],c["pitch"]])
    forward=Vector((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
    d=bpy.data.cameras.new("Storyboard preview");o=bpy.data.objects.new("Storyboard preview",d);scene.collection.objects.link(o)
    o.location=c["position"];o.rotation_euler=forward.to_track_quat("-Z","Y").to_euler()
    d.type="PERSP";d.sensor_fit="HORIZONTAL";d.sensor_width=36;d.lens=c["lens"]
    d.dof.use_dof=c["dof"];d.dof.aperture_fstop=c["fstop"];d.dof.focus_distance=c["focus"];d.dof.aperture_blades=9
    scene.camera=o
    set_levels(scene,**p["lights"])
    scene.view_settings.exposure=p["exposure"]
    scene["haze_density"]=p["haze"]
    haze=bpy.data.objects["E3 Optional haze"];haze.hide_render=haze.hide_viewport=p["haze"]==0
    if p["standins"]:proxies(json.loads(args[2]) if len(args)>2 else None)
    scene.update_tag();scene.frame_set(scene.frame_current);bpy.context.view_layer.update()
    assert all(abs(scene["dim_"+k]-v)<1e-6 for k,v in p["lights"].items())
    scene.render.resolution_x=640;scene.render.resolution_y=360;scene.render.resolution_percentage=100
    scene.cycles.samples=12;scene.cycles.use_denoising=True;scene.cycles.use_adaptive_sampling=True
    scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGB";scene.render.image_settings.color_depth="8"
    scene.render.filepath=str(out/"preview.png")
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    image=out/"preview.png";assert image.stat().st_size>0
    (out/"preview.json").write_text(json.dumps({"id":p["id"],"name":p["name"],"shot":p,"resolution":[640,360],"samples":12,"render_seconds":time.monotonic()-t,"sha256":hashlib.sha256(image.read_bytes()).hexdigest(),"layout_objects_changed":result["changed_objects"],"temporary_standins":p["standins"],"microphone":mic},indent=2))
if __name__=="__main__":main()
