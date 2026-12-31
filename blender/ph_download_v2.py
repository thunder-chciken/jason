"""Download the v2 asset set (CC0, polyhaven.com) into ph_assets/. Refuses to exceed CAP bytes in total."""
import json, os, sys, urllib.request, hashlib
from concurrent.futures import ThreadPoolExecutor
OUT = sys.argv[1]; CAP = 295e6
UA = {"User-Agent": "asset-downloader/1.0"}
MODELS = """sofa_02 modern_coffee_table_01 mid_century_lounge_chair bar_chair_round_01 potted_plant_02 potted_plant_04
ceiling_fan hanging_industrial_lamp modern_arm_chair_01 ceramic_vase_01 ceramic_vase_02 ceramic_vase_03 ceramic_vase_04 covered_car
metal_tool_chest shrub_02 shrub_04 side_table_01 modern_wooden_cabinet hanging_picture_frame_01 hanging_picture_frame_02
standing_picture_frame_01 book_encyclopedia_set_01 pachira_aquatica_01 potted_plant_01 anthurium_botany_01 wooden_bowl_01 food_apple_01
lemon wooden_cutting_board wicker_basket_01 wicker_basket_02 planter_box_01 outdoor_table_chair_set_01 Rockingchair_01 stone_fire_pit
steel_frame_shelves_01 steel_frame_shelves_03 tool_cart wall_clock vintage_electric_kettle
desk_lamp_arm_01 Ottoman_01 small_wooden_table_01 tree_small_02""".split()
TEX = sys.argv[2:]
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
def info(a): return json.loads(get("https://api.polyhaven.com/files/" + a))
jobs = []
def add(e, rel): jobs.append((e["url"], os.path.join(OUT, rel), e["size"], e.get("md5")))
with ThreadPoolExecutor(8) as ex: fm = dict(zip(MODELS, ex.map(info, MODELS))); ft = dict(zip(TEX, ex.map(info, TEX)))
for m, f in fm.items():
    if "gltf" not in f: print("no gltf", m); continue
    g = f["gltf"]["1k"]["gltf"]; add(g, f"{m}/{os.path.basename(g['url'])}")
    for rel, i in g.get("include", {}).items():
        assert ".." not in rel and not os.path.isabs(rel); add(i, f"{m}/{rel}")
for t, f in ft.items():
    for k, n in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
        if k in f: add(f[k]["1k"]["jpg"], f"{t}/{n}.jpg")
if not TEX:
    h = info("meadow_2"); add(h["hdri"]["4k"]["hdr"], "meadow_2/sky_4k.hdr"); add(h["tonemapped"], "meadow_2/sky_tonemapped.jpg")
have = sum(os.path.getsize(os.path.join(r, x)) for r, _, fs in os.walk(OUT) for x in fs)
todo = [j for j in jobs if not (os.path.exists(j[1]) and os.path.getsize(j[1]) == j[2])]
total = have + sum(j[2] for j in todo)
print(f"have {have/1e6:.0f} MB, total after {total/1e6:.0f} MB")
if total > CAP: sys.exit("over the size cap, nothing downloaded")
def dl(j):
    os.makedirs(os.path.dirname(j[1]), exist_ok=True); d = get(j[0])
    if j[3] and hashlib.md5(d).hexdigest() != j[3]: return j[1]
    open(j[1], "wb").write(d)
with ThreadPoolExecutor(8) as ex: bad = [b for b in ex.map(dl, todo) if b]
print("done", len(todo), "files; bad:", bad)
