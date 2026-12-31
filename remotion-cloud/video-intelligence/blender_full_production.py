#!/usr/bin/env python3
"""AIVISOR full Blender production: procedural 3D shots, animation, camera, edit and audio mix.
Run inside Blender: blender -b --python blender_full_production.py -- --plan ... --narration ... --music ... --output ...
"""
import argparse, json, math, random, subprocess, sys
from pathlib import Path
from mathutils import Vector

def args():
    tail=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--plan",type=Path,required=True)
    p.add_argument("--narration",type=Path,required=True)
    p.add_argument("--music",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--fps",type=int,default=30)
    p.add_argument("--width",type=int,default=1280)
    p.add_argument("--height",type=int,default=720)
    return p.parse_args(tail)

def material(bpy,name,color,rough=.7,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1);bs.inputs["Roughness"].default_value=rough;bs.inputs["Metallic"].default_value=metal
    return m

def add_cube(bpy,name,loc,scale,mat,bevel=.0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
    if bevel:
        b=o.modifiers.new("Rounded edges","BEVEL");b.width=bevel;b.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o

def add_sphere(bpy,name,loc,scale,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=loc);o=bpy.context.object;o.name=name;o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);bpy.ops.object.shade_smooth();return o

def key(obj,frame,loc=None,rot=None):
    if loc is not None: obj.location=loc;obj.keyframe_insert(data_path="location",frame=frame)
    if rot is not None: obj.rotation_euler=rot;obj.keyframe_insert(data_path="rotation_euler",frame=frame)

def make_shot(bpy,scene_data,index,frames,fps,out,width,height):
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    random.seed(index*197)
    sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=frames;sc.render.fps=fps
    palette=[((.012,.035,.07),(.07,.18,.25),(.8,.48,.2),(.015,.055,.07)),
             ((.05,.035,.08),(.2,.13,.27),(.85,.5,.27),(.035,.04,.09)),
             ((.015,.07,.05),(.1,.25,.17),(.8,.68,.35),(.015,.05,.04)),
             ((.1,.05,.03),(.3,.15,.08),(.85,.55,.3),(.05,.03,.025))]
    bg,mid,gold,deep=palette[(index-1)%len(palette)]
    floor=material(bpy,"Floor",deep);env=material(bpy,"Set",mid);trim=material(bpy,"Warm details",gold)
    skin=material(bpy,"Character skin",(.66,.42,.27));coat=material(bpy,"Character clothing",(.018,.045,.075));black=material(bpy,"Dark details",(.006,.009,.014))
    add_cube(bpy,"Stage",(0,0,-.35),(22,18,.5),floor)
    add_cube(bpy,"Backdrop",(0,5,4),(24,.4,10),material(bpy,"Backdrop",bg))
    text=(scene_data.get("text","")).lower()
    kind=next((k for k,terms in {"water":["sea","ocean","river","water","ship","بحر","ماء","نهر"],
      "forest":["forest","jungle","tree","woods","غابة","شجرة"],"desert":["desert","sand","sun","الصحراء","رمال"],
      "night":["night","dark","midnight","ليل","ظلام"]}.items() if any(t in text for t in terms)),"city")
    if kind=="water":
        for j in range(5): add_cube(bpy,"Ocean layer",(0,2.4-j*.8,.1-j*.14),(23,.5,.12),env if j%2 else trim)
        ship=add_cube(bpy,"Distant ship",(3,1.9,1.0),(2.7,.5,.4),black,.1)
        mast=add_cube(bpy,"Ship mast",(3,1.9,1.8),(.07,.07,1.6),trim)
    elif kind=="forest":
        for j in range(14):
            x=-9+j*1.4;h=random.uniform(3,5)
            add_cube(bpy,"Tree trunk",(x,2.8,h*.25),(.22,.25,h*.5),black)
            bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=1.0,radius2=.05,depth=h,location=(x,2.8,h))
            bpy.context.object.data.materials.append(env if j%2 else trim)
    elif kind=="desert":
        for j in range(6): add_sphere(bpy,"Dune",(random.uniform(-8,8),2.7+j*.25,-.1),(random.uniform(2,4),1,.45),env)
        add_sphere(bpy,"Sun",(5,3.6,5),(1,1,1),trim)
    elif kind=="night":
        for j in range(40): add_sphere(bpy,"Star",(random.uniform(-10,10),3.7,random.uniform(2,8)),(.035,.035,.035),trim)
        for j in range(12): add_cube(bpy,"Night skyline",(-9+j*1.6,2,1.5),(1.2,.8,3),env)
    else:
        for j in range(12):
            h=random.uniform(2.5,6);x=-9+j*1.6
            add_cube(bpy,"Building",(x,2,h/2),(1.25,1,h),env,.06)
            for z in range(1,int(h),2): add_cube(bpy,"Window",(x,1.45,z),(.14,.04,.2),trim)
    # Reusable stylized 3D character with independently animated body, head and limbs.
    root=bpy.data.objects.new("Character root",None);sc.collection.objects.link(root)
    head=add_sphere(bpy,"Character head",(0,0,0),(.52,.48,.58),skin)
    body=add_cube(bpy,"Character torso",(0,0,0),(.85,.5,1.25),coat,.16)
    head.parent=root;body.parent=root;head.location=(0,0,2.65);body.location=(0,0,1.55)
    limbs=[]
    for side in (-1,1):
        leg=add_cube(bpy,"Leg",(0,0,0),(.22,.25,.95),black,.06);leg.parent=root;leg.location=(side*.24,0,.48);limbs.append((leg,side,"leg"))
        arm=add_cube(bpy,"Arm",(0,0,0),(.2,.22,.9),coat,.06);arm.parent=root;arm.location=(side*.55,0,1.7);limbs.append((arm,side,"arm"))
    # face: eyes and mouth parented to head
    for side in (-1,1):
        eye=add_sphere(bpy,"Eye",(0,0,0),(.055,.045,.07),black);eye.parent=head;eye.location=(side*.18,-.43,.08)
    mouth=add_cube(bpy,"Mouth",(0,0,0),(.2,.035,.035),black);mouth.parent=head;mouth.location=(0,-.46,-.16)
    root.location=(-.8,-1.4,0);root.keyframe_insert(data_path="location",frame=1)
    root.location=(.8,-1.4,0);root.keyframe_insert(data_path="location",frame=frames)
    for f in range(1,frames+1,max(1,fps//2)):
        sc.frame_set(f);phase=(f/frames)*math.pi*4
        root.location.z=.06*math.sin(phase);root.keyframe_insert(data_path="location",frame=f)
        head.rotation_euler[1]=.10*math.sin(phase*.5);head.keyframe_insert(data_path="rotation_euler",frame=f)
        for obj,side,kind_limb in limbs:
            obj.rotation_euler[1]=(0.32 if kind_limb=="arm" else -0.38)*math.sin(phase*1.7+side*math.pi/2)
            obj.keyframe_insert(data_path="rotation_euler",frame=f)
    # camera push and lateral move
    bpy.ops.object.camera_add(location=(0,-15,6));cam=bpy.context.object;cam.data.lens=42
    cam.rotation_euler=(Vector((0,0,2))-cam.location).to_track_quat("-Z","Y").to_euler();sc.camera=cam
    cam.location=(-.4,-16,6.5);cam.keyframe_insert(data_path="location",frame=1)
    cam.location=(.5,-14,6.1);cam.keyframe_insert(data_path="location",frame=frames)
    bpy.ops.object.light_add(type="AREA",location=(-5,-6,9));keylight=bpy.context.object;keylight.data.energy=1500;keylight.data.shape="DISK";keylight.data.size=7
    keylight.rotation_euler=(Vector((0,0,1))-keylight.location).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.light_add(type="AREA",location=(6,2,6));rim=bpy.context.object;rim.data.energy=900;rim.data.color=(1,.58,.32);rim.data.size=5
    rim.rotation_euler=(Vector((0,0,2))-rim.location).to_track_quat("-Z","Y").to_euler()
    sc.render.engine="BLENDER_EEVEE_NEXT" if bpy.app.version >= (4,2,0) else "BLENDER_EEVEE"
    sc.render.resolution_x=width;sc.render.resolution_y=height;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format="PNG";sc.render.film_transparent=False
    sc.view_settings.view_transform="Standard"
    sc.render.filepath=str(out);sc.render.image_settings.color_mode="RGB"
    sc.render.filepath=str(out)
    # Render this shot to a numbered PNG sequence.
    sc.render.image_settings.file_format="PNG";sc.render.filepath=str(out/"frame_")
    bpy.ops.render.render(animation=True)
    return out

def assemble(bpy,clips,narration,music,output,total_frames,fps,width,height):
    sc=bpy.context.scene
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    sc.sequence_editor_create();se=sc.sequence_editor
    cursor=1
    for i,clip in enumerate(clips):
        # PNG sequence is imported as an image strip, preserving shot animation and order.
        files=sorted(clip.glob("frame_*.png"))
        if not files: raise RuntimeError("No rendered frames for "+str(clip))
        strip=se.strips.new_image("3D shot "+str(i+1),str(files[0]),channel=1,frame_start=cursor)
        for f in files[1:]: strip.elements.append(f.name)
        strip.frame_final_duration=len(files);cursor+=len(files)
    voice=se.strips.new_sound("Narration",str(narration),channel=2,frame_start=1);voice.volume=1.0
    score=se.strips.new_sound("Original ambient score",str(music),channel=3,frame_start=1);score.volume=.16
    score.frame_final_duration=total_frames
    sc.frame_start=1;sc.frame_end=total_frames;sc.render.fps=fps
    sc.render.resolution_x=width;sc.render.resolution_y=height;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format="FFMPEG";sc.render.ffmpeg.format="MPEG4";sc.render.ffmpeg.codec="H264"
    sc.render.ffmpeg.constant_rate_factor="HIGH";sc.render.ffmpeg.audio_codec="AAC";sc.render.filepath=str(output)
    sc.render.engine="BLENDER_EEVEE_NEXT" if bpy.app.version >= (4,2,0) else "BLENDER_EEVEE"
    bpy.ops.render.render(animation=True)

def main():
    import bpy
    a=args();data=json.loads(a.plan.read_text(encoding="utf-8"))
    a.output.parent.mkdir(parents=True,exist_ok=True);tmp=a.output.parent/"blender_shots";tmp.mkdir(exist_ok=True)
    fps=a.fps;clips=[];cursor=0
    for i,s in enumerate(data.get("scenes",[]),1):
        frames=max(2,int(round((float(s["end"])-float(s["start"]))*fps)))
        folder=tmp/f"shot_{i:04d}";folder.mkdir(exist_ok=True)
        make_shot(bpy,s,i,frames,fps,folder,a.width,a.height)
        clips.append(folder);cursor+=frames
    assemble(bpy,clips,a.narration,a.music,a.output,cursor,fps,a.width,a.height)
    print(json.dumps({"status":"rendered","engine":"Blender","shots":len(clips),"frames":cursor,"output":str(a.output)}))
if __name__=="__main__":main()
