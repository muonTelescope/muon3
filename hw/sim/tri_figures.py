"""README figures of the 3-channel station.   python3 sim/tri_figures.py plots            -> docs/tri/sim_signals.png, sim_rates.png (needs ngspice)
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
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as X: a, b = X.map(wave, [(1, 10, 36), (36, 20, 50)])
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6), constrained_layout=True); t = a[:, 0] * 1e9 - 200
    for i, (n, c, dy) in enumerate(((1, STEP[0], 9), (10, STEP[1], -16), (36, STEP[3], 34))): y = 1e3 * a[:, i + 1]; ax[0].plot(t, y, color=c); k = np.argmin(y); ax[0].annotate(f"{n} p.e.", (t[k], y[k]), xytext=(0, dy), textcoords="offset points", ha="center", color=INK)
    ax[0].axhline(1451, color=SEC, lw=1.2, ls=(0, (4, 3))); ax[0].text(1150, 1447, "10 p.e. threshold", ha="right", va="top", color=SEC); ax[0].set(title="Amplifier output for 1, 10 and 36 photoelectrons", xlabel="time after the muon (ns)", ylabel="mV", xlim=(-100, 1150))
    t = b[:, 0] * 1e9 - 200
    for i, (k, n, c) in enumerate(((4, "Tile 0 (36 p.e.)", BLUE), (5, "Tile 1 (20 p.e.)", BLUE), (6, "Tile 2 (50 p.e.)", BLUE), (7, "Triple output", ORANGE))): y = b[:, k] / 3.3 * .7 + (3 - i); ax[1].plot(t, y, color=c); ax[1].text(1140, 3 - i + .1, n, ha="right", va="bottom")
    ax[1].set(title="Logic chip: three hits make one triple", xlabel="time after the muon (ns)", yticks=[], xlim=(-100, 1150), ylim=(-.2, 4)); ax[1].grid(False); ax[1].spines["left"].set_visible(False)
    d = J("afe")["bias"]; x, y = [100 * q["duty"] for q in d], [q["v"] for q in d]; ax[2].plot(x, y, "-o", color=BLUE, ms=8); [ax[2].annotate(f"{v:.1f} V", (u, v), xytext=(8, 6), textcoords="offset points") for u, v in ((x[0], y[0]), (x[-1], y[-1]))]
    ax[2].set(title="SiPM bias against the ESP32's PWM setting", xlabel="PWM duty (%)", ylabel="V", xlim=(-5, 115), ylim=(45, 90)); fig.savefig(DOC + "sim_signals.png", dpi=130); plt.close(fig)
    S = J("stack3_results"); R = [r for r in S["rates"] if r["roof_cm"] == 0 and r["thr_pe"] == 10]; fig, ax = plt.subplots(1, 3, figsize=(15, 4.6), constrained_layout=True); T = (1, 6, 9, 12); r75 = {r["tile"]: r for r in R if r["pitch"] == 75}
    for i, (k, n, c) in enumerate((("adj", "either adjacent pair", BLUE), ("c01", "one adjacent pair", ORANGE), ("c012", "triple", AQUA))):
        v = [r75[q][k] for q in T]; ax[0].bar(np.arange(4) + (i - 1) * .27, v, .25, color=c, label=n); [ax[0].text(j + (i - 1) * .27, q + 3, f"{q:.0f}", ha="center", fontsize=9) for j, q in enumerate(v)]
    ax[0].set(title="Muons per minute, 75 mm pitch, 10 p.e.", xticks=range(4), xticklabels=[f"tile {q:02d}" for q in T], ylabel="per minute", ylim=(0, 345)); ax[0].grid(axis="x", visible=False); ax[0].legend(loc="upper left")
    P = (50, 75, 100); r1 = {r["pitch"]: r for r in R if r["tile"] == 1}
    for k, n, c in (("adj", "either adjacent pair", BLUE), ("c01", "one adjacent pair", ORANGE), ("c012", "triple", AQUA)): v = [r1[p][k] for p in P]; ax[1].plot(P, v, "-o", color=c, ms=8); ax[1].text(103, v[-1], n, va="center")
    ax[1].set(title="Spacing: tile 01, per minute", xlabel="distance between tiles (mm)", ylabel="per minute", xticks=P, xlim=(45, 142), ylim=(0, None))
    D = J("dark"); W = .45e-6
    for (k, c) in zip(("1MHz", "2MHz", "5MHz", "20MHz"), STEP):
        q = [(int(t), 2 * n * n * W * 60) for t, n in D[k].items() if n > 0]; ax[2].semilogy(*zip(*q), "-o", color=c, ms=6); ax[2].annotate(k.replace("MHz", " MHz"), q[-1], xytext=(8, 0), textcoords="offset points", va="center")
    ax[2].axvline(10, color=SEC, lw=1.2, ls=(0, (4, 3))); ax[2].text(9.8, 3e7, "default\nthreshold", va="top", ha="right", color=SEC); ax[2].set(title="False pairs per minute from sensor dark noise", xlabel="threshold (p.e.)", ylabel="false pairs per minute", xlim=(3.5, 18), ylim=(1e-6, 1e8)); fig.savefig(DOC + "sim_rates.png", dpi=130)
def label(R, D):
    from PIL import Image, ImageDraw, ImageFont
    def go(src, out, key=None, bar=None, ink="white", at=.07):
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
if __name__ == "__main__": sys.path.insert(0, HERE); plots() if sys.argv[1] == "plots" else label(*sys.argv[2:4])
