"""Ten million telescopes with four panels: best panel size and cost of the whole system.   Needs tile_scan.json from sim/tile_light/scan.py
python sim/mass_cost.py -> out/tri/sim/mass_cost.json, docs/tri/mass_cost.png.   Most prices are assumed ranges, U(low, high), in US dollars."""
import json, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + "/../out/tri/sim/tile_scan.json")); N, P, M = 10_000_000, 4, 20000
def fresh(): r = np.random.default_rng(5); return lambda a, b: r.uniform(a, b, M)
cool = lambda t: t * t / (np.pi ** 2 * .09) * np.log(8 / np.pi ** 2 * 180 / 45)
def rate(a, gap, n=400000):                               # muons a minute through the first and last panel
    r = np.random.default_rng(1); u = r.random(n) ** .25; t = np.sqrt(1 - u * u) / u; f = r.uniform(0, 2 * np.pi, n); x, y = r.uniform(0, a, n) + gap * t * np.cos(f), r.uniform(0, a, n) + gap * t * np.sin(f); return a * a / 100 * float(((x > 0) & (x < a) & (y > 0) & (y < a)).mean())
def eff(pe, spread, thr, n=200000):                       # share of muons above thr photoelectrons, with energy-loss tail, position spread and photon statistics
    r = np.random.default_rng(2); z = r.standard_normal(n); q = np.clip(1 + .1 * (-np.log(z * z + 1e-12) - 0), .75, 6) * np.clip(r.normal(1, spread, n), .3, 3); return float((r.poisson(pe * q) >= thr).mean())
def station(L, T, s, chip=False):
    U = fresh(); m = L * L * T * 1.05e-6; film = 1.1 * (2 * L * L + 4 * L * T) * 1e-6; k = (L / 100) ** 2; I = {}
    I["Scintillator plastic"] = P * m * U(2.5, 5); I["Moulding"] = P * ((cool(T) + 12) * U(25, 50) / 3600 / (16 / max(k, .5)) + U(.04, .1)); I["Mirror film and light seal"] = P * (film * U(8, 20) + U(.05, .15)); I["Panel assembly"] = P * (U(.08, .2) + U(.02, .06))
    si, pk = U(.06, .16), U(.1, .4); I["Light sensors"] = P * (s * s * si + pk) if not chip else P * (s * s * U(700, 1400) / (28000 * U(.75, .92)) + U(.12, .3) + U(5e6, 15e6) / (N * P))
    I["Panel boards and cable"] = P * U(.1, .25); I["Readout chip"] = U(.25, .5) + U(3e6, 10e6) / N if not chip else U(.05, .15)
    I["Controller with radio"] = U(.6, 1.1); I["Pressure and temperature"] = U(.3, .7); I["Main board and small parts"] = U(.7, 1.4) + U(.3, .7); I["Case and frame"] = U(.7, 1.6) * k ** .5 + .1; I["USB power supply and cable"] = U(.9, 1.8)
    I["Muon test and calibration"] = U(.1, .4); I["Box and packing"] = U(.35, .8) * k ** .5
    b = sum(I.values()); I["Rejects, repairs, factory margin"] = b * U(.12, .28); I["Shipping to the user"] = (U(.4, 1.2) + U(2, 5)) * (1 + .12 * P * m); return I
