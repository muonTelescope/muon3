"""Does the lamp fit together and print?   python lamp_check.py [TILES=1] -> lamp_<tile>/checks.json"""
import json, sys, numpy as np, trimesh, lamp as L
R = {}
for t in map(int, L.A.get("TILES", "1").split(",")):
    d = f"{L.HW}/out/tri/holder/lamp_{t:02d}"; q = json.load(open(d + "/params.json")); M = {n: trimesh.load(f"{d}/{n}.stl") for n in q["parts"]}; b = q["board"]
    X = lambda a, c: float(max(0, trimesh.boolean.intersection([a, c], engine="manifold").volume)) if (a.bounds[0] < c.bounds[1]).all() and (c.bounds[0] < a.bounds[1]).all() else 0.
    x0, z0, y = b["x0"], b["usb"], b["y"]; M["board"] = L.box(x0, x0 + 79, y, y + 1.6, z0, z0 + 46); M["parts_on_board"] = L.box(x0 + 1, x0 + 78, y + 1.6, y + 6.6, z0, z0 + 45)
    for i, u in enumerate((17.0, 64.5)): c = x0 + 79 - u; M[f"plug_{i}"] = L.box(c - 6.2, c + 6.2, y + 3.23 - 3.3, y + 3.23 + 3.3, z0 - 28, z0 - .5)
    N = list(M); col = {f"{a}/{c}": round(v, 1) for i, a in enumerate(N) for c in N[i + 1:] if not {a, c} <= {"board", "parts_on_board"} and (v := X(M[a], M[c])) > .3}
    slide = {}
    for n, below in (("short", ["base", "tile_0"]), ("tall", ["short", "tile_1"]), ("cap", ["tall", "tile_2"])):          # each section comes down over everything already standing
        m = 0
        for dz in (2, 6, 12, 25, 45, 70, 100, 140): k = M[n].copy(); k.apply_translation([0, 0, dz]); m = max([m] + [X(k, M[o]) for o in below + ["panel", "board", "parts_on_board", "plug_0", "plug_1"]])
        slide[n] = round(m, 1)
    pr = {}
    for n, up in (("short", 1), ("tall", 1), ("cap", -1), ("base", 1)):                                                                 # print direction: the cap stands on its top
        m = trimesh.load(f"{d}/{n}_vase.stl") if n != "base" else M[n]; nz = m.face_normals[:, 2] * up; c = m.triangles_center[:, 2]; e = m.bounds[0, 2] if up > 0 else m.bounds[1, 2]; f = abs(c - e) > .3
        a = m.area_faces; o = np.degrees(np.arcsin(np.clip(-nz, 0, 1))); g = f & (o < 89.5); w = np.argsort(o[g]); s = a[g][w]; pr[n] = dict(worst_overhang_deg=round(float(o[g].max()), 1), over_50_mm2=round(float(a[g & (o > 50)].sum())), over_45_mm2=round(float(a[g & (o > 45)].sum())), size=[round(float(v)) for v in np.ptp(m.bounds, axis=0)], outlines=sorted({len(p.polygons_full) + sum(len(z.interiors) for z in p.polygons_full) for z in np.linspace(m.bounds[0, 2] + .3, m.bounds[1, 2] - .3, 25) for p in [m.section([0, 0, 1], [0, 0, z]).to_2D()[0]]}) if n != "base" else None)
    kg = {n: M[n].volume * 1.27e-3 for n in ("base", "short", "tall", "cap", "panel")} | {f"tile_{i}": 145. for i in range(3)} | {"board": 22.}; W = sum(kg.values()); cm = sum(M[n].center_mass * v for n, v in kg.items()) / W
    from shapely.geometry import MultiPoint, Point
    h = q["hull"]; feet = MultiPoint(L.feet(h)).convex_hull; tip = np.degrees(np.arctan(feet.exterior.distance(Point(cm[:2])) / cm[2])) if feet.contains(Point(cm[:2])) else 0
    R = dict(closed={n: bool(m.is_volume) for n, m in M.items()}, bodies={n: len(m.split(only_watertight=False)) for n, m in M.items() if n in q["parts"]}, collisions=col, slide_blocked_mm3=slide, print=pr, grams={n: round(v) for n, v in kg.items()}, total_g=round(W), tips_at_deg=round(float(tip), 1)); json.dump(R, open(d + "/checks.json", "w"), indent=1); print(t, json.dumps(R))
