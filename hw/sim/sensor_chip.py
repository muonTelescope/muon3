"""Would a chip with its own light sensor (SPAD cells, each with a digital output) see the muons? And what does a cut-down readout chip need?
Light: the tile gives 36 photoelectrons with the present sensor (25 % detection efficiency), scaled by the chip's efficiency. The fibre's two ends need 2.4 x 1.2 mm of cells.
X-FAB XH018 cells, from its 2021 announcement: 13 dark counts/s/um2 and 33 % fill at 2 V over breakdown. Assumed: 25 to 35 % detection in the cell at 500 nm, 3 % crosstalk, 0.9 % afterpulses.
A hit is N counts within 50 ns.   python sim/sensor_chip.py -> out/tri/sim/sensor_chip.json, docs/tri/sensor_chip.png"""
import json, os, numpy as np
from concurrent.futures import ProcessPoolExecutor
W, AREA, PE0, PDE0 = 50e-9, 2.4 * 1.2, 36, .25; DCR = 13 * AREA * 1e6 * .33
CASES = {"present sensor": (PE0, 1e6, .10), "chip, 8 % efficiency": (PE0 * .08 / PDE0, DCR, .03), "chip, 12 % efficiency": (PE0 * .12 / PDE0, DCR, .03), "chip, 17 % efficiency": (PE0 * .17 / PDE0, DCR, .03),
         "chip 12 %, worst cells off": (PE0 * .12 / PDE0 * .9, DCR / 3, .03),
         "chip 12 %, 10 C warmer": (PE0 * .12 / PDE0, DCR * 2, .03), "chip 12 %, worst cells off, 10 C warmer": (PE0 * .12 / PDE0 * .9, DCR * 2 / 3, .03)}      # assumed: dark counts double every 10 C
def dark(a):                                                  # accidental hits per second, each threshold
    rate, xt, seed, live = a; r = np.random.default_rng(seed); t = r.uniform(0, live, r.poisson(rate * live)); p = t[r.random(len(t)) < .009]; t = np.sort(np.concatenate([t, t[r.random(len(t)) < xt], p + r.exponential(30e-9, len(p))]))
    out = {}
    for n in range(3, 15): c = t[n - 1:] - t[:len(t) - n + 1] < W; out[n] = int(np.count_nonzero(c[1:] & ~c[:-1]))
    return rate, xt, live, out
def muon(a):
    m, rate, xt, seed = a; r = np.random.default_rng(seed); n = 400000; f = np.clip(1 + .10 * (-np.log(r.gamma(.5, 2, n))) * .9, .5, 6) * np.clip(r.normal(1, .12, n), .5, 1.5)    # energy-loss tail, then 12 % for position and coupling
    k = r.poisson(m * f * .98); k = k + r.binomial(k, xt) + r.poisson(rate * W * (1 + xt), n); return {N: float((k >= N).mean()) for N in range(3, 15)}
def lean(ch, kB, k):
    c = dict(input_amplifier=.06, baseline=.03, two_thresholds=.05, dark_current=.02, peak_hold=.01); s = dict(references=.15, clock=.05, test_pulse=.03, adc=.10, logic=.25, memory=2 * kB * .2094); u, v = k * sum(c.values()), 1.2 * sum(s.values())
    return dict(channel_mm2=round(u, 2), shared_mm2=round(v, 2), total_mm2=round(v + ch * u, 2), quarter_1p73=int((1.73 - v) / u), half_5p02=int((5.02 - v) / u))
