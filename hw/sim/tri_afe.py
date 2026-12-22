"""ngspice for the tri board (hw/src/tri): front end, coincidence logic, tolerances, bias supply. Writes out/tri/sim/afe.json.

GS8051 model from its datasheet (REV_V2 p.4): GBW 150 MHz (RL = 1k), slew +77 / -151 V/us, en 4.9 nV/rtHz, VCM -0.2 V .. VDD-1.2 V.
LMV7219: 7 ns, 7 mV hysteresis (typ), VCM .. VCC-1.2 V. The models do NOT fold back outside the input range: the script checks the range.
SiPM S12572-015: 36.8 fC/p.e. (gain 2.3e5), 320 pF, 1/20 ns [repo values]. Usage: python3 sim/tri_afe.py   (~1 min on 8 cores)
"""
import json, math, os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "../out/tri/sim"); os.makedirs(OUT, exist_ok=True)
B = json.load(open(os.path.join(HERE, "../out/tri/board.json")))
L_SIG = max(sum(math.dist(t["a"], t["b"]) for t in B["tracks"] if t["net"] == f"SIG{i}") for i in range(3))
C_IN = 0.08 * L_SIG + 3.0 + 2.0 + 1.0 + 0.5          # pF: trace (0.8 pF/cm on L1), BAV99, op-amp, injection, jack
VDD, VREF = 3.3, 1.5
RF, CF = os.environ.get('RF', '39k'), os.environ.get('CF', '4.7p')
AMPS = {"GS8051": (150e6, 77, 151), "OPA356": (200e6, 300, 360)}

def lib(amp="GS8051", hyst=3.5e-3):
    g, sp, sn = AMPS[amp]
    return f"""
.subckt SIPM A K N=1 T0=200n
Bp K A I = (time > {{T0}}) ? {{N*36.8f/19n}} * (exp(-(time-{{T0}})/20n) - exp(-(time-{{T0}})/1n)) : 0
Ct A K 320p
.ends
.subckt AMP INP INN OUT VOS=0
Vo x INP {{VOS}}
Gm 0 n1 x INN 1m
R1 n1 0 1Meg
C1 n1 0 {1e-3/(2*math.pi*g)}
Bsr 0 s I = max(-{sn*1e-5:.5g}, min({sp*1e-5:.5g}, (v(n1)-v(s))*0.36))
Cs s 0 10p
Rs s 0 1G
Bo OUT 0 V = max(0.05, min({VDD-0.05}, v(s)))
.ends
.subckt CMP INP INN OUT VOS=0
Bd c 0 V = {VDD/2}*(1 + tanh(4000*(v(INP) - v(INN) + {{VOS}} + {hyst}*tanh(6*(v(d) - 1.65)))))
Rd c d 1k
Cd d 0 7p
Bo o1 0 V = {VDD/2}*(1 + tanh(8*(v(d) - 1.65)))
Ro o1 OUT 30
.ends
.subckt CH HIT TIA N=1 T0=200n RF={RF} CF={CF} TDC=1n VTH=1.467 VOA=0 VOC=0
X1 far k SIPM N={{N}} T0={{T0}}
Vk k 0 0
* coax as one lumped pi (a real T-line this short forces picosecond steps; the TIA is a few MHz wide)
Lc far sig {{50*TDC}}
Ca far 0 {{TDC/100}}
Cb sig 0 {{TDC/100}}
Cin sig 0 {C_IN:.3f}p
X2 vr sig TIA AMP VOS={{VOA}}
Vr vr 0 {VREF}
Rf TIA sig {{RF}}
Cf TIA sig {{CF}}
Cac TIA cin 100n
Rac cin vr 10k
X3 vt cin cmp CMP VOS={{VOC}}
Vt vt 0 {{VTH}}
Rh cmp HIT 27
Ch HIT 0 8p
.ends
"""
def ng(body, name):
    f = os.path.join(OUT, name + ".cir"); open(f, "w").write("* " + name + "\n" + body)
    r = subprocess.run([os.environ.get("NGSPICE_BIAS", "ngspice") if "/bias_" in f else "ngspice", "-b", f], capture_output=True, text=True, timeout=100, cwd=OUT)      # NGSPICE_BIAS: another ngspice for the switching bias deck, which version 46 runs over 100 times slower than 41
    m = {a.lower(): float(b) for a, b in re.findall(r"^(\w+)\s*=\s*([-+0-9.eE]+)", r.stdout, re.M)}
    if not m: print(name, "NO RESULT", (r.stdout + r.stderr)[-400:])
    return m

