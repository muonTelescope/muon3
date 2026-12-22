"""The converter's own fuse (BSMD0805-020: holds 0.2 A, trips at 0.5 A, 0.5 to 3.5 ohm) in the bias model: does normal use stay below the hold current, and does a shorted transistor trip it?
  python3 sim/tri_fuse.py   -> out/tri/sim/fuse.json"""
import json, os
from concurrent.futures import ProcessPoolExecutor
import tri_bias as B
CASES = [(rf, dark, d) for rf in (.5, 3.5) for dark, d in ((.3e-6, .5), (.3e-6, 0.), (10e-6, 0.))]
def run(a):
    """Input current with 10 uF behind the fuse; worst fuse resistance added in front of the converter."""
    rf, dark, d = a; vt = B.target(d); raw = vt; hv = raw - 10e3 * (raw / 2.075e6 + 3 * dark); i = 0.; on = lat = False; vb = 5.; T = 30e-3; N = int(T / B.DT); q = sq = 0.; n = 0; pk = 0.; m = 0.; lo = 9.
    for k in range(N):
        ph = (k * B.DT) % B.PER; ck = ph < .867 * B.PER
        if ph < B.DT: lat = True
        if not ck: on = False
        elif lat and (on or raw < vt): on = True
        if i > .136: lat = on = False
        i = max(0., i + B.DT / B.L * ((vb - i * (B.RL + B.RON)) if on else (vb - i * B.RL - raw - .8 if i > 0 else 0)))
        f = (5 - vb) / rf; vb += B.DT / 8e-6 * (f - i - 4e-3)
        raw += B.DT / B.CR * ((0 if on else i) - (raw - 1.25) / 1.02e6 - (raw - hv) / 10e3); hv += B.DT / B.CH * ((raw - hv) / 10e3 - hv / 2.075e6 - 3 * dark)
        if k > N * .6: q += f; sq += f * f; n += 1; pk = max(pk, f); m += raw; lo = min(lo, vb)
    return dict(fuse_ohm=rf, dark_uA=dark * 1e6, set_v=round(vt, 1), bias_v=round(m / n, 1), mean_mA=round(1e3 * q / n, 1), rms_mA=round(1e3 * (sq / n) ** .5, 1), peak_mA=round(1e3 * pk), lowest_supply=round(lo, 2))
if __name__ == "__main__":
    with ProcessPoolExecutor(6) as X: R = list(X.map(run, CASES))
    F = [dict(fuse_ohm=rf, shorted_transistor_A=round(5 / (rf + B.RL + B.RON), 2)) for rf in (.5, 3.5)]
    json.dump(dict(normal=R, fault=F), open(os.path.dirname(os.path.abspath(__file__)) + "/../out/tri/sim/fuse.json", "w"), indent=1); [print(r) for r in R + F]
