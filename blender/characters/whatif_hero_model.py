"""Original channel hero: round yellow face, red spiky hair, green shirt, dark cargo pants."""
import bpy, math, os
from mathutils import Vector

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.armatures, bpy.data.cameras, bpy.data.lights):
    pass

def material(name, color, rough=0.72):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bs.inputs: bs.inputs["Specular IOR Level"].default_value = 0.12
    return m

INK = material("Outline | deep ink", (0.012, 0.009, 0.018))
YELLOW = material("Face | warm golden yellow", (1.0, 0.69, 0.08))
YELLOW_LIGHT = material("Face highlight", (1.0, 0.82, 0.24))
RED = material("Hair | vivid red", (0.82, 0.012, 0.025))
RED_LIGHT = material("Hair highlight", (1.0, 0.055, 0.045))
GREEN = material("Shirt | bright green", (0.055, 0.58, 0.055))
GREEN_LIGHT = material("Shirt detail", (0.12, 0.76, 0.08))
PANTS = material("Cargo pants | charcoal", (0.035, 0.045, 0.065))
PANTS_LIGHT = material("Cargo pocket seams", (0.11, 0.12, 0.15))
WHITE = material("Sneaker white", (0.92, 0.94, 0.96))
SHOE_GREEN = material("Sneaker green", (0.035, 0.36, 0.12))
BLACK = material("Eyes and shoe details", (0.005, 0.006, 0.01))

def smooth(obj):
    if obj.type == "MESH":
        for p in obj.data.polygons: p.use_smooth = True
    return obj

def sphere(name, loc, scale, mat, segments=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=24, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat); smooth(o)
    return o

def cube(name, loc, scale, mat, bevel=0.08):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if bevel:
        mod = o.modifiers.new("Soft cartoon edges", "BEVEL"); mod.width = bevel; mod.segments = 3
        o.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return o

def rod(name, a, b, radius, mat, depth=None):
    a, b = Vector(a), Vector(b); d = b-a
    o = sphere(name, (a+b)/2, (radius, depth or radius, d.length/2+radius*.25), mat)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o

def line(name, pts, radius, mat):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = radius; cu.bevel_resolution = 3
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts)-1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = "AUTO"; bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(ob); cu.materials.append(mat)
    return ob

# Coordinates: front of character faces camera at negative Y; floor at Z=0.
# Legs and sneakers
for side, x in (("L", -0.27), ("R", 0.27)):
    rod("Cargo trouser " + side, (x,0,1.12), (x*1.08,-0.01,0.34), .19, PANTS, .17)
    cube("Cargo side pocket " + side, (x*1.62,-0.17,0.78), (.22,.10,.32), PANTS_LIGHT, .035)
    line("Pocket flap seam " + side, [(x*1.48,-.23,.91),(x*1.78,-.23,.91)], .012, INK)
    sphere("Sneaker sole " + side, (x,-.18,.105), (.25,.39,.075), WHITE)
    sphere("Sneaker body " + side, (x,-.18,.20), (.235,.36,.13), SHOE_GREEN)
    sphere("Sneaker toe " + side, (x,-.43,.20), (.22,.16,.105), WHITE)
    for j in range(3):
        line("Shoe lace " + side + str(j), [(x-.10,-.49+j*.09,.27),(x+.10,-.49+j*.09,.27)], .012, WHITE)

# Shirt torso, neck and arms (relaxed, slightly open pose for later animation)
sphere("Torso outline", (0,0,1.66), (.48,.31,.61), INK)
sphere("Green shirt torso", (0,-.025,1.66), (.45,.30,.58), GREEN)
sphere("Neck", (0,-.02,2.22), (.16,.16,.20), YELLOW)
for side, s in (("L",-1),("R",1)):
    sphere("Shoulder " + side, (s*.43,-.01,2.02), (.22,.24,.23), GREEN)
    rod("Upper arm " + side, (s*.48,-.01,2.00), (s*.68,-.04,1.62), .14, GREEN, .14)
    rod("Forearm " + side, (s*.68,-.04,1.62), (s*.70,-.10,1.28), .12, YELLOW, .12)
    sphere("Hand " + side, (s*.70,-.11,1.20), (.13,.11,.16), YELLOW)
# shirt hem and collar
line("Shirt collar", [(-.16,-.27,2.18),(0,-.31,2.12),(.16,-.27,2.18)], .025, GREEN_LIGHT)
line("Shirt hem", [(-.36,-.12,1.18),(0,-.30,1.15),(.36,-.12,1.18)], .018, GREEN_LIGHT)

# Large round yellow head with dark graphic outline
sphere("Head outline", (0,-.015,3.02), (.79,.61,.78), INK)
sphere("Round yellow face", (0,-.075,3.04), (.75,.59,.74), YELLOW)
# ears
for side in (-1,1):
    sphere("Ear", (side*.72,-.07,3.02), (.14,.13,.19), YELLOW)
# Eyes, eyebrows, smile, all clearly on the front plane
for side in (-1,1):
    sphere("Eye outline", (side*.27,-.602,3.13), (.145,.055,.19), INK)
    sphere("Black oval eye", (side*.27,-.649,3.13), (.105,.04,.145), BLACK)
    sphere("Eye glint", (side*.235,-.684,3.20), (.026,.018,.032), WHITE)
    brow = rod("Expressive eyebrow", (side*.12,-.61,3.42), (side*.42,-.57,3.47), .045, INK, .035)
line("Small smile", [(-.19,-.635,2.82),(0,-.66,2.78),(.19,-.635,2.82)], .025, INK)

