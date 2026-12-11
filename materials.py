"""Material-only pass on the existing v0.7 scene. No mesh or camera edits."""
import bpy, json, re
from collections import Counter
from pathlib import Path

def material(name,color,rough=.4,metal=0,coat=0,sheen=0,emission=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.diffuse_color=(*color,1)
    p=m.node_tree.nodes.get("Principled BSDF")
    for key,value in {"Base Color":(*color,1),"Roughness":rough,"Metallic":metal,"Coat Weight":coat,"Sheen Weight":sheen,"Emission Color":(*color,1),"Emission Strength":emission}.items():
        if key in p.inputs: p.inputs[key].default_value=value
    return m

def texture(m,low,high,scale,stretch,bump=.08,distance=.015):
    n=m.node_tree.nodes; l=m.node_tree.links; p=n.get("Principled BSDF")
    coord=n.new("ShaderNodeTexCoord"); mapping=n.new("ShaderNodeVectorMath"); mapping.operation="MULTIPLY"; mapping.inputs[1].default_value=stretch
    l.new(coord.outputs["Generated"],mapping.inputs[0])
    noise=n.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=scale; noise.inputs["Detail"].default_value=3
    l.new(mapping.outputs[0],noise.inputs["Vector"])
    ramp=n.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position=.18; ramp.color_ramp.elements[0].color=(*low,1); ramp.color_ramp.elements[1].position=.82; ramp.color_ramp.elements[1].color=(*high,1)
    l.new(noise.outputs["Fac"],ramp.inputs[0]); l.new(ramp.outputs["Color"],p.inputs["Base Color"])
    b=n.new("ShaderNodeBump"); b.inputs["Strength"].default_value=bump; b.inputs["Distance"].default_value=distance
    l.new(noise.outputs["Fac"],b.inputs["Height"]); l.new(b.outputs["Normal"],p.inputs["Normal"])
    return m

M={}
def add(key,*args,**kw):
    M[key]=material(key,*args,**kw); return M[key]
texture(add("Walnut",(.075,.027,.009),.32,coat=.25),(.025,.008,.003),(.15,.052,.017),5,(18,18,.65))
texture(add("Walnut horizontal",(.075,.027,.009),.32,coat=.25),(.025,.008,.003),(.15,.052,.017),5,(.65,18,18))
for axis,stretch in [("X",(.55,22,3)),("Y",(22,.55,3))]:
    for i,f in enumerate((.78,.93,1.08,1.23)):
        texture(add("Parquet "+axis+str(i),(.16,.065,.022),.27,coat=.38),tuple(v*f for v in (.055,.019,.006)),tuple(v*f for v in (.25,.105,.035)),5,stretch,.06,.008)
texture(add("Burgundy velvet",(.12,.006,.014),.68,sheen=.85),(.045,.002,.006),(.17,.009,.023),35,(2,2,2),.12,.006)
texture(add("Red table linen",(.20,.012,.018),.76,sheen=.25),(.12,.006,.009),(.24,.018,.025),65,(2,2,2),.1,.004)
add("Antique brass",(.58,.31,.085),.25,metal=.92)
add("Chrome",(.62,.65,.68),.22,metal=.95)
add("Piano lacquer",(.008,.009,.012),.18,coat=.55)
add("Ivory",(.78,.71,.56),.35)
add("Dark leather",(.018,.009,.007),.42,coat=.12)
add("Amber shade",(.8,.40,.10),.36,emission=.65)
add("Ceiling diffuser",(.9,.65,.32),.4,emission=.8)
add("Dark seam",(.009,.004,.002),.8)
texture(add("Soundboard",(.26,.12,.035),.43),(.12,.05,.012),(.36,.18,.055),6,(1,20,3))
texture(add("Champagne sparkle",(.43,.26,.12),.34,metal=.55),(.19,.11,.045),(.65,.44,.23),95,(2,2,2),.2,.006)
add("Drum head",(.72,.66,.52),.56)
add("Cymbal bronze",(.55,.30,.075),.28,metal=.92)

def choose(o):
    n=re.sub(r"\.\d+$","",o.name)
    c=tuple(o.color[:3])
    gold=all(abs(a-b)<.001 for a,b in zip(c,(.65,.42,.16)))
    if n.startswith("Dance floor parquet plank"):
        axis="X" if o.dimensions.x>o.dimensions.y else "Y"
        return "Parquet "+axis+str(sum(ord(x) for x in o.name)%4)
    if n.startswith("Dance floor parquet") or n=="Floor": return "Parquet X0"
    if n.startswith(("Bass drum","Tom drum")):
        if "head" in n: return "Drum head"
        if any(x in n for x in ("rim","lug","support","pedestal")): return "Chrome"
        if "throne" in n: return "Dark leather"
        return "Champagne sparkle"
    if n.startswith("Cymbal"): return "Chrome" if "stand" in n or "fastener" in n else "Cymbal bronze"
    if n.startswith("Grand piano soundboard"): return "Soundboard"
    if n.startswith("Piano keyboard white"): return "Ivory"
    if n.startswith("Piano bench"): return "Dark leather"
    if n.startswith(("Grand piano","Piano ","Bench leg")): return "Antique brass" if gold else "Piano lacquer"
    if n=="Table lamp shade": return "Amber shade"
    if n.startswith("Ceiling fixture"): return "Ceiling diffuser"
    if n=="Door central seam": return "Dark seam"
    if n=="Tablecloth": return "Red table linen"
    if n.startswith(("Curtain","Banquette","Bar stool seat")) or n=="Stage wall": return "Burgundy velvet"
    if n=="Chair seat": return "Dark leather"
    if gold: return "Antique brass"
    if n.startswith(("Stage deck","Ceiling","Table pedestal","Bar counter top","Bar return top")): return "Walnut horizontal"
    if n.startswith(("Side wall","Entrance","Wall panel","Bar ","Back bar","Bottle shelf","Door ","Chair ","Column","Curved stage")): return "Walnut"
    raise ValueError("Unclassified mesh: "+o.name)

def assign():
    counts=Counter(); assignments={}
    for o in sorted(bpy.context.scene.objects,key=lambda o:o.name):
        if o.type!="MESH": continue
        key=choose(o); o.data.materials.clear(); o.data.materials.append(M[key])
        counts[key]+=1; assignments[o.name]=key
    assert assignments and sum(counts.values())==len(assignments)
    return {"material_version":"1.0","mesh_count":len(assignments),"counts":dict(counts),"assignments":assignments}
