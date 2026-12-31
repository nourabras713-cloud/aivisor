"""Build the locked What-If hero master asset for Blender."""
import bpy, math
from mathutils import Vector

# Clean scene
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    if c.name != "Collection": bpy.data.collections.remove(c)
scene=bpy.context.scene
root=bpy.data.collections.new("MASTER_Character_Rig")
scene.collection.children.link(root)

def move_to_root(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    root.objects.link(o)
    return o

def material(name, color, rough=0.58, metallic=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1); bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metallic
    return m

yellow=material("Face and hands | vivid golden yellow",(1.0,.66,.015))
hair=material("Hair | vivid flame red",(.72,.018,.012),.42)
hair_hi=material("Hair highlights | vermilion",(1,.075,.018),.45)
green=material("Hoodie | electric lime green",(.34,.82,.025))
green_dark=material("Hoodie seams | deep leaf green",(.08,.28,.018))
black=material("Ink | deep black",(.009,.006,.012),.4)
white=material("Eye glints | ivory",(1,.98,.86))
cord=material("Drawstrings | warm ivory",(.95,.83,.53))
blue=material("Backdrop | clear sky blue",(.12,.52,.92))

def uv(name, loc, scale, mat, seg=40, rings=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc)
    o=move_to_root(bpy.context.object); o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth=True
    return o

def cone_between(name,a,b,r1,r2,mat,verts=24):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d.length, location=(a+b)/2)
    o=move_to_root(bpy.context.object); o.name=name; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
    o.data.materials.append(mat)
    bevel=o.modifiers.new("Rounded sculpted edges","BEVEL"); bevel.width=min(r1,r2,.06)*.35; bevel.segments=3
    o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o

def curve(name, points, bevel, mat):
    cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions='3D'; cu.bevel_depth=bevel; cu.bevel_resolution=4
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(points)-1)
    for bp,co in zip(sp.bezier_points,points):
        bp.co=co; bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'
    ob=bpy.data.objects.new(name,cu); root.objects.link(ob); ob.data.materials.append(mat); return ob

# Body silhouette: broad hooded sweatshirt with sculpted folds
torso=uv("HERO_Hoodie_Torso",(0,0,1.85),(.72,.43,.92),green)
hood=uv("HERO_Hood_Outer",(0,.12,2.58),(.64,.48,.53),green)
hood_inner=uv("HERO_Hood_Opening",(0,-.245,2.58),(.43,.20,.36),green_dark)
uv("HERO_Hoodie_ShadowChest",(0,-.407,2.05),(.40,.045,.48),green)
# hood rim, drawstrings, ribbed hem and cuffs
curve("Hood_Rim",[(-.42,-.36,2.65),(-.30,-.44,2.88),(0,-.46,2.98),(.30,-.44,2.88),(.42,-.36,2.65)],.045,green_dark)
for x in (-.19,.19):
    curve("Hood_Drawstring",[(x,-.46,2.64),(x*1.05,-.49,2.35),(x*1.12,-.48,2.18)],.018,cord)
    uv("Drawstring_End",(x*1.12,-.48,2.17),(.035,.035,.055),cord)
# hem bands
for z in (1.05,1.11):
    curve("Ribbed_Hem",[(-.58,-.27,z),(-.30,-.40,z-.015),(0,-.43,z),(.30,-.40,z-.015),(.58,-.27,z)],.025,green_dark)

# Head and face
head=uv("HERO_Head",(0,-.015,3.48),(.83,.66,.82),yellow,64,40)
# ears
for x in (-.79,.79): uv("Ear",(x,-.01,3.46),(.14,.15,.19),yellow)
# Eyes: half-lidded black shapes, glints and thick expressive angled brows
for x in (-.30,.30):
    uv("Eye_Socket",(x,-.615,3.58),(.205,.085,.14),black)
    uv("Eye_White",(x,-.684,3.565),(.145,.035,.075),white)
    uv("Eye_Pupil",(x+.015,-.716,3.555),(.055,.025,.065),black)
    uv("Eye_Glint",(x-.012,-.739,3.59),(.018,.012,.02),white)
