"""The bias converter's switching edges with published part models instead of ideal ones.
Transistor: Diodes Inc. BSS123Z model v1.0M (2016). Diodes: BAV21 (Philips, 1990) and 1N4148 parameters from public libraries. Controller: only its output stage, a Darlington follower fed from 5 V, switched off through 20 ohm; its timing is imposed. Strays are estimates: 12 pF across the coil, 15 nH + 0.1 ohm in the switch loop, 4 pF of copper at the switch node.
Imposed on-time = the time to reach the 136 mA current limit.   python3 sim/tri_switch.py [ngspice ...] -> out/tri/sim/switch.json"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../out/tri/sim"); os.makedirs(OUT, exist_ok=True)
DIO = {"LL4148": ".model DX D(IS=2.52n RS=.568 N=1.752 CJO=4p M=.4 TT=20n BV=100 IBV=100u)", "BAV21WS": ".model DX D(IS=4.31n RS=.491 N=2 BV=266 IBV=100n CJO=1.5p VJ=.65 M=.233 TT=43.2n)"}
def deck(dio, raw, vto, vcc, ton):
    return f"""converter edges
Vcc vcc 0 {vcc}
* controller output: Darlington follower, base pulled up by a current and down by a transistor
Ib vcc b DC 0 PULSE(0 2m 1u 50n 50n {ton} 14.1u)
Qd vcc b e1 QN
Qo vcc e1 drv QO
Rbe e1 drv 100
Soff b 0 ck 0 SOFF
Vck ck 0 PULSE(1 0 1u 50n 50n {ton} 14.1u)
Cb b 0 5p
Vcl vcl 0 {vcc - .85}
D1 b vcl DCL $ the base cannot rise above about 0.2 V below the supply
Rdrv drv 0 1k
Rg drv g 330
X1 d g s BSS123Z
Ls s 0 5n
Ld sw d 10n
Rs vcc ipk 2.2
L1 ipk a 150u
Rl a sw 2.4
Cl ipk sw 12p
Csw sw 0 4p
Dx sw kr DX
Lk kr rawx 5n
Resr rawx c1 20m
C1 c1 0 .44u IC={raw}
Rld c1 0 680k
{DIO[dio]}
.model QN NPN(BF=75 IS=1e-15 CJC=2p CJE=3p TF=1n TR=50n RB=50)
.model QO NPN(BF=75 IS=3e-14 RC=.45 RB=1 CJC=8p CJE=10p TF=2n TR=100n)
.model DCL D(IS=1e-14 RS=1)
.model SOFF SW(RON=20 ROFF=1meg VT=.5 VH=.1)
.SUBCKT BSS123Z 10 20 30
M1 1 2 3 3 NM L=1E-006 W=1E-006
RD 10 1 2.298
RS 30 3 0.001
RG 20 2 17
CGS 2 3 5.7E-011
EGD 12 0 2 1 1
VFB 14 0 0
FFB 2 1 VFB 1
CGD 13 14 1E-011
R1 13 0 1
D1 12 13 DLIM
DDG 15 14 DCGD
R2 12 15 1
D2 15 0 DLIM
DSD 3 10 DSUB
.MODEL NM NMOS LEVEL=3 VMAX=5.378E+005 ETA=0.001 VTO={vto} TOX=6E-008 NSUB=1E+016 KP=1.58 U0=400 KAPPA=10
.MODEL DCGD D CJO=1.2E-011 VJ=0.8 M=0.6
.MODEL DSUB D IS=1.847E-009 N=1.638 RS=0.1103 BV=115 CJO=1E-011 VJ=0.7586 M=0.6096
.MODEL DLIM D IS=0.0001
.ENDS
.options method=gear reltol=1e-3 abstol=1e-9
.ic v(sw)={vcc} v(rawx)={raw} v(kr)={raw}
.tran 2n 58u 0 4n uic
.control
run
let ug=v(g)-v(s)
let uds=v(d)-v(s)
let udr=v(kr)-v(sw)
let pq=uds*i(Ld)
meas tran vgs MAX ug from=40u to=58u
meas tran vds_peak MAX uds from=2u to=58u
meas tran d_rev MAX udr from=2u to=58u
meas tran ipk MAX i(L1) from=2u to=58u
meas tran d_rev_i MIN i(Lk) from=2u to=58u
meas tran vds_on FIND uds AT={43.3e-6 + ton - 0.3e-6:.4e}
meas tran i_on FIND i(L1) AT={43.3e-6 + ton - 0.3e-6:.4e}
meas tran eq INTEG pq from=43.2u to=57.3u
meas tran toff TRIG ug VAL=2.5 FALL=4 TARG uds VAL=40 RISE=4
.endc
.end
"""
def run(a):
    ng, dio, raw, vto, vcc, ton = a; f = f"{OUT}/sw_{os.path.basename(os.path.dirname(os.path.dirname(ng)) or 'ng')}_{dio}_{raw}_{vto}_{vcc}.cir"; open(f, "w").write(deck(dio, raw, vto, vcc, ton))
    r = subprocess.run([ng, "-b", f], capture_output=True, text=True, timeout=110); m = {k: float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-\d.e+]+)", r.stdout, re.M)}; os.remove(f)
    if "vgs" not in m: return dict(sim=ng, diode=dio, error=(r.stdout + r.stderr)[-500:])
    return dict(sim=ng.split("/")[-3], diode=dio, raw_V=raw, vth_V=vto, vcc=vcc, gate_V=round(m["vgs"], 2), Ipeak_mA=round(m["ipk"] * 1e3), Ron=round(m["vds_on"] / m["i_on"], 1) if m.get("i_on") else None, vds_peak=round(m["vds_peak"], 1), diode_reverse=round(m["d_rev"], 1),
                recovery_mA=round(-m["d_rev_i"] * 1e3), uJ_per_cycle=round(m["eq"] * 1e6, 2))
if __name__ == "__main__":
    C = [(g, d, raw, vto, vcc, 4.6e-6) for g in sys.argv[1:] or ["ngspice"] for d, raw, vto, vcc in (("LL4148", 83.7, 1.75, 5), ("BAV21WS", 83.7, 1.75, 5), ("BAV21WS", 95, 1.75, 5), ("BAV21WS", 83.7, 2.6, 5), ("BAV21WS", 83.7, 2.6, 4.75), ("BAV21WS", 53, 1.75, 5))]
    with ThreadPoolExecutor(6) as X: R = list(X.map(run, C))
    json.dump(R, open(OUT + "/switch.json", "w"), indent=1); [print(r) for r in R]
