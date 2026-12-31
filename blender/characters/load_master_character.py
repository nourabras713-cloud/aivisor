"""Load the locked master character and create a local Library Override for animation.

Required asset:
    blender/characters/Master_Character_LOCKED.blend
The .blend file must contain a collection named MASTER_Character_Rig.
"""
import bpy
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MASTER_BLEND = os.path.join(SCRIPT_DIR, "Master_Character_LOCKED.blend")
COL_NAME = "MASTER_Character_Rig"


def link_and_override_master():
    if not os.path.isfile(MASTER_BLEND):
        raise FileNotFoundError(
            "Master character file is missing: " + MASTER_BLEND +
            ". Add Master_Character_LOCKED.blend to blender/characters/."
        )

    scene = bpy.context.scene
    view_layer = bpy.context.view_layer

    existing_col = bpy.data.collections.get(COL_NAME)
    if existing_col is None:
        with bpy.data.libraries.load(MASTER_BLEND, link=True) as (data_from, data_to):
            if COL_NAME not in data_from.collections:
                raise RuntimeError(
                    "Collection '" + COL_NAME + "' not found in " + MASTER_BLEND
                )
            data_to.collections = [COL_NAME]
        existing_col = bpy.data.collections.get(COL_NAME)

    if existing_col is None:
        raise RuntimeError("Blender did not load collection: " + COL_NAME)

    if existing_col.name not in scene.collection.children:
        scene.collection.children.link(existing_col)

    if existing_col.override_library is None:
        override_col = existing_col.override_hierarchy_create(
            scene, view_layer, reference=existing_col
        )
        return override_col

    return existing_col


if __name__ == "__main__":
    col = link_and_override_master()
    print("[OK] Ready for animation: " + col.name)
    # Save a working scene that contains the linked master and its override.
    output_path = os.path.abspath("whatif_master_character_scene.blend")
    bpy.ops.wm.save_as_mainfile(filepath=output_path)
    print("[OK] Saved working scene: " + output_path)