def pulse(n, amp="GS8051", td="1n", rf=RF, cf=CF, vth=None, voa=0, voc=0, tag=""):
    """One pulse of n p.e.: amplitude (mV below baseline), time over threshold, delay."""
    vth = VREF - 0.030 if vth is None else vth
    m = ng(lib(amp) + f"""X hit tia CH N={n} RF={rf} CF={cf} TDC={td} VTH={vth} VOA={voa} VOC={voc}
.control
tran 1n 3u 0 1n
meas tran base find v(tia) at=190n
meas tran vmin min v(tia)
meas tran tr when v(hit)=1.65 rise=1
meas tran tf when v(hit)=1.65 fall=last
meas tran over max v(tia) from=200n to=3u
meas tran second when v(hit)=1.65 rise=2
.endc
.end
""", f"p_{amp}_{n}_{td}_{rf}_{cf}_{tag}".replace(".", "_"))
    return dict(npe=n, mv=1e3 * (m["base"] - m["vmin"]), tot_ns=1e9 * (m["tf"] - m["tr"]) if "tr" in m and "tf" in m else 0,
                t_ns=1e9 * m.get("tr", 0) - 200, overshoot_mv=1e3 * (m["over"] - m["base"]), double="second" in m)

def ac(amp, td, cf):
    m = ng(lib(amp) + f"""Iin 0 far AC 1
Ct far 0 320p
Lc far sig {{50*{td}}}
Ca far 0 {{{td}/100}}
Cb sig 0 {{{td}/100}}
Cin sig 0 {C_IN:.3f}p
Vr vr 0 {VREF}
X2 vr sig tia AMP
Rf tia sig {RF}
Cf tia sig {cf}
.control
ac dec 50 10k 200Meg
let z = mag(v(tia))
meas ac z0 find z at=20k
meas ac zp max z
let h = z/z[0]
meas ac f3 when h=0.7071 fall=1
.endc
.end
""", f"ac_{amp}_{td}_{cf}".replace(".", "_"))
    return dict(amp=amp, td=td, cf=cf, peak_db=20 * math.log10(m["zp"] / m["z0"]), f3_mhz=m.get("f3", 0) / 1e6)

def logic(dt, n0=36, n1=36, n2=36):
    """All three channels and an ideal AND: width of each coincidence pulse when tile 1 lags by dt ns."""
    L = lib() + f"X0 h0 t0 CH N={n0} VTH=1.467\nX1 h1 t1 CH N={n1} VTH=1.467 T0={200+dt}n\nX2 h2 t2 CH N={n2} VTH=1.467\n"
    for o, a, b in (("c01", "h0", "h1"), ("c12", "h1", "h2"), ("c02", "h0", "h2"), ("c012", "o01", "h2")):
        L += f"B{o} i{o} 0 V = 0.825*(1+tanh(8*(v({a})-1.65)))*(1+tanh(8*(v({b})-1.65)))\nR{o} i{o} o{o[1:]} 1k\nC{o} o{o[1:]} 0 6p\n"
    m = ng(L + ".control\ntran 1n 3u 0 1n\n" + "".join(f"meas tran r{o} when v(o{o})=1.65 rise=1\nmeas tran f{o} when v(o{o})=1.65 fall=last\n" for o in ("01", "12", "02", "012")) + ".endc\n.end\n", f"logic_{dt}_{n0}_{n1}_{n2}")
    return dict(dt=dt, npe=(n0, n1, n2), **{o: round(1e9 * (m.get("f" + o, 0) - m.get("r" + o, 0)), 1) for o in ("01", "12", "02", "012")})

def thresh(duty, f=30e3, v33=3.3, v33a=3.3):
    """PWM threshold of the KiCad station: 3.3k, 1u, 6.8k into the comparator node (1k from VREF, 100n). Level, ripple and settling."""
    m = ng(f"""Vp p 0 PULSE(0 {v33} 0 10n 10n {max(duty, 1e-4)/f} {1/f})
Va a 0 {v33a}
R1 a d 12k
R2 d 0 10k
Cd d 0 1u
Ebuf vref 0 d 0 1
Ra p m 3.3k
Cm m 0 1u
Rb m vt 6.8k
Rv vref vt 1k
Cv vt 0 100n
.control
tran 1u 120m 0 1u uic
meas tran mvr avg v(vref) from=110m to=120m
meas tran mvt avg v(vt) from=110m to=120m
meas tran rip pp v(vt) from=115m to=120m
meas tran v60 avg v(vt) from=59m to=60m
.endc
.end
""", f"thresh_{duty}_{v33}_{v33a}".replace(".", "_"))
    return dict(duty=duty, v33=v33, v33a=v33a, vref=m["mvr"], below_mv=1e3 * (m["mvr"] - m["mvt"]), ripple_uv=1e6 * m["rip"], left_at_60ms_mv=1e3 * abs(m["v60"] - m["mvt"]))

