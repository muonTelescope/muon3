"""Three plots for docs/asic.md from asic.json and asic_channel.json.   python sim/asic_figure.py -> docs/tri/asic_plots.png"""
import json, os, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); L = lambda n: json.load(open(f"{H}/../out/tri/sim/{n}.json")); S, C = L("asic"), L("asic_channel"); INK, SEC, A, B = "#16181D", "#5B616E", "#2F80ED", "#C2570C"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SEC, "xtick.color": SEC, "ytick.color": SEC, "axes.edgecolor": "#bbbbbb", "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#ececec", "axes.axisbelow": True})
f, (a, b, c) = plt.subplots(1, 3, figsize=(15, 4.7)); T = lambda x, t, s: (x.text(0, 1.13, t, transform=x.transAxes, fontsize=12.5, weight="bold"), x.text(0, 1.05, s, transform=x.transAxes, fontsize=9.5, color=SEC))
for n, k, y in ((36, A, 1.0), (100, B, .24)):
    q = [r for r in S["sampling"] if r["shape"] == "chip" and r["npe"] == n]; a.plot([r["MSps"] for r in q], [r["time_ns"] for r in q], "-o", color=k, lw=2, ms=6, mec="white"); a.text(4000, y, f"{n} photoelectrons", color=k, ha="right", va="center", weight="bold")
a.axvline(200, color=SEC, lw=1, ls=":"); a.text(215, 3.3, "200 MS/s", color=SEC); a.set_xscale("log"); a.set_xticks([50, 100, 200, 400, 1000, 4000], ["50", "100", "200", "400", "1000", "4000"]); a.minorticks_off(); a.set_ylim(0, 4); a.set_xlabel("sampling speed, million samples per second"); a.set_ylabel("timing spread, ns")
T(a, "Faster than 200 MS/s gains nothing", "The light arrives spread over about 9 ns")
w = np.array(C["pulse"]); base = w[w[:, 0] < 95, 1].mean(); t = w[:, 0] - 100; m = (t > -40) & (t < 220); y = (base - w[:, 1]) * 1e3; b.plot(t[m], y[m], color=A, lw=2); g = np.arange(-40, 220, 5.); b.plot(g, np.interp(g, t, y), "o", color=INK, ms=3.5)
b.text(75, 42, "dots: samples at 200 MS/s", color=SEC); b.set_xlabel("time after the muon, ns"); b.set_ylabel("amplifier output, mV (inverted)"); T(b, "A typical muon at the chip's amplifier", "36 photoelectrons, 320 pF sensor, noise not drawn")
q = C["amplifier"]["trim"]; x = [r["v_in"] for r in q if r["vtrim"] >= 1.5]; c.axvspan(2.0, 3.4, color=A, alpha=.09, lw=0); c.plot(x, [r["sum_noise_pe"] for r in q if r["vtrim"] >= 1.5], "-o", color=A, lw=2, ms=6, mec="white"); c.text(2.7, .05, "usable: about 1.4 V", ha="center", color=INK)
c.set_ylim(0, .55); c.set_xlabel("sensor-side voltage set by the trim, V"); c.set_ylabel("noise after summing, photoelectrons"); T(c, "The trim range is narrow", "Outside it, the input slows down and gets noisier")
f.tight_layout(w_pad=3); f.savefig(H + "/../docs/tri/asic_plots.png", dpi=130)
