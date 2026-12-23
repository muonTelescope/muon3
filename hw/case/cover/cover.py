"""One-piece PETG cover for the top of the station board, modelled in SolidCraft.   python3 cover.py [CABLE=1.13]   -> hw/out/tri/cover/cover.{step,stl,sc}
Shaped around the parts: insulates the high voltage, holds the three U.FL plugs down and grips their cables. A tongue in the roof is the BOOT button.
Print in plain PETG, never in conductive filament: the shells of the tile connectors carry up to 84 V, 94 V in a fault.
Four M3 x 8 screws go through cover and board into nuts below, which are also the feet. The four high-voltage test pads on the bare back need insulating tape.
Axes: x as on the board, y = -(board y), z = 0 at the board's top face. Prints flat, upside down, without supports."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); HW = os.path.abspath(HERE + "/../.."); CLI = os.environ.get("SOLIDCRAFT_CLI", "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli")
A = dict(a.split("=") for a in sys.argv[1:]); OUT = A.get("OUT", HW + "/out/tri/cover"); CABLE = float(A.get("CABLE", 1.13)); os.makedirs(OUT, exist_ok=True)
B = json.load(open(HW + "/out/tri/board.json")); POCK = json.load(open(HERE + "/pockets.json")); W, H, T = B["w"], B["h"], B["thickness"]; part = {p["ref"]: p for p in B["parts"]}; JX = B["jack_x"]
mid = lambda r: ((part[r]["x0"] + part[r]["x1"]) / 2, -(part[r]["y0"] + part[r]["y1"]) / 2)
GAP, WALL, LIFT, ZL, SEAT = .3, 1.4, .3, 5.0, .8               # board to cover, wall, cover above bare board, top of the roof, depth of the screw-head recess
L0, L1 = GAP, GAP + WALL; ZC = 1.5; NOSE, NW = L1 + 1.8, 5.0   # offsets from the board edge; cable axis; the cable clamps stick out this far
SHELL = [(8.94, 3.16, mid(r)[0]) for r in ("J1", "J9")]; ZU = 1.58
BT = dict(L=13.0, w=6.0, t=1.0, gap=.5, air=.25, top=1.95)    # BOOT tongue: root to plunger, width, thickness, slit, free travel, height of the switch
class M:
    def __init__(s, name): s.name, s.c, s.n = name, [], 0
    def tag(s, w): s.n += 1; return f"{w} {s.n}"
    def op(s, cut): return dict(operation="cut", targets=[s.name]) if cut else (dict(operation="join", targets=[s.name]) if s.c else dict(operation="new", body_name=s.name))
    def box(s, x0, x1, y0, y1, z0, z1, cut=False, w="box"): s.c.append(dict(command="solid.box", params=dict(length=round(x1 - x0, 4), width=round(y1 - y0, 4), height=round(z1 - z0, 4), corner=[round(v, 4) for v in (x0, y0, z0)], name=s.tag(w), **s.op(cut)))); return s
    def rim(s, d, z0, z1, r, cut=False, w="body"):            # rounded box, d outside the board edge
        t = s.tag(w); o = s.op(cut); s.c += [dict(command="sketch.create", params=dict(plane="XY", offset=z0, name=t + " sketch")), dict(command="sketch.rectangle.rounded", params=dict(p0=[-d, -H - d], p1=[W + d, d], radius=r)), dict(command="sketch.finish", params={}), dict(command="solid.extrude", params=dict(distance=round(z1 - z0, 4), name=t, **o))]; return s
    def polys(s, P, z0, z1, w):
        t = s.tag(w); s.c.append(dict(command="sketch.create", params=dict(plane="XY", offset=z0, name=t + " sketch")))
        for p in P:
            for q in [p["out"]] + p["holes"]: s.c.append(dict(command="sketch.line", params=dict(points=[[x, -y] for x, y in q], closed=True)))
        s.c += [dict(command="sketch.finish", params={}), dict(command="solid.extrude", params=dict(distance=round(z1 - z0, 4), name=t, **s.op(True)))]; return s
    def cyl(s, x, y, z0, z1, d, cut=False, w="hole"): s.c.append(dict(command="solid.cylinder", params=dict(diameter=d, height=round(z1 - z0, 4), base=[x, y, z0], axis="Z", name=s.tag(w), **s.op(cut)))); return s
    def cyl_y(s, x, z, y0, y1, d, w="cable"): s.c.append(dict(command="solid.cylinder", params=dict(diameter=round(d, 4), height=round(y1 - y0, 4), base=[x, y0, z], axis="Y", name=s.tag(w), **s.op(True)))); return s
    def text(s, x, y, z, t, h, deep, ang=0): n = s.tag("text"); s.c += [dict(command="sketch.create", params=dict(plane="XY", offset=round(z - deep, 4), name=n + " sketch")), dict(command="sketch.text", params=dict(at=[x, y], text=t, height=h, align="center", vertical_align="middle", angle=ang)), dict(command="sketch.finish", params={}), dict(command="solid.extrude", params=dict(distance=deep + .5, name=n, **s.op(True)))]; return s
SCREW = [(q["x"], -q["y"]) for q in B["holes"]]; LEDS = [mid(p["ref"]) for p in B["parts"] if p["ref"] == "D1" or (p["value"] or "").startswith("HIT ")]
SIDE = [(mid(r)[1] - 3.4, mid(r)[1] + 3.4) for r in ("J5", "J7")]; AIR = (26.4, 32.4); LOW = -T - 1
def cover():
    m = M("cover").rim(L1, -T, ZL, 4.0); m.rim(L0, LOW, LIFT, 2.6, True, "board")
    for x, y in SCREW: m.cyl(x, y, 0, 1, 6.2, w="boss")
    for i, l in enumerate(POCK): m.polys(l["polys"], 0 if i == 0 else POCK[i - 1]["z"] - .01, l["z"], "pocket")
    d = CABLE + .07
    for x in JX: m.box(x - NW / 2, x + NW / 2, L1 - .5, NOSE, -T, ZL, w="clamp"); m.cyl_y(x, ZC, -1, NOSE + 1, d); m.box(x - d / 2 + .13, x + d / 2 - .13, -1, NOSE + 1, 0, ZC, True, "snap neck"); m.box(x - 1, x + 1, -1, NOSE + 1, LOW, ZC - d / 2 - .35, True, "cable way in")
    for w, h, x in SHELL: m.box(x - w / 2 - .3, x + w / 2 + .3, -H - 5, -H + .5, LOW, 3.55, True, "USB shell"); m.box(x - 6.4, x + 6.4, -H - 5, -H - .9, LOW, ZU + 3.55, True, "USB plug")      # room for the plug's plastic body, 12.35 x 6.5 mm at most
    for i, (a, b) in enumerate(SIDE): m.box(-L1 - 1 if i == 0 else -L1 + .5, .5, a, b, LOW, 3.45, True, "side plug")      # J7 keeps a 0.5 mm wall to cut out if the sensor port is used
    for x in AIR: m.box(x - .7, x + .7, -H - L1 - 1, -H + .2, -1, 1.1, True, "air")
    for x, y in LEDS: m.cyl(x, y, .5, ZL - .6, 2.6, True, "light")                                                          # 0.6 mm of PETG stays as a window
    bx, by = mid("SW1"); r, w, g = bx - BT["L"], BT["w"] / 2, BT["gap"]; tip = bx + 3.0                                       # BOOT: thin the roof, cut a U-shaped slit, add the plunger
    m.box(r, tip + g, by - w - g, by + w + g, -.01, ZL - BT["t"], True, "tongue room"); m.box(r, tip + g, by + w, by + w + g, 0, ZL + 1, True, "slit"); m.box(r, tip + g, by - w - g, by - w, 0, ZL + 1, True, "slit"); m.box(tip, tip + g, by - w - g, by + w + g, 0, ZL + 1, True, "slit")
    m.cyl(bx, by, BT["top"] + BT["air"], ZL - BT["t"] + .1, 2.6, w="plunger"); m.text(bx - 4.4, by, ZL, "BOOT", 2.2, .3)
    for x, y in SCREW: m.cyl(x, y, LOW, ZL + 1, 3.4, True, "M3"); m.cyl(x, y, ZL - SEAT, ZL + 1, 6.4, True, "head")
    for i, x in enumerate(JX): m.text(x, .2, ZL, f"TILE {i}", 2.2, .3)
    for x, t in ((mid("J1")[0], "5V 3A IN"), (mid("J9")[0], "PHONE")): m.text(x, -H + 1.6, ZL, t, 2.2, .3)
    m.text(31.1, -19.2, ZL, "HIT 0 1 2", 1.8, .3).text(mid("D1")[0] + 1.5, mid("D1")[1] - 3, ZL, "STATUS", 1.6, .3).text(4.5, sum(SIDE[0]) / 2, ZL, "TEMP", 1.8, .3, 90).text(4.5, sum(SIDE[1]) / 2, ZL, "I2C", 1.8, .3, 90)
    return m.text(W / 2, -8.2, ZL, "DANGER  84 V INSIDE", 3.4, .3).text(W / 2, -13.0, ZL, "UNPLUG BEFORE OPENING", 2.0, .3).text(27, -33.5, ZL, "MUON3 STATION", 3.2, .3)
if __name__ == "__main__":
    json.dump(dict(L1=L1, ZL=ZL, SEAT=SEAT, T=T, W=W, H=H, JX=JX, ZC=ZC, NOSE=NOSE, CABLE=CABLE, SCREW=SCREW, LEDS=LEDS, SW=mid("SW1"), BT=BT, USB=[x for *_, x in SHELL], SIDE=SIDE), open(OUT + "/params.json", "w")); f = OUT + "/cover.json"; json.dump(dict(commands=cover().c), open(f, "w"))
    r = subprocess.run([CLI, "run", f, "--quiet", "--save", OUT + "/cover.sc", "--out", OUT + "/cover.step", "--out", OUT + "/cover.stl"], capture_output=True, text=True); print("ok" if not r.returncode else "FAILED", (r.stderr + r.stdout)[-900:]); sys.exit(r.returncode)
