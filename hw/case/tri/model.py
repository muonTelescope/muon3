"""Three-tile frame of 2020 extrusion + electronics case, modelled in SolidCraft (command scripts run by solidcraft-cli).
  python3 hw/case/tri/model.py [TILE=1] [PITCH=75] [PHONE=pixel4|iphone16|none] [OUT=dir]     -> hw/out/tri/case/{part}.{step,stl}, assembly.{sc,step}, params.json
Works for all 12 inner HCal shapes: every tile is a trapezoid whose front and rear edges are parallel and 191 mm apart, so only the two rails
change (200 / 300 / 400 mm). The posts slide along the rails to the tile's corners, the clips slide up the posts to any tile spacing.
Printed: 6 stop clips (acute corners), 6 plain clips (other corners), 3 SiPM caps, 1 case base, 1 lid, 2 phone holder parts.
Phone: stands on the front left post, the one farthest from the amplifiers. Fixed foot with a slot for the USB plug; the top hook slides to any phone height.
Bought: 6 pieces of 2020 at 200 mm (4 posts, 2 ties), 2 rails, 8 corner brackets, M5 screws and slot-6 T-nuts.
Axes: x across the tiles, y from the front edge to the SiPM edge, z up. Middle of the lowest tile is z = 0. Units mm."""
import json, math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); HW = os.path.abspath(HERE + "/../.."); 
CLI = os.environ.get("SOLIDCRAFT_CLI", "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli")
A = dict(a.split("=") for a in sys.argv[1:]); TILE, PITCH = int(A.get("TILE", 1)), float(A.get("PITCH", 75)); PHONE = A.get("PHONE", "pixel4"); OUT = A.get("OUT", HW + "/out/tri/case"); os.makedirs(OUT, exist_ok=True)
B = json.load(open(HW + "/out/tri/board.json")); P = json.load(open(f"{HW}/../sim/geant4/gdml/mesh/InnerHCalTile{TILE:02d}_EJ200_mesh.json"))["params"]
h = P["hull_xy"]; ox, oy = h[0]; Q = [(x - ox, y - oy) for x, y in h]; FL, FR, RR, RL = Q; L = RL[1]; COUP = P["blocker"]["cx"] - ox
ZT = [i * PITCH for i in range(3)]

E, POST, TIE = 20.0, 200.0, 200.0                                        # extrusion size, post and tie length
WTOT = max(FR[0], RR[0]) - min(FL[0], RL[0]); RAIL = next(r for r in (200.0, 300.0, 400.0) if r >= WTOT - 4)
GAP_Y = (TIE - L) / 2; YF, YR = -GAP_Y, L + GAP_Y                      # inner faces of the front / rear posts and rails
ZB = -26.0; Z0, Z1 = ZB - E, ZB + POST                                  # top of the rails, floor, top of the posts
CLIP_T, JAW, SLOT, RIB_T = 4.0, 10.0, 8.2, 3.0                          # clip back plate, grip depth, slot height, jaw thickness
STOPS = {"fl": 12.0, "rr": RR[0] - 12.0}; PLAIN = {"fr": FR[0] - 10.0, "rl": RL[0] + 10.0}; PX = {**STOPS, **PLAIN}   # post centres
RX = (min(FL[0], RL[0]) + max(FR[0], RR[0])) / 2                         # rail centre
INS_D, INS_L, CLEAR = 4.0, 6.5, 3.4                                     # M3 heat-set insert, M3 clearance
PANEL, STAND, TB, HEAD, WALL, TOP, GAP, DUCT = 3.0, 4.0, B["thickness"], 5.4, 2.0, 2.2, 0.6, 10.0   # case: base, standoff, board, headroom, walls, cable space
CX, CZ = PX["rr"] - 30, PITCH                                          # the case hangs on the rear right post, turned toward the SiPMs
bx, bz = lambda x: CX - (x - B["w"] / 2), lambda y: CZ + B["h"] / 2 - y  # board (x, y down) seen from behind -> world
YP = YR + E; Y0 = YP + PANEL; YB = Y0 + STAND; YT = YB + TB; YC = YT + HEAD; YL = YC + TOP
holes = [(bx(q["x"]), bz(q["y"])) for q in B["holes"]]
part = {q["ref"]: q for q in B["parts"]}; mid = lambda r: ((part[r]["x0"] + part[r]["x1"]) / 2, (part[r]["y0"] + part[r]["y1"]) / 2)

