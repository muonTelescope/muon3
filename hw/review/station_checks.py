"""Reproduce the Rev 0.1 review with Python 3 and ngspice. No board files are written.

Run after exporting hw/out/tri. Use --panel to check the optional 10-up export.
The DC cases impose steady leakage in addition to one 36 p.e. charge packet.
They test operating points, not avalanche statistics or the SiPM I-V curve.
"""
import csv
import json
import math
import sys
import tempfile
from pathlib import Path

HW = Path(__file__).resolve().parents[1]
OUT = HW / "out" / "tri"
sys.path[:0] = [str(HW / "kicad"), str(HW / "sim")]
import circuit
import tri_afe as afe


def files(folder):
    with (folder / "bom.csv").open(newline="") as src:
        bom = [(r, p["LCSC Part #"]) for p in csv.DictReader(src) for r in p["Designator"].split(",")]
    with (folder / "cpl.csv").open(newline="") as src:
        cpl = [(p["Designator"], (float(p["Mid X"][:-2]), float(p["Mid Y"][:-2]), int(p["Rotation"]), p["Layer"]))
               for p in csv.DictReader(src)]
    assert len(bom) == len(dict(bom)) == len(cpl) == len(dict(cpl))
    assert dict(bom).keys() == dict(cpl).keys()
    return dict(bom), dict(cpl)


def audit():
    bom, cpl = files(OUT)
    assert bom == {p["ref"]: p["lcsc"] for p in circuit.PARTS if p["lcsc"]}
    assert bom == {p["ref"]: p["lcsc"] for p in afe.B["parts"] if p["lcsc"] != "TP"}
    for x, y, angle, side in cpl.values():
        assert 0 < x < 79 and 0 < y < 46 and angle % 90 == 0 and side == "Top"
    pads = {(p["ref"], p["num"]): p["net"] for p in afe.B["pads"]}
    for p in circuit.PARTS:
        for num, net in p["conn"].items():
            if net:
                assert pads[p["ref"], num] == net, (p["ref"], num, net)
    print(len(bom), "placements,", len(set(bom.values())), "SKUs, named pad nets agree")
    if "--panel" in sys.argv:
        pb, pc = files(OUT / "panel")
        assert len(pb) == 10 * len(bom)
        for i in range(10):
            col, row = divmod(i, 5)
            for ref, (x, y, a, side) in cpl.items():
                r = f"{ref}_{i+1}"
                assert pb[r] == bom[ref]
                xx, yy, aa, ss = pc[r]
                assert ss == side and aa == (a + col * 180) % 360
                assert abs(xx - (7 + 81*col + (79-x if col else x))) < .0011, r
                assert abs(yy - (238 - row*48 - (y if col else 46-y))) < .0011, r
        print(len(pc), "panel BOM, placement, side and rotation checks passed")


def front_end():
    print("DC uA | TIA idle V | HIT before, peak, after (V) | CAUTION high before means no new edge")
    with tempfile.TemporaryDirectory() as work:
        afe.OUT = work
        for ua in (0, .3, .82, 1, 1.5, 2, 4, 10):
            result = afe.ng(afe.lib() + f"""
X hit tia CH N=36 VTH=1.4511
Ileak 0 x.far {ua}u
.control
tran 1n 3u 0 1n
meas tran idle find v(tia) at=180n
meas tran before find v(hit) at=180n
meas tran peak max v(hit) from=200n to=1u
meas tran after find v(hit) at=2.9u
.endc
.end
""", f"leak_{ua}")
            print(f"{ua:5.2f} | {result['idle']:.4f} |", *(round(result[k], 2) for k in ("before", "peak", "after")))
        for n in (10, 10.5, 11, 12, 36):
            p = afe.pulse(n, vth=1.4511)
            print(n, "p.e., rise delay ns", round(p["t_ns"], 1) if p["tot_ns"] else "no complete hit")
        for cr, ch, cj in ((.44, .4, .10), (1.1, 1, .10), (.2, .2, .04)):
            for hold in (False, True):
                shutdown(cr, ch, cj, hold)
        if "--noise" in sys.argv:
            noise(Path(work))


