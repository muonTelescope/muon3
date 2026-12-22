"""3-channel board heat with KiTherm (FEM on the real copper), board vertical in its case.
  python3 sim/tri_thermal.py WORKDIR T_CASE_AIR {typical|worst} [lean]     (WORKDIR holds muon3.kicad_pcb + the project made by `kitherm init`)
lean: only the heat sources' nets, no tracks, no vias, coarser mesh. It reads high, but finishes in 6 min; the full copper did not mesh in 15 min.
Then: kitherm run muon3.kicad_pcb --method mesh
Power per part [EST: datasheet currents]: LDO (5-3.3 V) x I(3V3) + quiescent, ESP32 3.3 V x I, MC34063 bias stage 5 V x 12 / 25 mA."""
import json, sys, os, glob
W, TAIR, SC = sys.argv[1], float(sys.argv[2]), sys.argv[3]; site = glob.glob(os.path.expanduser("~/muon3/opt/uvtools/kitherm/lib/python*/site-packages"))[0]; sys.path.insert(0, site)
from kitherm import project as P, kicad
I = {"typical": 0.12, "worst": 0.35}[SC]; IB = {"typical": 0.012, "worst": 0.025}[SC]
HV = next(p["ref"] for p in json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/../out/tri/board.json"))["parts"] if p["lcsc"] == "C100023")   # bias chip
PW = {"U1": 3.3 * I, "U3": 1.7 * (I + .03) + .025, HV: 5 * IB * .6, "L1": 5 * IB * .15}
f = W + "/muon3.thermal.json"; d = json.load(open(f)); b = getattr(kicad, "load", None) or kicad.load_board; b = b(W + "/muon3.kicad_pcb")
d["sources"] = [P.new_source(b.footprint(r), "smd_package", round(p, 4)) for r, p in PW.items()]
d["geometry"]["orientation"] = "vertical"; d["ambient_C"] = TAIR; d["case"] = f"{SC}_{TAIR:g}"
allf = ["top_cu", "top_bare", "bottom_cu", "bottom_bare", "edges", "sources_top", "sources_sides"]
d["boundaries"] = [dict(name="Still air", type="convection", h=5, h_mode="natural", T=TAIR, surfaces=allf)]
d["mesh"].update(fine=0.25, copper=0.8, copper_far=1.2, max=4.0)
if "lean" in sys.argv: d["geometry"].update(nets={"mode": "sources"}, include_tracks=False, include_vias=False, custom_pads=False); d["mesh"].update(fine=0.5, copper=1.2, copper_far=2.0)
json.dump(d, open(f, "w"), indent=1); print(SC, "total W", round(sum(PW.values()), 2), PW)
