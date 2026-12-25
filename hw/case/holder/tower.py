"""The printed tower: three wrapped sPHENIX tiles between single-wall tubes that are printed in vase mode.   python3 tower.py [TILES=1,6,12]  -> ../../out/tri/holder/tower_<tile>/*.{step,stl}, params.json
The wall is the spacer: each tube slides 6 mm over the one below, seats on its 45 degree shoulder, and ends in a ledge that carries the next tile. A duct behind the sensor corner takes the new cables and the board.
base, tube_short, tube_tall: slice *_vase.step (solid) in spiral vase mode, 0 bottom layers, 0.8 mm line. cap and plate: ordinary prints. Axes as in model.py; mm."""
import json, math, os, sys
from concurrent.futures import ThreadPoolExecutor
from model import Part, A, HW, T, hull, offset, solid
W = .8                                                        # wall: one line
D0, D1, DY = -96.0, -14.0, 27.0                                # duct: left, right, depth behind the tile's rear edge (outer face of the body)
B, S, N = 3.0, 4.0, -3.0                                      # outer face beyond the tile outline: body, skirt, ledge
LAP, P1, P2 = 6.0, 50.0, 100.0                                # overlap, the two pitches
S1 = 8.0; SEAT = (S1, S1 + P1, S1 + P1 + P2); LEDGE = [s + 7 for s in SEAT]; Z = [l + T / 2 for l in LEDGE]; TOP = 192.0
CARD = dict(x0=-94.5, z0=TOP - 1.2 - 46 - 3.2, y=16.5)         # board: left end, jack edge (lowest), underside; it stands on its long edge, jacks down, USB up
JX, BW, BH = (15.7, 30.94, 46.18), 79.0, 46.0
def loop(h, d, c, sh=0, w=0):                                 # one closed outline: tile offset by d, duct by c (its sides drawn in by sh), corners rounded; w: shrink everything by the wall
    d, c = d - w, c - w; O = offset(h, (d,) * 4); y = h[2][1] + d; P = [O[0], O[1], O[2], (D1 + c - sh, y), (D1 + c - sh, DY + c - B), (D0 - c + sh, DY + c - B), (D0 - c + sh, y), O[3]]
    R = [max(.4, d + .4)] * 3 + [1.0] + [max(.4, c - 1)] * 2 + [1.0, max(.4, d + .4)]; Q = []                             # tile corners: true parallel curves, so every wall leans the same all the way round
    for i, r in enumerate(R):
        a, p, b = P[i - 1], P[i], P[(i + 1) % 8]; u = [a[k] - p[k] for k in (0, 1)]; v = [b[k] - p[k] for k in (0, 1)]; lu, lv = math.hypot(*u), math.hypot(*v); u, v = [x / lu for x in u], [x / lv for x in v]; g = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1]))) / 2; m = [u[k] + v[k] for k in (0, 1)]; lm = math.hypot(*m); o = [p[k] + m[k] / lm * r / math.sin(g) for k in (0, 1)]
        s0, e0 = [[p[k] + w_[k] * r / math.tan(g) - o[k] for k in (0, 1)] for w_ in (u, v)]; a0 = math.atan2(s0[1], s0[0]); da = (math.atan2(e0[1], e0[0]) - a0 + math.pi) % (2 * math.pi) - math.pi
        for q in range(6): t = a0 + da * q / 5; Q.append([round(o[0] + r * math.cos(t), 4), round(o[1] + r * math.sin(t), 4)])
    return Q
class Loft(Part):
    def walls(s, h, prof, cut=False, w=0):                    # prof: (z, d, c, sh)
        for a, b in zip(prof, prof[1:]):
            s.k += 1; o = s.op(cut); n = []
            for z, d, c, sh in (a, b): n.append(f"{s.n} {s.k} z{z:.2f}"); s.c += [dict(command="sketch.create", params=dict(plane="XY", offset=round(z, 3), name=n[-1])), dict(command="sketch.line", params=dict(points=loop(h, d, c, sh, w), closed=True)), dict(command="sketch.finish", params={})]
            s.c.append(dict(command="solid.loft", params=dict(sections=[dict(sketch=x) for x in n], name=f"{s.n} loft {s.k}", **o)))
        return s
