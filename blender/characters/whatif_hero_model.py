"""Stylized 3D What-If hero modeled to match the supplied red-haired, green-hoodie reference."""
import bpy, math, os
from mathutils import Vector

bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)

def mat(name, color, rough=.42, metallic=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1); p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metallic
    if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value=0.0
    if "Coat Weight" in p.inputs: p.inputs["Coat Weight"].default_value=0.0
    return m

outline=mat("Heavy ink outline",(0.004,.002,.006),.65)
skin=mat("Skin | golden yellow",(1.0,.67,.015),1.0)
skin_hi=mat("Skin highlights",(1.0,.78,.12))
hair=mat("Hair | vivid scarlet",(0.88,.012,.025),1.0)
hair_hi=mat("Hair highlights",(1.0,.055,.025),1.0)
hair_dark=mat("Hair shadow",(0.20,.003,.008),.38)
green=mat("Hoodie | saturated lime green",(.18,.72,.015),1.0)
green_hi=mat("Hoodie highlights",(.38,.9,.025),1.0)
green_dark=mat("Hoodie seams",(.035,.25,.008),1.0)
black=mat("Graphic outlines | deep black",(.006,.004,.008),.5)
eye=mat("Eyes | solid black",(.002,.002,.003),.25)
white=mat("Eye glints",(1,1,1),.2)
metal=mat("Eyelets | brushed silver",(.55,.60,.62),.25,.65)
pants=mat("Trousers | deep charcoal",(.025,.035,.055),.58)
shoe=mat("Shoes | charcoal black",(.012,.018,.028),.4)

def smooth(o):
    if o.type=='MESH':
        for f in o.data.polygons: f.use_smooth=True
    return o

def uv(name, loc, scale, material, rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    if rot: o.rotation_euler=rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material); smooth(o)
    return o

def capsule(name, a, b, radius, material, depth_scale=1.0):
    a=Vector(a); b=Vector(b); d=b-a
    o=uv(name,(a+b)/2,(radius,radius*depth_scale,d.length/2+radius*.42),material)
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return o

def curve_line(name, points, bevel, material, cyclic=False):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.resolution_u=24
    cu.bevel_depth=bevel; cu.bevel_resolution=4
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(points)-1)
    for bp,co in zip(sp.bezier_points,points):
        bp.co=co; bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'
    sp.use_cyclic_u=cyclic
    ob=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(ob); cu.materials.append(material)
    return ob

def swept_lock(name, coords, width=.20, thickness=.105, material=hair):
    # Broad sculpted ribbon-like hair lock with a tapered pointed tip.
    pts=[Vector(p) for p in coords]
    samples=[]
    for k in range(len(pts)-1):
        p0,p1=pts[k],pts[k+1]
        prev=pts[max(0,k-1)]; nxt=pts[min(len(pts)-1,k+2)]
        h1=p0+(p1-prev)/6; h2=p1-(nxt-p0)/6
        for j in range(12):
            t=j/12
            samples.append((1-t)**3*p0+3*(1-t)**2*t*h1+3*(1-t)*t*t*h2+t**3*p1)
    samples.append(pts[-1])
    verts=[]; faces=[]; sides=16
    for i,p in enumerate(samples):
        t=i/(len(samples)-1)
        tangent=(samples[min(i+1,len(samples)-1)]-samples[max(i-1,0)]).normalized()
        side=tangent.cross(Vector((0,1,0)))
        if side.length<.001: side=Vector((1,0,0))
        side.normalize(); normal=tangent.cross(side).normalized()
        taper=max(.008, min(1.0, .12+t*3.2, .06+(1-t)*7.0))
        w=width*taper; h=thickness*taper
        for j in range(sides):
            ang=2*math.pi*j/sides
            v=p+side*(math.cos(ang)*w)+normal*(math.sin(ang)*h)
            verts.append(tuple(v))
    for i in range(len(samples)-1):
        for j in range(sides):
            a=i*sides+j; b=i*sides+(j+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces += [tuple(range(sides-1,-1,-1)),tuple((len(samples)-1)*sides+j for j in range(sides))]
    me=bpy.data.meshes.new(name+"_mesh"); me.from_pydata(verts,[],faces); me.materials.append(material)
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); smooth(ob)
    sub=ob.modifiers.new("Polished sculpted hair","SUBSURF"); sub.levels=2
    return ob

