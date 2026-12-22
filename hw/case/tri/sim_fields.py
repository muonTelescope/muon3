"""Simulation fields -> pictures and curves for case/tri/render_sims.py.   python3 case/tri/sim_fields.py OUTDIR [air CFD_CASE] [heat] [radio RF_DIR]
air: streamlines of the OpenFOAM result (sim/tri_airflow.py) -> air.json. heat: thermal2d.npz (sim/tri_thermal2d.py) -> heat_*.png.
radio: Ef.h5 of `DUMP=1 sim/tri_rf.py` -> radio.png + radio.npy (dB below the strongest point). Needs numpy, matplotlib, h5py."""
import json, os, sys
import numpy as np, matplotlib
HERE = os.path.dirname(os.path.abspath(__file__)); SIM = HERE + "/../../out/tri/sim"; O = os.path.abspath(sys.argv[1]); os.makedirs(O, exist_ok=True); A = sys.argv[2:]
def img(a, lo, hi, cmap, f):
    from matplotlib import image; image.imsave(f, matplotlib.colormaps[cmap](np.clip((a - lo) / (hi - lo), 0, 1)))
if "heat" in A:
    d = np.load(SIM + "/thermal2d.npz"); [img(d[k], 30, 70, "inferno", f"{O}/heat_{k}.png") for k in d.files]; print({k: (round(float(d[k].min()), 1), round(float(d[k].max()), 1)) for k in d.files})
if "air" in A:
    C = A[A.index("air") + 1]; t = sorted((v for v in os.listdir(C) if v.replace(".", "").isdigit() and v != "0"), key=float)[-1]
    def rd(f): s = open(f"{C}/{t}/{f}").read().split("internalField")[1]; n = int(s.split("(")[0].split()[-1]); return s[s.index("(") + 1:].split("\n")[1:n + 1]
    m = np.load(C + "/air.npz"); X, box = m["xyz"], m["box"]; o = X.min(0); ix = np.round(X - o).astype(int); n = ix.max(0) + 1
    U = np.full((*n, 3), np.nan); T = np.full(n, np.nan); k = tuple(ix.T); U[k] = [[float(q) for q in v.strip("()").split()] for v in rd("U")]; T[k] = [float(v) - 293.15 for v in rd("T")]
    def at(F, p): i = np.round(p - o).astype(int); return F[tuple(i)] if np.all(i >= 0) and np.all(i < n) else np.nan
    def walk(p, s):
        r = []
        for _ in range(700):
            u = at(U, p)
            if np.any(np.isnan(u)): break
            r.append((*p, float(at(T, p)))); v = np.linalg.norm(u)
            if v < 2e-4: break
            h = at(U, p + s * .25 * u / v); u = h if not np.any(np.isnan(h)) else u; p = p + s * .5 * u / (np.linalg.norm(u) + 1e-12)
        return r
    rng = np.random.default_rng(3); L = []; lo, hi = box[:3] + 1, box[3:] - 1
    for _ in range(420):
        p = lo + rng.random(3) * (hi - lo); r = walk(p, -1)[::-1] + walk(p, 1)[1:]
        if len(r) > 60: L.append([[round(float(c), 2) for c in q] for q in r[::3]])
    tm = [q[3] for l in L for q in l]; hi = float(np.ceil(np.percentile(tm, 95) / 5) * 5); json.dump(dict(time=t, hi=hi, colors=[list(map(float, matplotlib.colormaps['inferno'](.25 + .7 * i / 9)[:3])) for i in range(10)], lines=L), open(O + "/air.json", "w")); print("iteration", t, "lines", len(L), "rise p5/50/95/max", np.round(np.percentile(tm, (5, 50, 95, 100)), 1))
if "radio" in A:
    import h5py
    f = h5py.File(A[A.index("radio") + 1] + "/Ef.h5"); a = np.sqrt((np.abs(f["FieldData/FD/f0"][()][:, :, :, 0]) ** 2).sum(0))   # |E|, x by y
    x, y = (f["Mesh"][k][()] for k in ("x", "y")); s = 1.0 if np.ptp(x) > 5 else 1000.; x, y = x * s, y * s
    X, Y = np.arange(-20, 104.1, .5), np.arange(-26, 74.1, .5); b = np.array([np.interp(X, x, c) for c in a.T]); b = np.array([np.interp(Y, y, c) for c in b.T]).T; d = 20 * np.log10(b / b.max() + 1e-9)   # rows y, columns x
    np.save(O + "/radio.npy", d); img(d, -60, 0, "viridis", O + "/radio.png"); json.dump(dict(x0=-20, x1=104, y0=-26, y1=74, nx=len(X), ny=len(Y), z=np.round(np.clip(d, -60, 0)[::2, ::2], 1).tolist()), open(O + "/radio.json", "w")); print("radio dB percentiles", np.round(np.percentile(d, (5, 50, 95)), 1))
