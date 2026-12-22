"""MC34063 against an RP2040-driven boost, both with and without a hardware limit, through the same normal cases and faults (20 ns steps).
Hardware limit: a comparator on HV_RAW turns the FET gate off above 90 V and lets go at 88 V, independent of the controller. RP2040 version also gets an AC-coupled gate, so a pin stuck high turns off after about 15 us.
  python3 sim/tri_bias_compare.py -> out/tri/sim/bias_compare.json"""
import json, math, os
from concurrent.futures import ProcessPoolExecutor
L, RL, RON, CR, CH, CJ, DT = 150e-6, 4.6, 2.0, .44e-6, .4e-6, .1e-6, 20e-9; SET = 68.4
def run(a):
    ctl, fault, limit = a; T = 30e-3 if fault in ("none", "5 V dips to 4.5 V", "sudden 50 uA per tile") else (100e-3 if fault == "voltage feedback lost" else 20e-3); start = 10e-3; raw, hv, j, i = SET, SET - .4, SET - .5, 0.; on = lat = trip = False; peak = raw; ipk = e_r = 0.; edges = 0; lo, hi, jl, jh = 1e9, 0, 1e9, 0; integ = ton = .8e-6; tsw = 0.; over = None; dark = .3e-6; v5 = 5.
    for k in range(int(T / DT)):
        t = k * DT; ph = t % 30e-6; ck = ph < 26e-6; F = t > start; was = on
        if F and fault == "5 V dips to 4.5 V": v5 = 4.5 if t < start + 5e-3 else 5.
        if F and fault == "sudden 50 uA per tile": dark = 50e-6
        sense = 0. if F and fault == "voltage feedback lost" else raw
        if ctl == "MC34063":
            if ph < DT: lat = True
            on = ck and lat and (on or sense < SET); 
            if i > .136: lat = on = False
            if F and fault == "switch transistor shorted": on = True
        else:
            if k % 50000 == 0 and not (F and fault in ("firmware hangs", "firmware hangs at full pulse")): e = SET - sense; integ = min(4e-6, max(0, integ + e * .1e-6)); ton = min(4e-6, max(0, integ + e * 1e-6))
            on = ph < ton
            if F and fault == "firmware hangs at full pulse": on = ck and (ph < 15e-6 if limit else True)
            if F and fault == "pin stuck high": on = (t - start < 15e-6) if limit else True
            if F and fault == "switch transistor shorted": on = True
        if limit: trip = raw > 90 or (trip and raw > 88); on = on and (not trip or fault == "switch transistor shorted")
        i = max(0., i + DT / L * ((v5 - i * (RL + RON)) if on else (v5 - i * RL - raw - .8 if i > 0 else 0))); ipk = max(ipk, i); edges += was and not on
        raw += DT / CR * ((0 if on else i) - raw / 1.02e6 - (raw - hv) / 10e3); hv += DT / CH * ((raw - hv) / 10e3 - hv / 2.075e6 - 3 * dark); j += DT / CJ * ((hv - j) / 47e3 - dark); peak = max(peak, raw)
        if over is None and raw > 100: over = t - start
        if t > T * .8: e_r += i * i * 2.2 * DT; jl, jh = min(jl, j), max(jh, j)
    return dict(controller=ctl, fault=fault, limit=limit, peak_raw=round(peak, 1), end_raw=round(raw, 1), end_tile=round(j, 2), over_100V_after_ms=over and round(1e3 * over, 2), peak_mA=round(1e3 * ipk), edges_per_s=round(edges / T), sense_resistor_W=round(e_r / (T * .2), 3))
C = [("MC34063", f, l) for f in ("none", "5 V dips to 4.5 V", "sudden 50 uA per tile", "voltage feedback lost", "switch transistor shorted") for l in (0, 1)] + [("RP2040", f, l) for f in ("none", "5 V dips to 4.5 V", "sudden 50 uA per tile", "voltage feedback lost", "firmware hangs", "firmware hangs at full pulse", "pin stuck high", "switch transistor shorted") for l in (0, 1)]
if __name__ == "__main__":
    with ProcessPoolExecutor(6) as X: R = list(X.map(run, C))
    json.dump(R, open(os.path.dirname(os.path.abspath(__file__)) + "/../out/tri/sim/bias_compare.json", "w"), indent=1)
    for r in R: print(*r.values(), sep=" | ")