# --- Body and oversized head silhouette ---
uv("Hoodie ink silhouette",(0,.015,1.62),(.685,.425,.825),outline)
uv("Hoodie torso",(0,-.025,1.62),(.64,.39,.78),green)
uv("Hood collar",(0,-.10,2.18),(.43,.34,.20),green_dark)
uv("Hood outer rim",(0,.17,2.20),(.51,.30,.42),green)
uv("Hood opening",(0,-.245,2.20),(.31,.08,.29),black)
# broad hood opening and neckline
uv("Neck",(0,-.01,2.38),(.23,.22,.25),skin)
# head: large, smooth, softly squared round silhouette
uv("Head ink silhouette",(0,-.025,3.12),(.925,.735,.865),outline)
uv("Head",(0,-.075,3.12),(.88,.70,.82),skin)
# Front facial plane: keep the golden face visible beneath the swept fringe.
uv("Face front | golden skin",(0,-.585,3.12),(.755,.205,.685),skin)
for x in (-.84,.84):
    uv("Ear",(x,-.035,3.05),(.16,.15,.23),skin)
# Hair cap sits around crown and wraps side/back
uv("Hair base ink silhouette",(0,.015,3.78),(.955,.725,.515),outline)
uv("Hair base",(0,-.005,3.80),(.91,.69,.47),hair)
# Back/side locks frame the head
swept_lock("Hair side left",[(-.70,.00,3.83),(-.91,-.02,3.56),(-.89,-.12,3.20),(-.76,-.28,3.02)],.18,.12,hair_dark)
swept_lock("Hair side left shine",[(-.68,-.12,3.80),(-.84,-.25,3.54),(-.82,-.32,3.32)],.14,.09,hair_hi)
swept_lock("Hair side right",[(.70,.02,3.84),(.92,-.02,3.58),(.91,-.13,3.30),(.78,-.30,3.12)],.18,.12,hair_dark)
swept_lock("Hair side right shine",[(.70,-.12,3.82),(.86,-.24,3.59),(.86,-.31,3.40)],.13,.085,hair_hi)
# Crown swept backward locks and dramatic front fringe
swept_lock("Hair crown back left",[(-.73,.16,3.84),(-.91,.18,4.15),(-.67,.12,4.40),(-.38,-.02,4.28)],.20,.12,hair)
swept_lock("Hair crown back center",[(-.34,.20,3.96),(-.48,.14,4.39),(-.18,.04,4.55),(.16,.02,4.36)],.23,.13,hair_hi)
swept_lock("Hair crown right",[(.05,.18,3.98),(.30,.12,4.38),(.60,.08,4.40),(.72,-.04,4.08)],.22,.13,hair)
swept_lock("Hair fringe main",[(-.72,-.40,3.98),(-.43,-.59,4.16),(-.04,-.64,4.14),(.32,-.60,3.97),(.53,-.48,3.72)],.24,.15,hair)
swept_lock("Hair fringe center",[(-.38,-.52,4.10),(-.08,-.66,4.29),(.28,-.64,4.24),(.43,-.57,4.00),(.18,-.65,3.76)],.22,.14,hair_hi)
swept_lock("Hair fringe right",[(.12,-.48,4.12),(.49,-.52,4.22),(.78,-.38,4.02),(.83,-.30,3.76)],.20,.12,hair)
swept_lock("Hair flick left",[(-.66,-.32,3.98),(-.94,-.38,4.10),(-1.02,-.24,4.34),(-.79,-.23,4.20)],.16,.11,hair)
swept_lock("Hair flick far right",[(.64,-.28,3.93),(.92,-.20,4.14),(1.02,-.10,4.34),(.98,-.18,4.02)],.15,.10,hair_dark)

# Face: heavy expressive brows, half-lidded black eyes, confident smile
for x,angle in [(-.34,-.12),(.34,.12)]:
    uv("Eye ink rim",(x,-.795,3.20),(.235,.065,.155),outline,rot=(0,angle,0))
    uv("Eye black",(x,-.835,3.20),(.205,.055,.12),eye,rot=(0,angle,0))
    uv("Eye glint",(x-.055,-.884,3.245),(.035,.018,.038),white)
    brow=uv("Thick angled eyebrow",(x,-.835,3.49),(.30,.07,.09),black,rot=(0,angle+(-.16 if x<0 else .16),0))
# smile curve
curve_line("Confident smile",[(-.24,-.755,2.83),(0,-.785,2.75),(.24,-.755,2.83)],.045,black)
# small nose, subtle cheek warmth
uv("Nose",(0,-.715,2.98),(.075,.055,.085),skin_hi)
for x in (-.52,.52): uv("Cheek warm tint",(x,-.625,2.91),(.11,.025,.055),skin_hi)

