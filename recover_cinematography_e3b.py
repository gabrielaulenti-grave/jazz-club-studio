"""Recover the E3b native scene from E3a and the original render manifest, without ray tracing."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin,cos,pi
out=Path("cinema-e3b-recovered").resolve();out.mkdir(exist_ok=True)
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
import sys,os,shutil
sys.path.insert(0,str(Path.cwd()))
from mathutils import Matrix
from performance_calibration import apply_cue
from exr_pipeline import color_config
baseline=json.loads(Path("baseline/report.json").read_text())
source=Path("recovered")
report=json.loads((source/"report.json").read_text())
assert baseline["pass"]=="E3a" and report["pass"]=="E3b"
assert report["baseline_run"]==48900363653 and report["raytrace_count"]==5
assert set(report["masters"])=={"stage_clear","stage_low_haze","lilly_closeup","pianist_cutaway","stage_fullhd"}
for file in source.iterdir():
    if file.is_file() and file.suffix in (".exr",".png"):
        shutil.copy2(file,out/file.name)
for v in report["masters"].values():
    p=out/v["master"]["file"]
    assert hashlib.sha256(p.read_bytes()).hexdigest()==v["master"]["sha256"]
report["recovery"]={"source_run":48904657863,"source_artifact":16586263068,"additional_raytraces":0,"recovery_revision":os.environ.get("GITHUB_SHA","local")}
def checkpoint():
    (out/"report.json").write_text(json.dumps(report,indent=2))
checkpoint()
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

# The earlier fingerprint used evaluated world matrices even for objects
# hidden from the dependency graph. Capture both authored and evaluated
# transforms, and compare the same visibility state rather than ignoring haze.
def authored(o):
    return {"basis":[list(row) for row in o.matrix_basis],
            "location":list(o.location),"scale":list(o.scale),"rotation_mode":o.rotation_mode,
            "rotation_euler":list(o.rotation_euler),"rotation_quaternion":list(o.rotation_quaternion),
            "parent":o.parent.name if o.parent else None}
def detail(o):
    return {"fingerprint":fingerprint(o),"world":[list(row) for row in o.matrix_world],
            "authored":authored(o),"hidden_viewport":o.hide_viewport,"hidden_render":o.hide_render}
changed={lilly.name,piano.name}
original={o.name:detail(o) for o in scene.objects if protected(o)}
assert haze.hide_viewport and haze.hide_render and scene["haze_density"]==0
# Force evaluation at zero density. The volume's physical geometry is still
# protected, and its material must be identical at the original density.
haze.hide_viewport=False;haze.hide_render=False
scene.update_tag();bpy.context.view_layer.update()
scene.frame_set(scene.frame_current);bpy.context.view_layer.update()
normalized={o.name:detail(o) for o in scene.objects if protected(o)}
report["recovery"]["activation_differences"]={n:{"before":original[n],"after":normalized[n]} for n in original if original[n]!=normalized[n]}
# Activation must not change authored transforms or geometry of ANY object.
# Compare every unrelated object exactly; the only permitted activation
# difference is the optional volume's visibility/evaluated matrix cache.
activation=report["recovery"]["activation_differences"]
checkpoint()
assert set(activation)<= {haze.name},activation
assert original[haze.name]["authored"]==normalized[haze.name]["authored"]
assert normalized[haze.name]["world"]==normalized[haze.name]["authored"]["basis"]
# Record the active zero-density shader state, not a stale hidden driver value.
material_before={n:mat_signature(m) for n,m in materials.items()}
for n,key in ((lilly.name,"lilly_closeup"),(piano.name,"pianist_cutaway")):
    o=bpy.data.objects[n];v=report["masters"][key]
    assert v["camera"]==n
    o.matrix_world=Matrix(v["camera_matrix"])
    o.data.lens=v["lens_mm"];o.data.dof.use_dof=v["dof"]
    o.data.dof.aperture_fstop=v["fstop"];o.data.dof.focus_distance=v["focus_distance"]
bpy.context.view_layer.update()
def verify_cameras():
    for n,key in ((lilly.name,"lilly_closeup"),(piano.name,"pianist_cutaway")):
        o=bpy.data.objects[n];v=report["masters"][key]
        err=max(abs(a-b) for row,expected in zip(o.matrix_world,v["camera_matrix"]) for a,b in zip(row,expected))
        assert err<1e-5,(n,err)
        assert abs(o.data.lens-v["lens_mm"])<1e-5 and abs(o.data.dof.focus_distance-v["focus_distance"])<1e-5
        assert abs(o.data.dof.aperture_fstop-v["fstop"])<1e-5 and o.data.dof.use_dof==v["dof"]
verify_cameras()
set_haze(density)
scene.camera=front
scene.render.resolution_x=960;scene.render.resolution_y=540;scene.render.resolution_percentage=100
scene.cycles.samples=24;scene.view_settings.exposure=1;scene.view_settings.look=look
scene["cinema_default"]="E3b +1 EV, standard AgX, low haze (provisional)"
scene["exr_pipeline_api"]="exr_pipeline.py"
scene["cinema_look_api"]="cinema_cues.py (historical E3a presets); E3b candidate stored in native scene"
scene.render.image_settings.file_format="OPEN_EXR";scene.render.image_settings.color_depth="16";scene.render.image_settings.color_mode="RGB";scene.render.image_settings.exr_codec="ZIP"
bpy.context.view_layer.update()
after={o.name:detail(o) for o in scene.objects if protected(o)}
assert set(after)==set(normalized)
report["recovery"]["legacy_check_differences"]={n:{"before":before[n],"after":after[n]["fingerprint"],"before_world":original[n]["world"],"after_world":after[n]["world"]} for n in before if n not in changed and before[n]!=after[n]["fingerprint"]}
unexpected={n:{"before":normalized[n],"after":after[n]} for n in normalized if n not in changed and normalized[n]!=after[n]}
report["recovery"]["normalized_check_differences"]=unexpected
checkpoint()
assert not unexpected,unexpected
assert rig_before=={n:light_sig(o) for n,o in lights.items()}
assert energy_before==energy()
assert dim_before=={k:scene[k] for k in scene.keys() if k.startswith("dim_")}==report["dim_levels"]
# Compare shader graph at matching density while volume is visible.
scene["haze_density"]=0.0
scene.update_tag();scene.frame_set(scene.frame_current);bpy.context.view_layer.update()
mdiff=[n for n,m in materials.items() if mat_signature(m)!=material_before[n]]
report["recovery"]["material_differences"]=mdiff;checkpoint()
assert not mdiff,mdiff
set_haze(density)
assert world==scene.world and world_driver_before==[driver_sig(fc) for fc in world.node_tree.animation_data.drivers]
assert not any(o.name.startswith("E3 TEST ") for o in scene.objects)
verify_cameras()
# The recovery runner installs the same verified Blender distribution. Record
# its OCIO files without claiming this was measured in the original run.
config=Path(os.environ["RECOVERY_OCIO_CONFIG"])
assert config.is_file()
report["recovery"]["ocio_config"]={"path":str(config),"sha256":hashlib.sha256(config.read_bytes()).hexdigest(),"blender":bpy.app.version_string}
assert bpy.app.version_string==report["color_config"]["blender"]
report.update({"original_geometry_and_canonical_cameras_unchanged":True,"original_materials_unchanged":True,"lighting_unchanged":True,"temporary_proxies_removed":True,"native_preview_resolution":[960,540]})
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-E3b.blend"))
checkpoint()
print("Recovery complete; no new Cycles renders.")
