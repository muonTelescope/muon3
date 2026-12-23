"""At what quantity does a chip with its own light sensor beat a bought sensor? Electronics on one tile only; US dollars; (low, high) ranges, uniform.   python sim/volume_cost.py
-> out/tri/sim/volume.json, docs/tri/volume_cost.png. Sources: 3 x 3 mm sensor about 20 RMB (CEPC cost review); 180 nm masks 60-500 k$, 200 mm wafers 0.8-6 k$ (published guides). The rest is assumed."""
import json, os, numpy as np
from sensor_chip import muon, dark, PE0, PDE0, DCR
N = 40000; r = np.random.default_rng(5); U = lambda a, b: r.uniform(a, b, N); Q = lambda x: [round(float(v), 2) for v in np.percentile(x, (10, 50, 90))]
buy = dict(sensor=U(2, 6), amplifier_and_threshold=U(.6, 1.2), bias_share=U(.1, .3), fitting=U(.2, .4)); buy1 = U(10e3, 40e3)
chip = dict(die=U(2000, 5000) / U(3800, 4800), clear_package=U(.5, 1.5), test=U(.15, .4), fitting=U(.2, .4)); chip1 = U(100e3, 400e3) + U(30e3, 80e3) + U(20e3, 60e3); design = U(300e3, 1200e3)
b, c = sum(buy.values()), sum(chip.values()); D = b - c; ok = D > .2
tile = dict(plastic=.0225 * .007 * 1050 * U(8, 20), fiber=.55 * U(1.1, 3.5), wrap=U(.3, 1), cover=U(.3, .8), assembly=U(1.5, 5)); tool = U(40e3, 150e3)
out = dict(each=dict(bought=Q(b), chip=Q(c), tile=Q(sum(tile.values())), tile_parts={k: Q(v) for k, v in tile.items()}), one_off=dict(chip=Q(chip1), design=Q(design), mould=Q(tool)),
           break_even=dict(without_design=Q((chip1 - buy1)[ok] / D[ok]), with_design=Q((chip1 + design - buy1)[ok] / D[ok]), never=float((~ok).mean())),
           at={str(n): dict(bought=Q(b + buy1 / n), chip=Q(c + chip1 / n), chip_with_design=Q(c + (chip1 + design) / n), chance_chip_cheaper=round(float((c + (chip1 + design) / n < b + buy1 / n).mean()), 2), chance_if_design_free=round(float((c + chip1 / n < b + buy1 / n).mean()), 2)) for n in (30000, 100000, 300000, 1000000)})
out["light"] = {}
for t, y in (("as good as today's tile", 1.), ("moulded, 20 % less light", .8), ("moulded, 30 % less light", .7)):
    out["light"][t] = {k: dict(pe=round(PE0 * y * e / PDE0, 1), eff={n: round(muon((PE0 * y * e / PDE0 * o, d, x, 3))[n], 4) for n in (6, 8, 10)}) for k, e, o, d, x in (("chip", .12, .9, DCR / 3, .03), ("bought sensor", .35, 1, 3e6, .1))}
print(json.dumps(out, indent=0)); H = os.path.dirname(os.path.abspath(__file__)); json.dump(out, open(H + "/../out/tri/sim/volume.json", "w"), indent=1)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; INK, SEC = "#16181D", "#5B616E"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SEC, "xtick.color": SEC, "ytick.color": SEC, "axes.edgecolor": "#bbbbbb", "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#ececec", "axes.axisbelow": True})
n = np.geomspace(3e4, 1e6, 40); f, a = plt.subplots(figsize=(9, 5.2))
for F, col, l, ly in ((lambda m: b + buy1 / m, "#C2570C", "bought sensor and parts", 6.75), (lambda m: c + (chip1 + design) / m, "#2F80ED", "sensor chip, design paid for", None), (lambda m: c + chip1 / m, "#1E9E5A", "sensor chip, design work free", 1.15)):
    p = np.array([np.percentile(F(m), (10, 50, 90)) for m in n]); a.fill_between(n, p[:, 0], p[:, 2], color=col, alpha=.10, lw=0); a.plot(n, p[:, 1], color=col, lw=2); a.text(*((9.8e5, ly) if ly else (8.4e4, 22)), l, color=INK, ha="right" if ly else "left", va="center"); a.plot(*((4.35e5, ly) if 0 else ([], [])))
a.set_xscale("log"); a.set_xticks([3e4, 1e5, 3e5, 1e6], ["30,000", "100,000", "300,000", "1 million"]); a.minorticks_off(); a.set_ylim(0, 30); a.set_xlim(3e4, 1e6); a.axvline(1e5, color=SEC, lw=1, ls=":"); a.axvline(3e5, color=SEC, lw=1, ls=":"); a.set_xlabel("tiles made"); a.set_ylabel("electronics on each tile, US dollars")
a.text(0, 1.10, "A sensor chip pays off only in very large numbers", transform=a.transAxes, fontsize=12.5, weight="bold"); a.text(0, 1.04, "Lines: middle estimate. Bands: 8 in 10 of the assumed price combinations", transform=a.transAxes, fontsize=9.5, color=SEC); f.tight_layout(); f.savefig(H + "/../docs/tri/volume_cost.png", dpi=130)
