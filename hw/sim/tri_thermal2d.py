"""3-channel board heat, fast 2-D cross-check of tri_thermal.py with the bench board's solver (sim/bench_thermal.py). Seconds on any computer.
  python3 sim/tri_thermal2d.py [T_CASE_AIR=30] [H_PER_FACE=10]   -> out/tri/sim/thermal2d.json      (same part powers as tri_thermal.py)"""
import json, os, sys
os.environ["BOARD"] = "tri"
import numpy as np, bench_thermal as M
M.T_AMB = float(sys.argv[1]) if len(sys.argv) > 1 else 30.0; M.H_AIR = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
cov = M.coverage(); G = M.K_FR4 * 1.6e-3 + M.K_CU * sum(M.T_CU[L] * cov[L] for L in range(4)); F = {}; res = {"T_air_C": M.T_AMB, "h_W_m2K": M.H_AIR}
j0, j1, i0, i1 = M.heat_box("U1"); G[j0:j1, i0:i1] += M.K_CU * 70e-6
HV = next(p["ref"] for p in json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/../out/tri/board.json"))["parts"] if p["lcsc"] == "C100023")   # bias chip
for name, I, IB in (("typical", .12, .012), ("worst", .35, .025)):
    P = {"U1": 3.3 * I, "U3": 1.7 * (I + .03) + .025, HV: 5 * IB * .6, "L1": 5 * IB * .15}; q = np.zeros_like(G)
    for r, p in P.items(): a, b, c, d = M.heat_box(r); q[a:b, c:d] += p / ((b - a) * (d - c))
    T, _ = M.board_solve(G, q); loss = 2 * M.H_AIR * (M.DX * 1e-3) ** 2 * float((T - M.T_AMB).sum())
    F[name] = T; res[name] = {"P_W": round(sum(P.values()), 2), "loss_W": round(loss, 2), "board_max_C": round(float(T.max()), 1), "board_mean_C": round(float(T.mean()), 1),
                 "parts": {r: {"P_W": round(p, 3), "board_C": round(float(T[slice(*M.heat_box(r)[:2]), slice(*M.heat_box(r)[2:])].max()), 1)} for r, p in P.items()}}
    for r, th in (("U3", 15), ("U1", 8), (HV, 60)): res[name]["parts"][r]["Tj_C"] = round(res[name]["parts"][r]["board_C"] + P[r] * th, 1)
np.savez_compressed(M.OUT + "/thermal2d.npz", **F); json.dump(res, open(M.OUT + "/thermal2d.json", "w"), indent=1); print(json.dumps(res))
