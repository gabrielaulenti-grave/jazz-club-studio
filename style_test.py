"""Opt-in GPU experiment. --prepare-only needs only numpy and Pillow."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser()
p.add_argument("--source",type=Path,default=Path("output"))
p.add_argument("--camera",default="front")
p.add_argument("--destination",type=Path,default=Path("style-output"))
p.add_argument("--prepare-only",action="store_true")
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
models=[a.base,"lllyasviel/control_v11f1p_sd15_depth","lllyasviel/control_v11p_sd15_canny"]
recipe={"geometry_version":manifest.get("geometry_version"),"camera":a.camera,"source_sha256":{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in paths},"models":models,"seed":a.seed,"resolution":[a.width,height],"steps":a.steps,"guidance_scale":6.5,"control_scales":[a.depth_scale,a.edge_scale],"depth_transform":{"inverse_percentiles":[float(lo),float(hi)]},"prompt":prompt,"negative_prompt":negative,"status":"prepared"}
def save(): (dest/"recipe.json").write_text(json.dumps(recipe,indent=2)+"\n")
save()
if not a.prepare_only:
    import torch, diffusers
    from diffusers import ControlNetModel, StableDiffusionControlNetPipeline, UniPCMultistepScheduler
    if not torch.cuda.is_available(): raise SystemExit("GPU required; preparation complete. No inference attempted.")
    controls=[ControlNetModel.from_pretrained(x,torch_dtype=torch.float16) for x in models[1:]]
    pipe=StableDiffusionControlNetPipeline.from_pretrained(models[0],controlnet=controls,torch_dtype=torch.float16)
    pipe.scheduler=UniPCMultistepScheduler.from_config(pipe.scheduler.config)
    pipe.enable_model_cpu_offload()
    pipe.enable_vae_slicing()
    result=pipe(prompt=prompt,negative_prompt=negative,image=[d,e],width=a.width,height=height,num_inference_steps=a.steps,guidance_scale=6.5,controlnet_conditioning_scale=[a.depth_scale,a.edge_scale],generator=torch.Generator(device="cpu").manual_seed(a.seed))
    result.images[0].save(dest/"candidate.png")
    recipe.update(status="candidate_requires_review",diffusers=diffusers.__version__,torch=torch.__version__,nsfw_flag=result.nsfw_content_detected)
    save()
print(dest)
