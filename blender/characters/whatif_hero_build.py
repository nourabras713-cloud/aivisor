"""
AIVISOR What-If hero — original reusable Blender character blockout.
Run: blender -b --python whatif_hero_build.py
Creates a stylized, rig-ready character scene and saves whatif_hero_blockout.blend.
This is a first-pass asset; approve the preview and refine topology/rigging before production.
"""
import bpy, math
from mathutils import Vector

# Reset scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.armatures):
    pass

def mat(name, color, rough=0.72):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1); m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    return m

skin = mat("Hero • warm apricot", (0.78,0.43,0.25))
hair = mat("Hero • deep espresso", (0.075,0.035,0.025))
jacket = mat("Hero • electric teal", (0.025,0.43,0.48))
accent = mat("Hero • warm amber", (1.0,0.38,0.055))
shirt = mat("Hero • soft ivory", (0.92,0.86,0.70))
pants = mat("Hero • midnight plum", (0.105,0.09,0.20))
shoe = mat("Hero • graphite", (0.035,0.045,0.065))
white = mat("Eye • warm white", (0.98,0.97,0.88))
iris = mat("Eye • dark teal", (0.015,0.16,0.18))
black = mat("Face • ink", (0.012,0.008,0.012))

def uv(name, loc, scale, material, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=True
    return o

def cyl(name, a, b, radius, material, vertices=20):
    mid=(Vector(a)+Vector(b))/2; vec=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=vec.length, location=mid)
    o=bpy.context.object; o.name=name; o.rotation_mode='QUATERNION'; o.rotation_quaternion=vec.to_track_quat('Z','Y')
    o.data.materials.append(material)
    bevel=o.modifiers.new("Soft cartoon edges","BEVEL"); bevel.width=radius*0.22; bevel.segments=3
    o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return o

parts=[]
# Body: oversized head, compact torso
parts += [uv("Hero_Head",(0,0,3.18),(0.78,0.62,0.78),skin)]
parts += [uv("Hero_HairCap",(0,0.025,3.69),(0.77,0.62,0.38),hair)]
parts += [uv("Hero_HairTuft",(-0.25,-0.05,3.91),(0.30,0.35,0.18),hair)]
parts += [uv("Hero_Torso",(0,0,1.95),(0.48,0.32,0.70),jacket)]
parts += [uv("Hero_ShirtFront",(0,-0.305,2.12),(0.22,0.045,0.43),shirt)]
# collar and signature amber zipper stripe
parts += [uv("Hero_Collar",(0,-0.31,2.48),(0.20,0.06,0.12),accent)]
parts += [cyl("Hero_Zip",(0,-0.36,1.72),(0,-0.36,2.42),0.025,accent)]
# face eyes (front is -Y), brows, nose, smile line
for x in (-0.28,0.28):
    parts += [uv("EyeWhite",(x,-0.555,3.28),(0.16,0.075,0.20),white)]
    parts += [uv("EyeIris",(x,-0.622,3.27),(0.075,0.035,0.105),iris)]
    parts += [uv("EyePupil",(x,-0.65,3.27),(0.035,0.02,0.06),black)]
    brow=uv("ExpressiveBrow",(x,-0.57,3.54),(0.20,0.055,0.055),hair)
    brow.rotation_euler[1] = -0.12 if x<0 else 0.12
parts += [uv("Nose",(0,-0.60,3.08),(0.075,0.07,0.10),skin)]
# smile curve
cu=bpy.data.curves.new("Hero_SmileCurve","CURVE"); cu.dimensions='3D'; cu.bevel_depth=0.018; cu.bevel_resolution=3
sp=cu.splines.new('POLY'); sp.points.add(12)
for i,p in enumerate(sp.points):
    x=-0.19+0.38*i/12; z=2.91+0.10*(1-(x/0.19)**2)
    p.co=(x,-0.595,z,1)
sm=bpy.data.objects.new("Hero_Smile",cu); bpy.context.collection.objects.link(sm); sm.data.materials.append(black); parts.append(sm)
# arms and mitten hands
for side, x in (("L",-1),("R",1)):
    shoulder=(x*0.43,0,2.36); elbow=(x*0.72,-0.01,1.90); wrist=(x*0.76,-0.05,1.52)
    parts += [uv("Hero_Shoulder_"+side,shoulder,(0.20,0.22,0.22),jacket),
              cyl("Hero_UpperArm_"+side,shoulder,elbow,0.16,jacket),
              uv("Hero_Elbow_"+side,elbow,(0.16,0.16,0.16),jacket),
              cyl("Hero_Forearm_"+side,elbow,wrist,0.125,jacket),
              uv("Hero_Hand_"+side,(x*0.77,-0.07,1.39),(0.16,0.13,0.18),skin)]
