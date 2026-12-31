import bpy

MASTER_BLEND = "//Master_Character_LOCKED.blend"
COL_NAME = "MASTER_Character_Rig"

def link_and_override_master():
    scene = bpy.context.scene
    view_layer = bpy.context.view_layer

    existing_col = bpy.data.collections.get(COL_NAME)
    if existing_col is None:
        with bpy.data.libraries.load(MASTER_BLEND, link=True) as (data_from, data_to):
            if COL_NAME not in data_from.collections:
                raise RuntimeError(f"Collection '{COL_NAME}' not found in {MASTER_BLEND}")
            data_to.collections = [COL_NAME]
        existing_col = bpy.data.collections.get(COL_NAME)

    if existing_col.name not in scene.collection.children:
        scene.collection.children.link(existing_col)

    if existing_col.override_library is None:
        override_col = existing_col.override_hierarchy_create(scene, view_layer, reference=existing_col)
        return override_col
    return existing_col

if __name__ == "__main__":
    col = link_and_override_master()
    print(f"[OK] Ready for animation: {col.name}")
