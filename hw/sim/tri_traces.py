"""Station board copper checks from the KiCad layout (out/tri/board.json): supply drop through tracks, vias and power planes, and crosstalk into the amplifier inputs.
  python3 sim/tri_traces.py   -> out/tri/sim/traces.json      (0.2 mm grid per layer, 1 oz outside, 0.5 oz inside, 20 um via plating; needs numpy + scipy)"""
import json, math, os, sys
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
os.environ["BOARD"] = "tri"; import bench_traces as S
B, DX = S.B, 0.2; NX, NY = round(B["w"] / DX), round(B["h"] / DX); X, Y = np.meshgrid((np.arange(NX) + .5) * DX, (np.arange(NY) + .5) * DX); RS = [4.9e-4, 9.8e-4, 9.8e-4, 4.9e-4]
# source part, then peak amps by reference [datasheet typ/max; RP2040 100 mA, flash 25 mA, phone at its 1.5 A offer and at the 2.2 A limit]
U = lambda *l: [p["ref"] for p in B["parts"] if p["lcsc"] in l]
def loads(phone): return {"5V": ("J1", {"U6": phone, "U2": .22, "U3": .02, "U10": .14}), "PHONE_5V": ("U6", {"J9": phone}), "3V3": ("U2", {"U1": .10, "U4": .025, "U7": .001, "U8": .001, "U9": .001}),
    "3V3A": ("U3", {**{r: .0028 for r in U("C157721")}, **{r: .0011 for r in U("C20613263")}, "U1": .001, "U11": .0003})}
def inside(poly, x=X, y=Y):
    P = np.asarray(poly); m = np.zeros(x.shape, bool); a = P[-1]
    for b in P: c = ((a[1] > y) != (b[1] > y)); m ^= c & (x < (b[0] - a[0]) * (y - a[1]) / ((b[1] - a[1]) or 1e-12) + a[0]); a = b
    return m
