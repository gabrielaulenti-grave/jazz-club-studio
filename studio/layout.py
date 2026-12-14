"""Set editor bridge. Run with Blender on the unmodified Pass F .blend.
The scene is authoritative; browser edits are data only, never executable code.
"""
import bpy, json, math, hashlib, sys
from pathlib import Path
from mathutils import Vector, Matrix
from collections import Counter
BASELINE="pass-F:16713432063"
SCHEMA=1
ROOM=[-18,-20,18,20]
ENTRANCE=[-3.05,-20,3.05,-7]
def bounds(o):
    pts=[o.matrix_world@Vector(c) for c in o.bound_box]
    return [min(p.x for p in pts),min(p.y for p in pts),max(p.x for p in pts),max(p.y for p in pts)]
def center(o):
    a,b,c,d=bounds(o)
    return [(a+c)/2,(b+d)/2]
def dist(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def closest(p,items):
    ds=sorted((dist(p,c),i) for i,c in enumerate(items))
    assert len(ds)==1 or ds[1][0]-ds[0][0]>1e-4,("ambiguous ownership",p,ds[:2])
    return ds[0][1],ds[0][0]
def box_union(boxes):return [min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes)]
def overlap(a,b,margin=.03):return min(a[2],b[2])-max(a[0],b[0])>margin and min(a[3],b[3])-max(a[1],b[1])>margin
def transform_box(b,c,x,y,deg):
    t=math.radians(deg);co=math.cos(t);si=math.sin(t)
    pts=[(x+(px-c[0])*co-(py-c[1])*si,y+(px-c[0])*si+(py-c[1])*co) for px in (b[0],b[2]) for py in (b[1],b[3])]
    return [min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)]
