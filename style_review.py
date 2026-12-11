"""Diagnostic metrics only: never certify semantic identity from edges or color."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
p=argparse.ArgumentParser()
p.add_argument("--source",type=Path,required=True)
p.add_argument("--candidate",type=Path,required=True)
p.add_argument("--destination",type=Path,required=True)
p.add_argument("--camera",default="front")
a=p.parse_args()
a.destination.mkdir(parents=True,exist_ok=True)
m=json.loads((a.source/"manifest.json").read_text())
im=Image.open(a.candidate).convert("RGB")
size=im.size
src=Image.open(a.source/(a.camera+".png")).convert("RGB").resize(size,Image.Resampling.LANCZOS)
ids=np.asarray(Image.open(a.source/(a.camera+"_objects.png")).resize(size,Image.Resampling.NEAREST))
edges=np.asarray(Image.open(a.source/(a.camera+"_edges.png")).resize(size,Image.Resampling.NEAREST))>0
gray=np.asarray(im.convert("L"),dtype=np.float32)
# Gradient edge proxy, not a trained object detector.
gy,gx=np.gradient(gray)
grad=np.hypot(gx,gy)
cand_edges=grad>=12
def dilate(x,r=3):
    return np.asarray(Image.fromarray(x.astype(np.uint8)*255).filter(ImageFilter.MaxFilter(2*r+1)))>0
ce=dilate(cand_edges); re=dilate(edges)
groups={
 "stage":("Curved stage","Stage brass nosing","Stage deck"),
 "piano":("Grand piano","Piano ","Bench leg"),
 "drums":("Bass drum","Tom drum","Drum head","Cymbal"),
 "curtains":("Curtain fold",),
 "dance_floor":("Dance floor",),
 "bar":("Bar counter","Bar return","Back bar","Bottle shelf","Bar stool"),
 "entrance":("Entrance door","Door "),
 "columns":("Column",),
 "ceiling_details":("Ceiling stepped","Ceiling medallion","Ceiling fixture"),
}
colors={"stage":(255,205,75),"piano":(65,205,255),"drums":(95,255,115),"curtains":(255,90,160)}
colors.update({"dance_floor":(255,170,60),"bar":(120,180,255),"entrance":(205,140,255),"columns":(150,255,200)})
colors["ceiling_details"]=(245,220,160)
overlay=src.copy()
draw=ImageDraw.Draw(overlay)
report={"camera":a.camera,"geometry_version":m.get("geometry_version"),"resolution":list(size),"semantic_status":"requires_human_review","edge_tolerance_px":3,"gradient_threshold":12,"regions":{}}
for name,prefix in groups.items():
    relevant=[int(i) for i,n in m["objects"].items() if n.startswith(prefix)]
    mask=np.isin(ids,relevant)
    if not mask.any():
        report["regions"][name]={"status":"not_visible"}
        continue
    yy,xx=np.where(mask)
    bounds=[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]
    roi=dilate(mask,4)
    expected=edges&roi
    observed=cand_edges&roi
    recall=float(ce[expected].mean()) if expected.any() else None
    precision=float(re[observed].mean()) if observed.any() else None
    report["regions"][name]={"bbox_xyxy":bounds,"visible_pixels":int(mask.sum()),"edge_recall_proxy":recall,"edge_precision_proxy":precision,"dark_pixel_fraction":float((gray[mask]<70).mean()),"status":"review_required"}
    draw.rectangle(bounds,outline=colors[name],width=2)
    draw.text((bounds[0]+2,max(0,bounds[1]-12)),name,fill=colors[name],stroke_width=1,stroke_fill="black")
    # Paired crops preserve spatial alignment for a human reviewer.
    x0,y0,x1,y1=bounds
    pad=8; box=(max(0,x0-pad),max(0,y0-pad),min(size[0],x1+pad+1),min(size[1],y1+pad+1))
    crops=[x.crop(box) for x in (src,im)]
    sheet=Image.new("RGB",(crops[0].width*2,crops[0].height+16),(24,24,24))
    for i,c in enumerate(crops): sheet.paste(c,(i*c.width,16))
    d=ImageDraw.Draw(sheet); d.text((2,2),"Blender",fill="white");d.text((crops[0].width+2,2),"Candidate",fill="white")
    sheet.save(a.destination/(name+".png"))
sheet=Image.new("RGB",(size[0],size[1]*3+48),(24,24,24))
d=ImageDraw.Draw(sheet)
for i,(label,pic) in enumerate((("Blender region guide",overlay),("Expected edges",Image.fromarray(edges.astype(np.uint8)*255).convert("RGB")),("Generated candidate",im))):
    y=i*(size[1]+16);d.text((4,y+2),label,fill="white");sheet.paste(pic,(0,y+16))
sheet.save(a.destination/"comparison.jpg",quality=94)
(a.destination/"metrics.json").write_text(json.dumps(report,indent=2)+"\n")
(a.destination/"semantic-review.json").write_text(json.dumps({"status":"pending","criteria":{k:None for k in (["centered_double_doors","bar_left_of_entrance","dance_floor_proportions","column_positions","consistent_materials","fixed_architecture","no_portable_props"] if a.camera=="reverse" else ["raised_stage","grand_piano","drum_kit","curtain_backdrop","clear_center_stage","no_sofa_on_stage","fixed_architecture","no_portable_props"])},"notes":""},indent=2)+"\n")
print(json.dumps(report,indent=2))