def solve(net, src, load):
    M = np.zeros((4, NY, NX), bool); own = {}
    for z in B["pours"]:
        if z["net"] == net:
            m = inside(z["poly"])
            for h in z["holes"]: m &= ~inside(h)
            M[z["layer"]] |= m
    for t in B["tracks"]:
        if t["net"] == net:
            (ax, ay), (bx, by) = t["a"], t["b"]; dx, dy = bx - ax, by - ay; u = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(dx * dx + dy * dy, 1e-12), 0, 1); M[t["layer"]] |= np.hypot(X - ax - u * dx, Y - ay - u * dy) <= max(t["w"] / 2, .71 * DX)
    pads = {}
    for p in B["pads"]:
        if p["net"] == net:
            m = inside(p["poly"]); m[min(NY - 1, int(p["y"] / DX)), min(NX - 1, int(p["x"] / DX))] = True; M[0] |= m; pads.setdefault(p["ref"], np.zeros((NY, NX), bool)); pads[p["ref"]] |= m
    idx = -np.ones(M.shape, int); idx[M] = np.arange(M.sum()); I, J, G = [], [], []
    for l in range(4):
        for a, b in ((idx[l][:, :-1], idx[l][:, 1:]), (idx[l][:-1], idx[l][1:])): k = (a >= 0) & (b >= 0); I += [a[k]]; J += [b[k]]; G += [np.full(k.sum(), 1 / RS[l])]
    for v in B["vias"]:
        if v["net"] == net:
            i, j = min(NX - 1, int(v["x"] / DX)), min(NY - 1, int(v["y"] / DX)); n = [idx[l, j, i] for l in range(4) if idx[l, j, i] >= 0]; g = math.pi * v["drill"] * .02 / (1.72e-5 * 1.5)
            for a, b in zip(n, n[1:]): I += [np.array([a])]; J += [np.array([b])]; G += [np.array([g])]
    I, J, G = map(np.concatenate, (I, J, G)); N = M.sum(); A = sp.coo_matrix((np.r_[G, G, -G, -G], (np.r_[I, J, I, J], np.r_[I, J, J, I])), (N, N)).tocsr() + sp.identity(N) * 1e-9; q = np.zeros(N)
    s = idx[0][pads[src]]; A = A + sp.coo_matrix((np.full(len(s), 1e4), (s, s)), (N, N)).tocsr()
    for r, a in load.items(): k = idx[0][pads[r]]; k = k[k >= 0]; q[k] += a / len(k)
    v = sl.spsolve(A.tocsc(), q); jd = np.zeros(M.shape)
    for l in range(4):
        f = np.zeros((NY, NX)); f[M[l]] = v[idx[l][M[l]]]; gx = np.where(M[l][:, :-1] & M[l][:, 1:], np.diff(f, axis=1), 0); gy = np.where(M[l][:-1] & M[l][1:], np.diff(f, axis=0), 0); jd[l][:, :-1] += gx ** 2; jd[l][:-1] += gy ** 2; jd[l] = np.sqrt(jd[l]) / RS[l] / DX          # A per mm width
    vmax = max((abs(v[idx[a, j, i]] - v[idx[b, j, i]]) * math.pi * w["drill"] * .02 / (1.72e-5 * 1.5), w["x"], w["y"]) for w in B["vias"] if w["net"] == net for i, j in [(min(NX - 1, int(w["x"] / DX)), min(NY - 1, int(w["y"] / DX)))] for n in [[l for l in range(4) if idx[l, j, i] >= 0]] for a, b in zip(n, n[1:])) if any(w["net"] == net for w in B["vias"]) else (0, 0, 0)
    pk = [np.unravel_index(np.argmax(jd[l]), jd[l].shape) for l in range(4)]; l = int(np.argmax([jd[l][pk[l]] for l in range(4)]))
    return dict(drop_mV={r: round(float(1e3 * v[idx[0][pads[r]][idx[0][pads[r]] >= 0]].max()), 1) for r in load}, peak_A_per_mm=round(float(jd[l][pk[l]]), 1), at=[l, round(float(pk[l][1] * DX), 1), round(float(pk[l][0] * DX), 1)], hottest_via_A=[round(float(z), 2) for z in vmax])
if __name__ == "__main__":
    S.AGGR.update({"SCL": 3.3, "SDA": 3.3, "NTC": 0.0, "INJ": 3.3, "HV_PWM": 3.3, "HV_CT": .5, "HV_IPK": .3, "VPWM": 3.3, "QCK": 3.3, "QD": 3.3, "QSS": 3.3, "UDM": 3.3, "UDP": 3.3, "PDM": 3.3, "PDP": 3.3, "PHONE_EN": 0, "X": 3.3, "TRIM": 3.3, "TRIMF": 0, "TRIME": 0, "HV_DRV": 5.0, "HV_STOP": 5.0})
    S.INJ_NODE_PF = S.inj_node_pf() - 1.0
    res = {"ir": {f"{n} @ phone {a} A": solve(n, *loads(a)[n]) for a, L in ((1.5, ("5V", "PHONE_5V", "3V3", "3V3A")), (2.2, ("5V", "PHONE_5V"))) for n in L}, "xtalk": S.xtalk()}; json.dump(res, open(os.path.join(S.OUT, "traces.json"), "w"), indent=1)
    for n, r in res["ir"].items(): print(n, r)
    print("SIG length mm", {n: round(sum(math.dist(t["a"], t["b"]) for t in B["tracks"] if t["net"] == n), 1) for n in ("SIG0", "SIG1", "SIG2")})
    print("crosstalk screen:", sum(S.victim_gain(t["net"]) > 0 for t in B["tracks"]), "victim and", sum(S.swing(t["net"]) > 0 for t in B["tracks"]), "aggressor segments,", len(res["xtalk"]), "coupled pairs")
    for r in res["xtalk"][:12]: print(r["victim"], "<-", r["aggressor"], r["Cm_fF"], "fF", r["swing_V"], "V", r["pe"], "pe", r["where"])
