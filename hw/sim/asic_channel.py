"""One channel of the proposed chip in the open GF180MCU process: input amplifier and sampling cell, with the foundry's transistor models (schematic level, no layout parasitics).
Input: PMOS common gate held by an amplifier, so the sensor sits at a settable voltage (the trim) and sees a low resistance. The current is mirrored into a load resistor: signal and dark current.
python sim/asic_channel.py [sweep]   needs PDK=<gf180mcu_fd_pr/models/ngspice>, ngspice 46 as NGSPICE -> out/tri/sim/asic_channel.json"""
import json, os, re, subprocess, sys, tempfile, numpy as np
fl = lambda d: {k: float(v) if isinstance(v, np.floating) else v for k, v in d.items()}
from concurrent.futures import ProcessPoolExecutor
PDK, NG = os.environ.get("PDK"), os.environ.get("NGSPICE", "ngspice"); QPE, CD = 36.8e-15, 320e-12
def run(body, corner="typical", temp=27):
    head = f"* asic\n.include {PDK}/design.spice\n.lib {PDK}/sm141064.spice {corner}\n.temp {temp}\n.option method=gear reltol=1e-4\n"
    with tempfile.TemporaryDirectory() as d:
        open(d + "/.spiceinit", "w").write("set ngbehavior=hsa\nset num_threads=1\n"); open(d + "/a.cir", "w").write(head + body.replace("@", d + "/"))
        p = subprocess.run([NG, "-b", "a.cir"], cwd=d, capture_output=True, text=True, timeout=110); o = p.stdout + p.stderr
        F = {f: np.loadtxt(d + "/" + f, skiprows=0) for f in os.listdir(d) if f.endswith(".txt") and os.path.getsize(d + "/" + f)}
        return o, F
