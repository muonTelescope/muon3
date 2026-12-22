"""(1) Amplifier answer to one converter edge, per fF of stray capacitance and per uV induced in the input loop. (2) A per-tile bias trim: an NPN pulls current through that tile's existing 47k.
  python3 sim/tri_trim.py -> out/tri/sim/trim.json"""
import json, os
import tri_afe as A
from concurrent.futures import ThreadPoolExecutor as T
def edge(kind, val, tr=25e-9, sw=69.7, hold=2.6e-7):
    ch = A.lib()
    if kind == "cap": src = f"Vs s 0 PULSE(0 {sw} 300n {tr} {tr} {hold} 1)\nCs s x.sig {val}f"
    else: ch = ch.replace("Vk k 0 0", f"Vk k 0 PULSE(0 {val}u 300n {tr} {tr} {hold} 1)"); src = ""      # HV_SW steps from about 0 to 69.7 V for the 0.26 us the coil empties
    m = A.ng(ch + f"X hit tia CH N=0 VTH=1.45\n{src}\n.control\ntran 0.5n 2u 0 0.5n\nmeas tran b find v(tia) at=290n\nmeas tran lo min v(tia) from=290n to=2u\nmeas tran hi max v(tia) from=290n to=2u\n.endc\n.end\n", f"edge_{kind}_{val}_{tr}".replace(".", "_"))
    return kind, val, tr, round((m["b"] - m["lo"]) / 4.89e-3, 4), round((m["hi"] - m["b"]) / 4.89e-3, 4)
def trim(duty, temp=25, v33=3.3):
    on = duty / 19.5e3; drv = f"Vp p 0 PULSE(0 {v33} 0 10n 10n {on} {1/19.5e3})" if 0 < duty < 1 else f"Vp p 0 {v33*duty}"; vb = v33 * duty; ic = max(0, vb - .62) / 22e3
    m = A.ng(f""".temp {temp}
.model N5551 NPN(IS=2.5e-15 BF=120 VAF=100 CJC=4p CJE=20p TF=0.4n BVCEO=160 XTB=1.5 EG=1.11)
Vhv hv 0 74
Rj hv j {47e3}
Cj j 0 100n IC={74-47e3*ic}
Id j 0 0.3u
{drv}
Rp p b 10k
Cb b 0 1u IC={vb}
Q1 j b e N5551
Re e 0 22k
Cs j tin 320p
E1 tia 0 0 tin 1e4
Rf tia tin 39k
Cf tia tin 4.7p
.control
tran 200n 60m 0 200n uic
meas tran v avg v(j) from=50m to=60m
meas tran pp pp v(tia) from=55m to=60m
.endc
.end
""", f"trim_{duty}_{temp}_{v33}".replace(".", "_")); return dict(duty=duty, temp_c=temp, v33=v33, tile_v=round(m["v"], 3), noise_pe=float(f"{m['pp']/4.89e-3:.2g}"))
if __name__ == "__main__":
    with T(6) as X:
        e = list(X.map(lambda a: edge(*a), [("cap", v, tr) for v in (.05, .5, 5) for tr in (10e-9, 25e-9)] + [("emf", v, 25e-9) for v in (10, 100, 1000)])); t = list(X.map(lambda a: trim(*a), [(0,), (.25,), (.5,), (.75,), (1,), (.5, 0), (.5, 45), (.5, 25, 3.333)]))
    json.dump(dict(edge=e, trim=t), open(os.path.join(A.OUT, "trim.json"), "w"), indent=1); [print(r) for r in e + t]