# phone bodies: width, height, depth, corner radius, screen width, height, screen centre above the middle, name.  iPhone 16: Apple 121029; Pixel 4: 147.1 x 68.8 x 8.2 mm, 5.7 in 1080 x 2280
PHONES = dict(pixel4=(68.8, 147.1, 8.2, 9.0, 62.0, 130.9, -3.6, "Pixel 4"), iphone16=(71.6, 147.6, 7.8, 11.0, 65.1, 141.1, 0.0, "iPhone 16"))
PH = PHONES.get(PHONE, PHONES["pixel4"]); PW_IN, PD_IN = 76.0, 12.0     # pocket: phones up to 76 mm wide and 12 mm deep, thin case included; foam takes up the rest
HX, HY, HZ, HT = PX["fl"], YF - E, 8.0, 6.0                              # post centre, front face of the post, phone's lower edge, back plate thickness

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

def extrusion(name, axis, c, a0, a1):   # 2020 with 6 mm slots; c = centre in the two other axes, in x, y, z order
    m = M(name)
    def bar(u0, u1, v0, v1, cut=False, w="slot", e=0.0):
        r = {"x": (a0 - e, a1 + e, c[0] + u0, c[0] + u1, c[1] + v0, c[1] + v1), "y": (c[0] + u0, c[0] + u1, a0 - e, a1 + e, c[1] + v0, c[1] + v1), "z": (c[0] + u0, c[0] + u1, c[1] + v0, c[1] + v1, a0 - e, a1 + e)}[axis]; m.box(*r, cut=cut, w=w)
    bar(-10, 10, -10, 10, w="bar")
    for s in (-1, 1):
        for d0, d1, h in ((8.1, 11, 3.1), (6.0, 8.2, 5.5), (4.3, 6.1, 3.1)):
            lo, hi = sorted((s * d0, s * d1)); bar(lo, hi, -h, h, True, e=1); bar(-h, h, lo, hi, True, e=1)
    return m
def clip(z, corner):   # back plate on the post's inner face, tile edge in the jaws, one M5 above the tile, key in the slot against turning
    rear = corner[0] == "r"; m = M(f"Clip {corner} {round(z)}"); f = (lambda d: L - d) if rear else (lambda d: d); x = PX[corner]
    stop = {"fl": -1, "rr": 1}.get(corner, 0); x0, x1 = x - 10, x + 10; o = {-1: -3.0, 1: RR[0] + 3.0}.get(stop)
    if stop: x0, x1 = min(x0, o), max(x1, o)
    Y = lambda a, b: sorted((f(a), f(b)))
    m.box(x0, x1, *Y(-GAP_Y, -GAP_Y + CLIP_T), z - SLOT / 2 - RIB_T, z + 23, w="plate")
    for a in (z - SLOT / 2 - RIB_T, z + SLOT / 2): m.box(x0, x1, *Y(-GAP_Y, JAW), a, a + RIB_T, w="jaw")
    if stop: m.box(*sorted((o, o - stop * 2.4)), *Y(-GAP_Y, JAW), z - SLOT / 2 - 1, z + SLOT / 2 + 1, w="stop")
    m.box(x - 2.8, x + 2.8, *Y(-GAP_Y - 1.2, -GAP_Y + 1), z - SLOT / 2 - RIB_T, z + 8, w="key")
    return m.cyl(x, min(Y(-GAP_Y - 2, 2)), z + 15, 5.4, 8, cut=True, w="M5")
def bracket(name, x, y, z, u, v):   # cast 2020 corner bracket in the corner at (x, y, z), legs along the unit vectors u and v, 17 wide
    m = M(name); w = [i for i in range(3) if not u[i] and not v[i]][0]; p = (x, y, z)
    def b(a0, a1, b0, b1, h0, h1, cut=False):
        lo, hi = [0] * 3, [0] * 3
        for i in range(3):
            t = [p[i] + u[i] * a0 + v[i] * b0, p[i] + u[i] * a1 + v[i] * b1] if i != w else [p[i] + h0, p[i] + h1]; lo[i], hi[i] = min(t), max(t)
        m.box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], cut=cut)
    b(0, 19, 0, 3, -8.5, 8.5); b(0, 3, 0, 19, -8.5, 8.5)
    for h in (-8.5, 6.5): b(0, 12, 0, 12, h, h + 2)
    return m
def panel():
    hw, hh = B["w"] / 2 + GAP + WALL, B["h"] / 2 + GAP + WALL; m = M("Case base").box(CX - hw, CX + hw, YP, Y0, CZ - hh, CZ + hh + DUCT)
    for x, z in holes: m.cyl(x, Y0 - 1, z, 8.0, STAND + 1, w="boss")
    for x, z in holes: m.cyl(x, YP - 1, z, INS_D, PANEL + STAND + 2, cut=True, w="insert")
    for z in (CZ - 11, CZ + 11): m.cyl(CX + 30, YP - 1, z, 5.4, PANEL + 2, cut=True, w="M5")
    if "clip" in B: x0, y0, x1, y1 = B["clip"]; m.box(bx(x1) - 1.8, bx(x0) + 1.8, YP - 1, Y0 + 1, bz(y1) - 1.8, bz(y0) + 1.8, cut=True, w="debug clip")      # TC2030-CLIP goes on from behind
    return m.box(CX - 30, CX + 20, YP - 1, Y0 + 1, CZ + B["h"] / 2 + 3, CZ + B["h"] / 2 + 9, cut=True, w="cable slot")
