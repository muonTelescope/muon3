"""Light from moulded tiles of every size, thickness and sensor size.   python scan.py -> ../../hw/out/tri/sim/tile_scan.json
Same model, scale and moulded-plastic assumptions as ideas.py. `low` is a third of the model."""
import json
from check import run, E, H
K = .39
S = {1: (2, .65, 3, 1.2), 1.3: (2.4, .65, 3, 1.2), 2: (3, .7, 3, 1.2), 3: (4.2, 1.45, 4, 2), 4: (5.2, 1.45, 5, 2), 6: (7.2, 1.45, 6, 2)}
C = {}
for L in (50, 75, 100, 150, 200):
    for T in (5, 7, 10):
        for s, (pk, h, r, d) in S.items():
            for g in (0, 1): n = f"{L}_{T}_{s}_{g}"; C[n] = (n, L, T, 1, r, d, s, pk, h, .38, 0, .985, .68, 1000, .01, 1, g, pk / 2 + .4, 100000)
A = run(C.values()); out = {}
for n, v in A.items(): p = K * v[0] * 1e4 * E(C[n][2]) * .7; out[n] = dict(pe=round(p, 1), low=round(p / 3, 1), spread=round(v[1], 3), lo=v[2])
json.dump(out, open(H + "/../../hw/out/tri/sim/tile_scan.json", "w"))
for g in (1, 0):
    print("filled" if g else "air", "low photoelectrons; columns: sensor", *S)
    for L in (50, 75, 100, 150, 200):
        for T in (5, 7, 10): print(L, T, *[out[f"{L}_{T}_{s}_{g}"]["low"] for s in S])