P0 = dict(ib=.5, w1=200, wo=1500, it=1.2, rz=2, rl=2, ln=3, cl=1, lp=3)   # mA, um, um, mA, kohm, kohm, um (load transistors), pF, um (bias source)
def fe(p, vtrim=2.5, idark=0, npe=36):
    I0 = npe * QPE / 11e-9                                # 20 ns recovery, 9 ns light decay
    return f"""Vdd vdd 0 5
Vd3 v3 0 3.3
Vt vt 0 {vtrim}
Bs 0 in I = time>100n ? {I0}*(exp(-(time-100n)/20n)-exp(-(time-100n)/9n)) : 0
Iac 0 in dc {idark} ac 1
Cd in 0 {CD}
* bias of the input branch
Ib0 pb 0 {p['ib']/5}m
XB0 pb pb vdd vdd pfet_06v0 w=40u l={p['lp']}u nf=4
XB1 in pb vdd vdd pfet_06v0 w=200u l={p['lp']}u nf=20
* input device, own well
X1 d1 g in in pfet_06v0 w={p['w1']}u l=0.55u nf=40
* regulating amplifier
It0 pt 0 {p['it']/6}m
XT0 pt pt vdd vdd pfet_06v0 w=40u l=1u nf=4
XT1 tl pt vdd vdd pfet_06v0 w=240u l=1u nf=24
X3 g in tl tl pfet_06v0 w={p['wo']}u l=0.55u nf=20
X4 dm vt tl tl pfet_06v0 w={p['wo']}u l=0.55u nf=20
X5 g dm 0 0 nfet_06v0 w=60u l={p['ln']}u nf=6
X6 dm dm 0 0 nfet_06v0 w=60u l={p['ln']}u nf=6
Rz g dm {p['rz']}k
* mirror to the load
X7 d1 d1 0 0 nfet_03v3 w=60u l=0.5u nf=6
X8 out d1 0 0 nfet_03v3 w=60u l=0.5u nf=6
Rl v3 out {p['rl']}k
Cl out 0 {p['cl']}p
"""
def channel(a):
    p, corner, temp, vtrim, idark, npe, full = a; ctl = ".control\nop\nprint v(in) v(g) v(out) v(d1) i(vdd) i(vd3)\ntran 0.25n 1.2u 0 0.25n\nwrdata @t.txt v(out) v(in)\nac dec 20 1k 1g\nwrdata @z.txt vm(in) vm(out)\n"
    if full: ctl += "noise v(out) Iac dec 40 1k 1g\nsetplot noise1\nwrdata @n.txt onoise_spectrum\n"
    o, F = run(fe(p, vtrim, idark, npe) + ctl + ".endc\n.end\n", corner, temp); m = {k: float(v) for k, v in re.findall(r"^(\S+) = ([-+\d.e]+)", o, re.M)}
    if "t.txt" not in F: return dict(error=o[-900:])
    T = F["t.txt"]; t, v, vi = T[:, 0], T[:, 1], T[:, 3]; b = v[(t > 50e-9) & (t < 99e-9)].mean(); y = b - v; k = y.argmax(); pk = y[k]; r = y[:k + 1]; w = lambda f: np.interp(f * pk, r[t[:k + 1] > 99e-9], t[:k + 1][t[:k + 1] > 99e-9])
    aft = y[k:]; fall = t[k:][np.argmax(aft < .1 * pk)] - t[k]; Z = F["z.txt"]; f, z, h = Z[:, 0], Z[:, 1], Z[:, 3]
    out = dict(vtrim=vtrim, corner=corner, temp=temp, dark_uA=idark * 1e6, npe=npe, v_in=round(m["v(in)"], 3), v_out=round(m["v(out)"], 3), mW=round(-5e3 * m["i(vdd)"] - 3.3e3 * m["i(vd3)"], 2), peak_mV=round(1e3 * pk, 3), rise_ns=round(1e9 * (w(.9) - w(.1)), 1),
               peak_ns=round(1e9 * t[k] - 100, 1), fall_ns=round(1e9 * fall, 1), undershoot_pct=round(-100 * y[k:].min() / pk, 1), input_move_mV=round(1e3 * (vi.max() - vi[(t < 99e-9)].mean()), 1), z_1MHz=round(float(np.interp(1e6, f, z)), 1), z_max=round(float(z.max()), 1),
               z_peak_over_low=round(float(h.max() / h[0]), 2), f3_MHz=round(float(f[np.argmax(h < .707 * h[0])]) / 1e6, 1))
    if "n.txt" in F: n = F["n.txt"]; out["noise_uV"] = round(1e6 * float(np.sqrt(np.trapezoid(n[:, 1] ** 2, n[:, 0]))), 1); out["noise_pe"] = round(out["noise_uV"] / 1e3 / (pk * 1e3 / npe), 3)
    if "n.txt" in F:                                      # the same after summing samples: a 60 ns window minus the mean baseline of the 240 ns before it
        dt = .25e-9; u = np.arange(0, 1.19e-6, dt); yy = np.interp(u, t, y); W, Bn = 60e-9, 240e-9; c = np.concatenate([[0], np.cumsum(yy)]) * dt; k0 = int(90e-9 / dt); s1 = max(c[k0 + i + int(W / dt)] - c[k0 + i] for i in range(0, int(60e-9 / dt), 4)) / npe
        fr = n[:, 0]; H = W * np.sinc(fr * W) * np.exp(-1j * np.pi * fr * W) - W * np.sinc(fr * Bn) * np.exp(1j * np.pi * fr * Bn); out["sum_noise_pe"] = round(float(np.sqrt(np.trapezoid(n[:, 1] ** 2 * np.abs(H) ** 2, fr)) / s1), 3)
    return fl(out)
