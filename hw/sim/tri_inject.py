"""Test pulse on the station board: what a scope should show on a TIA pad. INJ (3.3 V) through 10k over 1k, then 1 pF into each input. Writes out/tri/sim/inject.json.   python3 sim/tri_inject.py"""
import json, os
from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault("RF", "39k"); from tri_afe import C_IN, CF, OUT, RF, VREF, lib, ng
CASES = {"nothing plugged in": 0, "tile, 77 mm cable": 328, "tile, 200 mm cable": 340}          # pF at the jack: sensor 320 pF, cable about 1 pF/cm
def run(c):
    n, pf = c; r = dict(case=n, pf=pf)
    m = ng(lib() + f"""Vi inj 0 PULSE(0 3.3 200n 3n 3n 20u 100u)
Ra inj d 10k
Rb d 0 1k
Cd d 0 5p
C1 d sig 1p
C2 d 0 2p
Cin sig 0 {C_IN + pf:.2f}p
Vr vr 0 {VREF}
X2 vr sig tia AMP
Rf tia sig {RF}
Cf tia sig {CF}
Cac tia cin 100n
Rac cin vr 10k
X3 vt cin cmp CMP
Vt vt 0 {VREF - .010 * 1 - .020}
Rh cmp hit 27
Ch hit 0 8p
.control
tran 1n 22u 0 1n
meas tran base find v(tia) at=190n
meas tran low min v(tia) from=200n to=5u
meas tran tlow when v(tia)={VREF - .02} fall=1
meas tran back when v(tia)={VREF - .005} rise=1
meas tran high max v(tia) from=20.1u to=22u
meas tran div max v(d)
meas tran tr when v(hit)=1.65 rise=1
meas tran tf when v(hit)=1.65 fall=1
.endc
.end
""", "inject_" + str(pf))
    r.update(down_mv=1e3 * (m["base"] - m["low"]), up_mv=1e3 * (m["high"] - m["base"]), div_v=m["div"], back_ns=1e9 * m.get("back", 0) - 200, hit_ns=1e9 * (m["tf"] - m["tr"]) if "tr" in m and "tf" in m else None); return r
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as x: R = list(x.map(run, CASES.items()))
    for r in R: print({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()})
    json.dump(R, open(os.path.join(OUT, "inject.json"), "w"), indent=1)
