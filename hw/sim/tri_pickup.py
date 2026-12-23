"""Pickup from the bias converter into the amplifier inputs, with and without shields. Reads out/tri/board.json.
Electric: 3-D Laplace solve (0.25 mm grid) for the stray capacitance from HV_SW copper, diode and inductor body to each SIG net, over the solid ground plane 0.21 mm below.
Magnetic: inductor as a vertical dipole over a perfect plane (image method); EMF is the integral of dA/dt along the real input path (jack, SIG copper, bias capacitor).
  python3 sim/tri_pickup.py   -> out/tri/sim/pickup.json   needs numpy + scipy (run on Chimera, fem env)
Assumed, not measured: winding body at 50 % of the switch swing (100 % = upper bound), 40 turns, 1.5 mm gap between pole faces, leakage fraction as listed. Left out: other parts, case, tile wiring, ground bounce."""
import json, math, os
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(H + "/../out/tri/board.json")); D = .25; X0, X1, Y1 = 8., B["w"], 26.; Y0 = -6.
ZE = np.r_[-.21, -.105, 0, .125, .25, np.arange(.5, 4.01, .25), 4.4, 5, 5.8, 7, 8.6, 11, 14, 18]        # cell edges, mm; copper is the first cell layer above z = 0
x, y, z = np.arange(X0 + D / 2, X1, D), np.arange(Y0 + D / 2, Y1, D), (ZE[1:] + ZE[:-1]) / 2; dz = np.diff(ZE); NX, NY, NZ = len(x), len(y), len(z); XX, YY = np.meshgrid(x, y); TOP = 2; E0 = 8.854e-3  # fF/um -> fF/mm x1e3 below
def inside(P):
    m = np.zeros(XX.shape, bool); a = P[-1]
    for b in P: m ^= ((a[1] > YY) != (b[1] > YY)) & (XX < (b[0] - a[0]) * (YY - a[1]) / ((b[1] - a[1]) or 1e-12) + a[0]); a = b
    return m
def copper(net):
    m = np.zeros(XX.shape, bool)
    for t in B["tracks"]:
        if t["net"] == net and t["layer"] == 0:
            (ax, ay), (bx, by) = t["a"], t["b"]; dx, dy = bx - ax, by - ay; u = np.clip(((XX - ax) * dx + (YY - ay) * dy) / max(dx * dx + dy * dy, 1e-12), 0, 1); m |= np.hypot(XX - ax - u * dx, YY - ay - u * dy) <= max(t["w"] / 2, D * .55)
    for p in B["pads"]:
        if p["net"] == net and p["layer"] != "bottom": m |= inside(p["poly"])
    return m
box = lambda x0, y0, x1, y1: (XX > x0) & (XX < x1) & (YY > y0) & (YY < y1)
CAN = (57.4, 4.2, 68.2, 13.4)       # over Q1, L1 and the switch side of D2; its lid is at 3 mm, 0.25 mm gap at the board
AMP = [(cx - .2, 6., cx + 6.8, 12.6) for cx in B["jack_x"]]
def cap(a):
    name, frac, shield = a; F = np.zeros((NZ, NY, NX), np.int8)       # 0 free, 1 fixed at 0 V, 2 switch node, 3 inductor body, 4..6 SIG
    for q in B["pours"]:
        if q["net"] == "GND" and q["layer"] == 0:
            m = inside(q["poly"])
            for h in q["holes"]: m &= ~inside(h)
            F[TOP][m] = 1
    for i in range(3):
        F[TOP][copper(f"SIG{i}")] = 4 + i; j = B["jack_x"][i]; F[TOP:8][:, np.hypot(XX - j, YY - 3) < .3] = 4 + i; ring = abs(np.hypot(XX - j, YY - 3) - 1.) < .2; F[TOP:8][:, ring] = 1
    F[TOP][copper("HV_SW")] = 2; hz = lambda a_, b_: np.where((z > a_) & (z < b_))[0]
    for k in hz(.1, 1.8): F[k][box(62.8, 7.9, 66.8, 11.9)] = 3
    for k in hz(.1, 1.4): F[k][box(62., 5.2, 63.6, 6.6)] = 2
    def can(b):
        for k in hz(.2, 3.25):
            lid = z[k] > 3.; w = box(*b); inn = box(b[0] + .3, b[1] + .3, b[2] - .3, b[3] - .3); F[k][w if lid else (w & ~inn)] = 1
    if shield == "converter can": can(CAN)
    if shield == "fence":
        for k in hz(-.0, 3.25): F[k][box(55.3, 1., 55.65, 20.)] = 1
    if shield == "amplifier cans": [can(b) for b in AMP]
    if shield == "PETG liner, conductive skin": F[z > 4.65] = 1           # hw/case/cover: grounded skin 4.75 mm above the board
    n = F.size; V = np.zeros(F.shape); V[F == 2] = 1; V[F == 3] = frac; free = F == 0; idx = -np.ones(F.shape, int); idx[free] = np.arange(free.sum()); N = free.sum()
    er = np.where(z < 0, 4.2, np.where((z > .25) & (z < 4.65) & (shield or "").startswith("PETG"), 2.9, 1.));      # PETG everywhere above the parts: an upper bound, the pockets hold air
    gx = er * dz; gz = D * D / (dz[1:] / 2 / er[1:] + dz[:-1] / 2 / er[:-1]); gb = D * D / (dz[0] / 2 / er[0]); I, J, G, diag, rhs = [], [], [], np.zeros(F.shape), np.zeros(F.shape)
    for ax, g in ((2, gx[:, None, None]), (1, gx[:, None, None]), (0, gz[:, None, None])):
        lo = [slice(None)] * 3; hi = lo[:]; lo[ax] = slice(None, -1); hi[ax] = slice(1, None); lo, hi = tuple(lo), tuple(hi); W = np.broadcast_to(g, V[lo].shape)
        diag[lo] += W; diag[hi] += W; rhs[lo] += np.where(free[hi], 0, W * V[hi]); rhs[hi] += np.where(free[lo], 0, W * V[lo]); k = free[lo] & free[hi]; I.append(idx[lo][k]); J.append(idx[hi][k]); G.append(W[k])
    diag[0] += gb; I, J, G = map(np.concatenate, (I, J, G)); d = diag[free]; A = sp.csr_matrix((np.r_[-G, -G, d], (np.r_[I, J, np.arange(N)], np.r_[J, I, np.arange(N)])), (N, N)); P = sp.diags(1 / d)
    v, info = sl.cg(A, rhs[free], rtol=1e-8, maxiter=6000, M=P); V[free] = v; out = []
    for i in range(3):
        q = 0.
        for ax, g in ((2, gx[:, None, None]), (1, gx[:, None, None]), (0, gz[:, None, None])):
            lo = [slice(None)] * 3; hi = lo[:]; lo[ax] = slice(None, -1); hi[ax] = slice(1, None); lo, hi = tuple(lo), tuple(hi); f = np.broadcast_to(g, V[lo].shape) * (V[hi] - V[lo]); s = F == 4 + i; q += f[s[lo] & ~s[hi]].sum() - f[s[hi] & ~s[lo]].sum()
        out.append(round(float(q) * 8.854, 5))      # fF per volt on the switch node
    return dict(case=name, body=frac, shield=shield, cg=int(info), cells=int(N), fF=out)