# Red hair cap and separate pointed locks; keep forehead and eyes unobstructed.
sphere("Hair cap outline", (0,.015,3.61), (.79,.57,.42), INK)
sphere("Red hair cap", (0,-.005,3.64), (.76,.55,.40), RED)
# crown spikes, each a tapered cone angled outward
spikes = [
    ((-.58,.00,3.78),(-.88,.02,4.10),.20),
    ((-.32,-.02,3.91),(-.47,-.01,4.28),.21),
    ((-.05,-.02,3.96),(.02,-.01,4.36),.22),
    ((.24,-.01,3.91),(.49,.00,4.27),.21),
    ((.52,.01,3.78),(.85,.02,4.08),.19),
    ((-.66,-.18,3.62),(-.92,-.22,3.78),.16),
    ((.66,-.18,3.62),(.91,-.22,3.79),.16),
]
for i,(base,tip,r) in enumerate(spikes):
    d = Vector(tip)-Vector(base)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r, radius2=.012, depth=d.length, location=(Vector(base)+Vector(tip))/2)
    o=bpy.context.object; o.name="Red hair spike %02d"%i
    o.rotation_euler=d.to_track_quat("Z","Y").to_euler(); o.data.materials.append(RED if i%2==0 else RED_LIGHT)
    bevel=o.modifiers.new("Rounded hair tips","BEVEL"); bevel.width=.045; bevel.segments=3
    o.modifiers.new("Hair normals","WEIGHTED_NORMAL")
# short front fringe tufts above brows
for i,x in enumerate((-.42,-.15,.14,.40)):
    sphere("Front fringe tuft "+str(i), (x,-.43,3.76-(abs(x)*.12)), (.20,.17,.23), RED if i%2==0 else RED_LIGHT)

# Simple armature skeleton for the next animation pass
arm = bpy.data.armatures.new("Channel Hero Rig")
rig = bpy.data.objects.new("Hero_Rig", arm); bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig; rig.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
def bone(name, head, tail, parent=None):
    b=arm.edit_bones.new(name); b.head=head; b.tail=tail
    if parent: b.parent=arm.edit_bones[parent]
bone("root",(0,0,.05),(0,0,.45))
bone("spine",(0,0,.45),(0,0,2.15),"root")
bone("head",(0,0,2.15),(0,0,3.05),"spine")
for side,s in (("L",-1),("R",1)):
    bone("upper_arm."+side,(s*.43,0,2.02),(s*.68,0,1.62),"spine")
    bone("forearm."+side,(s*.68,0,1.62),(s*.70,0,1.25),"upper_arm."+side)
    bone("thigh."+side,(s*.27,0,1.12),(s*.29,0,.65),"root")
    bone("shin."+side,(s*.29,0,.65),(s*.29,0,.20),"thigh."+side)
bpy.ops.object.mode_set(mode="OBJECT"); rig.show_in_front=True

# Group the reusable character separately from the studio.
char_col=bpy.data.collections.new("MASTER_Character_Rig")
bpy.context.scene.collection.children.link(char_col)
for obj in list(bpy.context.scene.objects):
    if obj == rig or obj.type not in {"LIGHT","CAMERA"} and obj.name != "Studio_Backdrop":
        for c in list(obj.users_collection): c.objects.unlink(obj)
        char_col.objects.link(obj)
rig.name="Hero_Rig"; rig.data.name="Hero_Production_Armature"
char_col["asset_status"]="character_blockout_needs_visual_and_rig_validation"
char_col["character_identity"]="round yellow face, red spiky hair, green shirt, dark cargo pants, green-white sneakers"

# Studio backdrop and camera
back=material("Studio blue background",(.012,.12,.42))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,1.8,2.1), rotation=(math.pi/2,0,0))
bg=bpy.context.object; bg.name="Studio_Backdrop"; bg.data.materials.append(back)
world=bpy.data.worlds.new("Blue studio world"); world.use_nodes=True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(.012,.08,.25,1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=.5
bpy.context.scene.world=world
def area(name,loc,power,color,size):
    bpy.ops.object.light_add(type="AREA", location=loc); l=bpy.context.object; l.name=name
    l.data.energy=power; l.data.color=color; l.data.shape="DISK"; l.data.size=size
    l.rotation_euler=(Vector((0,0,2.1))-l.location).to_track_quat("-Z","Y").to_euler()
area("Key softbox",(-3,-5,6),950,(1,.82,.65),4)
area("Front fill",(4,-4,3.5),700,(.58,.76,1),4)
area("Hair rim",(1,2,5),1000,(1,.18,.12),3)
bpy.ops.object.camera_add(location=(0,-10,2.18))
cam=bpy.context.object; cam.name="Character_Camera"
cam.rotation_euler=(Vector((0,0,2.18))-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.type="ORTHO"; cam.data.ortho_scale=4.75; bpy.context.scene.camera=cam

sc=bpy.context.scene
sc.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items else "BLENDER_EEVEE"
sc.render.resolution_x=1024; sc.render.resolution_y=1024; sc.render.resolution_percentage=100
sc.render.image_settings.file_format="PNG"; sc.render.image_settings.color_mode="RGBA"
sc.render.filepath=os.path.abspath("whatif_hero_turntable.png")
sc.render.fps=30; sc.frame_end=90
sc.view_settings.view_transform="Standard"; sc.view_settings.look="Medium High Contrast"
sc.render.use_freestyle=True; sc.render.line_thickness=1.5
sc.camera.data.dof.use_dof=False
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("whatif_hero.blend"))
bpy.ops.render.render(write_still=True)
