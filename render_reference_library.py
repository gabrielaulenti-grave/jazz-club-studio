"""Pass F: render approved architectural views independently, with EXR masters.
Run from repository root on the recovered E3b scene. No geometry edits.
"""
import bpy, sys, os, json, hashlib, time, resource, shutil
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from exr_pipeline import save_master,grade_master
from performance_calibration import apply_cue
VIEWS=("front","reverse","left","right","elevated","bar_overview","stage_medium")
name=sys.argv[sys.argv.index("--")+1]
assert name in VIEWS
out=Path("reference-output")/name;out.mkdir(parents=True,exist_ok=True)
base=Path("baseline")
source=json.loads((base/"report.json").read_text())
assert source["pass"]=="E3b" and source["recovery"]["additional_raytraces"]==0
assert all(source[k] for k in ("original_geometry_and_canonical_cameras_unchanged","original_materials_unchanged","lighting_unchanged","temporary_proxies_removed"))
assert source["exr_roundtrip"]["fraction_within_2_codes"]>=.995
scene=bpy.context.scene
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
config=Path(os.environ["REFERENCE_OCIO_CONFIG"])
assert config.is_file() and sha(config)==source["recovery"]["ocio_config"]["sha256"]
assert bpy.app.version_string==source["color_config"]["blender"]
assert scene.view_settings.view_transform=="AgX"
look=source["grade"]["look"];ev=source["grade"]["exposure"]
density=source["candidate_haze"]
assert ev==1.0 and abs(density-.00125)<1e-9
haze=bpy.data.objects["E3 Optional haze"]
assert not haze.hide_viewport and not haze.hide_render
assert abs(scene["haze_density"]-density)<1e-9
assert not any(o.name.startswith(("E3 TEST ","E2c TEST ")) for o in scene.objects)
assert all(bpy.data.objects.get(n) and bpy.data.objects[n].type=="CAMERA" for n in VIEWS)
apply_cue(scene,"performance_default")
scene.frame_set(scene.frame_current);bpy.context.view_layer.update()
assert {k:scene[k] for k in scene.keys() if k.startswith("dim_")}==source["dim_levels"]
def family(o):return o.name.split(".")[0]
def protected(o):return o.type in {"MESH","CAMERA"} 
def fingerprint(o):
    d=[o.type,[list(r) for r in o.matrix_world]]
    if o.type=="MESH":
        d += [[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type,m.show_render,[(k,getattr(m,k)) for k in ("width","segments","thickness","offset","keep_sharp") if hasattr(m,k)]) for m in o.modifiers]]
    if o.type=="CAMERA":d += [o.data.lens,o.data.sensor_width,o.data.sensor_height,o.data.shift_x,o.data.shift_y]
    if o.type=="LIGHT":d += [o.data.energy,list(o.data.color),o.data.type]
    return hashlib.sha256(json.dumps(d).encode()).hexdigest()
def driver_sig(fc):
    return (fc.data_path,fc.driver.expression,tuple((v.name,v.targets[0].data_path) for v in fc.driver.variables))
def light_sig(o):
    d=o.data
    return ([list(row) for row in o.matrix_world],d.type,list(d.color),getattr(d,"size",None),getattr(d,"size_y",None),getattr(d,"shadow_soft_size",None),getattr(d,"spot_size",None),getattr(d,"spot_blend",None),[driver_sig(fc) for fc in d.animation_data.drivers])
def mat_signature(m):
    def val(s):
        v=s.default_value
        return list(v) if hasattr(v,"__len__") and not isinstance(v,str) else v
    if not m.use_nodes:return [list(m.diffuse_color)]
    t=m.node_tree
    return [list(m.diffuse_color),[(n.name,n.bl_idname,[(s.identifier,val(s)) for s in n.inputs if hasattr(s,"default_value")],[(e.position,list(e.color)) for e in n.color_ramp.elements] if n.type=="VALTORGB" else []) for n in t.nodes],sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in t.links),[driver_sig(fc) for fc in t.animation_data.drivers] if t.animation_data else []]

def snapshot():
    bpy.context.view_layer.update()
    objects={o.name:{"fingerprint":fingerprint(o),"basis":[list(row) for row in o.matrix_basis],"visibility":[o.hide_viewport,o.hide_render]} for o in scene.objects if protected(o)}
    rig={o.name:light_sig(o) for o in scene.objects if o.type=="LIGHT"}
    materials={m.name:m for o in scene.objects if o.type=="MESH" for m in o.data.materials if m}
    shaders={n:hashlib.sha256(repr(mat_signature(m)).encode()).hexdigest() for n,m in materials.items()}
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    energy={o.name:o.evaluated_get(dg).data.energy for o in scene.objects if o.type=="LIGHT"}
    return {"objects":objects,"rig":rig,"shaders":shaders,"energy":energy,"dim_levels":{k:scene[k] for k in scene.keys() if k.startswith("dim_")},"haze":scene["haze_density"]}
