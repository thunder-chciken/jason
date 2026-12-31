"""Copy the baked model + sky into public/m/<hash>/ and point index.html at it. Usage: package_v2.py [model|model_test]"""
import hashlib, json, os, re, shutil, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); M = os.path.join(H, "site", sys.argv[1] if len(sys.argv) > 1 else "model")
g = json.load(open(os.path.join(M, "mehnert.gltf"), encoding="utf-8")); bake = json.load(open(os.path.join(M, "bake.json")))
files = {i["uri"] for i in g.get("images", []) if "uri" in i} | {b["uri"] for b in g["buffers"] if "uri" in b} | {"mehnert.gltf", "bake.json"} | {v["file"] for v in bake["groups"].values()}
Image.MAX_IMAGE_PIXELS = None
sky = Image.open(os.path.join(R, "ph_assets", "meadow_2", "sky_tonemapped.jpg")).convert("RGB")
for n, s in (("sky.jpg", 8192), ("sky_s.jpg", 4096)):
    p = os.path.join(M, n)
    if not os.path.exists(p): sky.resize((s, s // 2), Image.LANCZOS).save(p, quality=82, optimize=True)
    files.add(n)
for v in bake["groups"].values():                      # half-size lightmaps for phones
    n = v["file"].replace(".jpg", "_s.jpg"); im = Image.open(os.path.join(M, v["file"])); im.resize((max(1, im.width // 2),) * 2, Image.BOX).save(os.path.join(M, n), quality=88); files.add(n)
h = hashlib.sha256()
for f in sorted(files): h.update(f.encode()); h.update(open(os.path.join(M, f), "rb").read())
d = os.path.join(R, "public", "m", h.hexdigest()[:10]); os.makedirs(d, exist_ok=True)
for f in files: shutil.copy2(os.path.join(M, f), os.path.join(d, f))
p = os.path.join(R, "public", "index.html"); s = open(p, encoding="utf-8").read()
s, n = re.subn(r'const MODEL_DIR = "m/[^"]*/"', f'const MODEL_DIR = "m/{os.path.basename(d)}/"', s); assert n == 1
open(p, "w", encoding="utf-8", newline="\n").write(s)
print(d, len(files), "files", round(sum(os.path.getsize(os.path.join(d, f)) for f in files) / 1e6, 1), "MB")
