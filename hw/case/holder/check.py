"""Collisions, closed solids, sizes, cable reach and tipping for every modelled holder.   python check.py -> ../../out/tri/holder/checks.json   (needs trimesh, manifold3d, networkx)"""
import glob, itertools, json, os
import numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)) + "/../../out/tri/holder/"; out = {}; RHO = dict(tile=1.08, foam=.033, backplate=1.27, base=.68, post=.95, jaw=2.7, rubber=1.2, sheet=2.7, latch=2.7)     # g/cm3; post: 2040 profile, hollow
for d in sorted(glob.glob(H + "*_[01][0-9]")):
    P = json.load(open(d + "/params.json")); M = {n: trimesh.load(f"{d}/{n}.stl") for n in P["parts"]}; bad = [n for n, m in M.items() if not m.is_volume]
    b = trimesh.creation.box(bounds=[[P["JE"] - 46, P["by"], P["zc"] - 30.94], [P["JE"], P["by"] + 1.6 + 5, P["zc"] + 48.06]]); M["board"] = b; hit = {}
    for a, c in itertools.combinations(M, 2):
        A, C = M[a], M[c]
        if (A.bounds[0] >= C.bounds[1] - 1e-3).any() or (C.bounds[0] >= A.bounds[1] - 1e-3).any(): continue
        v = trimesh.boolean.intersection([A, C], engine="manifold").volume
        if v > 1: hit[f"{a}/{c}"] = round(float(v), 1)
    kg = {n: m.volume / 1000 * next(r for k, r in RHO.items() if n.startswith(k)) / 1000 for n, m in M.items() if n != "board"}; tot = sum(kg.values()); com = sum(m.center_mass * kg[n] for n, m in M.items() if n != "board") / tot
    foot = [n for n in M if n in ("foam_0", "base", "sheet")][0]; F = M[foot]; v = F.vertices[F.vertices[:, 2] < F.bounds[0][2] + .1][:, :2]; q = trimesh.convex.convex_hull(np.vstack([np.c_[v, 0 * v[:, 0]], np.c_[v, 0 * v[:, 0] + 1]])); n = q.facets_normal; o = q.facets_origin; s = abs(n[:, 2]) < .1; dist = -((com[:2] - o[s][:, :2]) * n[s][:, :2]).sum(1); tip = np.degrees(np.arctan2(dist.min(), com[2] - F.bounds[0][2]))
    cab = []                                                  # exit of the tile cable -> 10 mm straight out -> beside the jack edge -> 3 mm onto the board, +6 % for the curves; the shortest cable that would do
    for z, jx in zip(P["z"], P["JX"]): p = np.array([(-14, 6, z), (-14, 12, z), (P["JE"] + 5, P["by"] + 3, P["zc"] - 30.94 + jx), (P["JE"] - 3, P["by"] + 3, P["zc"] - 30.94 + jx)], float); cab.append(round(1.06 * float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum()), 1))
    r = dict(open=bad, collisions=hit, size=[round(float(x)) for x in np.ptp(np.vstack([m.bounds for m in M.values()]), axis=0)], holder_g=round(1000 * (tot - sum(v for k, v in kg.items() if k.startswith("tile")))), total_g=round(1000 * tot), tips_at_deg=round(float(tip), 1), cable_mm=cab); out[os.path.basename(d)] = r; print(os.path.basename(d), r)
json.dump(out, open(H + "checks.json", "w"), indent=1)
