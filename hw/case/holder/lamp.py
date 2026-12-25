"""The lamp: three wrapped sPHENIX tiles inside soft, translucent, single-wall printed sections that glow when a muon passes.   python lamp.py [TILES=1] -> ../../out/tri/holder/lamp_<tile>/*.stl, params.json, checks.json
Sections (short, tall, cap) are free-form, so they are meshes, made here for vase mode. base is an ordinary print. panel is an ordinary print that carries the board, all cables and an empty seat for an LED strip; every joint screws into it. Needs numpy, trimesh, manifold3d, shapely.
Axes: origin at the tile's rear right (sensor) corner, y to the rear, z up from the desk; mm."""
import json, math, os, sys
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); HW = os.path.abspath(HERE + "/../.."); A = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
T, W = 7.5, .7                                                # wrapped tile; wall: one 0.7 mm line from a 0.4 mm nozzle
B, S, N, C = 2.9, 3.9, -3.0, -1.1                             # outer face beyond the tile edge: beside a tile, skirt, ledge, clamp
S1 = 22.0; SEAT = (S1, S1 + 50, S1 + 150); LEDGE = [s + 7 for s in SEAT]; Z = [l + T / 2 for l in LEDGE]; TOP = 226.0
DL, DR, DY = -109.0, -7.0, 27.5                               # room for the spine behind the tiles: left, right, depth (outer face)
BOARD = dict(x0=-97.5, usb=162.0, y=16.4); JX = (15.7, 30.94, 46.18); BH = ((3.5, 42.5), (75.5, 42.5), (3.5, 3.5), (75.5, 3.5))    # left end, lowest (USB) edge, underside; parts face the back; jacks; screw holes (from the left end, above the USB edge)
PY, PT, PTOP = 10.4, 3.0, 213.0                               # panel: front face, thickness, top; its front lies on the print bed, so it needs no supports
LED = dict(x=-90.0, w=10.4, d=1.2, z0=20.0)                   # empty seat for a standard 10 mm LED strip
def hull(t): h = json.load(open(f"{HW}/../sim/geant4/gdml/mesh/InnerHCalTile{t:02d}_EJ200_mesh.json"))["params"]["hull_xy"]; return [(x - h[2][0], y - h[2][1]) for x, y in h]
def offset(h, d):
    L = []
    for i in range(4): (x0, y0), (x1, y1) = h[i], h[(i + 1) % 4]; dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy); L.append((x0 + dy / n * d[i], y0 - dx / n * d[i], dx, dy))
    P = []
    for i in range(4): x0, y0, a, b = L[i - 1]; x1, y1, c, e = L[i]; k = ((x1 - x0) * e - (y1 - y0) * c) / (a * e - b * c); P.append((x0 + a * k, y0 + b * k))
    return P
def RB(h, i):                                                 # largest outer corner radius beside a tile that still leaves its sharp corner 0.3 mm of room
    p, a, b = (np.array(h[k % 4]) for k in (i, i - 1, i + 1)); u, v = (a - p) / np.linalg.norm(a - p), (b - p) / np.linalg.norm(b - p); s = math.sin(math.acos(u @ v) / 2); return (B - W - .3 * s) / (1 - s) + W
def outline(h, d, f, w=0, n=16, m=26, e=0):                         # d: offset of front and sides; e: duct drawn in, inside a joint; f: 0 at a tile .. 1 on the belly: rounder corners and bowed sides; w: inwards by the wall
    rear = B + min(1, max(0, d - B)) + .75 * max(0, d - B - 1); O = offset(h, (d - w, d - w, B - w, d - w)); dr = min(DR, offset(h, (N - 1,) * 4)[2][0] - 3); g = rear - B - w - e
    P = [O[0], O[1], O[2], (dr + g, DY + g), (DL - g, DY + g), O[3]]; R = [max(.6, RB(h, i) + max(0, d - B) + 24 * f - w) for i in (0, 1)] + [max(.8, 3 - w) + 12 * f, 9 - w + 14 * f, 9 - w + 14 * f, max(.8, 3 - w) + 12 * f]; Q, E = [], []
    for i, r in enumerate(R):
        p = np.array(P[i]); u, v = np.array(P[i - 1]) - p, np.array(P[(i + 1) % 6]) - p; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv; g2 = math.acos(np.clip(u @ v, -1, 1)) / 2; r = min(r, .46 * min(lu, lv) * math.tan(g2)); k = (u + v) / np.linalg.norm(u + v); o = p + k * r / math.sin(g2); s0, e0 = p + u * r / math.tan(g2) - o, p + v * r / math.tan(g2) - o; a0 = math.atan2(s0[1], s0[0]); da = (math.atan2(e0[1], e0[0]) - a0 + math.pi) % (2 * math.pi) - math.pi; E.append([o + r * np.array([math.cos(a0 + da * q / (n - 1)), math.sin(a0 + da * q / (n - 1))]) for q in range(n)])
    for i in range(6):                                        # arcs, then the side to the next corner, bowed outwards by up to 3.5 mm
        Q += E[i]; a, b = E[i][-1], E[(i + 1) % 6][0]; t = b - a; nrm = np.array([t[1], -t[0]]) / max(1e-9, np.linalg.norm(t)); sag = 3.5 * f * min(1, np.linalg.norm(t) / 90) if i in (0, 1, 5) else 0
        Q += [a + t * q / (m + 1) + nrm * sag * (1 - (2 * q / (m + 1) - 1) ** 2) ** 2 for q in range(1, m + 1)]
    return np.array(Q)