def neck(s): return [(s, B, B, 0), (s + 1.2, B - 1.2, B - 1.2, 0), (s + 6, N, B - 1.2, 0), (s + 7, N, B - 1.2, 0)]                                                  # shoulder, 45 degrees, then the ledge under the next tile
def skirt(s): return [(s - LAP, S, S, 0), (s - .2, S, S, 0), (s + .8, B, B, 0)]                                          # slides over the tube below, narrows onto its shoulder
def pinch(l): return [(l + 5.8, B, B, 0), (l + 9.8, -1, B, 0), (l + 10.8, -1, B, 0), (l + 14.8, B, B, 0)]                 # waist just above a tile: centres it and stops it lifting
def rib(z): return [(z, B, B, 0), (z + 2.5, B - 2.5, B, 0), (z + 5, B, B, 0)]                                           # groove that stiffens the flat walls
def tower(t):
    h = hull(t); s1, s2, s3 = SEAT; l1, l2, l3 = LEDGE; zs = CARD["z0"] - 1.5; k = 4.2; a, b = 104, zs - k                    # tall tube: the duct is drawn in by k between a and zs, a 45 degree stop under the board
    base = [(0, B, B, 0)] + neck(s1); short = skirt(s1) + pinch(l1) + neck(s2)
    tall = skirt(s2) + pinch(l2) + rib(87) + [(a - 4, B, B, 0), (a - 4 + k, B, B, k)] + [(z, d, c, k) for z, d, c, _ in rib(112)] + [(b, B, B, k), (zs, B, B, 0)] + neck(s3)
    P = []
    for n, p in (("base", base), ("tube_short", short), ("tube_tall", tall)): P += [Loft(n).walls(h, p).walls(h, p, True, W), Loft(n + "_vase").walls(h, p)]
    q = skirt(s3) + pinch(l3) + [(TOP, B, B, 0)]; c = Loft("cap").walls(h, q); c.walls(h, q[:-1] + [(TOP - 1.2, B, B, 0)], True, W); y = CARD["y"] + 1.6 + 1.63
    for x in (17.0, 64.5): c.box(CARD["x0"] + x - 7, CARD["x0"] + x + 7, y - 4, y + 4, TOP - 3, TOP + 1, True)           # the two USB plugs
    for i in range(6): x = CARD["x0"] + 27 + i * 5.2; c.box(x, x + 3, 8, 23, TOP - 3, TOP + 1, True)                     # warm air leaves here
    p = Part("plate").box(CARD["x0"] - 1.3, CARD["x0"] + 80.3, CARD["y"] - 5, CARD["y"] - 3, CARD["z0"] - 3.4, CARD["z0"] + 47.4)
    for bx, by in ((3.5, -3.5), (75.5, -3.5), (3.5, -42.5), (75.5, -42.5)): p.cyl(CARD["x0"] + bx, CARD["y"] - 3, CARD["z0"] - by, 3, 7.5); p.cyl(CARD["x0"] + bx, CARD["y"] - 6, CARD["z0"] - by, 8, 2.7, cut=True)
    e = (h[2][0] - h[1][0]) / (h[2][1] - h[1][1])               # the taped sensor bump follows the slanted edge; its place is known only for shapes 1 and 2, from photos
    tiles = [Part(f"tile_{i}").poly(h, z - T / 2, z + T / 2).poly([(-53 - 12 * e, -12), (-14 - 12 * e, -12), (-14, 0), (-14, 8), (-53, 8), (-53, 0)], z - 5, z + 5) for i, z in enumerate(Z)]
    return P + [c, p] + tiles, dict(z=Z, top=TOP, card=CARD, JX=JX, T=T, tile=t, hull=h, name="tower", seats=SEAT, ledges=LEDGE, duct=[D0, D1, DY], wall=W, parts=["base", "tube_short", "tube_tall", "cap", "plate"] + [f"tile_{i}" for i in range(3)], profiles=dict(base=base, tube_short=short, tube_tall=tall, cap=q))
if __name__ == "__main__":
    for t in map(int, A.get("TILES", "1,6,12").split(",")):
        d = f"{HW}/out/tri/holder/tower_{t:02d}"; os.makedirs(d, exist_ok=True); P, q = tower(t); P = [p for p in P if p.n.startswith(A.get("ONLY", ""))]; json.dump(q, open(d + "/params.json", "w"))
        with ThreadPoolExecutor(4) as X: bad = [r for r in X.map(lambda p: solid(d, p), P) if r[1]]
        print("tower", t, len(P), "parts", "ok" if not bad else bad)
