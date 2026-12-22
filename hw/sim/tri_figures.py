"""README figures of the 3-channel station.   python3 sim/tri_figures.py plots            -> docs/tri/sim_signals.png, sim_rates.png (needs ngspice)
                                           python3 sim/tri_figures.py more | storm     -> sim_sensor.png, sim_bias.png (needs ngspice) | sim_storm.png
                                           python3 sim/tri_figures.py label RENDER_DIR DATA_DIR   -> docs/tri/sim_{muons,photons,heat,air,radio}.jpg (colour bars on the Blender renders)"""
import json, os, subprocess, sys
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); SIM = HERE + "/../out/tri/sim/"; DOC = HERE + "/../docs/tri/"; J = lambda f: json.load(open(SIM + f + ".json"))
INK, SEC, GRID = "#191919", "#666666", "#e6e6e6"; BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"; STEP = ["#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SEC, "xtick.color": SEC, "ytick.color": SEC, "axes.edgecolor": "#bbbbbb", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": .8, "axes.axisbelow": True, "axes.titlesize": 11.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "lines.linewidth": 2, "legend.frameon": False})
def wave(npe, vth=1.45):
    import tri_afe as A
    f = "wave_" + "_".join(map(str, npe)); L = A.lib() + "".join(f"X{i} h{i} t{i} CH N={n} VTH={vth}\n" for i, n in enumerate(npe))
    for o, p, q in (("c01", "h0", "h1"), ("c012", "oc01", "h2")): L += f"B{o} i{o} 0 V = 0.825*(1+tanh(8*(v({p})-1.65)))*(1+tanh(8*(v({q})-1.65)))\nR{o} i{o} o{o} 1k\nC{o} o{o} 0 6p\n"
    open(SIM + f + ".cir", "w").write("* " + f + "\n" + L + f".control\ntran 1n 1.4u 0 1n\nset wr_singlescale\nwrdata {f}.txt v(t0) v(t1) v(t2) v(h0) v(h1) v(h2) v(oc012)\n.endc\n.end\n")
    subprocess.run(["ngspice", "-b", f + ".cir"], cwd=SIM, capture_output=True, timeout=100, check=True); d = np.loadtxt(SIM + f + ".txt"); os.remove(SIM + f + ".txt"); os.remove(SIM + f + ".cir"); return d
