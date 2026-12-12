"""One ray-traced master per physical setup. Blender 4.2 save_render applies
the scene view/display transform to PNG, not to scene-linear OpenEXR.
Use from Blender Python; no external OCIO installation required.
"""
import bpy, time, hashlib, os
from pathlib import Path
from contextlib import contextmanager

@contextmanager
def output_settings(scene,fmt,depth,exposure,look):
    s=scene.render.image_settings;v=scene.view_settings
    old=(s.file_format,s.color_mode,s.color_depth,s.exr_codec,s.color_management,v.exposure,v.look,scene.render.dither_intensity)
    try:
        s.file_format=fmt;s.color_mode="RGB";s.color_depth=str(depth)
        s.color_management="FOLLOW_SCENE"
        if fmt=="OPEN_EXR":s.exr_codec="ZIP"
        v.exposure=exposure;v.look=look
        scene.render.dither_intensity=0
        yield
    finally:
        fmt0,mode,depth0,codec,cm,ev,look0,dither=old
        s.file_format=fmt0;s.color_mode=mode;s.color_depth=depth0;s.exr_codec=codec;s.color_management=cm
        v.exposure=ev;v.look=look0;scene.render.dither_intensity=dither

def save_master(scene,path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    result=bpy.data.images.get("Render Result")
    assert result is not None
    with output_settings(scene,"OPEN_EXR",16,0,scene["e3_baseline_look"]):
        result.save_render(str(path),scene=scene)
    assert path.stat().st_size>0
    return {"file":path.name,"bytes":path.stat().st_size,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"encoding":"scene-linear RGB half float ZIP OpenEXR"}

def export_png(scene,image,path,exposure,look):
    start=time.monotonic()
    with output_settings(scene,"PNG",8,exposure,look):
        image.save_render(str(path),scene=scene)
    return {"file":Path(path).name,"bytes":Path(path).stat().st_size,"seconds":time.monotonic()-start,"exposure":exposure,"look":look}

def grade_master(scene,master,variants,out):
    start=time.monotonic()
    im=bpy.data.images.load(str(master),check_existing=False)
    try:
        assert im.is_float and im.size[0]>0
        # Blender's scene-linear input space for standard RGB EXR.
        im.colorspace_settings.name="Linear Rec.709"
        return {"load_seconds":time.monotonic()-start,"input_colorspace":im.colorspace_settings.name,
                "variants":{name:export_png(scene,im,Path(out)/(name+".png"),ev,look) for name,(ev,look) in variants.items()}}
    finally:bpy.data.images.remove(im)

def color_config(scene):
    # Hash Blender's bundled OCIO config (or explicitly selected config).
    config=Path(os.environ.get("OCIO") or bpy.utils.system_resource("DATAFILES",path="colormanagement/config.ocio"))
    return {"blender":bpy.app.version_string,"ocio_config":str(config),"ocio_config_sha256":hashlib.sha256(config.read_bytes()).hexdigest() if config.is_file() else None,"display":scene.display_settings.display_device,"view":scene.view_settings.view_transform,"gamma":scene.view_settings.gamma,"baseline_look":scene["e3_baseline_look"]}
