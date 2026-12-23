"""The 10 x 10 x 1 cm divot tile and variations: light, counting rate, noise in orbit, cost.   python ideas.py -> ../../hw/out/tri/sim/tile_ideas.json, ../../hw/docs/tri/tile_ideas.png
Scale 0.39 comes from check.py. Real tiles may give as little as a third (the 15 cm check), so both are listed."""
import json, os, numpy as np
from math import lgamma
from check import run, E, H
K, NP = .39, 300000; ESR, WHITE = .985, .87
def cfg(n, L=100, T=10, s=3, wrap=0, R=ESR, att=3800, rough=0, ns=1, glued=0, pde=.38, shape=1, open_=False, N=NP):
    pk, h, r, d = {1.3: (2.4, .65, 3, 1.2), 1.7: (3.4, .7, 3, 1.2), 3: (4.2, 1.45, 4, 2), 6: (7.2, 1.45, 6, 2)}[s]; return (n, L, T, shape, r, d, s, pk, h, pde, wrap, R, .68, att, rough, ns, glued, 99 if open_ else pk / 2 + .4, N)
MO = dict(att=1000, rough=.01); W = dict(wrap=1, R=WHITE)
B = dict(s=6); C = {k: cfg(k, **v) for k, v in {"yours": B, "white": {**B, **W}, "cap": {**B, "shape": 0}, "glued": {**B, "glued": 1}, "one3": {}, "two3": dict(ns=2), "four3": dict(ns=4), "two6": {**B, "ns": 2}, "t5": {**B, "T": 5}, "t7": {**B, "T": 7},
     "moulded": {**B, **MO}, "moulded_white": {**B, **MO, **W}, "moulded_t5": {**B, "T": 5, **MO}, "moulded_glued": {**B, "glued": 1, **MO}, "moulded_two3_glued": dict(ns=2, glued=1, **MO), "moulded_t5_glued": {**B, "T": 5, "glued": 1, **MO},
     "common_air": {**B, "L": 90, **MO}, "common": {**B, "L": 90, "glued": 1, **MO}, "common_two3": dict(L=90, ns=2, glued=1, **MO), "common_four3": dict(L=90, ns=4, glued=1, **MO), "common_two6": {**B, "L": 90, "ns": 2, "glued": 1, **MO}, "common_t5_two6": {**B, "L": 90, "T": 5, "ns": 2, "glued": 1, **MO}}.items()}
def pairs(a, gap, n=3000000, seed=1):                       # muon pairs a minute through two level square tiles, cos^2 law, 1 muon/cm2/min on a flat surface
    r = np.random.default_rng(seed); u = r.random(n) ** .25; t = np.sqrt(1 - u * u) / u; f = r.uniform(0, 2 * np.pi, n); x, y = r.uniform(0, a, n) + gap * t * np.cos(f), r.uniform(0, a, n) + gap * t * np.sin(f); return a * a / 100 * float(((x > 0) & (x < a) & (y > 0) & (y < a)).mean())