def plots():
    a = wave((1, 10, 36))
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6), constrained_layout=True); t = a[:, 0] * 1e9 - 200
    for i, (n, c, dy) in enumerate(((1, STEP[0], 9), (10, STEP[1], -16), (36, STEP[3], -16))): y = 1e3 * a[:, i + 1]; ax[0].plot(t, y, color=c); k = np.argmin(y); ax[0].annotate(f"{n} p.e.", (t[k], y[k]), xytext=(0, dy), textcoords="offset points", ha="center", color=INK)
    ax[0].axhline(1451, color=SEC, lw=1.2, ls=(0, (4, 3))); ax[0].text(1150, 1447, "10 p.e. threshold", ha="right", va="top", color=SEC); ax[0].set(title="Amplifier output for 1, 10 and 36 photoelectrons", xlabel="time after the muon (ns)", ylabel="mV", xlim=(-100, 1150))
    p = J("pio"); x, y = [c[0] for c in p["curve"]], [100 * c[1] for c in p["curve"]]; ax[1].plot(x, y, color=BLUE); ax[1].axvline(p["window_ns"], color=SEC, lw=1.2, ls=(0, (4, 3))); ax[1].text(p["window_ns"] + 6, 60, f"effective window\n{p['window_ns']:.0f} ns", color=SEC)
    ax[1].set(title="RP2040: two hits counted as one event", xlabel="delay between the two tiles (ns)", ylabel="% of pairs", xlim=(0, 300), ylim=(-3, 106))
    d = J("bias")[:5]; x, y = [100 * q["duty"] for q in d], [q["set_v"] for q in d]; ax[2].plot(x, y, "-o", color=BLUE, ms=8); [ax[2].annotate(f"{v:.1f} V", (u, v), xytext=(8, 6), textcoords="offset points") for u, v in ((x[0], y[0]), (x[-1], y[-1]))]
    ax[2].set(title="Shared bias supply against its PWM setting", xlabel="PWM duty (%)", ylabel="V", xlim=(-5, 115), ylim=(45, 90)); fig.savefig(DOC + "sim_signals.png", dpi=130); plt.close(fig)
    S = J("stack3_results"); R = [r for r in S["rates"] if r["roof_cm"] == 0 and r["thr_pe"] == 10]; fig, ax = plt.subplots(1, 3, figsize=(15, 4.6), constrained_layout=True); T = (1, 6, 9, 12); r75 = {r["tile"]: r for r in R if r["pitch"] == 75}
    for i, (k, n, c) in enumerate((("adj", "either adjacent pair", BLUE), ("c01", "one adjacent pair", ORANGE), ("c012", "triple", AQUA))):
        v = [r75[q][k] for q in T]; ax[0].bar(np.arange(4) + (i - 1) * .27, v, .25, color=c, label=n); [ax[0].text(j + (i - 1) * .27, q + 3, f"{q:.0f}", ha="center", fontsize=9) for j, q in enumerate(v)]
    ax[0].set(title="Muons per minute, 75 mm pitch, 10 p.e.", xticks=range(4), xticklabels=[f"tile {q:02d}" for q in T], ylabel="per minute", ylim=(0, 345)); ax[0].grid(axis="x", visible=False); ax[0].legend(loc="upper left")
    P = (50, 75, 100); r1 = {r["pitch"]: r for r in R if r["tile"] == 1}
    for k, n, c in (("adj", "either adjacent pair", BLUE), ("c01", "one adjacent pair", ORANGE), ("c012", "triple", AQUA)): v = [r1[p][k] for p in P]; ax[1].plot(P, v, "-o", color=c, ms=8); ax[1].text(103, v[-1], n, va="center")
    ax[1].set(title="Spacing: tile 01, per minute", xlabel="distance between tiles (mm)", ylabel="per minute", xticks=P, xlim=(45, 142), ylim=(0, None))
    D = J("dark"); W = J("pio")["window_ns"] * 1e-9
    for (k, c) in zip(("1MHz", "2MHz", "5MHz", "20MHz"), STEP):
        q = [(int(t), 2 * n * n * W * 60) for t, n in D[k].items() if n > 0]; ax[2].semilogy(*zip(*q), "-o", color=c, ms=6); ax[2].annotate(k.replace("MHz", " MHz"), q[-1], xytext=(8, 0), textcoords="offset points", va="center")
    ax[2].axvline(10, color=SEC, lw=1.2, ls=(0, (4, 3))); ax[2].text(9.8, 3e7, "default\nthreshold", va="top", ha="right", color=SEC); ax[2].set(title="False pairs per minute from sensor dark noise", xlabel="threshold (p.e.)", ylabel="false pairs per minute", xlim=(3.5, 18), ylim=(1e-6, 1e8)); fig.savefig(DOC + "sim_rates.png", dpi=130)
def dark_wave(uA, dc):          # comparator input with a steady dark current and one 36 p.e. pulse; dc = the old direct connection
    import tri_afe as A
    f = f"dark_{uA}_{int(dc)}"; L = A.lib()
    if dc: assert L.count("Cac TIA cin 100n\n") == 1; L = L.replace("Cac TIA cin 100n\n", "Rdc TIA cin 1m\n").replace("Rac cin vr 10k\n", "")
    open(SIM + f + ".cir", "w").write(f"* {f}\n" + L + f"X1 h t CH N=36 T0=12m VTH=1.451\nId 0 x1.sig PWL(0 0 10u {uA}u)\n.control\ntran 20n 12.0012m 11.9994m 20n\nset wr_singlescale\nwrdata {f}.txt v(x1.cin) v(h)\n.endc\n.end\n")
    subprocess.run(["ngspice", "-b", f + ".cir"], cwd=SIM, capture_output=True, timeout=300, check=True); d = np.loadtxt(SIM + f + ".txt"); [os.remove(SIM + f + e) for e in (".txt", ".cir")]; return d