def catalog():
    scene=bpy.context.scene
    bpy.context.view_layer.update()
    meshes=[o for o in scene.objects if o.type=="MESH"]
    tops=sorted((o for o in meshes if o.name.startswith("Refined Tabletop")),key=lambda o:(round(o.location.y,3),round(o.location.x,3)))
    assert len(tops)==11
    centers=[list(o.location[:2]) for o in tops]
    groups=[{"id":f"table-{i+1:02d}","label":f"Table {i+1:02d}","center":c,"members":[],"chairs":[],"parts":[]} for i,c in enumerate(centers)]
    def add(i,o,part):
        g=groups[i];g["members"].append(o.name)
        if part:g["parts"].append({"kind":part,"bounds":bounds(o)})
    chairs=sorted((o for o in meshes if o.name.startswith("Furniture B Chair padded seat")),key=lambda o:o.name)
    assert len(chairs)==22
    chair_centers=[center(o) for o in chairs]
    owners=[]
    for p in chair_centers:
        ds=[abs(dist(p,c)-2.05) for c in centers]
        ordered=sorted(range(len(ds)),key=ds.__getitem__)
        assert ds[ordered[0]]<.03 and ds[ordered[1]]-ds[ordered[0]]>.01,("chair owner",p,ds)
        owners.append(ordered[0]);groups[ordered[0]]["chairs"].append(p)
    chair_members=[[] for _ in chairs]
    counts=Counter()
    for o in meshes:
        n=o.name
        if n.startswith("Furniture B Chair "):
            j,d=closest(center(o),chair_centers)
            assert d<1,("chair part",n,d)
            chair_members[j].append(o);counts["chair"]+=1;continue
        table_part=n.startswith(("Refined Tabletop","Refined Tablecloth drape","Table pedestal","Furniture B Lamp ","Decor D Bud vase","Decor D Rose "))
        if n.startswith("Decor D Cut glass tumbler"):
            i,d=closest(center(o),centers)
            # Bar glasses are on shelves, not within a tabletop's radial envelope.
            table_part=d<1.15 and abs((o.matrix_world@Vector(o.bound_box[0])).z-2.63)<.5
        if table_part:
            i,d=closest(center(o),centers)
            assert d<1.15,("table part",n,d)
            add(i,o,None);counts["table_mesh"]+=1
    for j,parts in enumerate(chair_members):
        assert len(parts)==9,(chairs[j].name,len(parts))
        i=owners[j]
        for o in parts:add(i,o,None)
        groups[i]["parts"].append({"kind":"chair","bounds":box_union([bounds(o) for o in parts])})
    for i,g in enumerate(groups):
        assert len(g["chairs"])==2
        g["parts"].insert(0,{"kind":"table","bounds":box_union([bounds(bpy.data.objects[n]) for n in g["members"] if n.startswith(("Refined Tabletop","Refined Tablecloth drape","Table pedestal","Furniture B Lamp ","Decor D "))])})
    lights=[o for o in scene.objects if o.type=="LIGHT" and o.name.startswith("E2 Table practical")]
    assert len(lights)==11
    for o in lights:
        i,d=closest(list(o.location[:2]),centers);assert d<.01
        groups[i]["members"].append(o.name)
    assert counts["chair"]==198
    # 3 tabletop/pedestal/cloth, 6 lamp, 20 decor, 18 chair meshes + 1 light.
    for g in groups:
        assert len(g["members"])==48,(g["id"],len(g["members"]),g["members"])
        g["members"].sort()
    allmembers=[n for g in groups for n in g["members"]]
    assert len(allmembers)==len(set(allmembers))
    # Static obstacles: conservative floor-plan envelopes, derived from real meshes.
    obstacles=[]
    for label,prefixes in [
        ("Stage",("Stage deck",)),("Dance floor",("Dance floor brass border",)),
        ("Bar",("Bar counter base","Bar return",)),("Back bar",("Back bar shelving",)),
        ("Banquette",("Refined Banquette",)),("Column",("Column",)),
        ("Bar stool",("Furniture B Stool padded velvet",))]:
        for o in meshes:
            if o.name.startswith(prefixes):
                if label=="Column" and o.name.startswith("Column brass collar"):continue
                obstacles.append({"label":label,"bounds":bounds(o)})
    return {"schema":SCHEMA,"baseline":BASELINE,"room":ROOM,"entrance":ENTRANCE,"groups":groups,"obstacles":obstacles,"cameras":[{"name":o.name,"position":list(o.location),"lens_mm":o.data.lens} for o in scene.objects if o.type=="CAMERA"],"notes":"Plan shows conservative XY bounds, not a full collision or fire-code analysis."}
def validate(cat,patch):
    if set(patch)!={"schema","baseline","edits"} or patch["schema"]!=SCHEMA or patch["baseline"]!=BASELINE:raise ValueError("Wrong layout schema or baseline")
    if not isinstance(patch["edits"],list):raise ValueError("edits must be a list")
    gs={g["id"]:g for g in cat["groups"]};edits={}
    for e in patch["edits"]:
        if set(e)!={"id","x","y","rotation","hidden"} or e["id"] not in gs or e["id"] in edits:raise ValueError("Invalid/duplicate group")
        if type(e["hidden"]) is not bool or any(type(e[k]) not in (float,int) or not math.isfinite(e[k]) for k in ("x","y","rotation")):raise ValueError("Invalid transform")
        if not (-18<=e["x"]<=18 and -20<=e["y"]<=20 and -180<=e["rotation"]<=180):raise ValueError("Transform outside range")
        edits[e["id"]]=e
    def state(g):
        return edits.get(g["id"],{"id":g["id"],"x":g["center"][0],"y":g["center"][1],"rotation":0,"hidden":False})
    active=[]
    for g in gs.values():
        e=state(g)
        if e["hidden"]:continue
        bs=[transform_box(p["bounds"],g["center"],e["x"],e["y"],e["rotation"]) for p in g["parts"]]
        for b in bs:
            if b[0]<ROOM[0] or b[1]<ROOM[1] or b[2]>ROOM[2] or b[3]>ROOM[3]:raise ValueError(g["label"]+" crosses room boundary")
        active.append((g,bs,e))
    # Block newly introduced overlaps, grandfather existing layout contacts.
    warnings=[]
    for g,bs,e in active:
        orig=[p["bounds"] for p in g["parts"]]
        for ob in cat["obstacles"]+[{"label":"Entrance approach","bounds":ENTRANCE}]:
            for b,old in zip(bs,orig):
                if overlap(b,ob["bounds"]) and not overlap(old,ob["bounds"]):warnings.append(g["label"]+" overlaps "+ob["label"])
    for i,(g,bs,e) in enumerate(active):
        for h,cs,f in active[i+1:]:
            if any(overlap(b,c) and not overlap(p["bounds"],q["bounds"]) for b,p in zip(bs,g["parts"]) for c,q in zip(cs,h["parts"])):warnings.append(g["label"]+" overlaps "+h["label"])
    if warnings:raise ValueError("; ".join(sorted(set(warnings))))
    return edits
