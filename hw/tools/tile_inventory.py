"""How many 3-tile stations the sPHENIX inner HCal can make.   python3 tools/tile_inventory.py [USABLE=1.0]
Counts: 6144 tiles with one SiPM each, 24 per row = 12 shapes on each side of the middle (J. Lajoie, sPHENIX Director's Review, 2017:
"8 rows of 7mm scintillator tiles (24 tiles per row)", "32 sector; 1536 channels (6144 SiPMs)"). So 6144 / 12 = 512 of each shape.
Rates: Geant4, 75 mm spacing, 10 p.e., no roof (out/tri/sim/stack3_results.json)."""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)) + "/.."; F = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0; N = 6144 // 12
R = json.load(open(H + "/out/tri/sim/stack3_results.json")); r = {q["tile"]: q for q in R["rates"] if (q["pitch"], q["roof_cm"], q["thr_pe"]) == (75, 0, 10)}
print("| Tile | Front / rear edge, mm | Area, cm² | Rail, mm | Light, p.e. | Adjacent pair /min | Triple /min | Either pair /min | Hourly error | Stations |\n|---|---|---|---|---|---|---|---|---|---|"); tot = 0
for t in range(1, 13):
    h = json.load(open(f"{H}/../sim/geant4/gdml/mesh/InnerHCalTile{t:02d}_EJ200_mesh.json"))["params"]["hull_xy"]; A = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(h, h[1:] + h[:1]))) / 200
    fr, rr = h[1][0] - h[0][0], h[2][0] - h[3][0]; w = max(h[1][0], h[2][0]) - min(h[0][0], h[3][0]); rail = next(v for v in (200, 300, 400) if v >= w - 4); s = int(N * F) // 3; tot += s; q = r.get(t)
    if q: print(f"| {t:02d} | {fr:.0f} / {rr:.0f} | {A:.0f} | {rail} | {R['yield'][str(t)]['mean']:.0f} | {(q['c01'] + q['c12']) / 2:.0f} | {q['c012']:.0f} | {q['adj']:.0f} | {q['hourly_pct']:.2f} % | {s} |")
    else: print(f"| {t:02d} | {fr:.0f} / {rr:.0f} | {A:.0f} | {rail} | – | – | – | – | – | {s} |")
u = int(6144 * F); print(f"\n{u} usable tiles: {tot} single-shape stations, {u // 3} if the leftovers are mixed")
