"""Three-tile stack on all cores: optical yield (hcal_tile) + coincidence rates (stack3) -> stack3_results.json
usage (inside the Geant4 env): python3 run_stack3.py BUILD_DIR OUT_DIR {optical N_EVENTS | rates N_EVENTS | summary}"""
import json, math, os, random, subprocess, sys, csv, statistics as st
from concurrent.futures import ThreadPoolExecutor
B, O, mode = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(O, exist_ok=True)
P = lambda t: json.load(open(f"{HERE}/gdml/mesh/InnerHCalTile{t:02d}_EJ200_mesh.json"))["params"]
# all 12 shapes; TILES=2,3 PITCH=75 in the environment limits a run
TILES, PITCH, ROOF = (tuple(int(v) for v in os.environ.get(k, d).split(",")) for k, d in (("TILES", "1,2,3,4,5,6,7,8,9,10,11,12"), ("PITCH", "50,75,100"), ("ROOF", "0,20")))

def optical(a):
    t, s, n = a; d = f"{O}/opt_{t:02d}_{s}"; os.makedirs(d, exist_ok=True); p = P(t); b = p["bbox"]
    if not os.path.exists(d + "/gdml"): os.symlink(f"{HERE}/gdml", d + "/gdml")
    open(d + "/run.mac", "w").write(f"/random/setSeeds {1000*t+s} {77+s}\n/run/initialize\n/run/verbose 0\n/run/beamOn {n}\n")
    subprocess.run([B + "/hcal_tile", "-g", f"gdml/mesh/InnerHCalTile{t:02d}_EJ200_mesh.json", "--tile-center"] + [str(v) for v in ((b["xmin"]+b["xmax"])/2, (b["ymin"]+b["ymax"])/2, p["z_mid_mm"], b["dx"]/2, b["dy"]/2)] + ["run.mac"],
                   cwd=d, stdout=open(d + "/run.log", "w"), stderr=subprocess.STDOUT)
def rates(a):
    t, g, roof, s, n = a; h = f"{O}/hull_{t:02d}.txt"
    subprocess.run([B + "/stack3", h, str(g), str(roof), str(n), str(t*100000 + g*100 + roof + s*7919), f"{O}/r_{t:02d}_{g}_{roof}_{s}.csv"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

def yield_model(t):
    r = [x for s in range(8) if os.path.exists(f"{O}/opt_{t:02d}_{s}/muon_panel_hits.csv") for x in csv.DictReader(open(f"{O}/opt_{t:02d}_{s}/muon_panel_hits.csv"))]
    c = [(float(x["edep_MeV"]), int(x["photons_detected"])) for x in r if float(x["edep_MeV"]) > 0.3]
    return [n / e for e, n in c], [n for _, n in c]     # p.e. per MeV event by event (keeps the position spread + photon statistics)

if __name__ == "__main__":
    for t in TILES:   # centred: the files keep each tile's place in the calorimeter sector, up to 1.8 m off axis
        q = P(t)["hull_xy"]; cx, cy = (sum(v[i] for v in q) / len(q) for i in (0, 1)); open(f"{O}/hull_{t:02d}.txt", "w").write("\n".join(f"{x-cx} {y-cy}" for x, y in q))
    X = ThreadPoolExecutor(os.cpu_count())
    if mode == "optical": list(X.map(optical, [(t, s, int(sys.argv[4])) for s in range(8) for t in (map(int, sys.argv[5].split(",")) if len(sys.argv) > 5 else TILES)]))
    if mode == "rates": list(X.map(rates, [(t, g, roof, s, int(sys.argv[4])) for s in range(2) for t in TILES for g in PITCH for roof in ROOF]))
    if mode != "summary": sys.exit()
    R = {"yield": {}, "rates": []}; rng = random.Random(5)
    for t in TILES:
        k, n = yield_model(t)
        if n: R["yield"][t] = dict(muons=len(n), mean=round(st.mean(n), 1), sigma=round(st.pstdev(n), 1), min=min(n), ge5=round(100*sum(v >= 5 for v in n)/len(n), 2), ge10=round(100*sum(v >= 10 for v in n)/len(n), 2), err=round(st.pstdev(n)/math.sqrt(len(n)), 1))
        if not n: continue
        for g in PITCH:
            for roof in ROOF:
                live = 0; c = {q: dict.fromkeys(("s1", "c01", "c02", "c12", "c012", "adj", "tru"), 0) for q in (5, 10)}
                for s in range(9):
                    f = f"{O}/r_{t:02d}_{g}_{roof}_{s}.csv"
                    if not os.path.exists(f): continue
                    for l in open(f):
                        if l[0] == "#": live += float(l.split()[2]); continue
                        e = [float(v) for v in l.split(",")]; pe = [x * rng.choice(k) if x > 0 else 0 for x in e]
                        for q, d in c.items():
                            h = [v >= q for v in pe]; d["s1"] += h[1]; d["c01"] += h[0] and h[1]; d["c12"] += h[1] and h[2]; d["c02"] += h[0] and h[2]; d["c012"] += all(h); d["adj"] += h[1] and (h[0] or h[2]); d["tru"] += all(x > 0.3 for x in e)
                if not live: continue        # this spacing was not simulated for this tile
                for q, d in c.items(): R["rates"].append(dict(tile=t, pitch=g, roof_cm=roof, thr_pe=q, live_min=round(live), eff3=round(d["c012"]/max(1, d["tru"]), 4), **{a: round(v / live, 2) for a, v in d.items() if a != "tru"}, hourly_pct=round(100/math.sqrt(60*d["adj"]/live), 2)))
    json.dump(R, open(f"{O}/stack3_results.json", "w"), indent=1)
    print(json.dumps(R["yield"], indent=0)); [print({k: v for k, v in r.items()}) for r in R["rates"] if r["thr_pe"] == 5]