def f_of(d): t = np.clip((d - B) / 9.5, 0, 1); return float(t * t * (3 - 2 * t))
def belly(z0, d0, z1, d1, amp, p, step=1.0):                  # soft bulge between two pinches; the start leans out by no more than 45 degrees
    n = int((z1 - z0) / step); return [(z0 + (z1 - z0) * i / n, d0 + (d1 - d0) * i / n + amp * (1 - abs(2 * i / n - 1) ** p)) for i in range(n + 1)]
def skirt(s): return [(s - 6, S), (s - .2, S), (s + .8, B)]
def clamp(l): return [(l + 7.6, B), (l + 11.6, C), (l + 12.1, C)]
PIN = 1.1
def neck(s): return [(s, B), (s + PIN, B - PIN, PIN), (s + 5.9, N, PIN), (s + 7, N, PIN)]
def dome(z0): n = 40; H = TOP - z0; return [(z, min(C + (z - z0) * .95, 13.0 - 11.5 * max(0, 1 - (TOP - z) / 17) ** 1.5), 0, .75 * (z > TOP - 17)) for z in np.linspace(z0, TOP, n + 1)]     # the last number keeps the corners round to the very top
def prof(name):
    s1, s2, s3 = SEAT; l1, l2, l3 = LEDGE; e = 12.1
    return dict(short=lambda: skirt(s1) + clamp(l1) + belly(l1 + e, C, s2 - 6.5, B, 7.6, 1.5)[1:] + neck(s2)[1:], tall=lambda: skirt(s2) + clamp(l2) + belly(l2 + e, C, s3 - 6.5, B, 12.2, 2.5)[1:] + neck(s3)[1:], cap=lambda: skirt(s3) + clamp(l3) + dome(l3 + e)[1:])[name]()
def stack(h, p, w=0, fs=1):                              # closed solid through all outlines
    p = [(*q, 0, 0)[:4] for q in p]; L = [outline(h, d, max(fs * f_of(d), fm), w, e=e) for z, d, e, fm in p]; n = len(L[0]); V = [np.c_[q, np.full(n, z)] for q, (z, *_) in zip(L, p)]; F = []
    for i in range(len(V) - 1):
        a, b = i * n, (i + 1) * n; j = np.arange(n); k = (j + 1) % n; F += [np.c_[a + j, a + k, b + k], np.c_[a + j, b + k, b + j]]
    V = np.vstack(V); F = np.vstack(F)
    for q, zz, flip in ((L[0], 0, True), (L[-1], len(L) - 1, False)):
        import mapbox_earcut as mb; tri = mb.triangulate_float64(q, np.array([n], np.uint32)).reshape(-1, 3).astype(int); x = q[tri]; u, v = x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]; ar = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; tri = np.where((ar[:, None] < 0) != flip, tri[:, ::-1], tri); F = np.vstack([F, tri + zz * n])
    m = trimesh.Trimesh(V, F, process=True); return m if m.volume > 0 else trimesh.Trimesh(V, F[:, ::-1], process=True)
