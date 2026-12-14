"""Simple period microphone, separate from the immutable architectural set.
All dimensions use the club's feet-like Blender units.
"""
import bpy
from mathutils import Vector

CENTER=(0.0,11.50,6.23)
DECK=1.54
PREFIX="Performance microphone"

def add_microphone():
    if any(o.name.startswith(PREFIX) for o in bpy.context.scene.objects):
        raise ValueError("Microphone already present")
    coll=bpy.data.collections.new(PREFIX)
    bpy.context.scene.collection.children.link(coll)
    def material(name,color,metal,rough):
        m=bpy.data.materials.new(PREFIX+" "+name);m.use_nodes=True
        p=m.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value=(*color,1)
        p.inputs["Metallic"].default_value=metal
        p.inputs["Roughness"].default_value=rough
        return m
    silver=material("satin silver",(.57,.59,.61),.92,.26)
    dark=material("dark grille",(.024,.025,.027),.35,.53)
    base=material("black enamel",(.025,.024,.027),.32,.30)
    x,y,z=CENTER
    def finish(name,m,bevel):
        o=bpy.context.object;o.name=PREFIX+" "+name
        o.data.materials.append(m)
        for old in list(o.users_collection):old.objects.unlink(o)
        coll.objects.link(o)
        if bevel:
            b=o.modifiers.new("Soft machined edges","BEVEL");b.width=bevel;b.segments=3
            o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return o
    def box(name,loc,size,m,bevel):
        bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
        o=bpy.context.object;o.dimensions=size
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        return finish(name,m,bevel)
    def cylinder(name,z1,z2,r,m,bevel=.005):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=z2-z1,location=(x,y,(z1+z2)/2))
        return finish(name,m,bevel)
    cylinder("round weighted base",DECK+.005,DECK+.085,.43,base,.025)
    cylinder("base collar",DECK+.08,DECK+.22,.10,silver,.009)
    cylinder("stand outer tube",DECK+.19,4.20,.032,silver)
    cylinder("adjustment collar",4.13,4.27,.046,base)
    cylinder("stand inner tube",4.20,z-.35,.023,silver,.003)
    cylinder("swivel mount",z-.37,z-.23,.065,silver,.012)
    box("rounded broadcast head",(x,y,z),(.38,.24,.56),silver,.085)
    # Inset dark panels and broad horizontal silver ribs on both faces.
    # Enough silhouette for framing; photographic mesh detail is deferred.
    for side in (-1,1):
        box("grille panel "+str(side),(x,y+side*.116,z),(.294,.026,.438),dark,.012)
        for i in range(7):
            box("grille rib "+str(side)+" "+str(i),(x,y+side*.135,z+(i-3)*.060),(.291,.016,.019),silver,.006)
    bpy.context.view_layer.update()
    assert len(coll.objects)==23,len(coll.objects)
    return {"center":list(CENTER),"deck":DECK,"head_dimensions":[.38,.27,.56],"base_diameter":.86,"objects":len(coll.objects)}
