"""blender -b --factory-startup --python bake_v2.py -- samples scale [only,groups]
Bakes denoised lightmaps for every LM_* group and exports the web model to site/model/."""
import bpy, sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
A = sys.argv[sys.argv.index("--") + 1:]; SAMPLES, SCALE = int(A[0]), float(A[1])
OUT = os.path.join(HERE, "site", "model" if SCALE == 1 else "model_test"); os.makedirs(OUT, exist_ok=True)
EXPOSURE = 3.5
scene = build(); info = lights(scene); gpu(scene, SAMPLES); scene.cycles.use_denoising = False
GROUPS = {"LM_house": (4096, .0025), "LM_millwork": (4096, .001), "LM_studio": (2048, .003), "LM_fitout": (2048, .0015), "LM_shell": (4096, .0025),
          "LM_furn": (4096, .0006), "LM_plants": (2048, .001), "LM_site": (4096, .003)}
info.update(exposure=EXPOSURE, groups={})

def sel(ob):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob

def unwrap(ob, margin):
    me = ob.data; lm = me.uv_layers.new(name="LM"); me.uv_layers[0].active_render = True; me.uv_layers.active = lm; sel(ob)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=margin, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")

den = bpy.data.scenes.new("den"); den.render.engine = scene.render.engine; den.cycles.samples = 1
def denoise(px, size, tag):
    """OIDN through the compositor; returns float RGB."""
    im = bpy.data.images.new("d_" + tag, size, size, float_buffer=True, alpha=False); im.colorspace_settings.name = "Linear Rec.709"
    im.pixels.foreach_set(px.ravel()); im.update()
    tree = bpy.data.node_groups.new("den_" + tag, "CompositorNodeTree"); den.compositing_node_group = tree
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    a, b, c = tree.nodes.new("CompositorNodeImage"), tree.nodes.new("CompositorNodeDenoise"), tree.nodes.new("NodeGroupOutput"); a.image = im
    tree.links.new(a.outputs["Image"], b.inputs["Image"]); tree.links.new(b.outputs["Image"], c.inputs[0])
    if den.camera is None:
        cam = bpy.data.objects.new("dc", bpy.data.cameras.new("dc")); den.collection.objects.link(cam); den.camera = cam
    r = den.render; r.resolution_x = r.resolution_y = size; r.resolution_percentage = 100; r.use_compositing = True
    r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_depth = "32"; r.filepath = os.path.join(OUT, "_den.exr")
    bpy.ops.render.render(write_still=True, scene=den.name)
    o = bpy.data.images.load(r.filepath, check_existing=False); q = np.empty(size * size * 4, np.float32); o.pixels.foreach_get(q)
    for i in (im, o): bpy.data.images.remove(i)
    os.remove(r.filepath); return q.reshape(size, size, 4)[..., :3]

def srgb(x):
    x = np.clip(x, 0, 1); return np.where(x <= .0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - .055)

FINE = {"LM_millwork", "LM_fitout", "LM_furn"}       # many small UV islands: OIDN keeps their grain, so sample more and smooth
def smooth(rgb, mask, r=3):
    """Edge-aware blur that stays inside UV islands."""
    lum = rgb.mean(-1); base = np.maximum(lum, .03); n = lum.shape[0]
    acc = rgb * mask[..., None]; wt = mask.astype(np.float32)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if (dx, dy) == (0, 0) or dx * dx + dy * dy > r * r + 1: continue
            a = (slice(max(0, dy), n + min(0, dy)), slice(max(0, dx), n + min(0, dx))); b = (slice(max(0, -dy), n + min(0, -dy)), slice(max(0, -dx), n + min(0, -dx)))
            w = np.exp(-((lum[b] - lum[a]) / (.22 * base[a])) ** 2 - (dx * dx + dy * dy) / (r * r)) * mask[b] * mask[a]
            acc[a] += rgb[b] * w[..., None]; wt[a] += w
    return np.where(mask[..., None], acc / np.maximum(wt, 1e-6)[..., None], rgb).astype(np.float32)

rng = np.random.default_rng(0)
for g, (size, margin) in GROUPS.items():
    ob = bpy.data.objects[g]; size = int(size * SCALE)
    for s in ob.material_slots:
        if s.material: m = s.material.copy(); m.name = s.material.name.split("@")[0] + "@" + g; s.material = m
    unwrap(ob, margin); log("unwrapped", g)
    img = bpy.data.images.new("lm_" + g, size, size, float_buffer=True, alpha=True)
    for s in ob.material_slots:
        if not s.material: continue
        n = s.material.node_tree.nodes.new("ShaderNodeTexImage"); n.name = "LM_BAKE"; n.image = img; s.material.node_tree.nodes.active = n
    scene.cycles.samples = SAMPLES * (4 if g in FINE else 1)
    sel(ob); bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=int(max(4, size / 512)), margin_type="EXTEND", use_clear=True, target="IMAGE_TEXTURES")
    px = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(size, size, 4)
    mask = px[..., 3] > .5; mean = px[mask][:, :3].mean(0); px[~mask, :3] = mean; px[..., 3] = 1
    rgb = denoise(px, size, g) if g not in ("LM_plants",) else px[..., :3]
    if g in FINE: rgb = smooth(smooth(rgb, mask), mask)
    enc = srgb(rgb / EXPOSURE) + (rng.random((size, size, 1)) - .5) / 255
    out = bpy.data.images.new("o_" + g, size, size, alpha=False)
    out.pixels.foreach_set(np.concatenate([np.clip(enc, 0, 1), np.ones((size, size, 1))], -1).astype(np.float32).ravel())
    out.file_format = "JPEG"; out.save(filepath=os.path.join(OUT, f"lm_{g}.jpg"), quality=90)
    info["groups"][g] = {"file": f"lm_{g}.jpg", "size": size, "mean": [round(float(v), 3) for v in mean], "p99": round(float(np.percentile(rgb[mask], 99)), 2), "coverage": round(float(mask.mean()), 2)}
    for s in ob.material_slots:
        if s.material: s.material.node_tree.nodes.remove(s.material.node_tree.nodes["LM_BAKE"])
    bpy.data.images.remove(img); bpy.data.images.remove(out); log("baked", g, size, info["groups"][g])

for o in list(scene.objects):
    if o.type == "LIGHT": bpy.data.objects.remove(o, do_unlink=True)
col = bpy.data.collections["Mehnert"]
for o in bpy.context.view_layer.objects: o.select_set(o.name in col.objects)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "mehnert.gltf"), export_format="GLTF_SEPARATE", use_selection=True, export_apply=True, export_image_format="WEBP", export_image_quality=84,
    export_cameras=False, export_lights=False, export_yup=True, export_texcoords=True, export_normals=True, export_meshopt_compression_enable=True, export_meshopt_extension="EXT_meshopt_compression")
json.dump(info, open(os.path.join(OUT, "bake.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "mehnert_v2.blend")); log("exported")
