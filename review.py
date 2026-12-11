"""Validate exported PNGs and produce a contact sheet for mobile review."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
p=Path("output")
manifest=json.loads((p/"manifest.json").read_text())
cfg=json.loads(Path("scene.json").read_text())
assert set(manifest["cameras"])==set(cfg["cameras"])
ids={int(i) for i in manifest["objects"]}
if tuple(map(int,manifest["geometry_version"].split("."))) >= (0,4):
    portable=("microphone","upright bass","bass neck","bass endpin","music stand","trumpeter","trumpet")
    forbidden=[name for name in manifest["objects"].values() if any(term in name.lower() for term in portable)]
    assert not forbidden, "Portable props in master scene: "+str(forbidden)
    assert any("Grand piano body" in n for n in manifest["objects"].values())
    assert any("Bass drum" in n for n in manifest["objects"].values())
if manifest["geometry_version"]=="0.7":
    assert manifest["layout"]==cfg
    for prefix in ("Dance floor parquet plank","Ceiling medallion","Door pull handle","Bar counter raised panel","Grand piano lid","Piano keyboard white key","Bass drum head","Cymbal stand tripod"):
        assert any(n.startswith(prefix) for n in manifest["objects"].values()),prefix+" missing"
names=list(cfg["cameras"])
sheet=Image.new("RGB",(1280,204*len(names)),(32,32,32))
draw=ImageDraw.Draw(sheet)
report={}
for row,name in enumerate(names):
    images=[Image.open(p/(name+s+".png")) for s in ("","_depth","_edges","_objects")]
    assert all(im.size==(960,540) for im in images),name
    color,depth,edge,obj=[np.asarray(im) for im in images]
    assert depth.ndim==obj.ndim==edge.ndim==2
    assert depth.dtype.itemsize>=2 and obj.dtype.itemsize>=2
    assert 0<=depth.min()<depth.max()<=65535
    assert set(np.unique(obj)) <= ids|{0}
    assert set(np.unique(edge))=={0,255}
    boundary=np.zeros(obj.shape,dtype=bool)
    boundary[:,1:] |= obj[:,1:]!=obj[:,:-1]
    boundary[1:,:] |= obj[1:,:]!=obj[:-1,:]
    assert np.all(edge[boundary]==255),name+" object boundaries not represented in edge map"
    assert np.mean(obj!=0)>.98
    assert np.unique(obj).size>8
    report[name]={"visible_ids":int(np.unique(obj[obj>0]).size),"background_fraction":float(np.mean(obj==0)),"edge_fraction":float(np.mean(edge>0)),"depth_min":int(depth.min()),"depth_max":int(depth.max())}
    obj32=obj.astype(np.uint32)
    palette=np.stack([(obj32*73)%251,(obj32*137)%253,(obj32*199)%255],axis=-1).astype(np.uint8)
    previews=[images[0].convert("RGB"),Image.fromarray((depth/257).astype(np.uint8)).convert("RGB"),images[2].convert("RGB"),Image.fromarray(palette)]
    for col,im in enumerate(previews):
        sheet.paste(im.resize((320,180)),(col*320,row*204))
        draw.text((col*320+6,row*204+183),name+" / "+["color","depth","edge","IDs"][col],fill="white")
sheet.save(p/"contact_sheet.jpg",quality=90)
(p/"qa_report.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
