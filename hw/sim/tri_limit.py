"""The board's 91 V hardware limit and the tile trims with real part values (20 ns steps). Limit: 1M + 1M over 75k with 470 pF, LMV321 against 3V3A (1 V/us, 10 us recovery assumed), BSS123 on the switch gate.
  python3 sim/tri_limit.py -> out/tri/sim/limit.json"""
import json, os
from concurrent.futures import ProcessPoolExecutor
L, RL, RON, CR, CH, CJ, DT = 150e-6, 4.6, 2.0, .44e-6, .4e-6, .1e-6, 20e-9
def run(a):
    a = a if len(a) == 9 else a + (14.1e-6,)          # oscillator period: 30 us with 1 nF, 14.1 us with 470 pF
    name, vset, trims, dark, fb, tol, ref, T, P = a; I = [t + dark for t in trims]; raw = min(vset, 80.); hv = raw - 10e3 * (raw / 2.075e6 + sum(I)); J = [hv - 47e3 * q for q in I]; i = 0.; on = lat = False; s = raw * 75 / 2075; stop = 0.; pk = raw; n = m = e = 0; tr = None; v = 0.
    for k in range(int(T / DT)):
        t = k * DT; ph = t % P; ck = ph < .867 * P
        if ph < DT: lat = True
        on = ck and lat and (on or (0 if fb == "lost" else raw) < vset)
        if i > .136: lat = on = False
        s += DT / (72.4e3 * 470e-12) * (raw * 75 * tol / 2075 - s); stop = min(1., stop + DT / 12e-6) if s > ref else max(0., stop - DT / 12e-6)
        if stop > .5: on = False; tr = tr or t
        if fb == "driver stuck" and stop <= .5: on = ck and i < .52
        i = max(0., i + DT / L * ((5 - i * (RL + RON)) if on else (5 - i * RL - raw - .8 if i > 0 else 0)))
        raw += DT / CR * ((0 if on else i) - raw / 1.02e6 - raw / 2.075e6 - (raw - hv) / 10e3); hv += DT / CH * ((raw - hv) / 10e3 - hv / 2.075e6 - sum(I)); J = [j + DT / CJ * ((hv - j) / 47e3 - q) for j, q in zip(J, I)]; pk = max(pk, raw)
        if t > T * .8: m += raw; n += 1
    return dict(case=name, set_v=vset, mean_raw=round(m / n, 2), peak_raw=round(pk, 1), hv=round(hv, 2), tiles=[round(j, 2) for j in J], limit_first_acts_ms=tr and round(1e3 * tr, 2))
F = 119e-6; N, D = (0, 0, 0), .3e-6
C = [("normal, top of range, chip reference +2 %", 85.4, N, D, "", 1, 3.3, .04), ("same, limit at its lowest", 85.4, N, D, "", 1.02, 3.267, .04), ("two tiles trimmed fully", 80., (0, F, F), D, "", 1, 3.3, .12), ("two trimmed fully, 10 uA dark current each", 80., (0, F, F), 10e-6, "", 1, 3.3, .12), ("two trimmed fully, 10 uA, old 1 nF timing", 80., (0, F, F), 10e-6, "", 1, 3.3, .3, 30e-6), ("two trimmed fully, 10 uA, settled", 80., (0, F, F), 10e-6, "", 1, 3.3, .3), ("all three trimmed fully", 80., (F, F, F), D, "", 1, 3.3, .12),
     ("feedback lost", 80., N, D, "lost", 1, 3.3, .1), ("feedback lost, limit at its highest", 80., N, D, "lost", .98, 3.333, .1), ("driver stuck, full pulses", 80., N, D, "driver stuck", 1, 3.3, .03), ("driver stuck, limit at its highest", 80., N, D, "driver stuck", .98, 3.333, .03), ("3V3A lost", 80., N, D, "", 1, 0., .03)]
if __name__ == "__main__":
    with ProcessPoolExecutor(6) as X: R = list(X.map(run, C))
    json.dump(R, open(os.path.dirname(os.path.abspath(__file__)) + "/../out/tri/sim/limit.json", "w"), indent=1); [print(*r.values(), sep=" | ") for r in R]
