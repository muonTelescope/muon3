"""Sensor noise and muon efficiency with SimSiPM 2.1 (github.com/EdoPro98/SimSiPM): cells, recovery, dark counts, crosstalk and afterpulses of an S12572-015 (3 x 3 mm, 15 um cells).
SimSiPM makes the avalanches; each is then passed through the amplifier (one-pole, 200 ns, fitted to tri_afe) and the board's 1 ms high-pass, with 0.1 p.e. of electronic noise. Crosstalk 10 %, afterpulses 3 % are assumed
values: Hamamatsu gives no figures for this part.   mamba/envs/sipm/bin/python sim/tri_sipm.py -> out/tri/sim/sipm.json"""
import json, os, sys, numpy as np, SiPM
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import lfilter
DT, WIN, TAU, HP = 10e-9, 20000., 200e-9, 1e-3      # bin, SimSiPM window (ns), amplifier, coupling
TH = (4, 5, 6, 8, 10, 12, 15)
def sensor(dcr, seed, xt=.10, ap=.03):
    p = SiPM.SiPMProperties(); p.setSize(3); p.setPitch(15); p.setDcr(dcr); p.setXt(xt); p.setAp(ap); p.setSampling(10); p.setSignalLength(WIN); p.setRecoveryTime(20); p.setPdeType(p.PdeType.kNoPde)
    s = SiPM.SiPMSensor(p); s.rng().seed(seed) if hasattr(s.rng(), "seed") else None; return s
def hits(s, photons=()):
    s.resetState(); s.addPhotons(list(photons)); s.runEvent(); return [(h.time(), h.amplitude()) for h in s.hits()]
def amp(x, zi=None): return lfilter([1], [1, -np.exp(-DT / TAU)], x)
def coupled(y): a = np.exp(-DT / HP); return lfilter([1, -1], [1, -a], y) * (1 + a) / 2
def dark(a):
    dcr, seed, live = a; r = np.random.default_rng(seed); s = sensor(dcr, seed + 1); n = int(live / DT); w = int(WIN * 1e-9 / DT); x = np.zeros(n); m = 0
    for k in range(n // w):
        for t, q in hits(s):
            if 0 <= t < WIN: x[k * w + int(t * 1e-9 / DT)] += q; m += 1
    y = coupled(amp(x)) + r.normal(0, .1, n); y = y[int(5e-3 / DT):]; c = {}
    for t in TH: up = y > t; c[t] = int(np.count_nonzero(up[1:] & ~up[:-1]))
    return dcr, len(y) * DT, m / live, float(y.std()), c
def muon(a):
    dcr, npe, seed = a; r = np.random.default_rng(seed); s = sensor(dcr, seed + 7); w = int(WIN * 1e-9 / DT); got = 0; N = 1500
    for _ in range(N):
        k = r.poisson(npe); x = np.zeros(w)
        for t, q in hits(s, 10000 + r.exponential(9., k)):          # wavelength-shifting fibre: about 9 ns decay
            if 0 <= t < WIN: x[int(t * 1e-9 / DT)] += q
        y = amp(x); y -= y[200:990].mean(); y += r.normal(0, .1, w); got += bool((y[1000:1060] > 10).any() and not y[995] > 10)
    return dcr, npe, got / N
if __name__ == "__main__":
    s = sensor(1e6, 3); h = [len(hits(s)) for _ in range(300)]; print("check: 1 MHz over 20 us should give about", 20 * 1.1 * 1.03, "avalanches or slightly more; got", round(float(np.mean(h)), 1), "| cells", s.properties().nCells())
    D = [(d, i, l) for d, l in ((1e6, .1), (2e6, .1), (5e6, .06), (20e6, .02)) for i in range(4)]; M = [(d, n, 5) for d in (1e6, 5e6, 20e6) for n in (12, 15, 20, 32)]
    with ProcessPoolExecutor(6) as X: R = list(X.map(dark, D)); E = list(X.map(muon, M))
    out = {"dark": {}, "muon": [dict(dcr_MHz=d / 1e6, mean_pe=n, seen=round(e, 4)) for d, n, e in E]}
    for d in (1e6, 2e6, 5e6, 20e6):
        q = [x for x in R if x[0] == d]; T = sum(x[1] for x in q); out["dark"][f"{d/1e6:g} MHz"] = dict(live_s=round(T, 3), avalanches_MHz=round(sum(x[2] for x in q) / len(q) / 1e6, 2), rms_pe=round(sum(x[3] for x in q) / len(q), 2), rate_Hz={t: round(sum(x[4][t] for x in q) / T, 1) for t in TH})
        print(d / 1e6, "MHz", out["dark"][f"{d/1e6:g} MHz"])
    [print(m) for m in out["muon"]]; json.dump(out, open(os.path.dirname(os.path.abspath(__file__)) + "/../out/tri/sim/sipm.json", "w"), indent=1)