# Hoodie details: hood seam, ribbed cuffs, eyelets, drawstrings, pocket and folds
uv("Kangaroo pocket",(0,-.365,1.38),(.40,.075,.21),green_hi)
curve_line("Pocket top seam",[(-.37,-.405,1.48),(0,-.438,1.50),(.37,-.405,1.48)],.012,green_dark)
for x in (-.16,.16):
    uv("Drawstring eyelet",(x,-.435,2.14),(.055,.025,.055),metal)
    curve_line("Hood drawstring",[(x,-.46,2.12),(x,-.48,1.92),(x,-.47,1.75)],.023,green_hi)
# torso fold accents
for s in (-1,1):
    curve_line("Hoodie fold",[(s*.42,-.30,1.90),(s*.48,-.35,1.72),(s*.42,-.36,1.57)],.012,green_dark)

# Arms: raised outward pose and actual five-digit peace-sign hands
for side,x in (("L",-1),("R",1)):
    shoulder=(x*.49,0,2.05); elbow=(x*.76,-.015,1.78); wrist=(x*.91,-.10,1.57)
    capsule("Sleeve upper "+side,shoulder,elbow,.205,green,.88)
    capsule("Sleeve forearm "+side,elbow,wrist,.17,green_hi,.88)
    uv("Ribbed cuff "+side,wrist,(.19,.16,.12),green_dark)
    palm=(x*1.04,-.22,1.49)
    uv("Palm "+side,palm,(.225,.115,.235),skin)
    # Two long, clearly separated V fingers; the gap remains visible in the front view.
    fingers=[(-.105,.15,-.23,.62),(.105,.15,.23,.64)]
    for j,(dx,dz,spread,length) in enumerate(fingers):
        start=(palm[0]+x*dx,palm[1]-.025,palm[2]+dz)
        end=(palm[0]+x*(dx+spread),palm[1]-.035,palm[2]+length)
        capsule("Peace finger "+side+str(j),start,end,.078,skin,.90)
        uv("Rounded fingertip "+side+str(j),end,(.079,.082,.082),skin)
    # curled ring and little fingers
    for j,dx in enumerate((-.045,.065)):
        a=(palm[0]+x*dx,palm[1]-.055,palm[2]-.015)
        b=(palm[0]+x*(dx+.015),palm[1]-.075,palm[2]-.19)
        capsule("Curled finger "+side+str(j),a,b,.068,skin,.95)
        uv("Curled knuckle "+side+str(j),b,(.071,.078,.075),skin)
    # thumb crosses palm
    capsule("Thumb "+side,(palm[0]-x*.17,palm[1]-.085,palm[2]-.005),
            (palm[0]-x*.29,palm[1]-.095,palm[2]-.12),.082,skin,.95)

# Dark tapered trousers, knees, lower legs and sneakers
for side,x in (("L",-.27),("R",.27)):
    capsule("Trouser leg upper "+side,(x,0,1.13),(x,-.015,.64),.19,pants,.88)
    uv("Knee seam "+side,(x,-.03,.69),(.18,.17,.07),pants)
    capsule("Trouser shin "+side,(x,-.015,.62),(x,-.04,.22),.135,pants,.9)
    uv("Sneaker "+side,(x,-.17,.14),(.25,.39,.15),shoe)
    uv("Sneaker sole "+side,(x,-.16,.055),(.25,.38,.045),black)

# Starter armature for later production rigging
arm=bpy.data.armatures.new("Hero production rig"); rig=bpy.data.objects.new("Hero_Rig",arm); bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
def bone(name,head,tail,parent=None):
    b=arm.edit_bones.new(name); b.head=head; b.tail=tail
    if parent: b.parent=arm.edit_bones[parent]
bone("root",(0,0,.05),(0,0,.45)); bone("spine",(0,0,.45),(0,0,2.15),"root"); bone("head",(0,0,2.15),(0,0,3.15),"spine")
for side,x in (("L",-1),("R",1)):
    bone("upper_arm."+side,(x*.49,0,2.05),(x*.76,0,1.78),"spine")
    bone("forearm."+side,(x*.76,0,1.78),(x*.91,0,1.57),"upper_arm."+side)
    bone("thigh."+side,(x*.27,0,1.15),(x*.27,0,.64),"root")
    bone("shin."+side,(x*.27,0,.64),(x*.27,0,.22),"thigh."+side)