def limit_trace(a):             # tri_limit.run with the voltage kept: (feedback lost?, driver stuck?, limit fitted?)
    import tri_limit as M
    fb, lim, T = a; vset = 80.; raw = vset; hv = raw - .4; J = [hv] * 3; i = 0.; on = lat = False; s = raw * 75 / 2075; stop = 0.; o = []; t0 = 2e-3
    for k in range(int(T / M.DT)):
        t = k * M.DT; ph = t % 14.1e-6; ck = ph < .867 * 14.1e-6; F = t > t0
        if ph < M.DT: lat = True
        on = ck and lat and (on or (0 if F and fb == "lost" else raw) < vset)
        if i > .136: lat = on = False
        s += M.DT / (72.4e3 * 470e-12) * (raw * 75 / 2075 - s); stop = min(1., stop + M.DT / 12e-6) if s > 3.3 and lim else max(0., stop - M.DT / 12e-6)
        if stop > .5: on = False
        if F and fb == "driver stuck" and stop <= .5: on = ck and i < .52
        i = max(0., i + M.DT / M.L * ((5 - i * (M.RL + M.RON)) if on else (5 - i * M.RL - raw - .8 if i > 0 else 0)))
        raw += M.DT / M.CR * ((0 if on else i) - raw / 1.02e6 - raw / 2.075e6 - (raw - hv) / 10e3); hv += M.DT / M.CH * ((raw - hv) / 10e3 - hv / 2.075e6 - 3 * M.D - 3 * (hv - J[0]) / 47e3); J = [J[0] + M.DT / M.CJ * ((hv - J[0]) / 47e3 - M.D)] * 3
        if k % 1000 == 0: o.append((t * 1e3, raw))
    return np.array(o)
def switch_wave():
    import re, tri_switch as W
    d = W.deck("BAV21WS", 83.7, 1.75, 5, 4.6e-6); d = d.replace("meas tran vgs", "set wr_singlescale\nwrdata swv.txt uds ug i(L1)\nmeas tran vgs", 1); open(SIM + "swv.cir", "w").write(d)
    subprocess.run(["ngspice", "-b", "swv.cir"], cwd=SIM, capture_output=True, timeout=110); a = np.loadtxt(SIM + "swv.txt"); [os.remove(SIM + "swv" + e) for e in (".txt", ".cir")]; return a
def note(ax, x, y, t, c=INK, **k): ax.text(x, y, t, color=c, **{"va": "center", **k})
def more():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as X:
        dw = [X.submit(dark_wave, 3, d) for d in (True, False)]; lt = [X.submit(limit_trace, q) for q in (("lost", 0, .05), ("lost", 1, .05), ("driver stuck", 0, .012), ("driver stuck", 1, .05))]; sw = X.submit(switch_wave).result(); dw = [q.result() for q in dw]; lt = [q.result() for q in lt]
    # sensor: noise, efficiency, dark current
    W = J("pio")["window_ns"] * 1e-9; S, D = J("sipm"), J("dark"); fig, ax = plt.subplots(1, 3, figsize=(15, 4.6), constrained_layout=True)
    for k, c in zip(("1", "2", "5", "20"), STEP):
        q = [(int(t), 120 * n * n * W) for t, n in S["dark"][k + " MHz"]["rate_Hz"].items() if n > 0]; ax[0].semilogy(*zip(*q), "-o", color=c, ms=6); ax[0].annotate(k + " MHz", q[-1], xytext=(8, 0), textcoords="offset points", va="center")
    ax[0].axvline(10, color=SEC, lw=1.2, ls=(0, (4, 3))); note(ax[0], 9.8, 3e6, "default\nthreshold", SEC, ha="right"); ax[0].axhline(1, color=SEC, lw=1); note(ax[0], 14.6, 1.6, "one a minute", SEC, va="bottom", ha="right")
    ax[0].set(title="False pairs from sensor noise (SimSiPM)", xlabel="threshold (p.e.)", ylabel="false pairs per minute", xlim=(3.4, 14.8), ylim=(1e-5, 3e7))
    for r, c in ((1., STEP[1]), (20., STEP[3])): m = [q for q in S["muon"] if q["dcr_MHz"] == r]; ax[1].plot([q["mean_pe"] for q in m], [100 * q["seen"] for q in m], "-o", color=c, ms=8 if r == 1 else 5, label=f"{r:.0f} MHz dark counts")
    ax[1].legend(loc="lower right"); ax[1].axvspan(32, 38, color=AQUA, alpha=.18, lw=0); note(ax[1], 35, 80, "sPHENIX\ntiles", INK, ha="center"); ax[1].set(title="Muons seen in one tile at a 10 p.e. threshold", xlabel="mean light of that tile (p.e.)", ylabel="% of muons", xlim=(10, 40), ylim=(70, 101))
    for d, c in zip(dw, (ORANGE, BLUE)): ax[2].plot(1e9 * (d[:, 0] - 12e-3), 1e3 * d[:, 1], color=c)
    ax[2].axhline(1451, color=SEC, lw=1.2, ls=(0, (4, 3))); ax[2].set(title="3 µA of dark current and one muon", xlabel="time after the muon (ns)", ylabel="comparator input (mV)", xlim=(-500, 1100), ylim=(None, 1560))
    lo = 1e3 * dw[0][0, 1]; hi = 1e3 * dw[1][0, 1]; print("rest levels, direct and coupled (mV):", round(lo, 1), round(hi, 1), "comparator before / during:", [(round(float(d[0, 2]), 2), round(float(d[:, 2].max()), 2)) for d in dw])
    fig._muon = (lo, hi); return fig, ax, lt, sw
