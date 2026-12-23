"""Pocket outlines of the top cover, from the real part heights.   python3 pockets.py heights.json board.json pockets.json   (needs shapely)
Every part gets a box 0.4 mm larger than its body and at least 0.3 mm higher; solder pads get the lowest pocket. Webs thinner than 1 mm are removed, so a 0.4 mm nozzle can print what is left."""
import json, sys
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
LEVELS = [1.1, 1.9, 2.6, 3.55]; XY, Z, WEB = .4, .3, 1.0           # mm above the board
H, B = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])); P = {p["ref"]: p for p in B["parts"]}
need = []                                                          # (box, height needed)
for r, (a, b) in H.items():
    r = r.split("_")[0]
    if r not in P: continue                                        # the board itself
    need.append((box(a[0] - XY, a[1] - XY, b[0] + XY, b[1] + XY), b[2] - 1.6 + Z, r))
for p in B["parts"]:
    if p["lcsc"] != "TP" and p["ref"] != "J10": need.append((box(p["x0"], p["y0"], p["x1"], p["y1"]), LEVELS[0], p["ref"]))
for x in B["jack_x"]: need.append((box(x - 2.1, -1, x + 2.1, 5.4), 2.6, "plug"))                     # U.FL plug: 2.5 mm mated height at most, so 0.1 mm of play and it can't lift off
need += [(box(25.7, 40, 27.1, 47), 1.1, "air U9"), (box(31.7, 41, 33.1, 47), 1.1, "air U7")]         # air channels to the pressure and humidity sensors
over = [n for n in need if n[1] > LEVELS[-1] + 1e-6]; assert not over, over
out = []; grow = lambda g, d: g.buffer(d, join_style=2, cap_style=3)
bosses = unary_union([box(q["x"] - 3.1, q["y"] - 3.1, q["x"] + 3.1, q["y"] + 3.1) for q in B["holes"]]); area = box(0, 0, B["w"], B["h"])
for i, l in enumerate(LEVELS):
    lo = LEVELS[i - 1] if i else 0; g = unary_union([b for b, h, _ in need if h > lo + 1e-6]); g = grow(grow(g, WEB / 2), -WEB / 2)
    if i: g = g.intersection(prev.buffer(0))
    prev = g; hit = unary_union([b for b, h, _ in need if h > lo + 1e-6]).intersection(bosses); print("level", l, "parts under a boss:", round(hit.area, 2)); g = g.difference(bosses).intersection(box(-.3, -.3, B["w"] + .3, B["h"] + .3))
    polys = list(g.geoms) if g.geom_type == "MultiPolygon" else [g]; polys = [Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > 2]).simplify(.02) for p in polys if p.area > .05]
    out.append(dict(z=l, polys=[dict(out=[[round(c, 3) for c in v] for v in p.exterior.coords[:-1]], holes=[[[round(c, 3) for c in v] for v in h.coords[:-1]] for h in p.interiors]) for p in polys])); print(len(polys), "outlines", sum(len(p.exterior.coords) + sum(len(h.coords) for h in p.interiors) for p in polys), "points", round(g.area / area.area * 100), "% of the board")
json.dump(out, open(sys.argv[3], "w"))
