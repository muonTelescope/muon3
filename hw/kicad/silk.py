"""Everything printed on the board. Runs at the end of routing, or alone after an edit: make_pcb.py silk"""
import json, os
import pcbnew as K
import circuit as C, cell
O = 50.0; mm = K.FromMM; V = lambda x, y: K.VECTOR2I(mm(x + O), mm(y + O))
REV, DATE = "REV 0.1 DEV", "2026-12-22"
F, B = K.F_SilkS, K.B_SilkS
# front: name of each part people look for. The three channels use one list, at one offset from the tile connector
NAME = {"J1": "J1 5V 3A IN", "J9": "J9 PHONE", "J5": "J5 TILE TEMP", "J7": "J7 I2C", "J10": "J10 SWD", "U1": "U1 RP2040", "U4": "U4 FLASH", "SW1": "BOOT", "D1": "STATUS", "U7": "U7 BARO", "U8": "U8 TILT", "U9": "U9 RH", "U19": "U19 LIGHT",
        "U10": "U10 BIAS", "U18": "U18 91V LIMIT", "F1": "F1", "L1": "L1", "U11": "U11 VREF", "U2": "U2 3V3", "U3": "U3 3V3A", "U5": "U5 ESD", "U6": "U6 PHONE 5V", "Y1": "Y1 12MHZ"}
