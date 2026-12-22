"""Dark-count pile-up: how often noise alone crosses the threshold, and the false coincidences that makes.
Shot noise of independent dark pulses (exp decay TAU, 1 p.e. = 1) plus prompt crosstalk (geometric, PX), AC-coupled baseline removed.
DCR 1 MHz typ / 2 MHz max: S12572-33-015P at 25 C; higher rows stand for warm or neutron-damaged sensors [EST].  -> out/tri/sim/dark.json"""
import json, os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
TAU, PX, W, DT = 200e-9, 0.10, 0.45e-6, 20e-9
TH = (4, 5, 6, 7, 8, 10, 12, 15, 20)
def one(a):
    dcr, seed = a; r = np.random.default_rng(seed); T, N = 0.04, 25; cnt = {t: 0 for t in TH}
    from scipy.signal import lfilter
    for _ in range(N):
        n = int(T / DT); k = r.poisson(dcr * DT, n); x = k.astype(float); hit = k > 0; x[hit] += r.negative_binomial(k[hit], 1 - PX)
        y = lfilter([1], [1, -np.exp(-DT / TAU)], x); y -= dcr * TAU / (1 - PX); y += r.normal(0, .1, n)
        for t in cnt:
            up = y > t; cnt[t] += int(np.count_nonzero(up[1:] & ~up[:-1]))
    return dcr, T * N, cnt
if __name__ == "__main__":
    out = {}
    with ProcessPoolExecutor(8) as X: rs = list(X.map(one, [(d, s) for d in (1e6, 2e6, 5e6, 20e6) for s in range(6)]))
    for d in (1e6, 2e6, 5e6, 20e6):
        live = sum(r[1] for r in rs if r[0] == d); out[f"{d/1e6:g}MHz"] = {t: round(sum(r[2][t] for r in rs if r[0] == d) / live, 3) for t in TH}
    for k, v in out.items(): print(k, {t: (x, "pair/min %.3g" % (2 * x * x * W * 60)) for t, x in v.items()}, "live s", live)
    json.dump(out, open(os.path.dirname(os.path.abspath(__file__)) + "/../out/tri/sim/dark.json", "w"), indent=1)
