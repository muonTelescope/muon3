"""Geant4 tracks -> tracks.json for case/tri/render_sims.py (CAD axes, mm).
  python3 case/tri/sim_tracks.py STACK_CSV PHOTON_DIR OUT.json [TILE=1] [PITCH=75]
STACK_CSV: `STACK_TRACKS=stack.csv stack3 hull.txt 75 0 1500 11 e.csv`. PHOTON_DIR: photon_tracks.csv, photon_fate.csv and muon_panel_hits.csv of
one `HCAL_DEBUG=1 HCAL_DEBUG_EVENTS=1 hcal_tile` muon. Muons are taken in the order Geant4 made them: the first 14 that cross all three tiles,
the first 8 that cross one adjacent pair only and the first 10 that cross one tile."""
import csv, json, os, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); st, ph, out = sys.argv[1:4]; T, G = int(sys.argv[4]) if len(sys.argv) > 4 else 1, float(sys.argv[5]) if len(sys.argv) > 5 else 75.0
m = json.load(open(f"{HERE}/../../../sim/geant4/gdml/mesh/InnerHCalTile{T:02d}_EJ200_mesh.json")); q = m["params"]["hull_xy"]; cx, cy = (sum(v[i] for v in q) / len(q) for i in (0, 1))
def inside(x, y):
    s = [(b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) for a, b in zip(q, q[1:] + q[:1])]; return min(s) >= 0 or max(s) <= 0
ev = defaultdict(lambda: defaultdict(list)); info = {}
for e, t, p, pdg, mom, x, y, z in csv.reader(open(st)): k = (int(e), int(t)); ev[k[0]][k[1]].append((float(x) + cx, float(y) + cy, float(z) + G)); info[k] = (int(pdg), float(mom)) if k not in info else info[k]
def clip(P, lo=-55, hi=2 * G + 60, r=260):     # keep the part near the station
    o = []
    for a, b in zip(P, P[1:]):
        if a[2] < lo or abs(a[0] - cx) > r or abs(a[1] - cy) > r: break
        o = o or [a]
        f = 1.0 if b[2] >= lo else (a[2] - lo) / (a[2] - b[2]); b = tuple(u + f * (v - u) for u, v in zip(a, b)); o.append(b)
        if f < 1: break
    return o
want = {"triple": 14, "pair": 8, "single": 10}; got = defaultdict(list); el = []
for e in sorted(ev):
    P = ev[e].get(1);
    if not P or len(P) < 2: continue
    hit = []
    for i in range(3):
        z = i * G; h = False
        for a, b in zip(P, P[1:]):
            if a[2] >= z > b[2]: f = (a[2] - z) / (a[2] - b[2]); h = inside(a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])); break
        hit.append(h)
    n = sum(hit); k = "triple" if n == 3 else "pair" if n == 2 and hit[1] else "single" if n == 1 else None
    if k is None or len(got[k]) >= want[k]: continue
    got[k].append(clip(P))
    for t, Q in ev[e].items():
        if t > 1 and abs(info[(e, t)][0]) == 11: c = clip(Q); c and el.append(c)
S = [r for r in csv.DictReader(open(ph + "/photon_tracks.csv"))]; tr = defaultdict(list); cr = {}
for r in S: tr[r["track"]].append((float(r["x"]), float(r["y"]), float(r["z"]))); cr[r["track"]] = r["creator"]
fate = {r["track"]: r for r in csv.DictReader(open(ph + "/photon_fate.csv"))}; sip = [t for t in tr if "SiPM" in fate.get(t, {}).get("post", "") + fate.get(t, {}).get("pre", "")]
h = next(csv.DictReader(open(ph + "/muon_panel_hits.csv")))
d = dict(muons=got, electrons=el, scint=[v for t, v in tr.items() if cr[t] == "Scintillation"], wls=[v for t, v in tr.items() if cr[t] != "Scintillation" and t not in sip], sipm=[tr[t] for t in sip],
         fiber=m["fiber_path_xy"], sipm_at=[m["sipm"][k] for k in ("cx", "cy", "cz")], hit={k: float(v) for k, v in h.items()}, creators=sorted(set(cr.values())))
json.dump(d, open(out, "w")); print({k: len(v) for k, v in got.items()}, "electrons", len(el), "scint", len(d["scint"]), "wls", len(d["wls"]), "to SiPM", len(sip), d["hit"], d["creators"]); a = [v[0] for v in d["scint"]]; print("photon start centre", [round(sum(c) / len(a), 1) for c in zip(*a)])
