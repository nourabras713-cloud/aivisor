"""Create a first cinematic Blender animation test using the approved hero asset."""
import bpy, math, os
from mathutils import Vector

ROOT = os.getcwd()
SOURCE = os.path.join(ROOT, "whatif_hero.blend")
if not os.path.exists(SOURCE):
    raise RuntimeError("Missing whatif_hero.blend; build the character first.")
bpy.ops.wm.open_mainfile(filepath=SOURCE)
scene = bpy.context.scene

# Remove the character preview studio only; preserve the character collection.
for obj in list(scene.objects):
    if obj.type in {"CAMERA", "LIGHT"} or obj.name == "Studio_Backdrop":
        bpy.data.objects.remove(obj, do_unlink=True)

char_col = bpy.data.collections.get("MASTER_Character_Rig")
if char_col is None:
    raise RuntimeError("MASTER_Character_Rig collection is missing.")

# A single motion root keeps every character component together for this first test.
root = bpy.data.objects.new("Hero_Motion_Root", None)
scene.collection.objects.link(root)
root.empty_display_type = "PLAIN_AXES"
root.empty_display_size = 0.35
for obj in list(char_col.objects):
    if obj != root:
        world = obj.matrix_world.copy()
        obj.parent = root
        obj.matrix_world = world

def mat(name, color, rough=0.9):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough
    return m

GROUND = mat("Scene | warm sand", (0.28, 0.20, 0.12))
PATH = mat("Scene | path", (0.48, 0.34, 0.20))
ROCK = mat("Scene | dark rocks", (0.12, 0.16, 0.19))
LEAF = mat("Scene | deep green foliage", (0.025, 0.20, 0.09))
TRUNK = mat("Scene | tree trunks", (0.16, 0.075, 0.035))
SKY = mat("Scene | dusk sky", (0.035, 0.075, 0.16))

def cube(name, loc, scale, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        b=o.modifiers.new("Soft edges","BEVEL"); b.width=bevel; b.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o

def cone(name, loc, radius, depth, material, vertices=12):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius, radius2=0.0, depth=depth, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(material)
    return o

def tree(x, y, scale=1.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=.12*scale, depth=1.25*scale, location=(x,y,.62*scale))
    t=bpy.context.object; t.name="Set | tree trunk"; t.data.materials.append(TRUNK)
    cone("Set | lower canopy",(x,y,1.45*scale),.72*scale,1.45*scale,LEAF)
    cone("Set | upper canopy",(x,y,2.05*scale),.52*scale,1.2*scale,LEAF)

# Ground and winding trail.
cube("Set | ground",(0,1,-.22),(32,24,.35),GROUND)
cube("Set | trail",(0,-.1,-.025),(3.3,20,.08),PATH,.04)
# Background tree line and scattered rocks.
for x,y,s in [(-5,3,1.25),(-3.8,5,1.0),(4.8,4,1.3),(6,1,1.1),(-6,-1,.9),(5,-3,.95)]:
    tree(x,y,s)
for x,y,s in [(-2.3,-1,.65),(2.4,1,.8),(-4,2,.9),(4,-2,.7)]:
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=s, location=(x,y,.12))
    o=bpy.context.object; o.name="Set | rock"; o.scale=(1.4,.8,.55); o.data.materials.append(ROCK)

