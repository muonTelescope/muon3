"""openEMS: Wi-Fi pickup at the three amplifier inputs of the 84 x 54 mm board. Writes the openEMS XML itself (no Python bindings needed).
Model (mm, board frame, z = 0 at the board underside): FR4, solid L2 ground with the antenna cut-out, the ESP32 module's metal can,
a folded inverted-F antenna standing for the module's own PCB antenna, coax shields leaving the jacks, printed case lid, and
the three input traces with 50 ohm at the jack and a 50 ohm port at the amplifier. Voltages are scaled to 100 mW (+20 dBm) radiated+lost.
  python3 sim/tri_rf.py OUTDIR [nocable|nolid]      -> OUTDIR/rf.json   (DUMP=1: + OUTDIR/Ef.h5, the 2.44 GHz E field 2 mm above the board; needs numpy + the openEMS binary)"""
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]); VAR = sys.argv[2:]; os.makedirs(OUT, exist_ok=True)
B = json.load(open(HERE + "/../out/tri/board.json")); W, H, T, ZP = B["w"], B["h"], 1.6, 1.39; F0, FC = 2.44e9, 0.8e9; E0 = 8.854e-12
part = {p["ref"]: p for p in B["parts"]}; pads = lambda net: [p for p in B["pads"] if p["net"] == net]
xs, ys, zs = set(), set(), set(); cu, fr4, plastic, extra, NP = [], [], [], [], 0; f_ = lambda v: f"{v:.6g}"
def bx(a, b, pr): return f'<Box Priority="{pr}"><P1 X="{f_(a[0])}" Y="{f_(a[1])}" Z="{f_(a[2])}"/><P2 X="{f_(b[0])}" Y="{f_(b[1])}" Z="{f_(b[2])}"/></Box>'
def add(l, a, b, pr): l.append(bx(a, b, pr)); [s.update((p, q)) for s, p, q in zip((xs, ys, zs), a, b)]
def port(a, b, d, exc=False):      # lumped 50 ohm port along axis d
    global NP; NP += 1; n = NP; m = [(p + q) / 2 for p, q in zip(a, b)]; u0, u1, i0, i1 = m[:], m[:], list(a), list(b); u0[d], u1[d] = a[d], b[d]; i0[d] = i1[d] = m[d]; [s.update((p, q)) for s, p, q in zip((xs, ys, zs), a, b)]
    extra.append(f'<LumpedElement Name="r{n}" Direction="{d}" Caps="1" R="50"><Primitives>{bx(a, b, 12)}</Primitives></LumpedElement>')
    if exc: extra.append(f'<Excitation Name="e{n}" Type="0" Excite="{",".join("-1" if k == d else "0" for k in range(3))}"><Primitives>{bx(a, b, 12)}</Primitives></Excitation>')
    extra.append(f'<ProbeBox Name="ut{n}" Type="0" Weight="-1"><Primitives>{bx(u0, u1, 0)}</Primitives></ProbeBox><ProbeBox Name="it{n}" Type="1" Weight="1" NormDir="{d}"><Primitives>{bx(i0, i1, 0)}</Primitives></ProbeBox>'); return n
add(fr4, (0, 0, 0), (W, H, T), 1); a = B["antenna"]
add(cu, (.3, .3, ZP), (a["x0"], H - .3, ZP), 5); add(cu, (a["x0"], .3, ZP), (W - .3, a["y0"], ZP), 5); add(cu, (a["x0"], a["y1"], ZP), (W - .3, H - .3, ZP), 5)
u = part["U1"]; cx = 77.0; add(cu, (u["x0"] + 1, u["y0"] + 1, ZP), (cx, u["y1"] - 1, T + 3.1), 6)             # can, stitched to the plane
za, y0 = T + 0.8, u["y0"] + 1.5; xe = 83.2                                                                    # module board height
add(fr4, (cx, u["y0"], T), (84, u["y1"], za), 2)
add(cu, (cx, y0, za), (xe, y0 + .8, za), 8); add(cu, (cx + .8, y0 + 3.2, za), (xe, y0 + 4, za), 8)             # short, feed
L = float(os.environ.get("ARM", 14)); add(cu, (xe - .8, y0, za), (xe, y0 + L, za), 8); add(cu, (cx + 2.4, y0 + L - .8, za), (xe, y0 + L, za), 8); fold = float(os.environ.get("FOLD", 4)); add(cu, (cx + 2.4, y0 + L - fold, za), (cx + 3.2, y0 + L, za), 8)
ANT = port((cx, y0 + 3.2, za), (cx + .8, y0 + 4, za), 0, True); V = []
for k in range(3):
    ps = pads(f"SIG{k}"); j = next(p for p in ps if p["ref"] == f"J{k+2}"); o = min((p for p in ps if p["ref"].startswith("U")), key=lambda p: p["y"]); w = .2; xj, yj, xo, yo = (round(v, 1) for v in (j["x"], j["y"], o["x"], o["y"]))
    add(cu, (xj - w, yj, T), (xj + w, yo + w, T), 7); add(cu, (min(xj, xo) - w, yo - w, T), (max(xj, xo) + w, yo + w, T), 7)
    port((xj - w, yj, ZP), (xj + w, yj + 2 * w, T), 2); V.append(port((xo - w, yo - w, ZP), (xo + w, yo + w, T), 2))
    if "nocable" not in VAR: add(cu, (xj - .4, -28, T + 1), (xj + .4, yj - 1, T + 1.6), 6); add(cu, (xj - .4, yj - 2, ZP), (xj + .4, yj - 1, T + 1.6), 6)