if __name__ == "__main__":
    J = [(d, x, 100 * i + j, 1.0 if d < 5e6 else .5) for i, (d, x) in enumerate(sorted({(c[1], c[2]) for c in CASES.values()})) for j in range(6)]
    with ProcessPoolExecutor(6) as X: D = list(X.map(dark, J)); M = dict(zip(CASES, X.map(muon, [(*c, 9 + i) for i, c in enumerate(CASES.values())])))
    out = {}
    for name, (m, rate, xt) in CASES.items():
        q = [d for d in D if d[0] == rate and d[1] == xt]; T = sum(d[2] for d in q); R = {n: sum(d[3][n] for d in q) / T for n in range(3, 15)}
        out[name] = dict(mean_pe=round(m, 1), dark_MHz=round(rate / 1e6, 1), live_s=T, rows=[dict(N=n, eff=round(M[name][n], 4), dark_Hz=round(R[n], 2), false_pairs_per_min=round(60 * 2 * R[n] ** 2 * 100e-9, 3)) for n in R]); print(name, {k: v for k, v in out[name].items() if k != "rows"}); print("   ", [(x["N"], x["eff"], x["dark_Hz"], x["false_pairs_per_min"]) for x in out[name]["rows"]])
    L = {k: lean(8, .5, f) for k, f in (("likely", 1.5), ("careful", 2.2))}; print(L); H = os.path.dirname(os.path.abspath(__file__)); json.dump(dict(cases=out, lean=L), open(H + "/../out/tri/sim/sensor_chip.json", "w"), indent=1)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; INK, SEC = "#16181D", "#5B616E"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SEC, "xtick.color": SEC, "ytick.color": SEC, "axes.edgecolor": "#bbbbbb", "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#ececec", "axes.axisbelow": True})
    f, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.9)); T = lambda x, t, s: (x.text(0, 1.12, t, transform=x.transAxes, fontsize=12.5, weight="bold"), x.text(0, 1.05, s, transform=x.transAxes, fontsize=9.5, color=SEC))
    for e, c, y in (("17", "#1C5CAB", 100.6), ("12", "#2F80ED", 90.2), ("8", "#7FB2F5", 60)):
        q = out[f"chip, {e} % efficiency"]["rows"]; a.plot([r["N"] for r in q], [100 * r["eff"] for r in q], "-o", color=c, lw=2, ms=6, mec="white"); a.text(14.25, 100 * q[-1]["eff"], f"{e} % of light\ndetected", color=INK, va="center", fontsize=9)
    a.axvline(8, color=SEC, lw=1, ls=":"); a.text(7.85, 48, "chosen threshold", color=SEC, ha="right"); a.set_ylim(40, 102); a.set_xlim(2.7, 16.4); a.set_xticks(range(3, 15)); a.set_xlabel("photons needed for a hit"); a.set_ylabel("muons seen by one tile, %"); T(a, "The chip would see most muons", "Depends on how much of the light its cells detect")
    for n, c, l in (("chip, 12 % efficiency", "#C2570C", "all cells on"), ("chip 12 %, worst cells off", "#1E9E5A", "worst cells off")):
        q = [r for r in out[n]["rows"] if r["false_pairs_per_min"] > 0 and 5 <= r["N"] <= 10]; b.semilogy([r["N"] for r in q], [r["false_pairs_per_min"] for r in q], "-o", color=c, lw=2, ms=6, mec="white"); k = 2 if "all" in l else 1; b.text(q[k]["N"] + (-.15 if k == 2 else .15), q[k]["false_pairs_per_min"] * (.35 if k == 2 else 1.8), l, color=INK, ha="right" if k == 2 else "left")
    b.axhline(110, color=SEC, lw=1, ls="--"); b.text(10, 150, "real muon pairs, about 110", color=SEC, ha="right"); b.axvline(8, color=SEC, lw=1, ls=":"); b.set_xticks(range(5, 11)); b.set_ylim(5e-4, 2e5); b.set_xlabel("photons needed for a hit"); b.set_ylabel("false pairs a minute"); T(b, "False pairs stay rare at 8 photons", "Two tiles, 100 ns window, room temperature")
    f.tight_layout(w_pad=3); f.savefig(H + "/../docs/tri/sensor_chip.png", dpi=130)