# angled brows with swept thick shapes
cone_between("Brow_L",(-.52,-.66,3.83),(-.13,-.69,3.91),.075,.052,black)
cone_between("Brow_R",(.13,-.69,3.91),(.52,-.66,3.83),.052,.075,black)
# small nose and sly asymmetric smile
uv("Nose",(0,-.692,3.38),(.075,.065,.085),yellow)
curve("Sly_Smile",[(-.25,-.651,3.16),(-.08,-.69,3.12),(.10,-.69,3.14),(.28,-.64,3.24)],.026,black)
curve("Smile_Crease",[(.24,-.642,3.25),(.34,-.61,3.29)],.014,black)

# Fire-red hair: cap plus individually swept tapered locks, sculptural and layered
uv("Hair_Base",(0,.015,4.04),(.84,.68,.38),hair,56,32)
locks=[
((-0.58,-.12,4.12),(-.95,-.18,4.60),(-1.13,-.20,4.70)),
((-0.34,-.30,4.20),(-.47,-.39,4.72),(-.42,-.40,4.94)),
((-0.08,-.34,4.24),(.02,-.40,4.76),(.18,-.42,4.98)),
((.18,-.30,4.22),(.42,-.34,4.68),(.66,-.32,4.82)),
((.48,-.12,4.15),(.88,-.10,4.52),(1.08,-.05,4.55)),
((-.68,.18,4.08),(-1.02,.22,4.38),(-1.18,.28,4.40)),
((.62,.18,4.10),(.99,.25,4.38),(1.16,.30,4.43)),
((-.25,.32,4.20),(-.48,.42,4.58),(-.58,.46,4.70)),
((.12,.34,4.20),(.36,.43,4.58),(.48,.46,4.74)),
]
for i,(a,b,c) in enumerate(locks):
    cone_between("Flame_Lock_%02d"%i,a,b,.22,.12,hair)
    cone_between("Flame_Tip_%02d"%i,b,c,.12,.008,hair_hi if i%3==0 else hair)
# a few front fringe locks framing forehead
for i,x in enumerate((-.48,-.24,0,.24,.48)):
    cone_between("Fringe_%02d"%i,(x,-.55,4.08),(x*.92,-.69,3.80+(.05 if i%2 else 0)),.14,.015,hair_hi if i==2 else hair)

# Arms raised out and upward; sleeves, ribbed cuffs, palms and clearly separated V fingers
parts_by_bone={}
def register(o,bone): parts_by_bone.setdefault(bone,[]).append(o)
register(torso,"spine"); register(hood,"head"); register(hood_inner,"head"); register(head,"head")
for o in list(root.objects):
    if o.name.startswith(("Ear","Eye","Brow","Nose","Sly","Smile","Hair","Flame","Fringe")): register(o,"head")
for side,sgn in (("L",-1),("R",1)):
    shoulder=(sgn*.53,0,2.40); elbow=(sgn*.91,-.02,2.67); wrist=(sgn*1.15,-.10,2.94)
    register(uv("Sleeve_Shoulder_"+side,shoulder,(.28,.30,.30),green),"upper."+side)
    register(cone_between("Sleeve_Upper_"+side,shoulder,elbow,.23,.19,green),"upper."+side)
    register(uv("Sleeve_Elbow_"+side,elbow,(.20,.21,.20),green),"upper."+side)
    register(cone_between("Sleeve_Forearm_"+side,elbow,wrist,.19,.15,green),"fore."+side)
    # cuff ring approximated by torus oriented toward arm
    bpy.ops.mesh.primitive_torus_add(major_radius=.145,minor_radius=.035,major_segments=32,minor_segments=10,location=wrist)
    cuff=move_to_root(bpy.context.object); cuff.name="Ribbed_Cuff_"+side; cuff.rotation_euler[1]=math.radians(72*sgn); cuff.data.materials.append(green_dark); register(cuff,"hand."+side)
    palm=uv("Yellow_Palm_"+side,(sgn*1.22,-.13,3.12),(.20,.13,.22),yellow); register(palm,"hand."+side)
    # V fingers: index and middle spread, remaining fingers curled into palm
    for j,(dx,dz) in enumerate(((.13,.30),(-.13,.30))):
        start=(sgn*1.22+dx*.30,-.17,3.22)
        end=(sgn*1.22+dx,-.18,3.22+dz)
        register(cone_between("Peace_Finger_%s_%d"%(side,j),start,end,.065,.035,yellow,20),"hand."+side)
        register(uv("Finger_Tip_%s_%d"%(side,j),end,(.045,.045,.05),yellow,20,12),"hand."+side)
    # folded fingers
    for j,dx in enumerate((-.08,0,.08)):
        p=(sgn*1.22+dx,-.19,3.05)
        register(uv("Curled_Finger_%s_%d"%(side,j),p,(.065,.07,.10),yellow,20,12),"hand."+side)
    register(uv("Thumb_"+side,(sgn*1.05,-.19,3.12),(.08,.08,.12),yellow),"hand."+side)