def shutdown(cr, ch, cj, hold):
    """Power remains present. Compare bias-off with and without retaining trim.

    Start near 70 V shared, one heavily trimmed tile, two untrimmed. Replace
    the boost stage by an ideal switch that opens after DC equilibrium. Model
    the divider loads and the same NPN as tri_trim. Ignore sensor breakdown.
    """
    drive = 3.18  # PWM average before switch-off, approximately 5.4 V trim
    m = afe.ng(f"""
.model N5551 NPN(IS=2.5e-15 BF=120 VAF=100 CJC=4p CJE=20p TF=0.4n BVCEO=160 XTB=1.5 EG=1.11)
.model disconnect SW(Ron=0.01 Roff=1e12 Vt=1)
Vraw source 0 71.5
Vctl ctl 0 PWL(0 3.3 1m 3.3 1.001m 0)
Sboost source raw ctl 0 disconnect
Vfb fb 0 1.6
Rfb raw fb 1.02Meg
Rlim raw 0 2.075Meg
Craw raw 0 {cr}u
Rpost raw hv 10k
Chv hv 0 {ch}u
Rmon hv 0 2.075Meg
Rother hv other 23.5k
Cother other 0 {2*cj}u
Iother other 0 0.6u
Rj hv j 47k
Cj j 0 {cj}u
Idark j 0 0.3u
Vp p 0 PWL(0 {drive} 1m {drive} 1.001m {drive if hold else 0})
Rp p b 10k
Cb b 0 1u
Q1 j b e N5551
Re e 0 22k
.control
tran 5u 101m 0 5u
meas tran start find v(j) at=0.9m
meas tran rail find v(hv) at=0.9m
meas tran peak max v(j) from=1m to=101m
.endc
.end
""", f"off_{cr}_{hold}")
    print(f"Off, uF {cr}/{ch}/{cj}, trim held {hold}, HV {m['rail']:.2f} V, "
          f"tile {m['start']:.2f} -> peak {m['peak']:.2f} V, rise {m['peak']-m['start']:.2f} V")


def noise(work):
    """Illustrative shot-noise stress test. Same impulse model, no leakage source.

    Superposition is valid only for a linear unsaturated front end. Use 4 ns bins,
    a geometric multiplicity, and the project's ideal +/-3.5 mV comparator.
    No independent electronic noise, afterpulses, or comparator delay.
    """
    import numpy as np
    from scipy.signal import fftconvolve

    base = afe.ng(afe.lib() + """
X hit tia CH N=1 VTH=1.4511
.control
tran 4n 3u 0 0.5n
meas tran idle find v(tia) at=180n
linearize v(tia)
wrdata response.dat v(tia)
.endc
.end
""", "response")["idle"]
    t, v = np.loadtxt(work / "response.dat").T
    shape = 1e3 * (base - v[t >= 199e-9])
    assert 4.8 < max(shape) < 5
    dt = 4e-9
    rng = np.random.default_rng(42)
    samples, blocks = 500_000, 20
    for rate in (1e6, 2e6, 5e6, 20e6):
        counts = np.zeros(2, dtype=int)
        mean = rate * dt / .90 * shape.sum()
        for _ in range(blocks):
            events = rng.poisson(rate * dt, samples + len(shape))
            positive = events > 0
            events[positive] += rng.negative_binomial(events[positive], .90)
            drop = fftconvolve(events, shape, mode="valid")
            for i, trip in enumerate((48.9 - (1.5-base)*1000, 48.9 + mean)):
                # Count a new upward crossing only after dropping below reset.
                rises = np.flatnonzero((drop[:-1] < trip+3.5) & (drop[1:] >= trip+3.5))
                resets = np.flatnonzero((drop[:-1] > trip-3.5) & (drop[1:] <= trip-3.5))
                counts[i] += len(np.unique(np.searchsorted(resets, rises)))
        print(f"{rate/1e6:g} MHz, mean shift {mean:.2f} mV, fixed and mean-following crossings",
              counts.tolist(), f"in {samples*blocks*dt*1000:.1f} ms each")


def margins():
    for ext, resistance, label in [(5, 56, "legacy A-to-C"), (0, 5.1, "Rd"), (0, 1, "Ra")]:
        print(label, "unclamped CC volts", round((ext * 39 + 3.3 * resistance) / (39 + resistance), 3))
    for rf in (.5, 3.5):
        for rq in (0, 2, 6):
            amps = 5 / (rf + 2.2 + 2.4 + rq)
            print(f"F1 {rf} ohm, Q1 {rq} ohm, steady {amps:.3f} A, R20 {2.2*amps**2:.3f} W")
    case = OUT / "case" / "params.json"
    if case.exists():
        m = json.loads(case.read_text())
        # Render endpoints. The cable must cross the back wall slot at z >= ytop + 3.
        # A horizontal plane in place of the slot gives an optimistic lower bound.
        for z, x in zip(m["zt"], m["jacks"]):
            dz = m["ytop"] - 3 - z
            if z < m["ytop"] + 3:
                dz += 12  # reflect the jack 6 mm above the plane
            print(f"z={z} cable lower bound {math.hypot(m['COUP']-x, m['L']+9-m['YT']-1.6, dz):.1f} mm")


if __name__ == "__main__":
    audit()
    margins()
    front_end()
