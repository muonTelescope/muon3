"""Fit and insulation checks of the cover.   python3 check.py STL_DIR board.json heights.npz   (needs numpy, scipy, trimesh, manifold3d)"""
import json, sys, numpy as np, trimesh
from scipy.spatial import cKDTree
D, B, Z = sys.argv[1], json.load(open(sys.argv[2])), np.load(sys.argv[3]); P = json.load(open(D + "/params.json")); N = ("cover",)
m = {n: trimesh.load(f"{D}/{n}.stl") for n in N}; bad = 0
def ok(c, t): global bad; bad += not c; print("  ok  " if c else "  FAIL", t)
for n in N: ok(m[n].is_watertight and len(m[n].split()) == 1, f"{n}: one closed solid, {m[n].volume/1000:.2f} cm3, {np.ptp(m[n].bounds,0).round(2).tolist()} mm")
G, PAD = .25, 6; T = Z["T"]; iy, ix = np.nonzero(T > .02); X, Y, H = (ix + .5) * G - PAD, (iy + .5) * G - PAD, T[iy, ix]
def ray(mesh, o, d):
    L, r, _ = mesh.ray.intersects_location(o, np.tile(d, (len(o), 1)), multiple_hits=False); g = np.full(len(o), np.inf); g[r] = np.linalg.norm(L - o[r], axis=1); return g
q = np.c_[X, -Y, np.full(len(X), .001)]; q2 = q + [1.7e-4, 2.3e-4, 0]; ug = ray(m["cover"], q2, [0, 0, 1.]) + .001 - H; k = ug.argmin(); ok(ug.min() > .15, f"parts to cover roof: at least {ug.min():.2f} mm, at board x {X[k]:.1f}, y {Y[k]:.1f}")
s = cKDTree(trimesh.sample.sample_surface(m["cover"], 400000, seed=1)[0]); pts = np.concatenate([np.c_[X, -Y, H * f] for f in (.3, .6, .95)]); d, _ = s.query(pts); k = d.argmin(); ok(d.min() > .15, f"parts to cover, any direction: at least {d.min():.2f} mm, at board x {pts[k,0]:.1f}, y {-pts[k,1]:.1f}")
c = np.array([[x + a, -3 + b, 0.001] for x in B["jack_x"] for a in (-1.2, .1, 1.2) for b in (-1.2, .1, 1.2)]); u = ray(m["cover"], c, [0, 0, 1.]); ok(2.5 <= u.min() and u.max() < 2.75, f"cover sits {u.min():.2f}-{u.max():.2f} mm above the board over the U.FL plugs (mated plug 2.4 mm, 2.5 at most)")
HV = {"HV_RAW", "HVJ0", "HVJ1", "HVJ2", "HV", "HV_LIM_MID", "HV_MON_MID", "HV_FB_MID", "HV_SW"}; hp = []
for t in B["tracks"]:
    if t["net"] in HV: a, b = np.array(t["a"]), np.array(t["b"]); z = {0: 0, 3: -1.6}.get(t["layer"], -.8); hp += [[*(a + (b - a) * f), z] for f in np.linspace(0, 1, 8)]
hp += [[*v, 0 if p["layer"] == "top" else -1.6] for p in B["pads"] if p["net"] in HV for v in p["poly"]]; hp = np.array(hp); refs = {p["ref"] for p in B["pads"] if p["net"] in HV and not p["ref"].startswith("TP")}
R = {p["ref"]: p for p in B["parts"]}; h = np.zeros(len(X), bool)
for r in refs: p = R[r]; h |= (X > p["x0"]) & (X < p["x1"]) & (Y > p["y0"]) & (Y < p["y1"])
plug = np.array([[x + 1.9 * np.cos(a), 3 + 1.9 * np.sin(a), z] for x in B["jack_x"] for a in np.linspace(0, 6.28, 24) for z in (.5, 1.5, 2.5)]); allhv = np.concatenate([hp * [1, -1, 1], np.c_[X[h], -Y[h], H[h]], plug * [1, -1, 1]])
def solid(n, o, d): L, r, _ = m[n].ray.intersects_location(o, np.tile(d, (len(o), 1)), multiple_hits=True); g = {}; [g.setdefault(a, []).append(b) for a, b in zip(r, np.linalg.norm(L - o[r], axis=1))]; return np.array([sum(b - a for a, b in zip(*[iter(sorted(g.get(i, [])))] * 2)) for i in range(len(o))])
o = allhv[:, :3] + [3.1e-4, 1.7e-4, .002]; t = solid("cover", np.c_[o[:, :2], np.full(len(o), .001)], [0, 0, 1.]); ok(t.min() > .9, f"PETG above the high voltage: at least {t.min():.2f} mm")
back = [(p["ref"], p["net"]) for p in B["pads"] if p["net"] in HV and p["layer"] == "bottom"]; print("  note  bare high-voltage pads on the back, to tape over:", back)
b = P["BT"]; E, I = 2000., b["w"] * b["t"] ** 3 / 12; k = 3 * E * I / b["L"] ** 3; f = b["air"] + .25; e = 1.5 * b["t"] * f / b["L"] ** 2      # PETG 2 GPa; free travel plus 0.25 mm of switch travel (assumed)
ok(e < .01, f"BOOT tongue: {k:.2f} N/mm, {k*f:.2f} N on top of the switch's own force, {100*e:.2f} % strain at {f:.2f} mm")
x, y = P["SW"]; v = trimesh.boolean.intersection([m["cover"], trimesh.creation.box((b["L"] + 5, b["w"] + 2 * b["gap"] + .02, 2), trimesh.transformations.translation_matrix((x + 3 + b["gap"] - (b["L"] + 5) / 2, y, P["ZL"])))], engine="manifold"); ok(len(v.split()) >= 1, "tongue slit cut"); u = ray(m["cover"], np.array([[x + .01, y + .02, b["top"]]]), [0, 0, 1.])[0]; ok(abs(u - b["air"]) < .03, f"plunger stands {u:.2f} mm above the switch")
n = np.array([[a + 3.18 * np.cos(t), c + 3.18 * np.sin(t), -1.6] for a, c in P["SCREW"] for t in np.linspace(0, 6.28, 60)]); lo = hp[hp[:, 2] < -1.5] * [1, -1, 1]; d = cKDTree(lo).query(n)[0].min(); ok(d > .8, f"nuts under the board to high-voltage copper: at least {d:.2f} mm")
print("checks failed:", bad); sys.exit(bad > 0)
