"""Place Poly Haven furniture (CC0) into the Mehnert model and join it into LM_furn.

Placements are plan feet: x east, fy measured down from the rear wall, z above the
main floor, rotation in degrees about Z (models face -Y before rotation)."""
import bpy, glob, math, os
from mathutils import Matrix, Vector

F = 0.3048
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "ph_assets")
K = (21.0 - 15.1667) / 35.0
zr = lambda fy: 21.0 - (35 - fy) * K

PLACE = {
    # model: (decimate ratio, [(x, fy, z, rot, variant[, scale]), ...]); variant is an index, a list of indexes or None
    "sofa_02": (1.0, [(8.75, 4.6, 10.333, 0, None, 1.15)]),
    "modern_coffee_table_01": (0.6, [(34.9, 26.0, 0.05, 0, None), (8.75, 8.7, 10.36, 90, None)]),
    "mid_century_lounge_chair": (0.7, [(35.7, 19.6, 0.03, -160, None)]),
    "modern_wooden_cabinet": (6000, [(38.3, 26.0, 0.02, -90, None)]),
    "bar_chair_round_01": (0.3, [(32.9, fy, 0.02, 90, None) for fy in (9.3, 11.1, 12.9)]),
    "ceiling_fan": (2200, [(5.0, 8.0, 8.95, 0, None), (5.5, 27.0, 8.95, 20, None),
                          (34.4, 25.6, 13.0, 10, None), (11.0, 28.0, zr(28.0) - 0.2, 0, None)]),
    "potted_plant_01": (4500, [(38.3, 31.9, 0.02, 30, None, 1.05), (2.9, 2.7, 10.34, 70, None, 0.95), (1.7, 32.9, 0.02, 0, None),
                               (73.0, 33.0, 0.02, 0, None), (50.9, 7.6, 0.03, 0, None)]),
    "potted_plant_02": (2500, [(29.2, 38.0, -0.08, 0, None, .01), (20.4, 10.95, 0.05, 40, None, 0.8), (13.7, 32.3, 0.02, 100, None)]),
    "potted_plant_04": (900, [(20.6, 23.6, 3.0, 40, None), (53.3, 19.5, 3.0, 0, None), (15.8, 15.6, 3.0, 0, None), (24.9, 1.4, 3.0, 0, None)]),
    "pachira_aquatica_01": (5000, [(38.2, 17.6, 0.6, 0, [2, 6])]),
    "wicker_basket_02": (2600, [(38.2, 17.6, 0.02, 0, [0], 1.7), (13.9, 12.9, 0.02, 0, [0], 1.6), (15.9, 9.4, 0.05, 0, [0], 1.4)]),
    "wicker_basket_01": (3000, [(41.7, 10.4, 3.12, 90, None)]),
    "modern_arm_chair_01": (0.7, [(14.0, 8.3, 10.36, -90, None), (12.6, 9.2, 0.05, -70, None), (15.0, 29.6, 10.34, 180, None)]),
    "side_table_01": (0.6, [(31.4, 31.6, 0.02, 0, None, .95), (13.0, 5.0, 10.36, 0, None, .9)]),
    "ceramic_vase_01": (1300, [(60.5, 17.0, 3.05, 0, None), (38.4, 22.9, 2.25, 0, None, .8), (14.0, 2.0, 3.0, 0, None, .8)]),
    "ceramic_vase_02": (1300, [(63.5, 16.4, 3.05, 0, None), (28.9, 13.7, 3.0, 0, None, .7)]),
    "ceramic_vase_03": (1300, [(66.5, 17.8, 3.05, 0, None), (38.5, 23.5, 2.25, 0, None, .8), (14.1, 2.5, 3.0, 0, None, .7)]),
    "ceramic_vase_04": (1300, [(61.8, 18.2, 3.05, 0, None), (34.8, 25.2, 1.33, 0, None, .6)]),
    "standing_picture_frame_01": (0.7, [(38.5, 29.0, 2.25, 180, None), (14.1, 5.4, 3.0, 180, None)]),
    "book_encyclopedia_set_01": (0.08, [(17.2, 32.4, 12.9, 0, list(range(9))), (38.6, 28.0, 2.25, -90, list(range(6)), .9)]),
    "wooden_bowl_01": (0.3, [(29.9, 10.9, 3.0, 0, None, 1.2)]),
    "food_apple_01": (0.15, [(29.75, 10.8, 3.13, 0, None), (30.05, 10.75, 3.13, 60, None), (29.9, 11.1, 3.13, 150, None)]),
    "lemon": (0.25, [(29.95, 10.95, 3.42, 20, None), (30.15, 11.05, 3.3, 80, None)]),
    "wooden_cutting_board": (0.5, [(24.6, 1.9, 3.0, 20, None), (30.9, 1.9, 3.0, 90, None, .9)]),
    "vintage_electric_kettle": (0.35, [(22.55, 7.4, 3.08, 40, None, .8)]),
    "wall_clock": (0.5, [(23.7, 16.7, 6.6, 0, None, .01)]),
    "desk_lamp_arm_01": (0.12, [(12.7, 32.4, 13.0, 150, None)]),
    "Rockingchair_01": (4000, [(20.6, 38.6, -0.4, 12, None), (24.2, 38.6, -0.4, -12, None)]),
    "outdoor_table_chair_set_01": (1500, [(9.5, 39.0, -0.07, 90, None)]),
    "planter_box_01": (0.35, [(2.9, 41.0, -0.08, 0, None), (37.4, 41.0, -0.08, 0, None)]),
    "anthurium_botany_01": (0.12, [(2.4, 41.0, 1.0, 0, 1, .8), (3.4, 41.0, 1.0, 120, 2, .8), (36.9, 41.0, 1.0, 60, 1, .8), (37.9, 41.0, 1.0, 200, 2, .8)]),
    "covered_car": (2200, [(80.6, 14.0, 0.02, 180, None)]),
    "metal_tool_chest": (1000, [(88.1, 22.8, 0.02, -90, None)]),
    "tool_cart": (3000, [(76.3, 20.5, 0.02, 90, None)]),
}