RH = next(q["ref"] for q in B["parts"] if q["lcsc"] == "C2848306")
PORT = mid("J9")[0]
def lid():
    hw, hh = B["w"] / 2 + GAP, B["h"] / 2 + GAP; m = M("Lid").box(CX - hw - WALL, CX + hw + WALL, Y0, YL, CZ - hh - WALL, CZ + hh + DUCT + WALL)
    m.box(CX - hw, CX + hw, Y0 - 1, YC, CZ - hh, CZ + hh + DUCT, cut=True, w="cavity")
    for x, z in holes: m.cyl(x, YT, z, 6.4, HEAD + 1, w="column")
    for x, z in holes: m.cyl(x, YT - 1, z, CLEAR, HEAD + TOP + 2, cut=True, w="hole")
    zb = (CZ - hh - WALL - 1, CZ - hh + .3); zt = (CZ + hh + DUCT - .3, CZ + hh + DUCT + WALL + 1); u = mid("J1")[0]
    m.box(bx(u) - 6.5, bx(u) + 6.5, YT - 2, YC, *zb, cut=True, w="USB"); m.box(bx(PORT) - 6.5, bx(PORT) + 6.5, YT - 2, YC, *zb, cut=True, w="phone port")
    j = [mid(r)[1] for r in ("J5", "J7")]; m.box(CX + hw - .3, CX + hw + WALL + 1, YT - .2, YT + 4.2, bz(max(j) + 4.2), bz(min(j) - 4.2), cut=True, w="sensor plugs")
    for i in range(2): m.box(bx(mid(RH)[0] - 1.6 + 3 * i) - .8, bx(mid(RH)[0] - 1.6 + 3 * i) + .8, Y0 + 2, YC, *zb, cut=True, w="humidity vent")
    for i in (k for k in range(6) if 52 + 4.5 * k < B["w"] - 2 and abs(52 + 4.5 * k - PORT) > 8.5): m.box(bx(52 + 4.5 * i) - 1, bx(52 + 4.5 * i) + 1, Y0 + 2, YC, *zb, cut=True, w="vent")
    for i in range(14): m.box(bx(9 + 5 * i) - 1, bx(9 + 5 * i) + 1, Y0 + 2, YC, *zt, cut=True, w="vent")
    for r, d in (("SW1", 3.0), ("D1", 2.0)) + tuple((q["ref"], 2.0) for q in B["parts"] if q.get("value", "").startswith("HIT ")): x, y = mid(r); m.cyl(bx(x), YC - 1, bz(y), d, TOP + 2, cut=True, w=r)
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
    m.box(bx(part["U1"]["x1"]), bx(part["U1"]["x0"]), YT, YT + .9, bz(part["U1"]["y1"]), bz(part["U1"]["y0"]), w="RP2040"); return m.box(bx(part["J1"]["x1"]), bx(part["J1"]["x0"]), YT, YT + 3.3, bz(part["J1"]["y1"]), bz(part["J1"]["y0"]), w="USB-C")

def rib(m, z0, z1): return m.box(HX - 2.8, HX + 2.8, HY - 1, HY + 1.2, z0, z1, w="key")
def bolt(m, z): return m.cyl(HX, HY - HT - 1, z, 5.4, HT + 3, cut=True, w="M5").cyl(HX, HY - HT - 1, z, 10.6, 4.2, cut=True, w="head")
def foot():
    w = PW_IN / 2 + 3; y0 = HY - HT; m = M("Phone foot").box(HX - w, HX + w, y0, HY, HZ - 4, HZ + 30).box(HX - w, HX + w, y0 - PD_IN - 3, y0 + 1, HZ - 4, HZ, w="shelf")
    for s in (-1, 1):
        a = sorted((HX + s * w, HX + s * (w - 3))); m.box(*a, y0 - PD_IN - 3, y0 + 1, HZ - 1, HZ + 18, w="side"); b = sorted((HX + s * w, HX + s * (w - 15))); m.box(*b, y0 - PD_IN - 3, y0 - PD_IN, HZ - 1, HZ + 5, w="lip")
    m.box(HX - 8, HX + 8, y0 - PD_IN - 4, y0 - .5, HZ - 5, HZ + 1, cut=True, w="USB plug"); rib(m, HZ - 4, HZ + 30); return bolt(bolt(m, HZ + 7), HZ + 22)