def mutual(i, leak=1., h=.9, turns=40, gap=1.5):
    """volts induced per volt across the inductor in the loop jack centre -> SIG copper -> amplifier, closed by the jack shell, the bias capacitor and the plane"""
    cx = B["jack_x"][i]; S = [(53.18 - 52.5 + cx, 3., 1.2), (cx, 3., .1), (cx, 4.53, .02), (cx + .68, 4.8, .02), (cx + .68, 7.8, .02), (cx + .71, 9.12, .02), (cx + 1.15, 9.56, .02), (cx + 1.15, 9.8, 1.), (cx + 1.15, 9.8, -.21)]; S[0] = (cx, 3., 1.2)
    R = [(cx - 4.4, 5.15, -.21), (cx - 4.4, 5.15, .1), (cx - 4.4, 5.1, .9), (cx - 4.4, 3.3, .9), (cx - 4.4, 3.25, .02), (cx - 1.5, 3., .02), (cx - 1., 3., 1.2), (cx, 3., 1.2)]; path = R + S
    L = np.array([64.8, 9.9]); hh = h + .21; m = gap * 1e-3 / turns * leak          # dm/dt / mu0 per volt: flux rate V/N spread over a pole gap
    def A(p):
        o = np.zeros(3)
        for s, zz in ((1, h), (-1, -.21 - hh)): r = np.array([p[0] - L[0], p[1] - L[1], p[2] - zz]) * 1e-3; o += s * m / (4 * math.pi) * np.array([-r[1], r[0], 0]) / np.linalg.norm(r) ** 3
        return o
    e = 0.
    for a, b in zip(path, path[1:]):
        a, b = np.array(a), np.array(b)
        for k in range(40): e += A(a + (b - a) * (k + .5) / 40) @ (b - a) * 1e-3 / 40
    return abs(e)
CASES = [("as built", .5, None), ("as built, upper bound", 1., None), ("grounded can over the converter", .5, "converter can"), ("metal fence at x = 55.5 mm", .5, "fence"), ("cans over the three amplifiers", .5, "amplifier cans"), ("copper and diode only", 0., None), ("PETG liner, no skin", .5, "PETG liner"), ("PETG liner and grounded conductive skin", .5, "PETG liner, conductive skin")]
if __name__ == "__main__":
    if "covers" in os.sys.argv: [print(cap(c)) for c in CASES[-2:]]; os.sys.exit()          # quick look at the close-fitting covers alone
    with ProcessPoolExecutor(6) as X: R = list(X.map(cap, CASES))
    M = [[mutual(i, l) for i in range(3)] for l in (1., .3, .1)]; json.dump(dict(cap=R, emf_per_volt=dict(zip(("open core, 100 % leakage", "resin-shielded, 30 %", "moulded, 10 %"), M))), open(H + "/../out/tri/sim/pickup.json", "w"), indent=1)
    for r in R: print(r)
    for l, m in zip((1, .3, .1), M): print("leak", l, "uV in each input loop per volt across L:", [round(1e6 * v, 3) for v in m])