CH = [("J", "TILE {i}", 1.2), ("AMP", "AMP {i}", .8), ("CMP", "CMP {i}", .8), ("TP", "TIA", .8), ("Q", "TRIM", .8)]
NOTES = ["HV = HVMON X 27.7    LIMIT 91V", "TRIM LOWERS EACH TILE BY 0-5.7V", "VREF 1.5V    TEST PULSE = 8 PE", "J7: GND 3V3 SDA SCL", "J5: TILE0 TILE1 TILE2 GND", "UPDATE: HOLD BOOT, POWER 5V IN,", "USB-A CABLE TO PHONE PORT"]
def draw(b):
    for d in [d for d in b.GetDrawings() if d.GetLayer() in (F, B)]: b.Delete(d)
    bb_ = lambda bb, g=0.: (bb.GetLeft() / 1e6 - O - g, bb.GetTop() / 1e6 - O - g, bb.GetRight() / 1e6 - O + g, bb.GetBottom() / 1e6 - O + g); hit = lambda a, c: a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]
    def text(s, x, y, h, l=F, bold=False): t = K.PCB_TEXT(b); t.SetText(s); t.SetLayer(l); t.SetTextSize(K.VECTOR2I(mm(h), mm(h))); t.SetTextThickness(mm(max(.15, h * (.2 if bold else .15)))); t.SetPosition(V(x, y)); t.SetMirrored(l == B); b.Add(t); return t
    def shape(pts, l, w=0., fill=True, holes=()):
        p = K.SHAPE_POLY_SET(); p.NewOutline(); [p.Append(V(*q)) for q in pts]
        for h in holes: p.NewHole(); [p.Append(mm(q[0] + O), mm(q[1] + O), -1, p.HoleCount(0) - 1) for q in h]
        if holes: p.Fracture()
        s = K.PCB_SHAPE(b, K.SHAPE_T_POLY); s.SetPolyShape(p); s.SetLayer(l); s.SetWidth(mm(w)); s.SetFilled(fill); b.Add(s)
    def line(x0, y0, x1, y1, l, w=.15): s = K.PCB_SHAPE(b, K.SHAPE_T_SEGMENT); s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); s.SetLayer(l); s.SetWidth(mm(w)); b.Add(s)
    rect = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    # --- front: labels where there is room, never on a part, a pad or another label
    court, busy = {}, [(.0, .0, .0, .0)]
    for f in b.GetFootprints():
        r = f.GetReference()
        if r in C.JIG: continue
        f.BuildCourtyardCaches(); c = f.GetCourtyard(K.F_CrtYd); q = bb_(c.BBox()) if c.OutlineCount() else bb_(f.GetBoundingBox(False)); court[r] = q
        busy += [bb_(p.GetBoundingBox(), .15) for p in f.Pads()] + [bb_(g.GetBoundingBox(), .08) for g in f.GraphicalItems() if g.GetLayer() in (F, K.F_Fab) and not isinstance(g, K.PCB_TEXT)]
    miss = []
    def spot(q, s, h, shifts=(0.,), near=(.1, .4, .8, 1.3, 1.9, 2.6, 3.4)):
        t = text(s, 0, 0, h); bb = bb_(t.GetBoundingBox()); b.Delete(t); w, k = bb[2] - bb[0], (bb[3] - bb[1]) * .8; x0, y0, x1, y1 = q; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        opts = [(g + .25 * abs(d), cx + d, y) for g in near for d in (0, -.7, .7, -1.5, 1.5, -2.5, 2.5, -3.5, 3.5) for y in (y0 - g - k / 2, y1 + g + k / 2)] + [(g + .25 * abs(d) + .05, x, cy + d) for g in near for d in (0, -.6, .6, -1.2, 1.2, -2, 2) for x in (x0 - g - w / 2, x1 + g + w / 2)]
        for _, x, y in sorted(opts):
            R = [(x + d - w / 2, y - k / 2, x + d + w / 2, y + k / 2) for d in shifts]
            if all(a[0] > .5 and a[1] > .5 and a[2] < C.W - .5 and a[3] < C.H - .5 and not any(hit(a, o) for o in busy) for a in R):
                for d, a in zip(shifts, R): text(s.format(i=shifts.index(d)), x + d, y, h); busy.append((a[0] - .1, a[1] - .05, a[2] + .1, a[3] + .05))
                return
        miss.append(s)
    D = [x - C.CX[0] for x in C.CX]; q0 = next(p["ref"] for p in C.PARTS if p["group"] == "ch0" and p["ref"][0] == "Q"); t0 = next(p["ref"] for p in C.PARTS if p["group"] == "ch0" and p["val"] == "TIA0")
    ref = {"J": "J2", "AMP": "U12", "CMP": "U13", "TP": t0, "Q": q0}
    for k, s, h in CH: spot(court[ref[k]], s, h, D)
    for i in range(3): q = court[next(p["ref"] for p in C.PARTS if p["val"] == f"HIT {i}")]; spot(q, str(i), .8); i or spot((q[0], q[1], q[0], q[3]), "HIT", .8)
    for r, s in NAME.items(): spot(court[r], s if r != "U18" else "U18", 1.0 if r in ("J1", "J9", "J5", "J7", "SW1", "U1", "U10", "J10") else .8)
    other = [p["ref"] for p in C.PARTS if p["ref"][0] in "QD" and p["ref"] not in NAME and not p["val"].startswith("HIT") and p["group"][:2] != "ch"]
    for r in other: spot(court[r], r, .8, near=(.1, .4, .8, 1.2))
    print("no room for:", miss)
    # --- back
    x0, y0, x1, y1 = C.CLIP; L = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/logo.json"))
    lx, ly, ls = 57.5, 7.0, 15.5; P = [[(lx + ls * (1 - q[0]), ly + ls * q[1]) for q in p] for p in L]; shape(P[0], B, holes=[P[1]]); [shape(p, B) for p in P[2:]]
    text("MUON3 STATION", 34.0, 10.6, 2.4, B, True); text(f"{REV}   {DATE}", 34.0, 14.2, 1.6, B, True); text("GSU-NPG   sawaiz", 34.0, 17.2, 1.6, B)
    text("DANGER: UP TO 84V ON THE TILE CONNECTOR SHELLS", 39.5, 2.6, 1.2, B, True)
    for i, s in enumerate(NOTES): text(s, 23.0, 26.8 + 1.65 * i, 1.0, B)
    for c0, c1, c2, c3 in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): line(c0, c1, c0 + 1.6 * c2, c1, B); line(c0, c1, c0, c1 + 1.2 * c3, B)
    text("TC2030-CLIP", (x0 + x1) / 2, y1 + 1.0, .9, B)
    shape(rect(57.5, 24.6, 73.0, 28.6), B); shape(rect(57.5, 29.4, 73.0, 33.4), B); text("SN", 75.5, 26.6, 1.3, B, True); text("TILES", 75.5, 31.4, .9, B, True)
    text("github.com/muonTelescope/muon3", 41.0, 38.8, 1.0, B); text("OPEN HARDWARE  CERN-OHL-S-2.0", 41.0, 40.5, 1.0, B)
    text("LED", 34.3, 23.95, .8, B); alias = {f"HVJ{i}": f"BIAS {i}" for i in range(3)}
    for p in C.PARTS:
        if p["ref"] in C.JIG: (x, y, _), n = p["at"], p["conn"]["1"]; j = C.JIG[p["ref"]][1]; text(alias.get(n, n[3:] if n.startswith("LED") else n), x, y + (-1.45 if j in (7, 16) and p["ref"] and C.JIG[p["ref"]][0] % 2 else 1.45 if j != 16 else -2.45), .8, B)