def hook():
    z = HZ + PH[1]; y0 = HY - HT; m = M("Phone hook").box(HX - 20, HX + 20, y0, HY, z - 14, z + 18).box(HX - 20, HX + 20, y0 - PD_IN - 3, y0 + 1, z, z + 4, w="roof").box(HX - 20, HX + 20, y0 - PD_IN - 3, y0 - PD_IN, z - 5, z + 1, w="lip")
    return bolt(rib(m, z - 14, z + 18), z + 11)
def phone():
    w, h, d, r, *_ = PH; y1 = HY - HT; m = M("Phone").box(HX - w / 2 + r, HX + w / 2 - r, y1 - d, y1, HZ, HZ + h).box(HX - w / 2, HX + w / 2, y1 - d, y1, HZ + r, HZ + h - r)
    for a in (-1, 1):
        for b in (HZ + r, HZ + h - r): m.cyl(HX + a * (w / 2 - r), y1 - d, b, 2 * r, d, w="corner")
    return m

PRINT = {**{f"clip_{c}_{i}": clip(z, c) for c in PX for i, z in enumerate(ZT)}, "case_base": panel(), "lid": lid(), **{f"cap_{i}": cap(i) for i in range(3)}, **({"phone_foot": foot(), "phone_hook": hook()} if PHONE != "none" else {})}
yf, yr = YF - E / 2, YR + E / 2; zr = ZB - E / 2; xl, xr = RX - RAIL / 2, RX + RAIL / 2
FRAME = {"rail_front": extrusion("Rail front", "x", (yf, zr), xl, xr), "rail_rear": extrusion("Rail rear", "x", (yr, zr), xl, xr),
         "tie_left": extrusion("Tie left", "y", (xl + E / 2, zr), YF, YR), "tie_right": extrusion("Tie right", "y", (xr - E / 2, zr), YF, YR),
         **{f"post_{c}": extrusion(f"Post {c}", "z", (PX[c], yf if c[0] == "f" else yr), ZB, Z1) for c in PX},
         **{f"bracket_{c}": bracket(f"Bracket {c}", PX[c] + s * E / 2, yf if c[0] == "f" else yr, ZB, (s, 0, 0), (0, 0, 1)) for c, s in (("fl", 1), ("fr", -1), ("rl", 1), ("rr", -1))},
         **{f"bracket_t{n}": bracket(f"Bracket tie {n}", x, y, zr, (s, 0, 0), (0, t, 0)) for n, x, y, s, t in ((0, xl + E, YF, 1, 1), (1, xr - E, YF, -1, 1), (2, xl + E, YR, 1, -1), (3, xr - E, YR, -1, -1))}}
REF = {**FRAME, **{f"tile_{i}": tile(i) for i in range(3)}, **{f"coupler_{i}": coup(i) for i in range(3)}, "board": board(), **({"phone": phone()} if PHONE != "none" else {})}
def cli(name, cmds, *extra):
    f = f"{OUT}/{name}.json"; json.dump(dict(commands=cmds), open(f, "w")); r = subprocess.run([CLI, "run", f, "--quiet", *extra], capture_output=True, text=True); return name, r.returncode, (r.stderr + r.stdout)[-700:]
if __name__ == "__main__":
    json.dump(dict(phone=None if PHONE == "none" else dict(name=PHONE, w=PH[0], h=PH[1], d=PH[2], sw=PH[4], sh=PH[5], sdz=PH[6], x=HX, y=HY - HT, z=HZ), port=bx(PORT), tag=B.get("tag"), W=B["w"], H=B["h"], tile=TILE, pitch=PITCH, Y0=Y0, YB=YB, YT=YT, YC=YC, YL=YL, YR=YR, YF=YF, Z0=Z0, Z1=Z1, CX=CX, CZ=CZ, RAIL=RAIL, PX=PX, ZB=ZB, RX=RX, frame=list(FRAME), prints=list(PRINT), COUP=COUP, L=L, Q=Q, holes=holes, zt=ZT, jacks=[bx(x) for x in B["jack_x"]], ytop=bz(0)), open(OUT + "/params.json", "w"), indent=1)
    jobs = [(n, m.c, "--out", f"{OUT}/{n}.step", "--out", f"{OUT}/{n}.stl") for n, m in {**PRINT, **REF}.items()]
    with ThreadPoolExecutor(3) as X: bad = [r for r in X.map(lambda j: cli(*j), jobs) if r[1]]
    [print("FAILED", *r) for r in bad]
    if not bad:
        allc = sum((m.c for m in {**PRINT, **REF}.values()), []) + [dict(command="inspect.interference", params={})]
        n, rc, msg = cli("assembly", allc, "--results", "--json-out", f"{OUT}/results.json", "--save", f"{OUT}/assembly.sc", "--out", f"{OUT}/assembly.step"); print("assembly", rc, msg)
        if rc == 0: print("interference:", json.dumps(json.load(open(f"{OUT}/results.json"))[-1])[:1500])