def cell(a):
    """Sampling cell: transmission gate and 10 x 10 um capacitor (0.209 pF from the foundry's 2 fF/um2 value; its own leak is negligible).
    gmin is set far below ngspice's default, which would otherwise swamp the real leakage. Follow the input, hold it, wait 1 ms with the input moved to the other end."""
    v, corner, temp, hold, gmin = (*a, 1e-18)[:5]; far = 2.6 if v < 1.5 else .4
    body = f"""Vd3 v3 0 3.3
Vin s 0 PWL(0 {far} 5n {far} 5.1n {v} 60n {v} 61n {far})
Rs s a 50
Vp ck 0 PWL(0 0 5n 0 5.1n 3.3 40n 3.3 40.1n 0)
Vn cb 0 PWL(0 3.3 5n 3.3 5.1n 0 40n 0 40.1n 3.3)
XN h ck a 0 nfet_03v3 w=2u l=0.28u nf=1
XP h cb a v3 pfet_03v3 w=4u l=0.28u nf=1
CH h 0 0.209p
* read-out follower
XF 0 h rd v3 pfet_03v3 w=4u l=0.5u nf=1
Ir v3 rd 5u
.ic v(h)={far}
.option gmin={gmin} abstol=1e-17
"""
    ctl = f".control\ntran 0.05n 100n 0 0.05n\nwrdata @t.txt v(h)\ntran 200n {hold} 0 200n\nwrdata @d.txt v(h)\n.endc\n.end\n"; o, F = run(body + ctl, corner, temp)
    if "t.txt" not in F: return dict(error=o[-900:])
    if F["t.txt"][-1, 0] < 99e-9 or len(F["d.txt"]) < 100:                # the run stopped early: try again with a little more of ngspice's helper conductance
        return cell((v, corner, temp, hold, 1e-16)) if gmin < 1e-16 else dict(error="stopped early")
    t, h = F["t.txt"].T; q = np.abs(h - v) < abs(far - v) * np.exp(-1); tau = t[np.argmax(q & (t > 5.1e-9))] - 5.1e-9; D = F["d.txt"]; held = float(np.interp(95e-9, t, h))
    return dict(v=v, corner=corner, temp=temp, tau_ns=round(1e9 * float(tau), 3), step_mV=round(1e3 * (held - float(np.interp(39e-9, t, h))), 2), droop_mV_per_ms=round(float(1e3 * (float(D[-1, 1]) - float(np.interp(1e-6, D[:, 0], D[:, 1]))) / ((D[-1, 0] - 1e-6) * 1e3)), 3))
if __name__ == "__main__":
    if sys.argv[1:] == ["one"]: print(channel((P0, "typical", 27, 2.5, 0, 36, True))); print(cell((1.5, "typical", 27, "1m"))); sys.exit()
    if sys.argv[1:] == ["sweep"]:
        J = [(dict(P0, wo=o, it=t, rz=z, ln=l, lp=q), 'typical', 27, 2.5, 0, 36, True) for o in (500, 1500) for t in (1.2, 2.4) for z in (2, 4) for l in (1, 3) for q in (1, 3)]
        with ProcessPoolExecutor(8) as X: R = list(X.map(channel, J))
        for j, r in sorted(zip(J, R), key=lambda q: q[1].get("sum_noise_pe", 9)): print(*{k: j[0][k] for k in ("wo", "it", "rz", "ln", "lp")}.items(), "|", {k: r.get(k) for k in ("noise_pe", "sum_noise_pe", "peak_mV", "rise_ns", "undershoot_pct", "z_1MHz", "z_max", "z_peak_over_low", "mW", "error")})
        sys.exit()
    T = "typical"; J = {"size": [(P0, T, 27, 2.5, 0, n, n == 36) for n in (1, 5, 15, 36, 100, 200, 300, 500, 800)], "trim": [(P0, T, 27, v, 0, 36, True) for v in (1.0, 1.25, 1.5, 2, 2.5, 3, 3.25, 3.5, 3.75, 4)],
        "dark": [(P0, T, 27, 2.5, i * 1e-6, 36, False) for i in (0, 1, 10, 30, 100)], "corner": [(P0, c, k, v, 0, 36, True) for c in (T, "ss", "ff", "sf", "fs") for k in (0, 27, 60) for v in (1.5, 3)],
        "trim_corner": [(P0, c, 27, v, 0, 36, True) for c in ("ss", "ff", "sf", "fs") for v in (2, 2.25, 2.5, 3.25, 3.5)]}
    K = [(v, c, k, "1m") for c, k in ((T, 27), (T, 60), ("ss", 60), ("ff", 60)) for v in (.8, 1.2, 1.6, 2.0, 2.4)]
    with ProcessPoolExecutor(10) as X: R = {k: X.map(channel, j) for k, j in J.items()}; C = X.map(cell, K); R = {k: list(v) for k, v in R.items()}; C = list(C)
    for k, v in R.items(): print("==", k); [print({a: b for a, b in x.items() if a not in ("mW", "undershoot_pct", "noise_uV") or k == "corner"}) for x in v]
    print("== cell"); [print(x) for x in C]
    o, F = run(fe(P0, 2.5, 0, 36) + ".control\ntran 0.5n 700n 0 0.5n\nwrdata @t.txt v(out)\n.endc\n.end\n"); w = F["t.txt"]
    json.dump(dict(design=P0, amplifier=R, cell=C, pulse=[[round(float(a) * 1e9, 1), round(float(b), 5)] for a, b in w[::4]]), open(os.path.dirname(os.path.abspath(__file__)) + "/../out/tri/sim/asic_channel.json", "w"), indent=1)