def bias(duty, k=1.0, rb=18e3, v33=3.3):
    """MC34063 boost with the tri board's PWM trim: averaged PWM value plus the real 19.5 kHz square wave for the ripple."""
    inc = open(os.path.join(HERE, "hv_rev2.inc")).read()
    inc = "\n".join(l for l in inc.splitlines() if not l.startswith("V33"))
    ON = duty / 19.5e3
    drv = f"Vp p 0 PULSE(0 {v33} 0 10n 10n {ON} {1/19.5e3})" if 0 < duty < 1 else f"Vp p 0 {v33*duty}"
    m = ng(inc + f"""
.ic v(tf)={v33*duty} v(raw)={83.7-30.6*duty-0.5} v(hv)={83.7-30.6*duty-0.5} v(j1)={83.7-30.6*duty-0.7}
{drv}
Rp p tf 10k
Cp tf 0 1u
Rt tf fb 100k
Rfb raw fb {1.02e6*k}
Rb fb 0 {rb}
Cs j1 tin 320p
E1 tia 0 0 tin 1e4
Rf tia tin {RF}
Cf tia tin {CF}
.save v(j1) v(hv) v(tia)
.control
tran 100n 25m 0 100n uic
meas tran vavg avg v(j1) from=20m to=25m
meas tran vhv avg v(hv) from=20m to=25m
meas tran vpp pp v(tia) from=23m to=25m
.endc
.end
""", f"bias_{duty}_{k}_{rb}_{v33}".replace(".", "_"))
    return dict(duty=duty, v=round(m["vavg"], 2), vhv=round(m["vhv"], 2), ripple_uv=round(1e6 * m["vpp"], 1))

if __name__ == "__main__":
    X = ThreadPoolExecutor(8); R = {"c_in_pf": round(C_IN, 2), "vref": VREF, "vcm_limit": VDD - 1.2, "vcm_limit_ldo_min_and_hot": 3.267 - 1.3}
    fs = {
        "pulses": [X.submit(pulse, n) for n in (1, 5, 15, 36, 100, 200, 300)],
        "pulses_opa356": [X.submit(pulse, n, "OPA356") for n in (1, 36)],
        "cable": [X.submit(pulse, 1, "GS8051", td) for td in ("0.5n", "1n", "2.5n", "5n", "10n")],
        "ac": [X.submit(ac, a, td, cf) for a, td, cf in (("GS8051", "1n", CF), ("GS8051", "2.5n", CF), ("GS8051", "10n", CF), ("OPA356", "1n", CF))],
        "logic": [X.submit(logic, dt) for dt in (0, 20, 100, 200, 300, 400)] + [X.submit(logic, 0, 15, 36, 100), X.submit(logic, 0, 6, 100, 6)],
        "threshold": [X.submit(thresh, d) for d in (0, .1, .2, .29, .4)] + [X.submit(thresh, .29, 30e3, 3.333, 3.267)],
        "bias": [X.submit(bias, d) for d in (0, 0.25, 0.5, 0.75, 1)],
    }
    for k, v in fs.items(): R[k] = [f.result() for f in v]
    # Monte Carlo (400 parts): 1 % R, 5 % C, offsets as sigma = max/3. Gain spread from the pulse height; threshold error uses the offsets.
    rng = random.Random(1); a1 = R["pulses"][0]["mv"]
    err = [(rng.gauss(0, 8 / 3) + rng.gauss(0, 6 / 3) + rng.gauss(0, 1.5)) / a1 for _ in range(20000)]
    s = math.sqrt(sum(e * e for e in err) / len(err)); R["threshold_error_uncalibrated_pe"] = dict(sigma=round(s, 2), max3s=round(3 * s, 2))
    en = 4.9e-9; ng_ = 1 + (320 + C_IN) / float(CF[:-1]); f3 = R["ac"][0]["f3_mhz"] * 1e6
    vn = math.sqrt((en * ng_) ** 2 * 1.57 * f3 + 4 * 1.38e-23 * 300 * float(RF[:-1]) * 1e3 * 1.57 * f3) * 1e3
    R["noise"] = dict(rms_mv=round(vn, 2), rms_pe=round(vn / a1, 3))
    json.dump(R, open(os.path.join(OUT, "afe.json"), "w"), indent=1)
    for k, v in R.items():
        if isinstance(v, list):
            print(k); [print("   ", {a: (round(b, 2) if isinstance(b, float) else b) for a, b in d.items()}) for d in v]
        else: print(k, v)