# simple lower torso cropped at waist for portrait framing
# Rig with named controls
arm_data=bpy.data.armatures.new("WhatIfHero_MasterRig")
arm=bpy.data.objects.new("WhatIfHero_MasterRig",arm_data); root.objects.link(arm)
bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
def add_bone(name,h,t,parent=None):
    b=arm_data.edit_bones.new(name); b.head=h; b.tail=t
    if parent: b.parent=arm_data.edit_bones[parent]
add_bone("root",(0,0,.8),(0,0,1.2))
add_bone("spine",(0,0,1.2),(0,0,2.55),"root")
add_bone("head",(0,0,2.55),(0,0,3.55),"spine")
for s,sgn in (("L",-1),("R",1)):
    add_bone("upper."+s,(sgn*.53,0,2.4),(sgn*.91,0,2.67),"spine")
    add_bone("fore."+s,(sgn*.91,0,2.67),(sgn*1.15,-.1,2.94),"upper."+s)
    add_bone("hand."+s,(sgn*1.15,-.1,2.94),(sgn*1.22,-.13,3.25),"fore."+s)
bpy.ops.object.mode_set(mode='OBJECT'); arm.show_in_front=True
# Rigid parenting per character component (stable for pose animation)
for bone_name,objs in parts_by_bone.items():
    for o in objs:
        o.parent=arm; o.parent_type='BONE'; o.parent_bone=bone_name
        o.matrix_parent_inverse=arm.matrix_world.inverted()
# organize armature and rig collection
arm["asset_status"]="MASTER character rig; rigid-part controls for blocking animation"
arm["design"]="Yellow face, red flame hair, lime hoodie, double peace-sign hands"
# camera and studio
world=bpy.data.worlds.new("WhatIf Sky World"); world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.12,.52,.92,1)
world.node_tree.nodes["Background"].inputs[1].default_value=.8; scene.world=world
def area(name,loc,power,color,size,target):
    bpy.ops.object.light_add(type='AREA',location=loc); l=move_to_root(bpy.context.object); l.name=name
    l.data.energy=power; l.data.color=color; l.data.shape='DISK'; l.data.size=size
    l.rotation_euler=(Vector(target)-l.location).to_track_quat('-Z','Y').to_euler()
area("Key",(-4,-6,7),1050,(1,.82,.62),5,(0,0,3))
area("Fill",(4,-5,4),750,(.55,.78,1),4,(0,0,3))
area("Rim",(1,3,6),1200,(1,.20,.08),3,(0,0,3))
bpy.ops.object.camera_add(location=(0,-10,3.1)); cam=move_to_root(bpy.context.object); cam.name="Hero_Portrait_Camera"
cam.rotation_euler=(Vector((0,-.05,3.05))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=55; scene.camera=cam
scene.render.engine='BLENDER_EEVEE_NEXT'; scene.render.resolution_x=1080; scene.render.resolution_y=1080; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.filepath="//whatif_master_preview.png"
scene.view_settings.view_transform='Standard'; scene.view_settings.look='Medium High Contrast'
scene.frame_start=1; scene.frame_end=120; scene.render.fps=30
# Save master and preview
out=bpy.path.abspath("//blender/characters/Master_Character_LOCKED.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
bpy.ops.render.render(write_still=True)
print("MASTER_READY",out)
