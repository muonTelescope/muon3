"""How fast must a waveform sampler run for sPHENIX tile pulses? And how many channels fit on a die?
Photons leave the fibre with a 9 ns decay; each makes the same pulse (rise tr, fall tf), +-8 % gain; plus the amplifier's noise. The sampler adds 0.1 p.e. and 12-bit steps over 0-500 p.e.
Not included: light-path differences in the tile, crosstalk, afterpulses, sampling-clock jitter.   python sim/asic_sampling.py -> out/tri/sim/asic.json"""
import json, os, numpy as np
from concurrent.futures import ProcessPoolExecutor
DT, N, T0 = .25, 6000, 200.                                  # ns grid, 1.5 us window, muon time
SHAPE = {"chip": (11., 21.), "now": (12., 200.)}             # rise, fall in ns: the simulated chip input (asic_channel.py), and the present board
NOISE = {"chip": .66, "now": .04}                            # p.e. rms at the amplifier output, 25 MHz bandwidth for the chip, 1 MHz now
def pulse(tr, tf):
    t = np.arange(N) * DT; y = np.exp(-t / tf) - np.exp(-t / tr); return y / y.max()
def events(r, npe, n, shape, t0):
    x = np.zeros((n, N)); k = r.poisson(npe, n); q = np.zeros(n)
    for i in range(n):
        t = t0[i] + r.exponential(9., k[i]); a = 1 + .08 * r.standard_normal(k[i]); np.add.at(x[i], np.minimum((t / DT).astype(int), N - 1), a); q[i] = a.sum()
    F = np.fft.rfft(pulse(*SHAPE[shape]), 2 * N); return np.fft.irfft(np.fft.rfft(x, 2 * N, axis=1) * F, 2 * N, axis=1)[:, :N], q
def edge(y, step, frac=.2):                                  # time at 20 % of the peak, straight line between samples
    p = y.argmax(1); out = np.full(len(y), np.nan)
    for i, j in enumerate(p):
        th = frac * y[i, j]; b = np.nonzero(y[i, :j] < th)[0]
        if len(b): k = b[-1]; out[i] = step * (k + (th - y[i, k]) / (y[i, k + 1] - y[i, k]))
    return out
def job(a):
    shape, fs, npe, seed = a; r = np.random.default_rng(seed); n = 1500; t0 = T0 + r.uniform(0, 20, n); y, q = events(r, npe, n, shape, t0); s = max(1, round(1000 / fs / DT))
    bw = 25e6 if shape == 'chip' else 1e6; k = np.exp(-2 * np.pi * bw * DT * 1e-9); e = r.normal(0, 1, (n, N)); e = np.fft.irfft(np.fft.rfft(e, axis=1) / np.abs(1 - k * np.exp(-2j * np.pi * np.arange(N // 2 + 1) / N)) * np.sqrt(1 - k * k), N, axis=1) * NOISE[shape]
    y = y + e; z = y[:, ::s] + r.normal(0, .1, (n, len(range(0, N, s)))); z = np.round(z / (500 / 4096)) * (500 / 4096); b = int(150 / DT / s); z = z - z[:, :b].mean(1, keepdims=True)
    d = edge(z, s * DT) - t0; d = d[np.isfinite(d)]; lo, hi = np.percentile(d, [16, 84]); w = z[:, b:b + int((1100 if shape == "now" else 160) / DT / s)].sum(1)
    g = np.polyfit(w, q, 1) if npe > 5 else (0, 0); return dict(shape=shape, MSps=fs, npe=npe, time_ns=round(float(hi - lo) / 2, 2), charge_pct=round(100 * float(np.std(np.polyval(g, w) - q)) / npe, 2))
SRAM = 431.86 * 484.88 * 1e-6                               # mm2 for 512 bytes, from the open GF180MCU memory layout (0.209)
def area(cells, banks, fifo_kB, evts=None):
    """mm2. Cell: 200 fF at 2 fF/um2 = 100 um2 plus switches and wiring -> 250 um2 (assumed). Other blocks are assumed too; 1.5 = wiring and spacing."""
    ch = dict(input_amplifier=.06, baseline=.03, comparators_and_dacs=.07, trim_dac=.02, dark_current=.02, peak_hold=.01, adc=.08, sampler=cells * banks * 250e-6)
    shared = dict(references=.15, clock=.20, calibration=.05, adc_reference=.10, logic=.60, memory=2 * fifo_kB * SRAM); return ch, shared
if __name__ == "__main__":
    J = [(s, f, n, 11 + i) for i, (s, f, n) in enumerate((s, f, n) for s in SHAPE for n in (15, 36, 100) for f in (50, 100, 200, 400, 1000, 4000))]
    with ProcessPoolExecutor(6) as X: R = list(X.map(job, J))
    for s in SHAPE:
        for n in (15, 36, 100): print(s, n, "p.e.", [(x["MSps"], x["time_ns"], x["charge_pct"]) for x in R if x["shape"] == s and x["npe"] == n])
    CORE = {"quarter": 1.73, "half": 5.02, "full": 12.92}; A = []
    for name, (c, b, k) in {"no sampler": (0, 0, 1), "128 cells x 2": (128, 2, 1), "256 cells x 2": (256, 2, 2), "512 cells x 2": (512, 2, 2), "1024 cells x 2": (1024, 2, 4)}.items():
        ch, sh = area(c, b, k)
        for kf, lab in ((1.5, "likely"), (2.2, "careful")):
            u, v = sum(ch.values()) * kf, sum(sh.values()) * 1.2; A.append(dict(sampler=name, case=lab, channel_mm2=round(u, 3), shared_mm2=round(v, 2), **{m: max(0, int((z - v) / u)) for m, z in CORE.items()})); print(A[-1])
    json.dump(dict(sampling=R, area=A), open(os.path.dirname(os.path.abspath(__file__)) + "/../out/tri/sim/asic.json", "w"), indent=1)