def apply(cat,patch):
    edits=validate(cat,patch)
    scene=bpy.context.scene
    changed=set();expected={}
    before={o.name:([list(r) for r in o.matrix_basis],o.hide_render,o.hide_viewport) for o in scene.objects}
    for g in cat["groups"]:
        if g["id"] not in edits:continue
        e=edits[g["id"]];cx,cy=g["center"]
        delta=Matrix.Translation((e["x"],e["y"],0))@Matrix.Rotation(math.radians(e["rotation"]),4,"Z")@Matrix.Translation((-cx,-cy,0))
        for name in g["members"]:
            o=bpy.data.objects[name]
            assert o.parent is None,("unexpected parent",name)
            target=delta@o.matrix_world
            expected[name]=target.copy()
            o.matrix_world=target
            o.hide_render=e["hidden"];o.hide_viewport=e["hidden"]
            changed.add(name)
    bpy.context.view_layer.update()
    assert set(before)=={o.name for o in scene.objects}
    for name,target in expected.items():
        # All editable members are unparented; basis remains valid even hidden.
        actual=bpy.data.objects[name].matrix_basis
        assert max(abs(a-b) for row,ref in zip(actual,target) for a,b in zip(row,ref))<1e-4,(name,"transform mismatch")
    assert all(before[o.name]==([list(r) for r in o.matrix_basis],o.hide_render,o.hide_viewport) for o in scene.objects if o.name not in changed)
    return {"changed_objects":len(changed),"edited_groups":len(edits),"baseline":BASELINE,"patch":patch}
def main():
    args=sys.argv[sys.argv.index("--")+1:]
    mode=args[0];out=Path(args[1]);out.mkdir(parents=True,exist_ok=True)
    cat=catalog()
    (out/"layout.json").write_text(json.dumps(cat,indent=2))
    if mode=="export":
        template=Path("studio/editor.html").read_text()
        (out/"set-editor.html").write_text(template.replace("__LAYOUT_JSON__",json.dumps(cat).replace("</","<\\/")))
        # Smoke test: hide entrance-axis table as a reversible edit. No production changes.
        g=min(cat["groups"],key=lambda g:dist(g["center"],[0,-10]))
        patch={"schema":SCHEMA,"baseline":BASELINE,"edits":[{"id":g["id"],"x":g["center"][0]+.25,"y":g["center"][1],"rotation":90,"hidden":True}]}
        result=apply(cat,patch)
        assert all(bpy.data.objects[n].hide_render for n in g["members"])
        (out/"smoke-test.json").write_text(json.dumps(result,indent=2))
    elif mode=="apply":
        patch=json.loads(Path(args[2]).read_text())
        result=apply(cat,patch)
        bpy.ops.wm.save_as_mainfile(filepath=str((out/"club-layout-edited.blend").resolve()))
        (out/"patch-report.json").write_text(json.dumps(result,indent=2))
    else:raise ValueError("Unknown mode")
if __name__=="__main__":main()
