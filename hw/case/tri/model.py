"""Three-tile stand + electronics case, modelled in SolidCraft (command scripts run by solidcraft-cli).
  python3 hw/case/tri/model.py [TILE=1] [PITCH=75]      -> hw/out/tri/case/{part}.{step,stl}, assembly.{sc,step}, prints.3mf, params.json
Five printed part types: 2 side frames (tiles slide into their slots), 2 front bars, 1 rear panel (= case base), 1 lid, 3 SiPM caps.
Axes: x across the tiles, y from the front edge to the SiPM edge, z up. Middle of the lowest tile is z = 0. Units mm."""
import json, math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); HW = os.path.abspath(HERE + "/../.."); OUT = HW + "/out/tri/case"; os.makedirs(OUT, exist_ok=True)
CLI = os.environ.get("SOLIDCRAFT_CLI", "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli")
A = dict(a.split("=") for a in sys.argv[1:]); TILE, PITCH = int(A.get("TILE", 1)), float(A.get("PITCH", 75))
B = json.load(open(HW + "/out/tri/board.json")); P = json.load(open(f"{HW}/../sim/geant4/gdml/mesh/InnerHCalTile{TILE:02d}_EJ200_mesh.json"))["params"]
h = P["hull_xy"]; ox, oy = h[0]; Q = [(x - ox, y - oy) for x, y in h]; FL, FR, RR, RL = Q; L = RL[1]; COUP = P["blocker"]["cx"] - ox
ZT = [i * PITCH for i in range(3)]

CLR, PLATE, SLOT, RIB_T, RIB_W, POST = 0.8, 2.4, 8.2, 2.4, 5.0, 9.0     # tile clearance, side plate, slot height, rib thickness / depth, post width
YF, YR, Z0, Z1 = -CLR - 8, L + 15, -18.0, 2 * PITCH + 18                # frame ends
BAR, PANEL, ZS = 4.0, 2.4, (Z0 + 8, Z1 - 8)                             # front bar / rear panel thickness, screw heights
INS_D, INS_L, CLEAR = 4.0, 6.5, 3.4                                     # M3 heat-set insert, M3 clearance
STAND, TB, HEAD, WALL, TOP, GAP, DUCT = 4.0, B["thickness"], 5.4, 2.0, 2.2, 0.6, 10.0   # case: standoff, board, headroom, walls, cable space above the jacks

def edge(side, y):   # x of the tile's left / right edge at y
    a, b = (FL, RL) if side < 0 else (FR, RR); return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
K = {s: math.hypot(1, ((RL[0] - FL[0]) if s < 0 else (RR[0] - FR[0])) / L) for s in (-1, 1)}
ex = lambda s, y, d: edge(s, y) + s * d * K[s]                          # d mm outside the edge (negative: inside)
XL, XR = min(ex(-1, YR, CLR + PLATE), ex(-1, YF, CLR + PLATE)), max(ex(1, YR, CLR + PLATE), ex(1, YF, CLR + PLATE))
CX, CZ = (ex(-1, YR, CLR + PLATE) + ex(1, YR, CLR + PLATE)) / 2, PITCH
bx, bz = lambda x: CX - (x - B["w"] / 2), lambda y: CZ + B["h"] / 2 - y  # board (x, y down) seen from behind -> world
Y0 = YR + PANEL; YB = Y0 + STAND; YT = YB + TB; YC = YT + HEAD; YL = YC + TOP
holes = [(bx(q["x"]), bz(q["y"])) for q in B["holes"]]
part = {q["ref"]: q for q in B["parts"]}; mid = lambda r: ((part[r]["x0"] + part[r]["x1"]) / 2, (part[r]["y0"] + part[r]["y1"]) / 2)

class M:   # one body, built from prisms / boxes / cylinders
    def __init__(s, name): s.name, s.c, s.n = name, [], 0
    def tag(s, w): s.n += 1; return f"{s.name} {w} {s.n}"
    def op(s, cut): return dict(operation="cut", targets=[s.name]) if cut else (dict(operation="join", targets=[s.name]) if s.c else dict(operation="new", body_name=s.name))
    def box(s, x0, x1, y0, y1, z0, z1, cut=False, w="box"):
        s.c.append(dict(command="solid.box", params=dict(length=x1 - x0, width=y1 - y0, height=z1 - z0, corner=[x0, y0, z0], name=s.tag(w), **s.op(cut)))); return s
    def prism(s, pts, z0, z1, cut=False, w="prism"):
        t = s.tag(w); o = s.op(cut)
        s.c += [dict(command="sketch.create", params=dict(plane="XY", offset=z0, name=t + " sketch")), dict(command="sketch.line", params=dict(points=[list(p) for p in pts], closed=True)),
                dict(command="sketch.finish", params={}), dict(command="solid.extrude", params=dict(distance=z1 - z0, name=t, **o))]; return s
    def cyl(s, x, y, z, d, l, axis="Y", cut=False, w="cyl"):
        s.c.append(dict(command="solid.cylinder", params=dict(diameter=d, height=l, base=[x, y, z], axis=axis, name=s.tag(w), **s.op(cut)))); return s

