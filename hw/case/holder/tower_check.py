"""Is the tower printable in vase mode and does it go together?   python tower_check.py -> ../../out/tri/holder/tower_checks.json   (trimesh, manifold3d, shapely)"""
import glob, itertools, json, os
from multiprocessing import Pool
import numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)) + "/../../out/tri/holder/"
def one(d):
    P = json.load(open(d + "/params.json")); C = P["card"]; L = lambda n: trimesh.load(f"{d}/{n}.stl"); M = {n: L(n) for n in P["parts"]}; r = dict(open=[n for n, m in M.items() if not m.is_volume], vase={}, collisions={})
    for n in ("base", "tube_short", "tube_tall"):            # vase mode: every layer one closed outline without holes; steepest overhang, leaving out patches under 5 mm2 in all
        m = L(n + "_vase"); z0, z1 = m.bounds[:, 2]; zz = np.arange(z0 + .2, z1, .4); S = m.section_multiplane([0, 0, 0], [0, 0, 1], zz); cnt = [0 if s is None else len(s.polygons_full) for s in S]; holes = sum(len(p.interiors) for s in S if s for p in s.polygons_full); fn = m.face_normals; side = np.abs(fn[:, 2]) < .99; dn = -fn[:, 2] * side; o_ = np.argsort(dn); cum = np.cumsum(m.area_faces[o_][::-1]); down = -dn[o_][::-1][np.searchsorted(cum, 5.)]; e = np.ptp(m.bounds, axis=0)
        per = [s.polygons_full[0].exterior.length for s in S if s]; path = float(np.sum(per)); r["vase"][n] = dict(closed=bool(m.is_volume), layers=len(zz), outlines=[min(cnt), max(cnt)], holes=holes, overhang_deg=round(float(np.degrees(np.arcsin(-down))), 1), height=round(float(z1 - z0), 1), line_m=round(path / 1000, 1), plastic_g=round(path * .4 * .8 * 1.27 / 1000), hours_at_12mm3s=round(path * .4 * .8 / 12 / 3600, 1))
    x0, z0, y = C["x0"], C["z0"], C["y"]; M["board"] = trimesh.creation.box(bounds=[[x0, y, z0], [x0 + 79, y + 1.6, z0 + 46]]); M["cover"] = trimesh.creation.box(bounds=[[x0 - 1.5, y + 1.6, z0 - 3.5], [x0 + 80.5, y + 8.2, z0 + 47.5]])
    vol = lambda a, b: 0. if ((a.bounds[0] >= b.bounds[1] - 1e-3).any() or (b.bounds[0] >= a.bounds[1] - 1e-3).any()) else float(trimesh.boolean.intersection([a, b], engine="manifold").volume)
    for a, b in itertools.combinations(M, 2):
        if {a, b} <= {"board", "cover", "plate"}: continue
        v = vol(M[a], M[b])
        if v > .5: r["collisions"][f"{a}/{b}"] = round(v, 1)
    sweep = trimesh.creation.box(bounds=[[x0 - 1.5, y - 5, z0 - 3.5], [x0 + 80.5, y + 8.2, 260]]); r["card_path_blocked_mm3"] = round(sum(vol(sweep, M[n]) for n in ("tube_tall", "tile_2")), 1)
    # does each tube slide down over the tile below it? the tube 1..10 mm above its seat against that tile
    r["slide_blocked_mm3"] = round(max(vol(M[n].copy().apply_translation([0, 0, k]), M[f"tile_{i}"]) for i, n in enumerate(("tube_short", "tube_tall", "cap")) for k in (1, 3, 6, 10)), 1)
    ledge = M["base"].section([0, 0, 1], [0, 0, P["ledges"][0] - .5]).to_2D()[0]; r["ledge_g"] = None; kg = dict(tile=1.08, board=2.2, cover=0, **{k: 1.27 for k in ("base", "tube", "cap", "plate")}); w = {n: m.volume * next(v for k, v in kg.items() if n.startswith(k)) / 1000 for n, m in M.items()}
    com = sum(M[n].center_mass * w[n] for n in M) / sum(w.values()); q = np.array(P["profiles"] and M["base"].vertices[M["base"].vertices[:, 2] < .1][:, :2]); hull = trimesh.path.polygons.Polygon(q).convex_hull if False else __import__("shapely").MultiPoint(q).convex_hull.buffer(-8); r["tips_at_deg"] = round(float(np.degrees(np.arctan2(hull.exterior.distance(__import__("shapely").Point(com[:2])), com[2] + 5))), 1)
    r.update(size=[round(float(v)) for v in np.ptp(np.vstack([m.bounds for m in M.values()]), axis=0)], holder_g=round(sum(v for n, v in w.items() if n.startswith(("base", "tube", "cap", "plate")))), total_g=round(sum(w.values())))
    ex = [(-33.5, 10, z) for z in P["z"]]; r["cable_mm"] = [round(1.1 * float(np.linalg.norm(np.array(e) - (x0 + j, y + 3, z0 - 1), axis=0)) + 6) for e, j in zip(ex, P["JX"])]; del r["ledge_g"]; return os.path.basename(d), r
if __name__ == "__main__":
    with Pool(6) as p: out = dict(p.map(one, sorted(glob.glob(H + "tower_[01][0-9]")), 1))
    for k, v in out.items(): print(k, json.dumps(v))
    json.dump(out, open(H + "tower_checks.json", "w"), indent=1)
