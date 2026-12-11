"""Opt-in conditioned inference. --prepare-only needs only numpy and Pillow."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser()
p.add_argument("--source",type=Path,default=Path("output"))
p.add_argument("--camera",default="front")
p.add_argument("--destination",type=Path,default=Path("style-output"))
p.add_argument("--prepare-only",action="store_true")
p.add_argument("--device",choices=["cuda","cpu"],default="cuda")
p.add_argument("--control-mode",choices=["dual","depth","edge"],default="dual")
p.add_argument("--prompt-profile",choices=["baseline","stage"],default="baseline")
p.add_argument("--seed",type=int,default=28461)
p.add_argument("--depth-scale",type=float,default=.85)
p.add_argument("--edge-scale",type=float,default=.65)
p.add_argument("--steps",type=int,default=28)
p.add_argument("--width",type=int,default=768)
p.add_argument("--base",default="stable-diffusion-v1-5/stable-diffusion-v1-5")
a=p.parse_args()
assert a.width%128==0, "Choose width divisible by 128 for exact 16:9 and 8-pixel latent alignment"
height=a.width*9//16
manifest=json.loads((a.source/"manifest.json").read_text())
assert a.camera in manifest["cameras"]
dest=a.destination/a.camera
dest.mkdir(parents=True,exist_ok=True)
paths=[a.source/(a.camera+s+".png") for s in ("","_depth","_edges","_objects")]
depth=np.asarray(Image.open(paths[1]),dtype=np.float32)
ids=np.asarray(Image.open(paths[3]))
valid=ids>0
feet=manifest["depth_far_ft"]-(depth/65535)*(manifest["depth_far_ft"]-manifest["depth_near_ft"])
inv=1/np.maximum(feet,.5)
lo,hi=np.percentile(inv[valid],[2,98])
assert hi>lo
relative=np.where(valid,np.clip((inv-lo)/(hi-lo),0,1),0)
d=Image.fromarray(np.rint(relative*255).astype(np.uint8)).convert("RGB").resize((a.width,height),Image.Resampling.BILINEAR)
e=Image.open(paths[2]).convert("RGB").resize((a.width,height),Image.Resampling.NEAREST)
assert d.getextrema()[0][0]<d.getextrema()[0][1], 'Degenerate conditioning depth'
assert e.getextrema()[0]==(0,255), 'Degenerate conditioning edges'
d.save(dest/"control-depth.png");e.save(dest/"control-edge.png")
prompt="Photorealistic cinematic interior photograph of an intimate vintage Art Deco jazz club at closing time, empty room, dark polished walnut, brass trim, burgundy velvet curtains and banquettes, round red tablecloths, glowing amber table lamps, parquet dance floor, faithful architectural composition, natural materials, realistic furniture and instruments, subdued warm light"
views={"front":"wide frontal view toward the curved stage, grand piano on left, clear center stage, drum kit on right","reverse":"view from stage toward central double doors, bar to left of entrance","bar_overview":"view across club toward bar and entrance","stage_medium":"medium view of the clear center stage"}
prompt+=", "+views.get(a.camera,"oblique view of the club")
negative="people, microphone, microphone stand, upright bass, double bass, trumpet, music stand, extra rooms, extra doors, mirrored architecture, missing columns, warped furniture, changed layout, text, watermark, illustration, cartoon"
if a.prompt_profile=="stage":
    if a.camera in ("front","stage_medium","left","right","elevated"):
        prompt="Photorealistic cinematic interior photograph of an intimate vintage Art Deco live jazz music venue at closing time. Clearly raised curved wooden performance stage with brass nosing, deep burgundy stage curtains behind it, a recognizable black grand piano on the audience-left of the stage and an acoustic jazz drum kit with cymbals on the audience-right, unobstructed empty center stage. Audience seating and burgundy banquettes ONLY beside the dance floor, never on the stage. Dark polished walnut, amber table lamps, red tablecloths, parquet dance floor, realistic furniture, faithful camera composition. "+views.get(a.camera,"Oblique view of the club.")
        negative+=", sofa on stage, couch on stage, banquette on stage, armchair on stage, lounge seating on performance platform, seating replacing instruments, missing piano, missing drums"
    elif a.camera in ("reverse","bar_overview"):
        prompt="Photorealistic vintage Art Deco jazz club, camera looking away from the stage toward the entrance wall. Centered closed double doors, bar to the left of the doors as seen from the stage, dark walnut paneling, brass trim, burgundy banquettes along walls, round red tablecloths and warm amber table lamps, broad rectangular parquet dance floor, empty room, realistic materials, preserve exact camera composition."
        negative+=", bar on wrong side, extra entrance, stage facing camera, sofa on dance floor"
models=[a.base,"lllyasviel/control_v11f1p_sd15_depth","lllyasviel/control_v11p_sd15_canny"]
selected={"dual":[0,1],"depth":[0],"edge":[1]}[a.control_mode]
recipe={"prompt_profile":a.prompt_profile,"device":a.device,"control_mode":a.control_mode,"geometry_version":manifest.get("geometry_version"),"camera":a.camera,"source_sha256":{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in paths},"models":[models[0]]+[models[i+1] for i in selected],"seed":a.seed,"resolution":[a.width,height],"steps":a.steps,"guidance_scale":6.5,"control_scales":[[a.depth_scale,a.edge_scale][i] for i in selected],"depth_transform":{"inverse_percentiles":[float(lo),float(hi)]},"prompt":prompt,"negative_prompt":negative,"status":"prepared"}
def save(): (dest/"recipe.json").write_text(json.dumps(recipe,indent=2)+"\n")
save()
if not a.prepare_only:
    import torch, diffusers
    from diffusers import ControlNetModel, StableDiffusionControlNetPipeline, UniPCMultistepScheduler
    if a.device=="cuda" and not torch.cuda.is_available(): raise SystemExit("GPU required; preparation complete. No inference attempted.")
    if a.device=="cpu" and a.control_mode=="dual" and (a.width>512 or a.steps>15):
        raise SystemExit("CPU dual experiment limited to width <=512 and <=15 steps.")
    dtype=torch.float16 if a.device=="cuda" else torch.float32
    controls=[ControlNetModel.from_pretrained(models[i+1],torch_dtype=dtype,low_cpu_mem_usage=True) for i in selected]
    pipe=StableDiffusionControlNetPipeline.from_pretrained(models[0],controlnet=controls if len(controls)>1 else controls[0],torch_dtype=dtype,low_cpu_mem_usage=True)
    pipe.scheduler=UniPCMultistepScheduler.from_config(pipe.scheduler.config)
    if a.device=="cuda": pipe.enable_model_cpu_offload()
    else:
        pipe.to("cpu")
        pipe.enable_attention_slicing("max")
    pipe.enable_vae_slicing()
    result=pipe(prompt=prompt,negative_prompt=negative,image=[d,e] if len(selected)>1 else [d,e][selected[0]],width=a.width,height=height,num_inference_steps=a.steps,guidance_scale=6.5,controlnet_conditioning_scale=recipe["control_scales"] if len(selected)>1 else recipe["control_scales"][0],generator=torch.Generator(device="cpu").manual_seed(a.seed))
    result.images[0].save(dest/"candidate.png")
    recipe.update(status="candidate_requires_review",diffusers=diffusers.__version__,torch=torch.__version__,nsfw_flag=result.nsfw_content_detected)
    save()
print(dest)
