#!/usr/bin/env python3
"""Render simple original 3D scene plates with Blender in background mode.
This is a free procedural 3D renderer, not a text-to-3D or photorealistic AI model.
"""
import argparse, json, math, random, sys
from pathlib import Path

def arg_after_double_dash():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--plan",type=Path,required=True)
    return p.parse_args(args)

def reset_scene(bpy):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials,):
        pass

def mat(bpy,name,color,metallic=0.0,roughness=0.78):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Metallic"].default_value=metallic
    bs.inputs["Roughness"].default_value=roughness
    return m

def cube(bpy,name,loc,scale,material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name
    o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new("Soft edges","BEVEL"); mod.width=bevel; mod.segments=3
        o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return o

def sphere(bpy,name,loc,scale,material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc); o=bpy.context.object
    o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material); bpy.ops.object.shade_smooth(); return o

def cylinder(bpy,name,loc,radius,depth,material,rotation=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=radius,depth=depth,location=loc,rotation=rotation or (0,0,0))
    o=bpy.context.object;o.name=name;o.data.materials.append(material);return o

def build_scene(bpy, text, index, output):
    random.seed(index*7919)
    scene=bpy.context.scene
    reset_scene(bpy)
    palette=[
      ((.018,.055,.095),(.06,.20,.28),(.82,.56,.28),(.025,.08,.10)),
      ((.06,.045,.10),(.22,.15,.30),(.88,.55,.32),(.06,.07,.14)),
      ((.025,.09,.07),(.12,.28,.20),(.82,.68,.38),(.02,.07,.06)),
      ((.12,.07,.045),(.32,.17,.10),(.88,.60,.35),(.07,.045,.035)),
      ((.035,.07,.13),(.13,.23,.38),(.62,.78,.88),(.02,.04,.08))]
    bg,mid,gold,deep=palette[(index-1)%len(palette)]
    ground=mat(bpy,"Ground",deep); env=mat(bpy,"Environment",mid); accent=mat(bpy,"Warm accents",gold)
    skin=mat(bpy,"Character skin",(.72,.48,.31)); coat=mat(bpy,"Character coat",(.025,.055,.09)); dark=mat(bpy,"Details",(.008,.012,.02))
    words=text.lower()
    kind=next((k for k,terms in {
      "water":["sea","ocean","river","water","ship","بحر","ماء","نهر","سفينة"],
      "forest":["forest","jungle","tree","woods","غابة","شجرة"],
      "desert":["desert","sand","sun","الصحراء","رمال","شمس"],
      "night":["night","dark","midnight","ليل","ظلام"]}.items() if any(t in words for t in terms)),"city")
    cube(bpy,"Ground plane",(0,0,-.35),(24,18,.5),ground)
    # Distant backdrop and environment-specific geometry.
    cube(bpy,"Backdrop",(0,5,4),(24,.4,10),mat(bpy,"Backdrop material",bg))
    if kind=="water":
        for j in range(4):
            cube(bpy,"Ocean band",(0,2.6-j*.85,.0-j*.18),(23,.65,.12),env if j%2==0 else accent)
        for j in range(5):
            cube(bpy,"Distant wave",(random.uniform(-8,8),2.2-j*.45,.35),(random.uniform(1,3),.07,.035),accent)
        cube(bpy,"Distant vessel",(3,2.0,1.1),(3,.55,.45),dark,.12)
        cube(bpy,"Mast",(3,2.0,2.0),(.09,.09,2.0),accent)
    elif kind=="forest":
        for j in range(16):
            x=-9+j*1.2; y=random.uniform(2.0,4.0); h=random.uniform(2.7,5.0)
            cylinder(bpy,"Tree trunk",(x,y,h*.25),.16,h*.5,dark)
            bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=random.uniform(.8,1.25),radius2=.05,depth=h,location=(x,y,h))
            bpy.context.object.data.materials.append(env if j%2 else accent)
    elif kind=="desert":
        for j in range(5):
            sphere(bpy,"Dune",(random.uniform(-8,8),2.5+j*.35,-.15),(random.uniform(2.5,4.5),1.0,.55),env)
        sphere(bpy,"Sun",(5,3.8,5.0),(1.0,1.0,1.0),accent)
    elif kind=="night":
        for j in range(45):
            sphere(bpy,"Star",(random.uniform(-10,10),3.8,random.uniform(2.2,7.8)),(.035,.035,.035),accent)
        for j in range(12):
            cube(bpy,"Night skyline",(-9+j*1.65,2,random.uniform(.8,2.5)),(1.2,.8,random.uniform(2,5)),env)
    else:
        for j in range(12):
            h=random.uniform(2.5,6.5); x=-9+j*1.65
            cube(bpy,"City building",(x,2,h/2),(1.25,1.1,h),env,.08)
            for z in range(1,int(h),2):
                cube(bpy,"Lit window",(x,1.42,z),(.16,.035,.22),accent)
    # Original simplified human figure, staged in foreground.
    px=1.5 if index%2 else -1.2
    sphere(bpy,"Head",(px,-1.3,3.0),(.62,.52,.68),skin)
    cube(bpy,"Torso",(px,-1.25,1.85),(1.0,.62,1.55),coat,.18)
    for side in (-1,1):
        cylinder(bpy,"Leg",(px+side*.28,-1.3,.55),.16,1.15,dark)
        sphere(bpy,"Boot",(px+side*.28,-1.55,.12),(.3,.48,.16),dark)
        cylinder(bpy,"Arm",(px+side*.68,-1.3,2.05),.13,1.15,coat,rotation=(0,side*.25,side*.35))
    # Camera and cinematic lighting.
    bpy.ops.object.camera_add(location=(0,-17,7.0)); cam=bpy.context.object
    direction=(0,0,2.2); cam.rotation_euler=(math.radians(72),0,0)
    # Aim camera at scene center.
    from mathutils import Vector
    cam.rotation_euler=(Vector(direction)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=42; scene.camera=cam
    bpy.ops.object.light_add(type="AREA",location=(-5,-7,9)); key=bpy.context.object; key.data.energy=1700; key.data.shape="DISK"; key.data.size=8
    key.rotation_euler=(math.radians(25),0,math.radians(-25))
    bpy.ops.object.light_add(type="AREA",location=(6,1,6)); rim=bpy.context.object; rim.data.energy=950; rim.data.color=(1.0,.63,.35); rim.data.size=6
    rim.rotation_euler=(math.radians(20),0,math.radians(145))
    scene.render.engine="BLENDER_EEVEE_NEXT" if hasattr(bpy.types, "BLENDER_EEVEE_NEXT") else "BLENDER_EEVEE"
    scene.render.resolution_x=1280; scene.render.resolution_y=720; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"; scene.render.film_transparent=False
    scene.world.color=bg
    scene.view_settings.view_transform="Standard"
    scene.render.filepath=str(output)
    bpy.ops.render.render(write_still=True)

def main():
    import bpy
    a=arg_after_double_dash()
    data=json.loads(a.plan.read_text(encoding="utf-8"))
    folder=a.plan.parent/"scenes";folder.mkdir(parents=True,exist_ok=True)
    for i,s in enumerate(data.get("scenes",[]),1):
        out=folder/f"scene-{i:04d}.png"
        build_scene(bpy,s.get("text",""),i,out)
        s["visual_asset"]=f"production/scenes/{out.name}"
        s["asset_ready"]=True
        s["visual_kind"]="procedural_blender_3d_render"
        s["review_status"]="auto_generated_3d_plate_needs_editorial_review"
    data.setdefault("limitations",[]).append("3D plates are procedural Blender renders with simple geometry; they are not photorealistic AI-generated scenes or character animation.")
    a.plan.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"status":"completed","blender_3d_scenes":len(data.get("scenes",[]))}))
if __name__=="__main__": main()
