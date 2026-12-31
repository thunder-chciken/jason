"""Shared scene build + lighting for preview.py and bake_v2.py."""
import bpy, math, os, runpy, time
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(os.path.dirname(HERE), "ph_assets")
F = 0.3048
K = (21.0 - 15.1667) / 35.0
zs = lambda fy: 18.833 - (35 - fy) * K
zb = lambda fy: 12.4 - ((35 - fy) - 17.0) * (1.3 / 15.3)
SUN_AZ = math.atan2(-1.0, -0.62)      # toward the sun: south-southwest, front of the house
SUN_EL = math.radians(34)
t0 = time.time()
def log(*a): print(f"[{time.time()-t0:6.1f}s]", *a, flush=True)

def gpu(scene, samples):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind; prefs.get_devices()
            if any(d.type == kind for d in prefs.devices): break
        except Exception: pass
    for d in prefs.devices: d.use = d.type in ("OPTIX", "CUDA")
    scene.render.engine = "CYCLES"; c = scene.cycles
    c.device = "GPU"; c.samples = samples; c.max_bounces = 10; c.diffuse_bounces = 6; c.glossy_bounces = 3
    c.transparent_max_bounces = 12; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6
    log("device", prefs.compute_device_type, [d.name for d in prefs.devices if d.use])

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    runpy.run_path(os.path.join(HERE, "model.py"), run_name="__main__")
    runpy.run_path(os.path.join(HERE, "furnish.py"), run_name="lib_furnish")["run"]()
    log("built", {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"})
    return bpy.context.scene

def lights(scene):
    world = bpy.data.worlds.new("Sky"); scene.world = world; world.use_nodes = True; nt = world.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    src = bpy.data.images.load(os.path.join(ASSETS, "meadow_2", "sky_4k.hdr")); w, h = src.size
    a = np.empty(w * h * 4, np.float32); src.pixels.foreach_get(a); a = a.reshape(h, w, 4)
    l = a[..., :3].mean(-1); iy, ix = np.unravel_index(l.argmax(), l.shape); u = (ix + .5) / w
    a[..., :3] *= np.minimum(1, 6.0 / np.maximum(l, 1e-6))[..., None]          # the sun itself comes from the lamp
    b = a[:h // 2 * 2, :w // 2 * 2].reshape(h // 2, 2, w // 2, 2, 4).mean((1, 3)).astype(np.float32)
    im = bpy.data.images.new("sky_nosun", w // 2, h // 2, float_buffer=True); im.pixels.foreach_set(b.ravel()); im.pack()
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = im
    mp = nt.nodes.new("ShaderNodeMapping"); co = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(co.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.5
    alpha = -SUN_AZ - (u - .5) * 2 * math.pi
    mp.inputs["Rotation"].default_value[2] = alpha
    d = bpy.data.lights.new("sun", "SUN"); d.energy = 6.5; d.color = (1.0, .93, .82); d.angle = math.radians(.9)
    o = bpy.data.objects.new("sun", d); scene.collection.objects.link(o)
    sd = Vector((math.cos(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_EL)))
    o.rotation_euler = sd.to_track_quat("Z", "Y").to_euler()

    def point(x, fy, z, watts, color=(1.0, .90, .78), r=.08):
        d = bpy.data.lights.new("pt", "POINT"); d.energy = watts; d.color = color; d.shadow_soft_size = r
        o = bpy.data.objects.new("pt", d); o.location = (x * F, (35 - fy) * F, z * F); scene.collection.objects.link(o)
    def area(x, fy, z, sx, sy, watts, dirv, color=(.93, .97, 1.0)):
        d = bpy.data.lights.new("ar", "AREA"); d.shape = "RECTANGLE"; d.size = sx * F; d.size_y = sy * F; d.energy = watts; d.color = color
        o = bpy.data.objects.new("ar", d); o.location = (x * F, (35 - fy) * F, z * F); o.visible_camera = False; o.visible_glossy = False
        o.rotation_euler = (-Vector(dirv)).to_track_quat("Z", "Y").to_euler(); scene.collection.objects.link(o)
    # soft daylight coming in at each window (world direction into the room)
    W = 3.2
    for (x0, x1, z0, z1) in ((4, 8.5, 2, 7), (32.4, 36.9, 2, 7), (2.75, 8.75, 13.3, 17.55), (12.25, 18.25, 13.3, 17.55), (21.75, 27.75, 13.3, 17.55), (31.25, 37.25, 13.3, 17.55),
                             (59.4, 63.9, 2, 7), (68.4, 72.9, 2, 7), (77.4, 81.8, 2, 7), (57.5, 63.9, 11.3, 14.6), (67.5, 73.9, 11.3, 14.6), (77.4, 83.8, 11.3, 14.6)):
        area((x0 + x1) / 2, 34.1, (z0 + z1) / 2, x1 - x0, z1 - z0, W * (x1 - x0) * (z1 - z0) * .1 * 10 / 3, (0, 1, -.15))
    for (x0, x1, z0, z1) in ((3.6, 8, 2, 7), (30.6, 35.6, 3.4, 7.9), (53.6, 69.6, 1, 10), (76.8, 86.8, 1, 10)):
        area((x0 + x1) / 2, .9, (z0 + z1) / 2, x1 - x0, z1 - z0, W * (.35 if x0 > 50 else 1) * (x1 - x0) * (z1 - z0) * .1 * 10 / 3, (0, -1, -.15))
    area(.9, 27.3, 4.5, 4.4, 5, W * 22 / 3, (1, 0, -.15)); area(.9, 30.5, 15.5, 3, 4.7, W * 14 / 3, (1, 0, -.15))
    for (x, f) in ((89.0, 18), (89.0, 27.5)): area(x, f, 4.5, 4.5, 5, W * 22 / 3, (-1, 0, -.15))
    for (x, f, dv) in ((43.4, 3.6, (0, -1, -.15)), (48.5, 3.6, (0, -1, -.15)), (42.8, 17.1, (0, 1, -.15)), (48.5, 17.1, (0, 1, -.15))):
        area(x, f, 4.5, 4.4, 5, W * 9 / 3, dv)
    # fixtures
    for (x, fy) in ((3, 2.5), (11, 2.5), (3, 13.5), (11, 13.5), (17.5, 2.0), (3, 25), (10, 25), (3, 32), (10, 32), (12.2, 18.6), (17, 18.6), (5, 19.4), (24.5, 5.5), (24.5, 11.5)):
        point(x, fy, 8.7, 9)
    for (x, fy) in ((18.2, 10.0), (18.2, 25)): point(x, fy, 8.6, 24, r=.25)
    for x in (16.7, 18.2, 19.7): point(x, 15.75, 7.1, 6, r=.17)
    for fy in (21.9, 23.1): point(20.55, fy, 7.1, 6, r=.17)
    for fy in (9.0, 11.2, 13.4): point(30.05, fy, 6.95, 14, r=.4)
    for (x0, x1) in ((23.2, 30.2),): area((x0 + x1) / 2, 1.5, 4.46, x1 - x0, .15, 9, (0, 0, -1), (1, .86, .68))
    for (f0, f1) in ((2.2, 6.5), (9.9, 13)): area(22.4, (f0 + f1) / 2, 4.46, .15, f1 - f0, 6, (0, 0, -1), (1, .86, .68))
    point(34.5, 26.0, 12.0, 26, r=.6); point(8.0, 9.0, 14.6, 36, r=.7); point(18, 9, 14.8, 30, r=.7); point(12.0, 24.0, 16.2, 40, r=.7); point(29, 8, 14.5, 22, r=.6)
    for (x, fy) in ((1.475, 3.375), (1.475, 12.2), (1.7, 23.425), (9.6, 23.425)): point(x, fy, 3.35, 7, (1, .78, .55), .07)
    for (x, fy) in ((57, 10), (65, 10), (57, 22), (65, 22), (70, 30)): point(x, fy, zs(fy) - 1.2, 20, (1, .95, .88), .3)
    for (x, fy) in ((80, 12), (80, 26)): point(x, fy, zs(fy) - 1.2, 18, (1, .95, .88), .3)
    for fy in (10.0, 15.0): point(46, fy, zb(fy) - .5, 16)
    point(54.7, 31, 7.9, 12)
    for x in (6.5, 33.5): point(x, 39.0, 9.0, 12)
    for o in bpy.data.objects:                       # window glass must not tint or shadow the bake
        if o.name == "NOLM_glass": o.visible_shadow = False; o.visible_diffuse = False
        if o.name in ("NOLM_light", "NOLM_opal"): o.visible_shadow = False
    return dict(sky_rotation_deg=math.degrees(alpha), sun_u=float(u), sun_dir=list(sd), sun_elevation_deg=math.degrees(SUN_EL))
