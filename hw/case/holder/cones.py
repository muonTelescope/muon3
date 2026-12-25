"""Three equal tiles, two unequal gaps: the three viewing cones, and how accurately a holder must keep them.   python cones.py -> ../../out/tri/sim/cones.json
Straight muons, cos^2 law, 1 a minute per cm2 on a level surface, every tile fully efficient. All three tiles have the same outline, so a line through the outer two always crosses the middle one."""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); M = H + "/../../../sim/geant4/gdml/mesh/InnerHCalTile%02d_EJ200_mesh.json"
def hull(t): h = np.array(json.load(open(M % t))["params"]["hull_xy"]); return h - h[3]                      # origin: rear left corner, y negative towards the front
def inside(h, x, y):
    s = np.ones(len(x), bool)
    for a, b in zip(h, np.roll(h, -1, 0)): s &= (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) >= 0
    return s
area = lambda h: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(h, np.roll(h, -1, 0)))) / 2
def rays(h, n, seed=1):
    r = np.random.default_rng(seed); lo, hi = h.min(0), h.max(0); x, y = r.uniform(lo[0], hi[0], 2 * n), r.uniform(lo[1], hi[1], 2 * n); k = inside(h, x, y); x, y = x[k][:n], y[k][:n]; n = len(x)
    c = r.random(n) ** .25; t = np.sqrt(1 - c * c) / c; f = r.uniform(0, 2 * np.pi, n); return x, y, t * np.cos(f), t * np.sin(f), np.degrees(np.arccos(c))
def pair(h, R, g, dx=0, dy=0, tilt=0):                      # share of the muons in one tile that also cross a second one, g below it, shifted by dx, dy, tilted about x
    x, y, u, v, th = R; k = np.tan(np.radians(tilt)); z = (g + k * (y - h[:, 1].mean())) / (1 - k * v); return inside(h, x + u * z - dx, y + v * z - dy)
def cone(h, R, g):
    q = pair(h, R, g); th = R[4][q]; return dict(rate=round(float(area(h) / 100 * q.mean()), 1), mean=round(float(th.mean()), 1), p68=round(float(np.percentile(th, 68)), 1), p95=round(float(np.percentile(th, 95)), 1))
GAPS = (47.5, 97.5, 145)
def shape(t): h = hull(t); R = rays(h, 1000000); return t, {g: cone(h, R, g) for g in (47.5, 50, 75, 97.5, 100, 145, 150, 200, 300)}
def tol(a):
    t, g = a; h = hull(t); R = rays(h, 3000000, 7); b = pair(h, R, g).mean(); d = lambda g=g, **k: round(float(100 * (pair(h, R, g, **k).mean() / b - 1)), 2)
    return f"{t}_{g}", dict(gap_1mm=d(g=g + 1), side_1mm=d(dx=1), side_3mm=d(dx=3), side_5mm=d(dx=5), tilt_1deg=d(tilt=1), tilt_2deg=d(tilt=2))
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(6) as p: A = p.map_async(shape, range(1, 13), 1); B = p.map_async(tol, [(t, g) for t in (1, 12) for g in GAPS], 1); out = dict(tiles=dict(A.get()), tol=dict(B.get()))
    for t, q in out["tiles"].items(): print("tile", t, round(area(hull(t)) / 100), "cm2 ", *[f"{g}: {q[g]['rate']:.0f}/min {q[g]['mean']}°" for g in GAPS])
    print("change of the pair rate, %"); [print(" ", k, v) for k, v in out["tol"].items()]
    json.dump(out, open(H + "/../../out/tri/sim/cones.json", "w"), indent=1)