def ext(p, e): return [(p[0][0] - e, *p[0][1:])] + p + [(p[-1][0] + e, *p[-1][1:])]                                          # so that the inside cuts right through the ends
D = lambda a, b: trimesh.boolean.difference([a] + b, engine="manifold")
box = lambda x0, x1, y0, y1, z0, z1: trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]])
def cyl(x, y, z0, z1, r): m = trimesh.creation.cylinder(r, z1 - z0, sections=40); m.apply_translation([x, y, (z0 + z1) / 2]); return m
def ycyl(x, z, y0, y1, r, n=40): m = trimesh.creation.cylinder(r, y1 - y0, sections=n); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0])); m.apply_translation([x, (y0 + y1) / 2, z]); return m
U = lambda a: trimesh.boolean.union(a, engine="manifold")
def label(txt, x, z, size, depth, y, face):                   # letters sunk into the panel; face +1: read from the back, -1: from the front
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties; from shapely.geometry import Polygon
    p = None
    for q in TextPath((0, 0), txt, size=size, prop=FontProperties(family="DejaVu Sans", weight="bold")).to_polygons(): g = Polygon(q).buffer(0); p = g if p is None else p.symmetric_difference(g)
    x0, _, x1, z1 = p.bounds; L = []
    for g in getattr(p, "geoms", [p]):
        m = trimesh.creation.extrude_polygon(g, depth + 1); v = m.vertices.copy(); u = v[:, 0] - (x0 + x1) / 2; m.vertices = np.c_[x - face * u, y + face * (1 - v[:, 2]), z + v[:, 1] - z1 / 2]; m.fix_normals(); L.append(m)
    return L
def bosses(): return [(x, s + 4) for s in SEAT for x in (-101.7, -14.3)]                                                 # each joint: two screws from the back into the panel
def panel(h, xc):
    B0 = BOARD; ye = PY + PT; add = [trimesh.boolean.intersection([box(-105.4, -10.6, PY, ye, 2.6, PTOP), stack(h, [(0, N, PIN), (240, N, PIN)], 2.4)], engine="manifold")] + [ycyl(B0["x0"] + a, B0["usb"] + c, ye - .5, B0["y"], 3.2) for a, c in BH]
    for x, z in bosses(): g = 2.4 if z < 30 else W + .4; add.append(trimesh.boolean.intersection([ycyl(x, z, ye - .5, DY + 2, 3.7), stack(h, [(0, B, PIN), (240, B, PIN)], g), stack(h, [(0, N, PIN), (240, N, PIN)], g)], engine="manifold"))
    ux = [B0["x0"] + 79 - v for v in (17.0, 64.5)]
    for x in ux: add += [box(x + k * 3.7 - 1.2, x + k * 3.7 + 1.2, ye - .5, ye + 7, z - 4, z + 4) for k in (-1, 1) for z in (118, 62)]          # forks that keep the two USB cables straight
    cut = [ycyl(x, z, ye - 1.5, DY + 3, 1.25) for x, z in bosses()] + [ycyl(B0["x0"] + a, B0["usb"] + c, PY + 1.4, DY, 1.25) for a, c in BH]
    jx = [B0["x0"] + 79 - v for v in JX]
    for i, x in enumerate(jx):                                # one straight groove a cable, from just above its tile to its own jack; every 30 mm a lip narrows the mouth
        z0 = Z[i] + 14; cut += [box(x - .7, x + .7, PY + .6, PY + 1.7, z0, PTOP + 1), box(x - .45, x + .45, PY - 1, PY + 1, z0, PTOP + 1)]; z = z0
        while z < PTOP: cut.append(box(x - .8, x + .8, PY - 1, PY + 1, z - 1, min(z + 24, PTOP + 1))); z += 30
        cut += [box(x - 1.5, x + 1.5, PY - 1, ye + 1, PTOP - 2.2, PTOP + 1)] + label(str(i), x + 5.5, z0 + 5, 7, .6, PY, -1)
    cut += [box(LED["x"], LED["x"] + LED["w"], PY - 1, PY + LED["d"], LED["z0"], PTOP + 1), box(LED["x"] + 1.2, LED["x"] + 9.2, PY - 1, ye + 1, B0["usb"] - 9, B0["usb"] - 4)]         # LED seat, and the slot for its three wires
    cut += [box(x + k * 3.2 - .9, x + k * 3.2 + .9, PY - 1, ye + 1, 34, 38) for x in ux for k in (-1, 1)]                                       # a cable tie for each USB cable, so that a tug never reaches the board
    cut += label("MUON3", xc, 138, 9, .6, ye, 1) + [box(xc - 16, xc + 16, ye - .3, ye + 1, 84, 100)]
    p = D(U(add), cut); o = stack(h, [(0, S + 3.2), (15.0, S + 3.2)]); i = stack(h, [(1.2, S + .25), (15.5, S + .25)]); k = stack(h, [(-1, B - 1), (3, B - 1)])   # drill guide: hooks under a skirt
    q = D(o, [i, k, box(-300, 300, -400, 14, -5, 20)] + [ycyl(x, 1.2 + 10, 14, 60, 1.6) for x, _ in bosses()[:2]]); return p, q
