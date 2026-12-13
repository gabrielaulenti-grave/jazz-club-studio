"""Validate Pass F artifacts without Blender or further rendering."""
import hashlib,json,shutil
from pathlib import Path
from PIL import Image,ImageDraw
views=("front","reverse","left","right","elevated","bar_overview","stage_medium")
src=Path("reference-batches")
out=Path("reference-library");out.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
records={}
for name in views:
    folder=src/name
    r=json.loads((folder/"report.json").read_text())
    assert r["camera"]==name and r["resolution"]==[1920,1080] and r["samples"]==24
    assert r["preservation_passed"] and all(not v for v in r["preservation_differences"].values())
    assert r["reused"]==(name=="stage_medium")
    for k in ("master","png"):
        m=r[k];p=folder/m["file"]
        assert sha(p)==m["sha256"] and p.stat().st_size==m["bytes"]
        assert p.name==name+(".exr" if k=="master" else ".png")
        if k=="master":assert p.read_bytes()[:4]==bytes.fromhex("762f3101")
        else:
            with Image.open(p) as im:
                assert im.size==(1920,1080)
                assert any(hi-lo>30 for lo,hi in im.convert("RGB").getextrema())
        shutil.copy2(p,out/p.name)
    records[name]=r
common=("resolution","samples","adaptive_sampling","adaptive_threshold","denoise","denoiser","exposure","look","view_transform","haze","cue","dim_levels","blender","ocio_config_sha256","baseline_blend_sha256","baseline_run","baseline_artifact","scene_revision")
first=records[views[0]]
for r in records.values():
    assert all(r[k]==first[k] for k in common)
native=records["stage_medium"]["native_blend"]
p=src/"stage_medium"/native["file"]
assert p.stat().st_size==native["bytes"] and sha(p)==native["sha256"]
shutil.copy2(p,out/p.name)
sheet=Image.new("RGB",(1920,2240),(22,22,22));draw=ImageDraw.Draw(sheet)
for i,name in enumerate(views):
    with Image.open(out/(name+".png")) as im:
        im=im.convert("RGB");im.thumbnail((960,540))
        x=(i%2)*960;y=(i//2)*560
        draw.text((x+8,y+4),name.replace("_"," ").title(),fill="white")
        sheet.paste(im,(x,y+20))
sheet.save(out/"reference_contact_sheet.jpg",quality=94)
manifest={"pass":"F","complete":True,"settings":{k:first[k] for k in common},"views":records,"new_raytraces":sum(not r["reused"] for r in records.values()),"reused_masters":sum(r["reused"] for r in records.values()),"new_render_seconds":sum(r["render_seconds"] for r in records.values()),"native_blend":native,"artistic_review":"pending","characters":"none; architectural plates only"}
assert manifest["new_raytraces"]==6 and manifest["reused_masters"]==1
(out/"report.json").write_text(json.dumps(manifest,indent=2))
print(json.dumps({"views":list(records),"new_raytraces":6,"reused_masters":1,"render_seconds":manifest["new_render_seconds"]},indent=2))
