"""blender -b --factory-startup --python preview.py -- outdir [names...]   quick Cycles stills"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; NAMES = A[1:]
V = {"porch": (29.3, 42.6, 0, .12, -.05), "living": (37.6, 33.2, 0, .62, -.06), "living2": (27.3, 20.0, 0, -2.2, -.1), "kitchen": (37.3, 16, 0, 1.0, -.06), "master": (13.2, 14.6, 0, 1.0, -.08),
     "mbath": (16.5, 13.9, 0, -.3, -.2), "tub": (17.2, 10.6, 0, -.95, -.5), "mbath2": (17.4, 8.6, 0, 3.0, -.12), "bed2": (12.4, 31.8, 0, .95, -.1), "hbath": (16.1, 23.4, 0, -2.45, -.15), "loft": (18.5, 14.5, 10.333, .85, -.1),
     "breeze": (44.8, 16.0, 0, .1, -.05), "studio": (62, 30.5, 0, .25, -.05), "garage": (86.5, 30.5, 0, .5, -.08), "out": (-6, 112, 16, -.55, -.1), "outnear": (12, 74, 1, -.42, .02), "front": (45, 98, 2, .05, .02), "bed_s": (62, 52, 0, 0, -.1), "over": (19.5, 28, 10.333, -.75, -.25), "loft2": (4, 31, 10.333, -.6, -.1)}
s = build(); lights(s); gpu(s, 96); s.cycles.use_denoising = True
s.render.resolution_x, s.render.resolution_y = 800, 500; s.view_settings.view_transform = "AgX"; s.view_settings.exposure = .55
try: s.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print(e)
c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(c); s.camera = c; c.data.sensor_fit = "VERTICAL"; c.data.angle = math.radians(64); c.data.clip_start = .03
s.render.use_persistent_data = True
for n in NAMES or V:
    x, fy, z, yaw, pit = V[n]; c.location = (x * F, (35 - fy) * F, z * F + 1.62); c.rotation_euler = (math.pi / 2 + pit, 0, yaw)
    s.render.filepath = os.path.join(OUT, n + ".png"); bpy.ops.render.render(write_still=True); log("shot", n)