if "nolid" not in VAR:
    g, t = .6, 2.0
    for p, q in (((-g - t, -10 - g - t, T + 5.4), (W + g + t, H + g + t, T + 7.6)), ((-g - t, -10 - g - t, -6.4), (W + g + t, H + g + t, -4)), ((-g - t, -12.6, -4), (-g, H + g + t, T + 5.4)), ((W + g, -12.6, -4), (W + g + t, H + g + t, T + 5.4)), ((-g, H + g, -4), (W + g, H + g + t, T + 5.4))): add(plastic, p, q, 0)
M = 22; xs.update((-M, W + M)); ys.update((-28, H + M)); zs.update((-M, T + 7.6 + M))
def lines(s, mx, tol):
    o = []
    for v in sorted(s):
        if not o or v - o[-1] >= tol: o.append(v)
    r = [o[0]]
    for p, q in zip(o, o[1:]): n = max(1, math.ceil((q - p) / mx)); r += [p + (q - p) * i / n for i in range(1, n + 1)]
    return r
if os.environ.get("DUMP"): zd = T + 2; zs.add(zd); extra.append(f'<DumpBox Name="Ef" DumpType="10" DumpMode="2" FileType="1"><FD_Samples>{F0:.6g}</FD_Samples><Primitives>{bx((-M, -28, zd), (W + M, H + M, zd), 0)}</Primitives></DumpBox>')
X, Y, Z = lines(xs, 1.2, .15), lines(ys, 1.2, .15), lines(zs, 1.6, .18); wf = 2 * math.pi * F0 * E0; J = lambda v: ",".join(f_(q) for q in v)
mt = lambda n, e, td, pr: f'<Material Name="{n}"><Property Epsilon="{e}" Kappa="{f_(wf * e * td)}"/><Primitives>{"".join(pr)}</Primitives></Material>'
open(OUT + "/m.xml", "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<openEMS><FDTD NumberOfTimesteps="60000" endCriteria="3e-4" f_max="{F0 + FC}" OverSampling="4"><Excitation Type="0" f0="{F0}" fc="{FC}"/><BoundaryCond xmin="MUR" xmax="MUR" ymin="MUR" ymax="MUR" zmin="MUR" zmax="MUR"/></FDTD><ContinuousStructure CoordSystem="0"><Properties>{mt("FR4", 4.3, .02, fr4)}{mt("ABS", 2.8, .01, plastic)}<Metal Name="cu"><Primitives>{"".join(cu)}</Primitives></Metal>{"".join(extra)}</Properties><RectilinearGrid DeltaUnit="0.001" CoordSystem="0"><XLines>{J(X)}</XLines><YLines>{J(Y)}</YLines><ZLines>{J(Z)}</ZLines></RectilinearGrid></ContinuousStructure></openEMS>')
print("cells", round(len(X) * len(Y) * len(Z) / 1e6, 2), "M", flush=True)
r = subprocess.run(["openEMS", "m.xml", "--engine=multithreaded", f"--numThreads={os.environ.get('NT', 3)}"], cwd=OUT, capture_output=True, text=True); open(OUT + "/log", "w").write(r.stdout + r.stderr)
f = np.linspace(2.0e9, 3.0e9, 101)
def ft(n): d = np.loadtxt(f"{OUT}/{n}", comments="%"); return 2 * (d[1, 0] - d[0, 0]) * (np.exp(-2j * np.pi * np.outer(f, d[:, 0])) @ d[:, 1])
u, i = ft(f"ut{ANT}"), ft(f"it{ANT}"); i = i if (u * i.conj()).real[50] > 0 else -i; p = .5 * (u * i.conj()).real; zin = u / i; s11 = 20 * np.log10(abs((zin - 50) / (zin + 50))); b = (f > 2.40e9) & (f < 2.485e9)
res = dict(variant=VAR, cells=len(X) * len(Y) * len(Z), s11_band=[round(float(v), 1) for v in s11[b][::4]], fmin_GHz=round(float(f[np.argmin(s11)] / 1e9), 2), mV_at_100mW=[round(float((abs(ft(f"ut{n}")) * np.sqrt(.1 / p))[b].max() * 1e3), 1) for n in V])
json.dump(res, open(OUT + "/rf.json", "w")); print(res)
