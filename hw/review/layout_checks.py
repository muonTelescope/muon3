"""Read the KiCad export. Geometry screen in mm, not a substitute for KiCad DRC.
Requires Python 3.9+ and Shapely 2. Run with the reviewed four-layer stack.
"""
import json
import math
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

OUT = Path(__file__).resolve().parents[1] / "out" / "tri"
board = json.loads((OUT / "board.json").read_text())
parts = {p["ref"]: p for p in board["parts"]}
pads = [(Polygon(p["poly"]), p) for p in board["pads"]]
vias = [(Point(v["x"], v["y"]), v) for v in board["vias"]]
tracks = [(LineString([t["a"], t["b"]]), t) for t in board["tracks"]]
pours = [(Polygon(p["poly"], p["holes"]).buffer(0), p) for p in board["pours"]]
high = set("HV HVJ0 HVJ1 HVJ2 HV_SW HV_RAW HV_FB_MID HV_LIM_MID HV_MON_MID".split())


def layer_copper(layer):
    outer = {0: "top", 3: "bottom"}.get(layer)
    items = [(s, p["net"]) for s, p in pads if p["layer"] in ("multi", outer)]
    items += [(s.buffer(v["d"]/2), v["net"]) for s, v in vias]
    items += [(s.buffer(t["w"]/2), t["net"]) for s, t in tracks if t["layer"] == layer]
    items += [(s, p["net"]) for s, p in pours if p["layer"] == layer]
    return items


def square(p, radius):
    return box(p["x"]-radius, p["y"]-radius, p["x"]+radius, p["y"]+radius)


print(len(tracks), "segments,", len(vias), "vias,", len(pads), "numbered pads")
gap = min((s.distance(q) - v["drill"]/2, p["ref"]) for s, v in vias
          for q, p in pads if p["layer"] != "multi")
print("Smallest drill edge to SMD pad", round(gap[0], 4), gap[1])
for layer in range(4):
    items = layer_copper(layer)
    tree = STRtree([s for s, _ in items])
    closest = min((s.distance(items[i][0]) for s, n in items if n in high
                   for i in tree.query(s.buffer(.7)) if n != items[i][1]), default=None)
    print("Layer", layer, "min HV gap within 0.7 mm", round(closest, 4) if closest is not None else "none")

# Preserve the four SHT40 pad lands, inspect the rest of the 1.5 mm package area.
body = square(parts["U9"], .75).difference(unary_union([s for s, p in pads if p["ref"] == "U9"]))
top = layer_copper(0)
print("U9 non-pad top copper nets", sorted({n for s, n in top if s.intersection(body).area > 1e-6}))

# Restrict connectivity to local copper to avoid counting vias reached via long detours.
ep = next(s for s, p in pads if p["ref"] == "U1" and p["num"] == "57")
ground = unary_union([s for s, n in top if n == "GND"]).intersection(square(parts["U1"], 5))
local = next(s for s in getattr(ground, "geoms", [ground]) if s.covers(ep.centroid))
print("U1 exposed pad local vias in 10 mm square",
      [(v["x"], v["y"], round(ep.centroid.distance(s), 2)) for s, v in vias
       if v["net"] == "GND" and local.covers(s)])

for n in "UDM UDP PDP PDM QD0 QD1 QD2 QD3 QSS QCK XIN SIG0 SIG1 SIG2".split():
    length = sum(s.length for s, t in tracks if t["net"] == n)
    back = unary_union([s for s, t in tracks if t["net"] == n and t["layer"] == 3])
    refs = [(p["net"], round(s.intersection(back).length, 2)) for s, p in pours
            if p["layer"] == 2 and s.intersects(back)]
    print(n, round(length, 2), "total,", sum(v["net"] == n for _, v in vias),
          "vias, bottom", round(back.length, 2), "over L3", refs)

for h in board["holes"]:
    center = Point(h["x"], h["y"])
    clearance, ref = min((center.distance(box(p["x0"], p["y0"], p["x1"], p["y1"])) - 3.2, r)
                         for r, p in parts.items() if p["lcsc"] != "TP")
    print("Boss", h, "gap to courtyard rectangle", round(clearance, 3), ref)
print("Back pads in clip area", [p["ref"] for s, p in pads
                                  if p["layer"] == "bottom" and s.intersects(box(*board["clip"]))])

stack = OUT / "sim" / "stack3_results.json"
if stack.exists():
    rows = json.loads(stack.read_text())["rates"]
    print("eff3 > 1", sum(r["eff3"] > 1 for r in rows), "of", len(rows), "max", max(r["eff3"] for r in rows))
    for r in rows:
        if (r["tile"], r["pitch"], r["roof_cm"], r["thr_pe"]) == (1, 75, 0, 10):
            print(r)
            assert math.isclose(r["adj"], r["c01"] + r["c12"] - r["c012"], abs_tol=.021)