if __name__ == "__main__":
    med = lambda x: float(np.median(x)); q = lambda x: [round(float(v), 2) for v in np.percentile(x, (10, 50, 90))]
    print("efficiency at threshold 4:", {pe: round(eff(pe, .2, 4), 3) for pe in (4, 6, 8, 10, 12, 15, 20)}, " threshold 3:", {pe: round(eff(pe, .2, 3), 3) for pe in (4, 6, 8, 10)})
    acc = lambda dcr, xt, n, w=50e-9: dcr * xt ** (n - 1)
    for t, d in (("20 C", .8e6), ("40 C", 3.2e6)): r4 = acc(d, .12, 4); print(t, "noise hits/s at 4 pe", round(r4), "false pairs/min", round(2 * 50e-9 * r4 ** 2 * 60, 3), "false 4-fold/min", 4 * (50e-9) ** 3 * r4 ** 4 * 60)
    best = {}
    for L in (50, 75, 100, 150, 200):
        for T in (5, 7, 10):
            for s in (1, 1.3, 2, 3, 4, 6):
                d = D[f"{L}_{T}_{s}_1"]
                if d["low"] < 8 - .05: continue
                I = station(L, T, s); c = med(sum(I.values())); R = rate(L, 60)
                if L not in best or c < best[L]["cost"]: best[L] = dict(cost=round(c, 2), T=T, s=s, low=d["low"], pe=d["pe"], rate=round(R, 1), per=round(c / R, 3))
    for L, b in best.items(): print(L, b)
    L = 100; T, s = best[L]["T"], best[L]["s"]; I = station(L, T, s); tot = sum(I.values()); print("chosen", L, T, s, "total", q(tot))
    for k, v in I.items(): print(f"  {k:34s}", q(v))
    J = station(L, T, s * 1.6, True); print("sensor chip version (2.6x area for its lower sensitivity)", q(sum(J.values())), "sensors", q(J["Light sensors"]), "readout", q(J["Readout chip"]))
    sec = 2 * 8760 * 3600 * .85; m = L * L * T * 1.05e-6; print("tonnes", N * P * m / 1e3, "PPO t", N * P * m / 1e5, "film km2", N * P * 1.1 * (2 * L * L + 4 * L * T) * 1e-12, "wafers", N * P * s * s / (28000 * .85), "tiles/min", N * P / sec * 60, "moulding machines", N * P / 16 * (cool(T) + 12) / sec, "stations on 30 min muon test", N * 1800 / sec, "TB/yr", N * 160 * 525600 / 1e12, "MW at 0.7 W", N * .7 / 1e6)
    json.dump(dict(best=best, chosen=dict(L=L, T=T, s=s, total=q(tot), items={k: q(v) for k, v in I.items()})), open(H + "/../out/tri/sim/mass_cost.json", "w"), indent=1)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; INK, SEC = "#16181D", "#5B616E"
    G = {"Four panels, without sensors": ["Scintillator plastic", "Moulding", "Mirror film and light seal", "Panel assembly", "Panel boards and cable"], "Light sensors": ["Light sensors"], "Shipping to the user": ["Shipping to the user"], "Main electronics": ["Readout chip", "Controller with radio", "Pressure and temperature", "Main board and small parts"], "Rejects, repairs, factory margin": ["Rejects, repairs, factory margin"], "Case, box and muon test": ["Case and frame", "Box and packing", "Muon test and calibration"], "USB power supply and cable": ["USB power supply and cable"]}
    B = sorted(((g, *q(sum(I[k] for k in v))) for g, v in G.items()), key=lambda b: b[2]); f, a = plt.subplots(figsize=(10, 4.6)); plt.rcParams["font.family"] = "DejaVu Sans"
    for y, (g, lo, m, hi) in enumerate(B): a.barh(y, m, .6, color="#2F80ED"); a.text(m + .08, y, f"${m:.2f}", va="center", color=INK)
    a.set_yticks(range(len(B)), [b[0] for b in B]); a.tick_params(axis="y", length=0, labelcolor=INK); a.tick_params(axis="x", colors=SEC); [a.spines[k].set_visible(False) for k in ("top", "right", "left")]; a.spines["bottom"].set_color("#bbbbbb"); a.grid(axis="x", color="#ececec"); a.set_axisbelow(True); a.set_xlabel("US dollars per telescope, middle estimate from assumed prices", color=SEC)
    f.suptitle(f"Where ${med(tot):.0f} a telescope goes, at 10 million", x=.02, ha="left", weight="bold", color=INK); f.tight_layout(); f.savefig(H + "/../docs/tri/mass_cost.png", dpi=130); print([(b[0], b[2]) for b in B])