def more2(a):
    fig, ax, lt, sw = a; lo, hi = fig._muon
    y = ax[2].get_ylim(); note(ax[2], 1080, hi + 7, "capacitor-coupled: counts", BLUE, ha="right", va="bottom"); note(ax[2], 1080, lo + 7, "direct: comparator stuck on", "#b34a14", ha="right", va="bottom"); note(ax[2], -480, 1451, "10 p.e. threshold", SEC, va="bottom"); fig.savefig(DOC + "sim_sensor.png", dpi=130); plt.close(fig)
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6), constrained_layout=True)
    ax[0].plot(*lt[2].T, color=ORANGE); ax[0].plot(*lt[0].T, color="#f7ab84"); ax[0].plot(*lt[3].T, color=BLUE); ax[0].plot(*lt[1].T, color=STEP[0]); ax[0].axhline(100, color=SEC, lw=1.2, ls=(0, (4, 3)))
    note(ax[0], 14, 101, "part rating, 100 V", SEC, va="bottom"); ax[0].set(title="Bias supply after a fault at 2 ms", xlabel="time (ms)", ylabel="V", xlim=(0, 50), ylim=(75, 155)); print("fault ends:", [round(float(q[:, 1].max()), 1) for q in lt])
    ax[0].legend(["driver stuck, no limit", "feedback lost, no limit", "driver stuck, with limit", "feedback lost, with limit"], loc="upper right")
    t = sw[:, 0] * 1e6; k = (t > 42.5) & (t < 50.5); ax[1].plot(t[k] - 43.3, sw[k, 1], color=BLUE); ax[1].axhline(100, color=SEC, lw=1.2, ls=(0, (4, 3))); note(ax[1], 7.1, 101, "part rating, 100 V", SEC, ha="right", va="bottom"); ax[1].set(title="Boost transistor, published part models", xlabel="time in one switching cycle (µs)", ylabel="drain voltage (V)", ylim=(-5, 112), xlim=(-.8, 7.2)); print("sw peak", sw[k, 1].max())
    P = {q["case"]: q["fF"] for q in J("pickup")["cap"]}; N = (("as built", "as built"), ("metal fence", "metal fence at x = 55.5 mm"), ("cans over\nthe amplifiers", "cans over the three amplifiers"), ("can over\nthe converter", "grounded can over the converter")); e = [q for q in J("trim")["edge"] if q[0] == "cap" and q[1] == .5 and q[2] == 2.5e-8][0]; pe = e[3] / e[1]      # p.e. per fF, for one converter edge
    v = [P[k][2] * pe for _, k in N]; ax[2].bar(range(4), v, .55, color=BLUE); [ax[2].text(i, q + .006, f"{q:.2f}", ha="center") for i, q in enumerate(v)]; ax[2].set(title="Converter pickup in tile 2, by shield", xticks=range(4), xticklabels=[n for n, _ in N], ylabel="p.e. (the threshold is 10)", ylim=(0, .32)); ax[2].grid(axis="x", visible=False); fig.savefig(DOC + "sim_bias.png", dpi=130); plt.close(fig)
