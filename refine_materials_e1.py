"""Pass E1 — material-only photographic refinement on approved Pass D."""
import bpy, math, json, hashlib, time, resource
from pathlib import Path
from collections import Counter
from mathutils import Vector
from math import sin,cos,pi
out=Path("materials-e1-output").resolve();out.mkdir(exist_ok=True)
scene=bpy.context.scene
def family(o):return o.name.split(".")[0]
def protected(o):return o.type in {"MESH","CAMERA","LIGHT"} 
def fingerprint(o):
    d=[o.type,[list(r) for r in o.matrix_world]]
    if o.type=="MESH":
        d += [[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type,m.show_render,[(k,getattr(m,k)) for k in ("width","segments","thickness","offset","keep_sharp") if hasattr(m,k)]) for m in o.modifiers]]
    if o.type=="CAMERA":d += [o.data.lens,o.data.sensor_width,o.data.sensor_height,o.data.shift_x,o.data.shift_y]
    if o.type=="LIGHT":d += [o.data.energy,list(o.data.color),o.data.type]
    return hashlib.sha256(json.dumps(d).encode()).hexdigest()
bpy.context.view_layer.update()
before={o.name:fingerprint(o) for o in scene.objects if protected(o)}
# Refine the existing material datablocks in place; never reassign meshes.
mat=bpy.data.materials
def socket_value(s):
    v=s.default_value
    return list(v) if hasattr(v,"__len__") and not isinstance(v,str) else v
def principled(m):
    return next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
def node_snapshot(m):
    if not m.use_nodes:return {"diffuse":list(m.diffuse_color)}
    return {"diffuse":list(m.diffuse_color),"nodes":sorted([(n.name,n.bl_idname,[(s.identifier,socket_value(s)) for s in n.inputs if hasattr(s,"default_value")],[(e.position,list(e.color)) for e in n.color_ramp.elements] if n.type=="VALTORGB" else []) for n in m.node_tree.nodes],key=lambda x:x[0]),"links":sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in m.node_tree.links)}
used={m.name:m for o in scene.objects if o.type=="MESH" for m in o.data.materials if m}
initial={name:node_snapshot(m) for name,m in used.items()}
emissions={name:(socket_value(principled(m).inputs["Emission Color"]),socket_value(principled(m).inputs["Emission Strength"])) for name,m in used.items() if m.use_nodes and any(n.type=="BSDF_PRINCIPLED" for n in m.node_tree.nodes)}
def settings():
    return {"engine":scene.render.engine,"resolution":[scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage],"samples":scene.cycles.samples,"denoise":scene.cycles.use_denoising,"device":scene.cycles.device,"bounces":[scene.cycles.max_bounces,scene.cycles.diffuse_bounces,scene.cycles.glossy_bounces,scene.cycles.transmission_bounces],"adaptive":[scene.cycles.use_adaptive_sampling,scene.cycles.adaptive_threshold],"color":[scene.view_settings.view_transform,scene.view_settings.look,scene.view_settings.exposure,scene.view_settings.gamma],"world": [(n.name,[(s.identifier,socket_value(s)) for s in n.inputs if hasattr(s,"default_value")]) for n in scene.world.node_tree.nodes],"lights":{o.name:[o.data.energy,list(o.data.color),o.data.type,getattr(o.data,"size",None),getattr(o.data,"shadow_soft_size",None)] for o in scene.objects if o.type=="LIGHT"}}
baseline_settings=settings()
changes={}
def update(name,values,low=None,high=None,rough_range=None,micro=None):
    m=used[name];p=principled(m);n=m.node_tree.nodes;l=m.node_tree.links
    for k,v in values.items():p.inputs[k].default_value=v
    if low is not None:
        ramp=next(v for v in n if v.type=="VALTORGB")
        ramp.color_ramp.elements[0].color=(*low,1);ramp.color_ramp.elements[-1].color=(*high,1)
        m.diffuse_color=(*( (a+b)/2 for a,b in zip(low,high)),1)
    elif "Base Color" in values:m.diffuse_color=values["Base Color"]
    if rough_range:
        source=next(v for v in n if v.type=="TEX_NOISE")
        remap=n.new("ShaderNodeMapRange");remap.name="E1 roughness variation";remap.inputs["To Min"].default_value=rough_range[0];remap.inputs["To Max"].default_value=rough_range[1]
        l.new(source.outputs["Fac"],remap.inputs["Value"]);l.new(remap.outputs["Result"],p.inputs["Roughness"])
    if micro:
        # Use world-space position for consistent fine-grain size regardless of mesh dimensions.
        scale,strength,distance=micro
        coord=n.new("ShaderNodeNewGeometry");coord.name="E1 world position"
        noise=n.new("ShaderNodeTexNoise");noise.name="E1 surface microtexture";noise.inputs["Scale"].default_value=scale;noise.inputs["Detail"].default_value=2
        l.new(coord.outputs["Position"],noise.inputs["Vector"])
        bump=n.new("ShaderNodeBump");bump.name="E1 fine bump";bump.inputs["Strength"].default_value=strength;bump.inputs["Distance"].default_value=distance
        l.new(noise.outputs["Fac"],bump.inputs["Height"])
        old=list(p.inputs["Normal"].links)
        if old:l.new(old[0].from_socket,bump.inputs["Normal"])
        l.new(bump.outputs["Normal"],p.inputs["Normal"])
    changes[name]={"parameters":values,"base_color_ramp":[low,high] if low is not None else None,"roughness_range":rough_range,"microtexture":micro}