def import_model(name):
    path = glob.glob(os.path.join(ASSETS, name, "*.gltf"))[0]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = []
    for o in new:
        if o.type == "MESH":
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
            meshes.append(o)
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    return meshes


def decimate(o, ratio):
    if ratio > 1:                              # a face budget per part
        if any(k in o.name for k in ("pebbles", "dirt", "ground", "stem")):
            ratio *= .22
        ratio = min(1.0, ratio / len(o.data.polygons))
    if ratio >= 0.999:
        return
    mod = o.modifiers.new("dec", "DECIMATE")
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier=mod.name)


def run(collection="Mehnert"):
    col = bpy.data.collections[collection]
    placed = []
    for name, (ratio, spots) in PLACE.items():
        base = import_model(name)
        for o in base:
            if o.data.users > 1:
                o.data = o.data.copy()
            decimate(o, ratio)
        # each variant is centered on its own XY so it lands exactly at the placement point
        centers = []
        for o in base:
            pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
            centers.append(Vector(((min(p.x for p in pts) + max(p.x for p in pts)) / 2,
                                   (min(p.y for p in pts) + max(p.y for p in pts)) / 2, 0)))
        for (x, fy, z, rot, variant, *sc) in spots:
            if sc and sc[0] < 0.05:
                continue
            T = Matrix.Translation(Vector((x * F, (35 - fy) * F, z * F))) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Scale(sc[0] if sc else 1, 4)
            idx = list(range(len(base))) if variant is None else [variant] if isinstance(variant, int) else list(variant)
            items = [(i, base[i]) for i in idx]
            for i, o in items:
                c = o.copy()
                shift = Matrix.Translation(-centers[idx[0]]) if variant is not None else Matrix.Identity(4)
                c.matrix_world = T @ shift @ o.matrix_world
                col.objects.link(c)
                placed.append(c)
        for o in base:
            for uc in list(o.users_collection):
                uc.objects.unlink(o)
    # shrink furniture textures for the web
    for img in bpy.data.images:
        if img.filepath and "ph_assets" in bpy.path.abspath(img.filepath) and max(img.size) > 512:
            keep = any(k in img.name for k in ("lounge_chair_diff", "coffee_table_01_diff", "wooden_cabinet_diff", "arm_chair_01_legs_diff", "bar_chair_round_01_diff", "sofa_02_diff"))
            if not keep:
                img.scale(512, 512)
    # single-channel images can't be written as WebP: rebuild them as RGB
    import numpy as np
    for img in list(bpy.data.images):
        if img.filepath and "ph_assets" in bpy.path.abspath(img.filepath) and img.size[0]:
            w, h = img.size
            px = np.empty(w * h * img.channels, np.float32)
            img.pixels.foreach_get(px)
            if img.channels != 4 or img.depth in (8, 16):
                px = px.reshape(-1, img.channels)
                full = np.ones((w * h, 4), np.float32)
                full[:, :3] = px[:, :3] if img.channels >= 3 else px[:, :1]
                name, cs = img.name, img.colorspace_settings.name
                new = bpy.data.images.new("tmp", w, h, alpha=False)
                new.colorspace_settings.name = cs
                new.pixels.foreach_set(full.ravel())
                new.update()
                new.pack()
                img.user_remap(new)
                bpy.data.images.remove(img)
                new.name = name
    # join everything into one object for a single lightmap atlas
    for o in placed:
        o.data = o.data.copy()
    active = placed[0]
    with bpy.context.temp_override(active_object=active, object=active,
                                   selected_objects=placed, selected_editable_objects=placed):
        bpy.ops.object.join()
    active.name = "LM_furn"
    active.data.name = "LM_furn"
    # glTF imports name their texture UV map "UVMap" already; make sure it is first
    return active


if __name__ == "__main__":
    run()
