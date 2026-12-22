"""Bias supply of the station board, integrated step by step (20 ns). Replaces the ngspice switching model, whose ideal latch made false 3 V jumps.
MC34063 as a gated 71 kHz oscillator (470 pF) with a 136 mA peak limit, 150 uH, two RC filters (10k, 0.4 uF, then 47k, 0.1 uF per tile), PWM trim. Capacitors derated for bias voltage.
Noise at the amplifier: current through the 320 pF light sensor into 39k || 4.7 pF. Left out: coupling through the air, ground bounce, capacitor ESR.
  python3 sim/tri_bias.py   -> out/tri/sim/bias.json     mode: "chip" (as built), "mcu" (RP2040 PWM, voltage read once per ms), "stuck" (software stopped, longest pulses)"""
import json, os
from concurrent.futures import ProcessPoolExecutor
L, RL, RON, CR, CH, CJ, DT = 150e-6, 2.2 + 2.4, 2.0, .44e-6, .4e-6, .1e-6, 20e-9; PER = 14.1e-6; PE = 4.89e-3
def target(d, v33=3.3, ref=1.25): return ref + 1.02e6 * (ref / 18e3 + (ref - d * v33) / 110e3)
def run(a):
    name, d, v33, ref, dark, mode, T, dip = a; vt = target(d, v33, ref); raw = vt; hv = raw - 10e3 * (raw / 2.075e6 + 3 * dark); j = hv - 47e3 * dark; i = 0.; on = lat = False; tia = 0.; N = int(T / DT); lo, hi, m, n = 9, -9, 0., 0; rl, rh, pk, ton, t100 = 1e9, 0, 0., 1.5e-6, None; integ = 1.5e-6; v5 = 5.
    for k in range(N):
        t = k * DT; ph = t % PER; ck = ph < .867 * PER
        if dip and t > T * .7: v5 = 4.7
        if mode == "chip":
            if ph < DT: lat = True
            if not ck: on = False
            elif lat and (on or raw < vt): on = True
            if i > .136: lat = on = False
        elif mode == "mcu":
            if k % 50000 == 0: e = vt - raw; integ = min(4e-6, max(0, integ + e * .1e-6)); ton = min(4e-6, max(0, integ + e * 1e-6))
            on = ph < ton
        else: on = ck
        i += DT / L * ((v5 - i * (RL + RON)) if on else (v5 - i * RL - raw - .8 if i > 0 else 0)); i = max(0., i); pk = max(pk, i)
        raw += DT / CR * ((0 if on else i) - (raw - ref) / 1.02e6 - (raw - hv) / 10e3); hv += DT / CH * ((raw - hv) / 10e3 - hv / 2.075e6 - 3 * dark - 0); dj = ((hv - j) / 47e3 - dark) / CJ; j += DT * dj
        tia += DT / (39e3 * 4.7e-12) * (320e-12 * 39e3 * dj - tia)
        if t100 is None and raw > 100: t100 = t
        if t > T * .6: lo, hi, m, n, rl, rh = min(lo, tia), max(hi, tia), m + j, n + 1, min(rl, raw), max(rh, raw)
    return dict(name=name, duty=d, set_v=round(vt, 2), v=round(m / n, 2), raw_ripple_mv=round(1e3 * (rh - rl), 1), amp_uv=round(1e6 * (hi - lo), 3), amp_pe=float(f"{(hi - lo) / PE:.2g}"), peak_ma=round(1e3 * pk), reaches_100v_ms=t100 and round(1e3 * t100, 1), end_raw=round(raw, 1))
CASES = [(f"duty {d}", d, 3.3, 1.25, .3e-6, "chip", 40e-3, 0) for d in (0, .25, .5, .75, 1)] + [("3V3 +1 %", .5, 3.333, 1.25, .3e-6, "chip", 30e-3, 0), ("chip reference +1 %", .5, 3.3, 1.2625, .3e-6, "chip", 30e-3, 0),
    ("damaged tiles, 10 uA each", .5, 3.3, 1.25, 10e-6, "chip", 30e-3, 0), ("5 V drops 0.3 V", .5, 3.3, 1.25, .3e-6, "chip", 30e-3, 1), ("RP2040 drives the FET", .5, 3.3, 1.25, .3e-6, "mcu", 40e-3, 0), ("software stops, pulses go on", .5, 3.3, 1.25, .3e-6, "stuck", 10e-3, 0)]
if __name__ == "__main__":
    with ProcessPoolExecutor(6) as X: R = list(X.map(run, CASES))
    json.dump(R, open(os.path.dirname(os.path.abspath(__file__)) + "/../out/tri/sim/bias.json", "w"), indent=1); [print(r) for r in R]
    print("gate stuck high (steady): %.2f A, %.2f W in the 2.2 ohm resistor" % (5 / (RL + RON), 2.2 * (5 / (RL + RON)) ** 2))