# Values are scene-linear shader parameters, not display RGB.
for name in ("Walnut","Walnut horizontal"):
    update(name,{"Roughness":.48,"Coat Weight":.08,"Coat Roughness":.35,"Specular IOR Level":.34},(.010,.0035,.0015),(.065,.023,.008),(.42,.56),(95,.10,.0015))
for axis in ("X","Y"):
    for i,f in enumerate((.78,.93,1.08,1.23)):
        update("Parquet "+axis+str(i),{"Roughness":.46,"Coat Weight":.10,"Coat Roughness":.36,"Specular IOR Level":.36},tuple(v*f for v in (.036,.012,.004)),tuple(v*f for v in (.17,.065,.019)),(.40,.54),(110,.08,.001))
# Retain fabric sheen, but lower white grazing highlights and use red-tinted sheen.
update("Burgundy velvet",{"Roughness":.78,"Sheen Weight":.38,"Sheen Roughness":.62,"Sheen Tint":(.46,.075,.12,1),"Specular IOR Level":.22},(.025,.0014,.0034),(.115,.0045,.014),(.72,.84),(140,.17,.0018))
update("Red table linen",{"Roughness":.84,"Sheen Weight":.14,"Sheen Tint":(.65,.12,.16,1),"Specular IOR Level":.23},(.075,.0025,.0045),(.25,.009,.015),(.78,.90),(160,.20,.0014))
update("Dark leather",{"Base Color":(.012,.007,.005,1),"Roughness":.55,"Coat Weight":.035,"Specular IOR Level":.32},micro=(125,.17,.0012))
update("Antique brass",{"Base Color":(.61,.35,.12,1),"Roughness":.31,"Metallic":.92},micro=(100,.06,.0007))
# Preserve the black lacquer as a distinctive polished finish.
update("Piano lacquer",{"Roughness":.23,"Coat Weight":.30,"Coat Roughness":.22})
update("Decor D Clear glass",{"Base Color":(.98,.99,1,1),"Roughness":.075,"Transmission Weight":1.0})
for name,color,rough in [("Amber bottle",(.48,.24,.075,1),.16),("Olive bottle",(.24,.40,.14,1),.16),("Dark bottle",(.14,.070,.038,1),.22),("Clear bottle",(.94,.97,.96,1),.10)]:
    update("Decor D "+name,{"Base Color":color,"Roughness":rough})
# Emission, existing lights, world, cameras, geometry, and every untouched material are fixed.
bpy.context.view_layer.update()
assert before=={o.name:fingerprint(o) for o in scene.objects if protected(o)}
assert settings()==baseline_settings
assert all(node_snapshot(m)==initial[name] for name,m in used.items() if name not in changes)
assert all((socket_value(principled(used[name]).inputs["Emission Color"]),socket_value(principled(used[name]).inputs["Emission Strength"]))==v for name,v in emissions.items())
assert all(node_snapshot(used[name])!=initial[name] for name in changes)
meshes=[o for o in scene.objects if o.type=="MESH"]
assert all(o.data.materials and all(m is not None for m in o.data.materials) for o in meshes)
assert scene.render.engine=="CYCLES" and scene.cycles.samples==24 and scene.cycles.use_denoising
report={"pass":"E1","baseline_run":48870729654,"mesh_count":len(meshes),"protected_count":len(before),"protected_unchanged":True,"lighting_and_render_settings_unchanged":True,"emission_unchanged":True,"untouched_materials_verified":True,"material_coverage":len(meshes),"changed_material_count":len(changes),"changes":changes,"render_settings":baseline_settings,"renders":{}}
scene.camera=bpy.data.objects["front"]
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club-refined-E1.blend"))
(out/"report.json").write_text(json.dumps(report,indent=2))
for name in ("front","reverse","bar_overview"):
    scene.camera=bpy.data.objects[name];scene.render.filepath=str(out/(name+".png"))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    report["renders"][name]={"seconds":time.monotonic()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (out/"report.json").write_text(json.dumps(report,indent=2))
