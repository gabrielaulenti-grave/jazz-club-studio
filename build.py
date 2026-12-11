import bpy, json, math, os
from mathutils import Vector
from pathlib import Path
cfg=json.loads(Path("scene.json").read_text())
out=Path("output").resolve(); out.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def box(name,loc,size,color):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=size; o.color=(*color,1)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return o
def cyl(name,loc,r,h,color):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=h,location=loc)
    o=bpy.context.object; o.name=name; o.color=(*color,1); return o
wood=(.30,.16,.08); red=(.35,.04,.08); gold=(.65,.42,.16)
w=cfg["room"]["width"]; l=cfg["room"]["length"]; h=cfg["room"]["height"]
box("Floor",(0,0,-.15),(w,l,.3),wood)
for x in [-w/2,w/2]: box("Side wall",(x,0,h/2),(.3,l,h),wood)
box("Stage wall",(0,l/2,h/2),(w,.3,h),red)
for x in [-10.5,10.5]: box("Entrance wall",(x,-l/2,h/2),(15,.3,h),wood)
box("Entrance lintel",(0,-l/2,10),(6,.3,4),wood)
box("Ceiling",(0,0,h+.15),(w,l,.3),wood)
d=cfg["dance_floor"]; box("Dance floor",(*d["center"],.025),(d["width"],d["depth"],.05),gold)
s=cfg["stage"]; box("Stage",(0,l/2-s["depth"]/2,s["height"]/2),(s["width"],s["depth"],s["height"]),wood)
b=cfg["bar"]; box("Bar",b["center"]+[b["size"][2]/2],b["size"],wood)
for x in [-15,15]:
    box("Banquette",(x,1,.9),(2,23,1.8),red)
    for y in [-9,-3,3,9]:
        cyl("Table",(x*.83,y,2.5),1.25,.18,red)
        cyl("Table pedestal",(x*.83,y,1.2),.16,2.4,wood)
        for dy in [-2,2]:
            box("Chair",(x*.83,y+dy,.85),(1.2,1.2,1.7),wood)
    for y in [-11,11]: cyl("Column",(x,y,h/2),.75,h,gold)
box("Piano placeholder",(-7,15,3),(6,4,3),(.04,.04,.04))
cyl("Microphone stand",(0,12,3.6),.06,4.2,(.1,.1,.1))
cyl("Bass placeholder",(5,15,3.5),.65,4,wood)
for x,y,r in [(8,16,1),(10,16,.65),(9,14,.65)]: cyl("Drum placeholder",(x,y,2.5),r,2,gold)
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'; scene.display.shading.color_type='OBJECT'
scene.display.shading.show_shadows=True; scene.display.shading.show_cavity=True
scene.render.resolution_x=960; scene.render.resolution_y=540; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
cameras={}
for name,(pos,target) in cfg["cameras"].items():
    bpy.ops.object.camera_add(location=pos)
    cam=bpy.context.object; cam.name=name; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=24; cameras[name]=cam
scene.camera=cameras["front"]
bpy.ops.wm.save_as_mainfile(filepath=str(out/"club.blend"))
for name,cam in cameras.items():
    scene.camera=cam; scene.render.filepath=str(out/(name+".png")); bpy.ops.render.render(write_still=True)
