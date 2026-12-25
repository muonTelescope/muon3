"""Three clean-slate holders for three wrapped sPHENIX inner HCal tiles, modelled in SolidCraft.   python3 model.py [TILES=1,6,12]   -> ../../out/tri/holder/<concept>_<tile>/*.{step,stl}, params.json
Every design starts at the tile's sensor corner, so the board sits in the same place for all 12 shapes. Axes: origin at the rear right corner of the tile outline, x right, y to the rear, z up from the desk, mm.
cake: foam slabs and straps. mast: one post, three jaws. rack: one bent aluminium sheet with slots, and one latch."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); HW = os.path.abspath(HERE + "/../.."); CLI = os.environ.get("SOLIDCRAFT_CLI", "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli"); A = dict(a.split("=") for a in sys.argv[1:])
T = 7.5                                                       # wrapped tile
JX, BW, BH, BT = (15.7, 30.94, 46.18), 79.0, 46.0, 1.6         # board: jack positions along its length, size
JE = -26.0                                                    # the board's jack edge; its length stands upright, so the three jacks spread over 30 mm of height
SCREW = [(3.5, -3.5), (75.5, -3.5), (3.5, -42.5), (75.5, -42.5)]
def hull(t): h = json.load(open(f"{HW}/../sim/geant4/gdml/mesh/InnerHCalTile{t:02d}_EJ200_mesh.json"))["params"]["hull_xy"]; return [(x - h[2][0], y - h[2][1]) for x, y in h]      # front left, front right, rear right, rear left
def offset(h, d):                                             # d(front, right, rear, left) outwards
    L = []
    for i in range(4):
        (x0, y0), (x1, y1) = h[i], h[(i + 1) % 4]; dx, dy = x1 - x0, y1 - y0; n = (dx * dx + dy * dy) ** .5; L.append((x0 + dy / n * d[i], y0 - dx / n * d[i], dx, dy))
    P = []
    for i in range(4):
        x0, y0, a, b = L[i - 1]; x1, y1, c, e = L[i]; k = ((x1 - x0) * e - (y1 - y0) * c) / (a * e - b * c); P.append((x0 + a * k, y0 + b * k))
    return P
class Part:
    def __init__(s, n): s.n, s.c, s.k = n, [], 0
    def op(s, cut): return dict(operation="cut", targets=[s.n]) if cut else dict(operation="join", targets=[s.n]) if s.c else dict(operation="new", body_name=s.n)
    def poly(s, P, a, b, plane="XY", cut=False):              # XY: (x, y) from z = a to b. XZ: (x, z) from y = a to b. YZ: (y, z) from x = a to b
        s.k += 1; o = s.op(cut); t = f"{s.n} {s.k}"; P = [[round(u, 3), round(-v if plane == "XZ" else v, 3)] for u, v in P]
        s.c += [dict(command="sketch.create", params=dict(plane=plane, offset=round(a, 3), name=t + " sketch")), dict(command="sketch.line", params=dict(points=P, closed=True)), dict(command="sketch.finish", params={}), dict(command="solid.extrude", params=dict(distance=round(b - a, 3), name=t, **o))]; return s
    def box(s, x0, x1, y0, y1, z0, z1, cut=False): s.k += 1; s.c.append(dict(command="solid.box", params=dict(length=round(x1 - x0, 3), width=round(y1 - y0, 3), height=round(z1 - z0, 3), corner=[round(v, 3) for v in (x0, y0, z0)], name=f"{s.n} {s.k}", **s.op(cut)))); return s
    def cyl(s, x, y, z, l, d, axis="Y", cut=False): s.k += 1; s.c.append(dict(command="solid.cylinder", params=dict(diameter=d, height=round(l, 3), base=[round(v, 3) for v in (x, y, z)], axis=axis, name=f"{s.n} {s.k}", **s.op(cut)))); return s
def seat(p, zc, y0, y1):                                      # four bosses that hold the board, underside at y1
    for bx, by in SCREW: p.cyl(JE + by, y0, zc - JX[1] + bx, y1 - y0, 7.5); 
    for bx, by in SCREW: p.cyl(JE + by, y0 - 10, zc - JX[1] + bx, y1 - y0 + 12, 2.7, cut=True)
    return p
def common(h, z):                                             # tiles with the taped bump over the sensor
    return [Part(f"tile_{i}").poly(h, c - T / 2, c + T / 2).box(-53, -14, -12, 8, c - 5, c + 5) for i, c in enumerate(z)]
def cake(t):
    h = hull(t); O = offset(h, (10, 10, 10, 10)); r, l = O[2], O[3]; F = [O[0], O[1], r, (-6, 10), (-6, -14), (-62, -14), (-62, 10), l]; z = (43.75, 91.25, 188.75); S = ((0, 40), (47.5, 87.5), (95, 135), (135, 185), (192.5, 232.5)); zc = (z[0] + z[2]) / 2
    p = [Part(f"foam_{i}").poly(F, a, b) for i, (a, b) in enumerate(S)]; q = Part("backplate").box(-104, JE + 1, 10, 13, zc - 37, zc + 54); q.poly([(-104, zc - 37), (-94, zc - 37), (-104, zc - 27)], 9, 14, "XZ", True); seat(q, zc, 13, 16)
    for d in (4, 44): q.cyl(-88, 5, zc + d, 12, 5, cut=True)
    return p + [q], dict(z=z, zc=zc, by=16, outline=F, slabs=S, top=232.5, anchors=[(-88, zc + d) for d in (4, 44)], straps=[-50, -140])
def mast(t):
    h = hull(t); z = (36., 86., 186.); zc = (z[0] + z[2]) / 2; cx = sum(x for x, _ in h) / 4; x0 = min(-150, cx - 75); P = [Part("base").box(x0, 12, -165, 45, 0, 12), Part("post").box(-118, -78, 3, 23, 12, 200)]
    for x in (-108, -88): P[1].box(x - 3, x + 3, 2, 9, 11, 201, True).box(x - 3, x + 3, 17, 24, 11, 201, True)
    P[1].box(-79, -72, 10, 16, 11, 201, True).box(-124, -117, 10, 16, 11, 201, True)
    for i, c in enumerate(z): P.append(Part(f"jaw_{i}").box(-119, -57, -12, 3, c - 6.75, c + 6.75).box(-120, -56, -13, 1, c - 4.75, c + 4.75, True).cyl(-108, 0, c, 4, 5.3, cut=True).cyl(-88, 0, c, 4, 5.3, cut=True))
    for i, c in enumerate(z): P.append(Part(f"rubber_{i}").box(-119, -57, -12, 1, c - 4.75, c + 4.75).box(-120, -56, -13, 0, c - 3.75, c + 3.75, True))
    q = Part("backplate").box(-78, JE + 1, 10, 13, zc - 37, zc + 54).box(-78, -75, 4, 20, zc - 37, zc + 54); seat(q, zc, 13, 16)
    for d in (-28, 45): q.cyl(-79, 13, zc + d, 5, 5.3, "X", True)
    return P + [q], dict(z=z, zc=zc, by=16, com=cx, base=x0, top=200)
def rack(t):
    h = hull(t); z = (36., 86., 186.); zc = (z[0] + z[2]) / 2; s = 2.0; top = 200; hx, rx = h[0][0], h[3][0]; xf, xr = h[1][0] - 12, -78.; W = []
    p = Part("sheet").poly([(hx - 16, -185), (xf, -185), (xf, -150), (JE + 1, -40), (JE + 1, 11), (-75, 11), (-75, -5), (rx - 16, -5)], 8, 8 + s)
    left = lambda y: hx + (rx - hx) * (y + 191) / 191            # left edge of the tile at depth y
    for x0, x1, y0 in ((hx - 16, xf, -185), (rx - 16, xr, -7)):
        c0 = min(left(y0), left(y0 + s))
        p.box(x0, x1, y0, y0 + s, 8, top)
        for c in z: p.box(c0 - 1.5, x1 + 5, y0 - 1, y0 + s + 1, c - 5, c + 5, True)
    p.box(-75, JE + 1, 9, 11, 8, zc + 54)
    for bx, by in SCREW: p.cyl(JE + by, 6, zc - JX[1] + bx, 8, 3.4, cut=True)
    lx = h[1][0] * 174 / 191 + 2.5; g = Part("latch").box(lx, lx + 3, -186, -174, 10, 197).box(xf - 24, lx + 3, -183, -174, 10, 12)
    return [p, g], dict(z=z, zc=zc, by=16, top=top, standoffs=True)
def solid(d, p):
    f = f"{d}/{p.n}.json"; json.dump(p.c, open(f, "w")); r = subprocess.run([CLI, "run", f, "--quiet", "--out", f"{d}/{p.n}.step", "--out", f"{d}/{p.n}.stl"], capture_output=True, text=True); return p.n, r.returncode, (r.stderr + r.stdout)[-300:]
if __name__ == "__main__":
    for t in map(int, A.get("TILES", "1,6,12").split(",")):
        for name, f in dict(cake=cake, mast=mast, rack=rack).items():
            d = f"{HW}/out/tri/holder/{name}_{t:02d}"; os.makedirs(d, exist_ok=True); P, q = f(t); h = hull(t); P += common(h, q["z"]); q.update(tile=t, hull=h, name=name, parts=[p.n for p in P], JE=JE, JX=JX, T=T); json.dump(q, open(d + "/params.json", "w"))
            with ThreadPoolExecutor(4) as X: bad = [r for r in X.map(lambda p: solid(d, p), P) if r[1]]
            print(name, t, len(P), "parts", "ok" if not bad else bad)