def side(s, name):
    m = M(name); quad = lambda y0, y1, d0, d1: [(ex(s, y0, d0), y0), (ex(s, y1, d0), y1), (ex(s, y1, d1), y1), (ex(s, y0, d1), y0)]
    m.prism(quad(YF, YR, CLR, CLR + PLATE), Z0, Z1, w="plate")
    for z in ZS:
        for y0, y1 in ((YF, -CLR), (YR - 10, YR)): m.prism(quad(y0, y1, -POST, CLR + 1), z - 8, z + 8, w="screw block")
    for z in ZT:
        for y0, y1 in ((-CLR - 3, -CLR), (L + CLR, L + CLR + 3)): m.prism(quad(y0, y1, -RIB_W, CLR + 1), z - SLOT / 2 - 1, z + SLOT / 2 + 1, w="stop")
    for z in ZT:
        for a in (z - SLOT / 2 - RIB_T, z + SLOT / 2): m.prism(quad(-CLR - 3, L + CLR + 3, -RIB_W, CLR + 1), a, a + RIB_T, w="rib")
    x = sorted((ex(s, 0, -1), ex(s, L, -1), ex(s, 0, 9), ex(s, L, 9)))
    for z in ZT[:2]:
        for y0, y1 in ((6, L / 2 - 4), (L / 2 + 4, L - 6)):
            m.prism(quad(y0, y1, CLR - .5, CLR + PLATE + 1), z + 11, z + PITCH - 11, cut=True, w="window")
    for z in ZS: m.cyl(ex(s, YF, -3.8), YF - 1, z, INS_D, INS_L + 1, cut=True, w="insert"); m.cyl(ex(s, YR, -3.8), YR - INS_L, z, INS_D, INS_L + 1, cut=True, w="insert")
    return m
def bar(z, name):
    m = M(name).box(ex(-1, YF, CLR + PLATE), ex(1, YF, CLR + PLATE), YF - BAR, YF, z - 8, z + 8)
    for s in (-1, 1): m.cyl(ex(s, YF, -3.8), YF - BAR - 1, z, CLEAR, BAR + 2, cut=True, w="hole")
    return m
def panel():
    m = M("Rear panel").box(ex(-1, YR, CLR + PLATE), ex(1, YR, CLR + PLATE), YR, Y0, Z0, Z1)
    for x, z in holes: m.cyl(x, Y0 - 1, z, 8.0, STAND + 1, w="boss")
    for x, z in holes: m.cyl(x, YR - 1, z, INS_D, PANEL + STAND + 2, cut=True, w="insert")
    for s in (-1, 1):
        for z in ZS: m.cyl(ex(s, YR, -3.8), YR - 1, z, CLEAR, PANEL + 2, cut=True, w="hole")
    return m.box(CX - 30, CX + 30, YR - 1, Y0 + 1, CZ + 30, CZ + 36, cut=True, w="cable slot")
def lid():
    hw, hh = B["w"] / 2 + GAP, B["h"] / 2 + GAP; m = M("Lid").box(CX - hw - WALL, CX + hw + WALL, Y0, YL, CZ - hh - WALL, CZ + hh + DUCT + WALL)
    m.box(CX - hw, CX + hw, Y0 - 1, YC, CZ - hh, CZ + hh + DUCT, cut=True, w="cavity")
    for x, z in holes: m.cyl(x, YT, z, 6.4, HEAD + 1, w="column")
    for x, z in holes: m.cyl(x, YT - 1, z, CLEAR, HEAD + TOP + 2, cut=True, w="hole")
    zb = (CZ - hh - WALL - 1, CZ - hh + .3); zt = (CZ + hh + DUCT - .3, CZ + hh + DUCT + WALL + 1); u, c = mid("J1")[0], mid("J6")[0]
    m.box(bx(u) - 6.5, bx(u) + 6.5, YT - 2, YC, *zb, cut=True, w="USB"); m.box(bx(c) - 7.5, bx(c) + 7.5, YT - .5, YT + 3.5, *zb, cut=True, w="microSD")
    for i in range(6): m.box(bx(52 + 4.5 * i) - 1, bx(52 + 4.5 * i) + 1, Y0 + 2, YC, *zb, cut=True, w="vent")
    for i in range(14): m.box(bx(9 + 5 * i) - 1, bx(9 + 5 * i) + 1, Y0 + 2, YC, *zt, cut=True, w="vent")
    for r, d in (("SW1", 3.0), ("D1", 2.0)): x, y = mid(r); m.cyl(bx(x), YC - 1, bz(y), d, TOP + 2, cut=True, w=r)
    return m