def foot(z): return B + 12 * (1 - (z / 15.5) ** 1.5) - (1.6 * (1 - z / 2.4) if z < 2.4 else 0)
def feet(h):                                                  # as far out as a 10 mm rubber foot still sits fully on the rounded base
    from shapely.geometry import Polygon, Point; from shapely.ops import nearest_points
    p = Polygon(outline(h, foot(0), .3)).buffer(-6); x0, y0, x1, y1 = p.bounds; return [tuple(map(float, nearest_points(p, Point(c))[0].coords[0])) for c in ((h[0][0] - 25, y0 - 10), (h[1][0] + 25, y0 - 10), (DL - 25, y1 + 10), (10, y1 + 10))]
def make(t):
    h = hull(t); d = f"{HW}/out/tri/holder/lamp_{t:02d}"; os.makedirs(d, exist_ok=True); M = {}
    for n in ("short", "tall", "cap"):
        p = prof(n); o = stack(h, p); q = ext(p, .5); v = []
        if n == "cap": t0 = TOP - .92; q = [(p[0][0] - .5, *p[0][1:])] + [x for x in p if x[0] < t0 - .1] + [(t0, float(np.interp(t0, [x[0] for x in p], [x[1] for x in p])), 0, .75)]; v = [box(BOARD["x0"] + 9 + 9 * k, BOARD["x0"] + 12 + 9 * k, 7, 21, t0, TOP + 1) for k in range(7)]      # closed top, four layers; warm air leaves through slots in it
        M[n] = D(o, [stack(h, q, W)] + v); M[n + "_vase"] = D(o, v) if v else o
    ft = [(z, foot(z)) for z in np.linspace(0, 15.5, 24)]; o = stack(h, ft + neck(S1)[1:], 0, .3); ip = [(2.4, B)] + [(z, dd) for z, dd in ft if z > 2.4] + neck(S1)[1:]; i = stack(h, ip + [(LEDGE[0] + .5, N, PIN)], 2.0, .3); b = D(o, [i])
    # base: gate at the back for two USB plugs, closed later by the foot of the spine; two screws for the spine; four recesses for rubber feet
    from shapely.geometry import Polygon
    floor = trimesh.creation.extrude_polygon(Polygon(offset(h, (-32,) * 4)).buffer(14), 6); floor.apply_translation([0, 0, -1])      # open floor: less plastic, and air comes in
    xc = BOARD["x0"] + 38.25; b = D(b, [box(xc - 17, xc + 17, DY - 8, DY + 20, 4, 15)] + [cyl(x, y, -.1, 1.0, 5.2) for x, y in feet(h)] + [floor]); M["base"] = b
    M["panel"], M["jig"] = panel(h, xc)
    e = (h[2][0] - h[1][0]) / 191
    for i, z in enumerate(Z): a = trimesh.creation.extrude_polygon(Polygon(h), T); a.apply_translation([0, 0, z - T / 2]); k = trimesh.creation.extrude_polygon(Polygon([(-53 - 12 * e, -12), (-14 - 12 * e, -12), (-14, 0), (-14, 8), (-53, 8), (-53, 0)]), 10); k.apply_translation([0, 0, z - 5]); M[f"tile_{i}"] = trimesh.boolean.union([a, k], engine="manifold")
    for n, m in M.items(): m.export(f"{d}/{n}.stl")
    q = dict(tile=t, hull=h, z=Z, seats=SEAT, ledges=LEDGE, top=TOP, board=BOARD, T=T, wall=W, duct=[DL, DR, DY], xc=xc, jx=[BOARD["x0"] + 79 - v for v in JX], bosses=bosses(), led=LED, feet=feet(h), panel=[PY, PT, PTOP], parts=["base", "short", "tall", "cap", "panel"] + [f"tile_{i}" for i in range(3)], profiles={n: [tuple(map(float, x)) for x in prof(n)] for n in ("short", "tall", "cap")}); json.dump(q, open(d + "/params.json", "w")); return h, d, M, q
if __name__ == "__main__":
    for t in map(int, A.get("TILES", "1").split(",")): h, d, M, q = make(t); print(t, {n: (m.is_volume, [round(float(v)) for v in np.ptp(m.bounds, axis=0)], round(m.volume / 1000)) for n, m in M.items()})