# Atmospheric world and soft cinematic lighting.
world=bpy.data.worlds.new("Scene | dusk world") if not bpy.data.worlds else bpy.data.worlds[0]
world.use_nodes=True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(.025,.045,.11,1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=.55
scene.world=world

def area(name, loc, energy, color, size, target=(0,0,2)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l=bpy.context.object; l.name=name; l.data.energy=energy; l.data.color=color; l.data.shape="DISK"; l.data.size=size
    l.rotation_euler=(Vector(target)-l.location).to_track_quat("-Z","Y").to_euler()
area("Light | key",(-4,-5,7),1200,(1,.72,.48),5)
area("Light | fill",(4,-3,4),850,(.42,.62,1),4)
area("Light | rim",(0,4,6),1400,(.18,.45,1),3)

# 16:9 camera, framed on the character with a gentle push-in.
bpy.ops.object.camera_add(location=(0,-10,3.1))
cam=bpy.context.object; cam.name="Scene_Camera"
cam.rotation_euler=(Vector((0,0,2.05))-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.lens=48
scene.camera=cam
cam.location=(0,-10,3.1); cam.keyframe_insert(data_path="location",frame=1)
cam.location=(0,-8.7,2.85); cam.keyframe_insert(data_path="location",frame=150)
cam.rotation_euler=(Vector((0,0,2.05))-cam.location).to_track_quat("-Z","Y").to_euler()
cam.keyframe_insert(data_path="rotation_euler",frame=150)
cam.rotation_euler=(Vector((0,0,2.05))-Vector((0,-10,3.1))).to_track_quat("-Z","Y").to_euler()
cam.keyframe_insert(data_path="rotation_euler",frame=1)

# Character performs a small anticipation, forward lean and settle.
root.location=(0,0,0); root.rotation_euler=(0,0,0)
root.keyframe_insert(data_path="location",frame=1)
root.keyframe_insert(data_path="rotation_euler",frame=1)
root.location=(0,-.12,.08); root.rotation_euler=(math.radians(-3),0,0)
root.keyframe_insert(data_path="location",frame=45)
root.keyframe_insert(data_path="rotation_euler",frame=45)
root.location=(0,0,0); root.rotation_euler=(0,0,0)
root.keyframe_insert(data_path="location",frame=90)
root.keyframe_insert(data_path="rotation_euler",frame=90)
root.location=(0,.10,.03); root.rotation_euler=(math.radians(2),0,0)
root.keyframe_insert(data_path="location",frame=150)
root.keyframe_insert(data_path="rotation_euler",frame=150)

# Animate separate character parts to create distinct poses on every rendered frame.
# Blender renders these frames in sequence into the final MP4.
def animate_part(obj_name, axis, amplitude, phase=0.0):
    obj = bpy.data.objects.get(obj_name)
    if obj is None:
        return
    for frame in (1, 20, 40, 60, 80, 100, 120, 140, 150):
        angle = amplitude * math.sin((frame - 1) / 149.0 * 2.0 * math.pi + phase)
        obj.rotation_euler[axis] = angle
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)

# Alternating arm and leg swing, plus a gentle head/body bounce.
animate_part("Upper arm L", 1, 0.42, 0.0)
animate_part("Forearm L", 1, 0.22, 0.6)
animate_part("Upper arm R", 1, 0.42, math.pi)
animate_part("Forearm R", 1, 0.22, math.pi + 0.6)
animate_part("Cargo trouser L", 1, 0.30, math.pi)
animate_part("Cargo trouser R", 1, 0.30, 0.0)
animate_part("Head outline", 0, 0.035, 0.0)
animate_part("Round yellow face", 0, 0.035, 0.0)
for name in ("Red hair cap", "Red hair spike 00", "Red hair spike 01", "Red hair spike 02",
             "Red hair spike 03", "Red hair spike 04", "Red hair spike 05", "Red hair spike 06"):
    animate_part(name, 0, 0.025, 0.0)

# Blender 5.x stores action curves in layered action data; keyframes created
# above already use Blender's default Bezier interpolation. Avoid the removed
# legacy Action.fcurves API so this script remains compatible with Blender 5.x.

scene.frame_start=1; scene.frame_end=150; scene.render.fps=30
scene.render.resolution_x=1280; scene.render.resolution_y=720; scene.render.resolution_percentage=100
scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items else "BLENDER_EEVEE"
scene.render.image_settings.file_format="PNG"
scene.render.filepath=os.path.join(ROOT,"hero_test_frame_")
scene.render.film_transparent=False
scene.view_settings.view_transform="Standard"
scene.view_settings.look="Medium High Contrast"
scene.camera.data.dof.use_dof=False
scene.render.image_settings.color_mode="RGB"
scene.render.filepath=os.path.join(ROOT,"hero_animation_test.mp4")
scene.render.image_settings.file_format="FFMPEG"
scene.render.ffmpeg.format="MPEG4"
scene.render.ffmpeg.codec="H264"
scene.render.ffmpeg.constant_rate_factor="MEDIUM"
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"hero_animation_test.blend"))
bpy.ops.render.render(animation=True)
print("BLENDER_ANIMATION_TEST_RENDERED")