# legs and shoes
for side, x in (("L",-1),("R",1)):
    hip=(x*0.22,0,1.40); knee=(x*0.24,-0.015,0.78); ankle=(x*0.25,-0.04,0.28)
    parts += [uv("Hero_Hip_"+side,hip,(0.22,0.23,0.22),pants),
              cyl("Hero_Thigh_"+side,hip,knee,0.18,pants),
              uv("Hero_Knee_"+side,knee,(0.17,0.18,0.17),pants),
              cyl("Hero_Shin_"+side,knee,ankle,0.125,pants),
              uv("Hero_Shoe_"+side,(x*0.25,-0.16,0.16),(0.23,0.38,0.15),shoe)]
# subtle amber shoe side marks
for x in (-0.25,0.25):
    parts.append(cyl("Shoe_Accent",(x,-0.47,0.18),(x,-0.43,0.18),0.025,accent))

# Create simple animator-friendly armature with torso/head/limb bones
arm_data=bpy.data.armatures.new("WhatIfHero_Rig")
arm=bpy.data.objects.new("WhatIfHero_Rig",arm_data); bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def bone(name, head, tail, parent=None):
    b=arm_data.edit_bones.new(name); b.head=head; b.tail=tail
    if parent: b.parent=arm_data.edit_bones.get(parent); b.use_connect=False
    return b
bone("root",(0,0,0.1),(0,0,0.5))
bone("spine",(0,0,0.5),(0,0,2.2),"root")
bone("head",(0,0,2.2),(0,0,3.3),"spine")
for s,x in (("L",-1),("R",1)):
    bone("upper_arm."+s,(x*.42,0,2.35),(x*.72,0,1.9),"spine")
    bone("forearm."+s,(x*.72,0,1.9),(x*.76,0,1.5),"upper_arm."+s)
    bone("hand."+s,(x*.76,0,1.5),(x*.78,0,1.3),"forearm."+s)
    bone("thigh."+s,(x*.2,0,1.4),(x*.24,0,.78),"root")
    bone("shin."+s,(x*.24,0,.78),(x*.25,0,.28),"thigh."+s)
    bone("foot."+s,(x*.25,0,.28),(x*.25,-.28,.14),"shin."+s)
bpy.ops.object.mode_set(mode='OBJECT')
arm.show_in_front=True; arm_data.display_type='BBONE'

# Parent each component to the nearest bone for a usable first blockout rig.
# This initial pass uses rigid bone parenting; deformation weights will be refined after preview approval.
for o in parts:
    if o.type not in {'MESH','CURVE'}: continue
    o.parent=arm
    o.matrix_parent_inverse=arm.matrix_world.inverted()
    name=o.name.lower()
    if 'head' in name or 'hair' in name or 'eye' in name or 'brow' in name or 'nose' in name or 'smile' in name:
        bname="head"
    elif 'upperarm' in name or 'shoulder' in name or 'elbow' in name:
        bname="upper_arm.L" if name.endswith("_l") else "upper_arm.R"
    elif 'forearm' in name:
        bname="forearm.L" if name.endswith("_l") else "forearm.R"
    elif 'hand' in name:
        bname="hand.L" if name.endswith("_l") else "hand.R"
    elif 'thigh' in name or 'hip' in name:
        bname="thigh.L" if name.endswith("_l") else "thigh.R"
    elif 'shin' in name or 'knee' in name:
        bname="shin.L" if name.endswith("_l") else "shin.R"
    elif 'shoe' in name:
        bname="foot.L" if name.endswith("_l") else "foot.R"
    else: bname="spine"
    o.parent_type='BONE'; o.parent_bone=bname

# Ground, camera, lights
groundmat=mat("Studio • deep teal", (0.018,0.11,0.14))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-0.02)); ground=bpy.context.object; ground.name="Preview_Ground"; ground.data.materials.append(groundmat)
world=bpy.context.scene.world or bpy.data.worlds.new("World"); bpy.context.scene.world=world; world.color=(0.12,0.12,0.12)
def area(name, loc, power, color, size, target):
    bpy.ops.object.light_add(type='AREA', location=loc); l=bpy.context.object; l.name=name; l.data.energy=power; l.data.color=color; l.data.shape='DISK'; l.data.size=size; l.rotation_euler=(Vector(target)-l.location).to_track_quat('-Z','Y').to_euler()
area("Key • warm", (4,-6,7), 900, (1.0,.78,.58), 5, (0,0,2))
area("Fill • cool", (-4,-4,4), 650, (.40,.75,1.0), 4, (0,0,2))
area("Rim", (1,3,5), 1100, (1.0,.32,.12), 3, (0,0,2))
bpy.ops.object.camera_add(location=(4,-9,3.0)); cam=bpy.context.object; cam.name="Preview_Camera"; cam.rotation_euler=(Vector((0,0,2.05))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=58
scene=bpy.context.scene; scene.camera=cam
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=1280; scene.render.resolution_y=720; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath="//whatif_hero_preview.png"
scene.view_settings.view_transform='Standard'
scene.view_settings.look='AgX - Medium High Contrast'
scene.camera.data.dof.use_dof=False
# timeline placeholder
scene.frame_start=1; scene.frame_end=90; scene.render.fps=30
bpy.ops.wm.save_as_mainfile(filepath="//whatif_hero_blockout.blend")
bpy.ops.render.render(write_still=True)