def storm():                    # an invented storm, to show what the counting statistics allow
    r = np.random.default_rng(3); h = np.arange(0, 24 * 10); N = 158 * 60; dip = np.where(h < 72, 0, -.03 * np.exp(-(h - 72) / 60.) * np.minimum(1, (h - 72) / 8.)); fig, ax = plt.subplots(1, 2, figsize=(15, 4.4), sharey=True, constrained_layout=True)
    for a, n, t in zip(ax, (1, 100), ("Simulated example: one station", "Simulated example: average of 100 stations")): y = 100 * (r.poisson(n * N * (1 + dip)) / (n * N) - 1); a.plot(h / 24, y, "o", ms=4, color=STEP[0], label="each hour"); a.plot(h / 24, 100 * dip, color=ORANGE, label="invented 3 % storm"); s = np.convolve(y, np.ones(6) / 6, "valid"); a.plot(h[3:3 + len(s)] / 24, s, color=STEP[3], label="6-hour average"); a.set(title=t, xlabel="days", xlim=(0, 10), ylim=(-6, 4)); a.legend(loc="lower right", ncols=3)
    ax[0].set_ylabel("change in muon rate (%)"); fig.savefig(DOC + "sim_storm.png", dpi=130); plt.close(fig)
def label(R, D):
    from PIL import Image, ImageDraw, ImageFont
    def go(src, out, key=None, bar=None, ink="white", at=.07):
        if not os.path.exists(f"{R}/tri_{src}.png"): return
        im = Image.open(f"{R}/tri_{src}.png").convert("RGB"); w, h = im.size; f = plt.figure(figsize=(w / 100, h / 100), dpi=100); ax = f.add_axes([0, 0, 1, 1]); ax.imshow(im); ax.axis("off"); s = w / 100
        for i, (c, t) in enumerate(key or []): y = h * (.035 + .034 * i); ax.plot([w * .025, w * .055], [y, y], color=c, lw=s * .22, solid_capstyle="round"); ax.text(w * .065, y, t, color=ink, va="center", fontsize=s * .78)
        if bar: cm, lo, hi, t = bar; q = f.add_axes([.03, at, .30, .022]); q.imshow(np.linspace(0, 1, 256)[None], aspect="auto", cmap=cm, extent=(lo, hi, 0, 1)); q.set_yticks([]); q.grid(False); q.tick_params(colors=ink, labelsize=s * .8, length=0); [p.set_visible(False) for p in q.spines.values()]; q.set_title(t, color=ink, fontsize=s * .9, fontweight="normal")
        f.savefig(DOC + out + ".png", dpi=100); plt.close(f); Image.open(DOC + out + ".png").convert("RGB").save(DOC + out + ".jpg", quality=88); os.remove(DOC + out + ".png"); print(out)
    go("sim_muons", "sim_muons", [("#ffb040", "crosses all three tiles: triple"), ("#55ccff", "crosses one adjacent pair"), ("#8a8fb0", "crosses one tile"), ("#ff4050", "knocked-out electrons")])
    go("sim_photons", "sim_photons", [("#ffb040", "muon"), ("#5a7bff", "blue scintillation light"), ("#40e070", "green light re-emitted by the fiber"), ("#e8ff50", "light that reaches the SiPM")])
    go("sim_heat_worst", "sim_heat", bar=("inferno", 30, 70, "board temperature (°C), worst case, 30 °C air"), ink="#191919", at=.92)
    from matplotlib.colors import LinearSegmentedColormap as L
    if os.path.exists(R + "/tri_sim_air.png"): a = json.load(open(D + "/air.json")); go("sim_air", "sim_air", bar=(L.from_list("a", a["colors"]), 0, a["hi"], "air above room temperature (K), yellow = 45 or more"))
    if os.path.exists(R + "/tri_sim_radio.png"): go("sim_radio", "sim_radio", bar=("viridis", -60, 0, "2.44 GHz field, dB below the strongest point"))
if __name__ == "__main__": sys.path.insert(0, HERE); {"plots": plots, "more": lambda: more2(more()), "storm": storm}[sys.argv[1]]() if len(sys.argv) == 2 else label(*sys.argv[2:4])