def cap(i):
    z = ZT[i]; m = M(f"SiPM cap {i}").box(COUP - 13, COUP + 13, L - 3, L + 12.8, z - 7.2, z + 7.2)
    m.box(COUP - 11, COUP + 11, L - 4, L + 11.2, z - 5.6, z + 5.6, cut=True, w="cavity"); m.box(COUP - 14, COUP + 14, L - 4, L + .2, z - 4.1, z + 4.1, cut=True, w="tile slot")
    return m.box(COUP - 2, COUP + 2, L + 10, L + 14, z - 1.6, z + 1.6, cut=True, w="cable")
def tile(i): return M(f"Tile {i}").prism(Q, ZT[i] - 3.75, ZT[i] + 3.75)            # 7 mm scintillator + reflector + wrap
def coup(i): return M(f"Coupler {i}").box(COUP - 8, COUP + 8, L, L + 6, ZT[i] - 4, ZT[i] + 4).box(COUP - 7, COUP + 7, L + 6, L + 7, ZT[i] - 4, ZT[i] + 4, w="SiPM board")
def board():
    m = M("Board").box(CX - B["w"] / 2, CX + B["w"] / 2, YB, YT, CZ - B["h"] / 2, CZ + B["h"] / 2)
    for x, z in holes: m.cyl(x, YB - 1, z, 3.2, TB + 2, cut=True, w="hole")
    m.box(bx(part["U1"]["x1"]), bx(part["U1"]["x0"]), YT, YT + 3.2, bz(part["U1"]["y1"]), bz(part["U1"]["y0"]), w="ESP32"); return m.box(bx(part["J1"]["x1"]), bx(part["J1"]["x0"]), YT, YT + 3.3, bz(part["J1"]["y1"]), bz(part["J1"]["y0"]), w="USB-C")

PRINT = {"side_left": side(-1, "Side left"), "side_right": side(1, "Side right"), "bar_bottom": bar(ZS[0], "Bar bottom"), "bar_top": bar(ZS[1], "Bar top"), "rear_panel": panel(), "lid": lid(), **{f"cap_{i}": cap(i) for i in range(3)}}
REF = {**{f"tile_{i}": tile(i) for i in range(3)}, **{f"coupler_{i}": coup(i) for i in range(3)}, "board": board()}
def cli(name, cmds, *extra):
    f = f"{OUT}/{name}.json"; json.dump(dict(commands=cmds), open(f, "w")); r = subprocess.run([CLI, "run", f, "--quiet", *extra], capture_output=True, text=True); return name, r.returncode, (r.stderr + r.stdout)[-700:]
if __name__ == "__main__":
    json.dump(dict(tile=TILE, pitch=PITCH, Y0=Y0, YB=YB, YT=YT, YC=YC, YL=YL, YR=YR, YF=YF, Z0=Z0, Z1=Z1, CX=CX, CZ=CZ, XL=XL, XR=XR, COUP=COUP, L=L, Q=Q, holes=holes, zt=ZT, jacks=[bx(x) for x in B["jack_x"]], ytop=bz(0)), open(OUT + "/params.json", "w"), indent=1)
    jobs = [(n, m.c, "--out", f"{OUT}/{n}.step", "--out", f"{OUT}/{n}.stl") for n, m in {**PRINT, **REF}.items()]
    with ThreadPoolExecutor(3) as X: bad = [r for r in X.map(lambda j: cli(*j), jobs) if r[1]]
    [print("FAILED", *r) for r in bad]
    if not bad:
        allc = sum((m.c for m in {**PRINT, **REF}.values()), []) + [dict(command="inspect.interference", params={})]
        n, rc, msg = cli("assembly", allc, "--results", "--json-out", f"{OUT}/results.json", "--save", f"{OUT}/assembly.sc", "--out", f"{OUT}/assembly.step"); print("assembly", rc, msg)
        if rc == 0: print("interference:", json.dumps(json.load(open(f"{OUT}/results.json"))[-1])[:1500])