bpy.ops.object.mode_set(mode='OBJECT'); rig.show_in_front=True

# Studio backdrop inspired by the vivid blue reference
back=mat("Backdrop | vivid electric blue",(.005,.22,.82),.8)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.02)); bpy.context.object.data.materials.append(back)
world=bpy.data.worlds.new("Blue studio"); world.use_nodes=True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(.005,.18,.65,1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=.45
bpy.context.scene.world=world

def area(name,loc,power,color,size):
    bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.name=name
    l.data.energy=power; l.data.color=color; l.data.shape='DISK'; l.data.size=size
    l.rotation_euler=(Vector((0,0,2.25))-l.location).to_track_quat('-Z','Y').to_euler()
area("Key softbox",(-3,-5,7),1100,(1.0,.82,.63),4)
area("Front fill",(4,-4,4),850,(.55,.78,1),4)
area("Hair rim",(1,2,6),1400,(1,.16,.12),3)

bpy.ops.object.camera_add(location=(0,-10.8,2.55)); cam=bpy.context.object
cam.rotation_euler=(Vector((0,-.05,2.25))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type="ORTHO"; cam.data.ortho_scale=5.35; bpy.context.scene.camera=cam

sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items else 'BLENDER_EEVEE'
sc.render.resolution_x=1024; sc.render.resolution_y=1024; sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'; sc.render.filepath=os.path.abspath("whatif_hero_turntable.png")
sc.render.fps=30; sc.frame_end=90
sc.view_settings.view_transform='Standard'
sc.view_settings.look="Medium High Contrast"
# Flat graphic finish: remove glossy reflections and use restrained, broad studio lighting.
sc.render.image_settings.color_mode="RGBA"
# Bold graphic contour rendering for the 2D gaming-avatar finish.
sc.render.use_freestyle=True
sc.render.line_thickness=1.8
sc.camera.data.dof.use_dof=False

# --- Production master organization and rigid starter bindings ---
# Keep the character asset separate from studio camera, lights and backdrop.
character_col = bpy.data.collections.new("MASTER_Character_Rig")
bpy.context.scene.collection.children.link(character_col)
studio_names = {"Camera", "Plane"}
for obj in list(bpy.context.scene.objects):
    if obj == bpy.context.scene.camera or obj.type in {"LIGHT", "CAMERA"}:
        continue
    if obj.name.startswith("Plane"):
        continue
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    character_col.objects.link(obj)

# Rigid bone parenting makes every modeled part follow its intended control.
# This is a reliable first animation blockout; deformation weights/face controls
# are deliberately left for the next rig-polish pass.
def bind_to_bone(obj, bone_name):
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    obj.matrix_parent_inverse = rig.matrix_world.inverted()

for obj in list(character_col.objects):
    if obj == rig:
        continue
    n = obj.name.lower()
    if any(k in n for k in ("head", "hair", "eye", "brow", "smile", "nose", "ear", "cheek")):
        target = "head"
    elif any(k in n for k in ("sleeve upper", "hoodie torso", "hoodie ink", "hood collar", "hood outer", "hood opening", "kangaroo", "drawstring", "pocket", "hoodie fold", "neck")):
        target = "spine"
    elif any(k in n for k in ("sleeve forearm", "cuff", "palm", "peace finger", "fingertip", "curled finger", "knuckle", "thumb")):
        target = "forearm." + ("L" if n.endswith(" l") or " l" in n else "R")
    elif "sleeve upper" in n:
        target = "upper_arm." + ("L" if n.endswith(" l") else "R")
    elif any(k in n for k in ("trouser leg upper", "knee seam")):
        target = "thigh." + ("L" if n.endswith(" l") else "R")
    elif any(k in n for k in ("trouser shin", "sneaker")):
        target = "shin." + ("L" if n.endswith(" l") else "R")
    else:
        target = "spine"
    if arm.bones.get(target):
        bind_to_bone(obj, target)

rig.name = "Hero_Rig"
rig.data.name = "Hero_Production_Armature"
rig.show_in_front = True
character_col["asset_status"] = "starter_rigged_preview"
character_col["next_pass"] = "deformation_weights_face_controls_and_animation_validation"

# Save the reusable master and a clean preview from the same scene.
sc.render.filepath = os.path.abspath("whatif_hero_turntable.png")
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("whatif_hero.blend"))
bpy.ops.render.render(write_still=True)