def tail(mu, N): k = np.arange(N, N + 400); return float(np.exp(-mu + k * np.log(mu) - np.array([lgamma(i + 1) for i in k])).sum())
def thr2(rate, goal=100., w=20e-9): return next(N for N in range(1, 2000) if 2 * w * (tail(rate * w, N) / w) ** 2 < goal)      # each of two sensors, both needed within 20 ns
def thr(rate, goal=100., w=50e-9): N = 3; return next(N for N in range(3, 2000) if tail(rate * w, N) / w < goal)         # photoelectrons needed for under `goal` noise hits a second
if __name__ == "__main__":
    A = run(C.values()); out = dict(light={}, rate={}, orbit={}, cost={})
    for n, v in A.items(): y = (.7 if "moulded" in n or "common" in n else 1); p = K * v[0] * 1e4 * E(C[n][2]) * y; out["light"][n] = dict(pe=round(p), low=round(p / 3), spread=round(v[1], 3), lo=v[2], hi=v[3], err=v[4] / v[0])
    for a, g in ((100, 20), (100, 50), (100, 75), (90, 20), (90, 40), (147, 75), (200, 75)): out["rate"][f"{a} mm, {g} mm apart"] = round(pairs(a, g))
    for t, f in (("new", 1), ("x10", 10), ("x100", 100), ("x500", 500)): out["orbit"][t] = {f"{mm} mm": dict(one_20ns=thr(d * f, w=20e-9), each_of_two=thr2(d * f)) for mm, d in ((3, .5e6), (6, 2e6))}
    r = np.random.default_rng(3); U = lambda a, b: r.uniform(a, b, 40000); q = lambda x: [round(float(v), 2) for v in np.percentile(x, (10, 50, 90))]; m = .105
    out["cost"] = dict(moulded=q(m * U(8, 20) + U(.4, 1.2) + U(.7, 2.5) + U(.5, 1.5)), cast=q(m * U(40, 80) + U(5, 15) + U(.7, 2.5) + U(.5, 1.5)), **{k: q(m * U(8, 20) + U(.4, 1.2) + U(.7, 2.5) + U(.5, 1.5) + n * (U(*c) + U(.6, 1.2)) + U(.1, .3) + U(.5, 1.5)) for k, n, c in (("one_6mm", 1, (5, 14)), ("two_3mm", 2, (2, 6)), ("two_6mm", 2, (5, 14)))}, cooling_s={str(t): round(t * t / (np.pi ** 2 * .09) * np.log(8 / np.pi ** 2 * (220 - 40) / (85 - 40))) for t in (5, 7, 10)})
    for k in out: print(k, json.dumps(out[k]))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; INK, SEC = "#16181D", "#5B616E"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SEC, "xtick.color": SEC, "ytick.color": INK, "axes.edgecolor": "#bbbbbb", "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "x", "grid.color": "#ececec", "axes.axisbelow": True})
    G = [("Cast plastic, 10 x 10 x 1 cm", [("your tile: 6 mm sensor, air in the divot", "yours"), ("white wrap instead of mirror film", "white"), ("half as thick, 5 mm", "t5"), ("two 3 mm sensors instead", "two3"), ("divot filled with clear silicone", "glued")]),
         ("Moulded plastic, 10 x 10 x 1 cm", [("same as your tile", "moulded"), ("divot filled", "moulded_glued"), ("divot filled, two 3 mm sensors", "moulded_two3_glued")]), ("Moulded, 9 x 9 x 1 cm, fits a CubeSat", [("divot filled, one 6 mm sensor", "common"), ("divot filled, two 3 mm sensors", "common_two3"), ("divot filled, two 6 mm sensors", "common_two6")])]
    f, a = plt.subplots(figsize=(10.5, 6.4)); y = 0; tk, tl = [], []
    for g, rs in G:
        a.text(0, y - .1, g, weight="bold", va="center"); y -= 1
        for l, k in rs: p, lo = out["light"][k]["pe"], out["light"][k]["low"]; a.barh(y, p, .62, color="#A9CCF7", lw=0); a.barh(y, lo, .62, color="#2F80ED", lw=0); a.text(p + 4, y, f"{lo} to {p}", va="center"); tk.append(y); tl.append(l); y -= 1
        y -= .3
    a.set_yticks(tk, tl); a.tick_params(axis="y", length=0); a.set_xlabel("photoelectrons from a typical muon"); a.set_ylim(y + .4, .6); a.text(-.42, 1.075, "How the sensor meets the plastic matters most", transform=a.transAxes, fontsize=12.5, weight="bold"); a.text(-.42, 1.025, "Dark: cautious value, a third of the model. Light: the model as fitted to published 3 mm tiles", transform=a.transAxes, fontsize=9.5, color=SEC); f.tight_layout(); f.savefig(H + "/../../hw/docs/tri/tile_ideas.png", dpi=130)
    json.dump(out, open(H + "/../../hw/out/tri/sim/tile_ideas.json", "w"), indent=1)
