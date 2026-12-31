"""
Build the recurring What-If hero in Blender.
Golden skin, vivid red hair, green hoodie. Modular mesh parts and a starter armature.
Run: blender -b --python whatif_hero_model.py
Outputs: whatif_hero.blend and whatif_hero_turntable.png
"""
import bpy, math, os
from mathutils import Vector

bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def material(name, color, rough=0.65):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1); p.inputs["Roughness"].default_value=rough
    return m
gold=material("Skin | warm golden",(.92,.57,.10))
red=material("Hair | vivid red",(.72,.018,.025))
green=material("Hoodie | bright green",(.025,.42,.095))
dark=material("Ink | near black",(.012,.009,.012))
white=material("Eyes | ivory",(.98,.96,.82))
iris=material("Eyes | deep brown",(.10,.035,.015))
sole=material("Shoes | charcoal",(.025,.03,.04))
def uv(name,loc,scale,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat)
    for f in o.data.polygons:f.use_smooth=True
    return o
def capsule(name,a,b,r,mat):
    v=Vector(b)-Vector(a); mid=(Vector(a)+Vector(b))/2
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=v.length, location=mid)
    o=bpy.context.object;o.name=name;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.data.materials.append(mat)
    be=o.modifiers.new("Rounded cartoon edges","BEVEL");be.width=r*.35;be.segments=3;o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    uv(name+"_jointA",a,(r,r,r),mat);uv(name+"_jointB",b,(r,r,r),mat);return o
# body
uv("Torso_Hoodie",(0,0,1.78),(.52,.34,.70),green)
uv("Hood_Back",(0,.24,2.18),(.42,.22,.43),green)
uv("Hood_Opening",(0,-.28,2.20),(.29,.075,.34),dark)
uv("Hoodie_Pocket",(0,-.35,1.60),(.30,.045,.16),green)
# head
uv("Head_Gold",(0,-.015,2.92),(.73,.59,.72),gold)
# ears
for x in (-.70,.70): uv("Ear",(x,-.005,2.92),(.14,.13,.20),gold)
# hair cap + locks
uv("Hair_Cap",(0,.015,3.48),(.73,.59,.39),red)
for x,z,rx,rz,ang in [(-.48,3.62,.25,.38,-.55),(-.20,3.76,.25,.40,-.2),(.10,3.78,.25,.42,.12),(.40,3.65,.25,.37,.5),(.60,3.48,.20,.30,.7)]:
    o=uv("Hair_Lock",(x,-.02,z),(rx,.46,rz),red);o.rotation_euler[1]=ang
# face on -Y
for x in (-.27,.27):
    uv("Eye_White",(x,-.548,3.03),(.145,.065,.18),white)
    uv("Eye_Iris",(x,-.607,3.02),(.068,.035,.095),iris)
    uv("Eye_Pupil",(x,-.638,3.02),(.032,.018,.052),dark)
    brow=uv("Eyebrow",(x,-.555,3.30),(.19,.055,.055),dark);brow.rotation_euler[1]=(-.15 if x<0 else .15)
uv("Nose",(0,-.60,2.84),(.065,.055,.09),gold)
# mouth curve
cu=bpy.data.curves.new("MouthCurve","CURVE");cu.dimensions='3D';cu.bevel_depth=.018;cu.bevel_resolution=3
sp=cu.splines.new('POLY');sp.points.add(12)
for i,p in enumerate(sp.points):
    x=-.16+.32*i/12;z=2.67+.055*(1-(x/.16)**2);p.co=(x,-.578,z,1)
mouth=bpy.data.objects.new("Mouth_Smile",cu);bpy.context.collection.objects.link(mouth);cu.materials.append(dark)
# hoodie drawstrings
for x in (-.11,.11):
    capsule("Hoodie_Drawstring",(x,-.39,2.22),(x,-.40,1.91),.018,white)
# arms
parts=[]
for s,x in (("L",-1),("R",1)):
    a=(x*.43,0,2.20);e=(x*.67,-.02,1.75);w=(x*.68,-.07,1.34)
    parts += [capsule("UpperArm_"+s,a,e,.17,green),capsule("Forearm_"+s,e,w,.135,green),uv("Hand_"+s,(x*.68,-.10,1.22),(.15,.13,.18),gold)]
# legs
for s,x in (("L",-1),("R",1)):
    hip=(x*.22,0,1.20);knee=(x*.23,-.01,.65);ank=(x*.23,-.04,.22)
    parts += [capsule("Thigh_"+s,hip,knee,.18,dark),capsule("Shin_"+s,knee,ank,.13,dark),uv("Shoe_"+s,(x*.23,-.14,.14),(.22,.34,.14),sole)]
# armature
ad=bpy.data.armatures.new("WhatIfHero_Rig");rig=bpy.data.objects.new("WhatIfHero_Rig",ad);bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,parent=None):
    b=ad.edit_bones.new(n);b.head=h;b.tail=t
    if parent:b.parent=ad.edit_bones[parent]
bone("root",(0,0,.1),(0,0,.5));bone("spine",(0,0,.5),(0,0,2.15),"root");bone("head",(0,0,2.15),(0,0,3.1),"spine")
for s,x in (("L",-1),("R",1)):
    bone("upper_arm."+s,(x*.43,0,2.2),(x*.67,0,1.75),"spine");bone("forearm."+s,(x*.67,0,1.75),(x*.68,0,1.34),"upper_arm."+s)
    bone("thigh."+s,(x*.22,0,1.2),(x*.23,0,.65),"root");bone("shin."+s,(x*.23,0,.65),(x*.23,0,.22),"thigh."+s)
bpy.ops.object.mode_set(mode='OBJECT');rig.show_in_front=True
# Parent head/torso/limbs rigidly to bones for a first posing blockout
for o in list(bpy.context.scene.objects):
    if o==rig or o.type not in {'MESH','CURVE'}:continue
    n=o.name.lower()
    bn="head" if any(k in n for k in ["head_","hair_","eye_","eyebrow","mouth","nose","ear"]) else "spine"
    if "upperarm" in n:bn="upper_arm.L" if n.endswith("_l") else "upper_arm.R"
    elif "forearm" in n:bn="forearm.L" if n.endswith("_l") else "forearm.R"
    elif "thigh" in n:bn="thigh.L" if n.endswith("_l") else "thigh.R"
    elif "shin" in n or "shoe" in n:bn="shin.L" if n.endswith("_l") else "shin.R"
    o.parent=rig;o.parent_type='BONE';o.parent_bone=bn
# floor and lighting
floor=material("Backdrop | deep teal",(.018,.095,.12))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.03));bpy.context.object.data.materials.append(floor)
world=bpy.data.worlds.new("Studio World");world.color=(.12,.12,.12);bpy.context.scene.world=world
def light(name,loc,power,color,size):
    bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.name=name;l.data.energy=power;l.data.color=color;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(Vector((0,0,2))-l.location).to_track_quat('-Z','Y').to_euler()
light("Key",(4,-5,6),950,(1,.78,.55),4);light("Fill",(-4,-3,3.5),700,(.48,.72,1),4);light("Rim",(1,3,5),1200,(1,.2,.12),3)
bpy.ops.object.camera_add(location=(4,-9,3.0));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.95))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=55
sc=bpy.context.scene;sc.camera=cam;sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items else 'CYCLES';sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.filepath=os.path.abspath("whatif_hero_turntable.png");sc.render.fps=30;sc.frame_end=90
sc.view_settings.view_transform='Standard';sc.view_settings.look='Medium High Contrast'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("whatif_hero.blend"));bpy.ops.render.render(write_still=True)