before=snapshot()
assert len(before["rig"])==58
cam=bpy.data.objects[name];scene.camera=cam
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.cycles.samples=24
assert scene.render.engine=="CYCLES" and scene.cycles.device=="CPU" and scene.cycles.use_denoising
assert scene.cycles.denoiser=="OPENIMAGEDENOISE"
scene.view_settings.exposure=ev;scene.view_settings.look=look
scene.render.image_settings.file_format="OPEN_EXR";scene.render.image_settings.color_depth="16";scene.render.image_settings.color_mode="RGB";scene.render.image_settings.exr_codec="ZIP";scene.render.image_settings.color_management="FOLLOW_SCENE"
master=out/(name+".exr");png=out/(name+".png")
matrix=[list(row) for row in cam.matrix_world]
benchmark=source["masters"]["stage_fullhd"]
meta={"camera":name,"camera_matrix":matrix,"lens_mm":cam.data.lens,"dof":cam.data.dof.use_dof,"fstop":cam.data.dof.aperture_fstop,"focus_distance":cam.data.dof.focus_distance,"resolution":[1920,1080],"samples":24,"adaptive_sampling":scene.cycles.use_adaptive_sampling,"adaptive_threshold":scene.cycles.adaptive_threshold,"denoise":True,"denoiser":scene.cycles.denoiser,"exposure":ev,"look":look,"view_transform":"AgX","haze":density,"cue":"performance_default","dim_levels":source["dim_levels"],"blender":bpy.app.version_string,"ocio_config_sha256":sha(config),"baseline_blend_sha256":sha(base/"club-refined-E3b.blend"),"baseline_run":49067307856,"baseline_artifact":16656104749,"scene_revision":os.environ.get("GITHUB_SHA","local"),"reused":name=="stage_medium"}
def checkpoint():
    (out/"report.json").write_text(json.dumps(meta,indent=2))
checkpoint()
if name=="stage_medium":
    assert benchmark["camera"]==name and benchmark["resolution"]==meta["resolution"] and benchmark["samples"]==24
    assert benchmark["haze"]==density and benchmark["cue"]==meta["cue"] and not benchmark["temporary_proxies"]
    assert all(benchmark[k]==meta[k] for k in ("lens_mm","dof","fstop","focus_distance","adaptive_sampling","adaptive_threshold","denoise"))
    assert max(abs(a-b) for row,old in zip(matrix,benchmark["camera_matrix"]) for a,b in zip(row,old))<1e-6
    src=base/benchmark["master"]["file"]
    assert sha(src)==benchmark["master"]["sha256"]
    shutil.copy2(src,master)
    meta["master"]={**benchmark["master"],"file":master.name}
    meta["source_render_seconds"]=benchmark["render_seconds"];meta["render_seconds"]=0
    meta["source_peak_rss_kib"]=benchmark["peak_rss_kib"]
    meta["source_run"]=48904657863
else:
    start=time.monotonic();bpy.ops.render.render()
    meta["render_seconds"]=time.monotonic()-start
    meta["master"]=save_master(scene,master)
checkpoint()
# Use the identical grade pipeline already validated in E3b, including for reused master.
meta["grading"]=grade_master(scene,master,{name:(ev,look)},out)
meta["png"]={"file":png.name,"bytes":png.stat().st_size,"sha256":sha(png)}
meta["peak_rss_kib"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
after=snapshot()
diff={k:[n for n in set(before[k])|set(after[k]) if before[k].get(n)!=after[k].get(n)] for k in ("objects","rig","shaders","energy","dim_levels")}
meta["preservation_differences"]=diff
checkpoint()
assert all(not v for v in diff.values()) and before["haze"]==after["haze"],diff
meta["preservation_passed"]=True
# Native scene is saved only by the reuse job; no additional render is needed.
if name=="stage_medium":
    scene.camera=bpy.data.objects["front"]
    scene["reference_library"]="Pass F; seven canonical views; 1920x1080/24 samples"
    scene.render.filepath="//reference-output/front.exr"
    path=out/"club-reference-library.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    meta["native_blend"]={"file":path.name,"bytes":path.stat().st_size,"sha256":sha(path)}
checkpoint()
print(json.dumps(meta,indent=2))
