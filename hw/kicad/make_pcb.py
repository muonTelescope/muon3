"""circuit.py -> station/station.kicad_pcb (placed, not routed) + station.pretty.   Run with KiCad's Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 make_pcb.py [place|dsn|ses FILE|finish]
place: footprints, nets, outline, planes.  dsn: export for Freerouting.  ses: import its result.  finish: ground pours, stitching, labels."""
import json, math, os, re, sys
import pcbnew as K
import circuit as C
from make_sch import U, ROOT
H = os.path.dirname(os.path.abspath(__file__)); D = H + "/station"; PCB = D + "/station.kicad_pcb"; FP = os.environ.get("KICAD_FOOTPRINTS", "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"); O = 50.0
mm = K.FromMM; V = lambda x, y: K.VECTOR2I(mm(x + O), mm(y + O))
# JLC parts KiCad has no footprint for: pads from hw/parts (JLC's own library), renamed to the symbol's pin numbers
SPECIAL = {"USB_C_16P_ShouHan": ("C2765186", {"A1B12": ("A1", "B12"), "B1A12": ("B1", "A12"), "A4B9": ("A4", "B9"), "B4A9": ("B4", "A9"), "13": ("SH",), "14": ("SH",)}),
           "SW_TS-1088": ("C720477", {}), "HP203B": ("C138665", {}), "LTR-308ALS": ("C492382", {})}
MODEL_AT = {"USB_C_16P_ShouHan": "0 -1.31 1.58"}     # this STEP file has its origin in the middle of the shell, not on the board
USB_LEG = {1.8999962: (2.05, 1.7), 1.5999968: (1.8, 1.4)}      # shell legs: pad and slot length from the maker's drawing; JLC's library has them 0.4 mm shorter
NN = lambda n: n if n == "GND" else "/" + n        # local labels on the root sheet carry a slash in KiCad
def black():      # board colours and layers, for KiCad's 3D view and whoever orders the board
    s = open(PCB).read()
    s = re.sub(r'\(model "[^"]*SHT4x[^"]*"', '(model "${KIPRJMOD}/../../parts/C2848306/model.step"', s); open(PCB, "w").write(s)      # KiCad has no SHT4x model
    if "(stackup" in s: return
    cu = lambda n, t: f'(layer "{n}" (type "copper") (thickness {t}))'; di = lambda i, k, t: f'(layer "dielectric {i}" (type "{k}") (thickness {t}) (material "FR4") (epsilon_r 4.4) (loss_tangent 0.02))'; sm = lambda q: f'(layer "{q}.Mask" (type "{"Top" if q == "F" else "Bottom"} Solder Mask") (color "Black") (thickness 0.015))'; sk = lambda q: f'(layer "{q}.SilkS" (type "{"Top" if q == "F" else "Bottom"} Silk Screen") (color "White"))'; pa = lambda q: f'(layer "{q}.Paste" (type "{"Top" if q == "F" else "Bottom"} Solder Paste"))'
    q = [sk("F"), pa("F"), sm("F"), cu("F.Cu", .035), di(1, "prepreg", .21), cu("In1.Cu", .0152), di(2, "core", 1.04), cu("In2.Cu", .0152), di(3, "prepreg", .21), cu("B.Cu", .035), sm("B"), pa("B"), sk("B")]
    open(PCB, "w").write(s.replace("(setup", "(setup\n\t\t(stackup " + "\n\t\t\t".join(q) + '\n\t\t\t(copper_finish "HAL lead-free") (dielectric_constraints no))', 1))
def special():
    os.makedirs(D + "/station.pretty", exist_ok=True)
    for name, (lc, ren) in SPECIAL.items():
        f = json.load(open(f"{H}/../parts/{lc}/part.json"))["footprint"]; o = [f'(footprint "{name}" (version 20241229) (generator "muon3") (layer "F.Cu") (descr "{lc}, pads as in JLC\'s library") (attr smd)', '(property "Reference" "REF**" (at 0 -6 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))', f'(property "Value" "{name}" (at 0 6 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']
        xs, ys = [], []
        for p in f["pads"]:
            if p["num"] in ("A1B12", "B1A12"): p["h"] -= .08; p["y"] -= .04          # 0.2 mm to the locating-peg hole
            if name.startswith("USB_C") and p["h"] in USB_LEG: p["h"], p["drillLen"] = USB_LEG[p["h"]]
            xs += [p["x"] - p["w"] / 2, p["x"] + p["w"] / 2]; ys += [p["y"] - p["h"] / 2, p["y"] + p["h"] / 2]; th = p["layer"] == "multi"
            for n in ren.get(p["num"], (p["num"],)):
                dr = f' (drill oval {min(p["drill"], p["w"])} {p["drillLen"]})' if th and p.get("drillLen") and p["h"] > p["w"] else f' (drill oval {p["drillLen"]} {p["drill"]})' if th and p.get("drillLen") else f' (drill {p["drill"]})' if th else ""
                o.append(f'(pad "{n}" {"thru_hole" if th else "smd"} {"oval" if p["shape"] in ("oval", "circle") else "rect"} (at {p["x"]:.4f} {p["y"]:.4f} {p["rot"]}) (size {p["w"]:.4f} {p["h"]:.4f}){dr} (layers {chr(34)}{"*.Cu" if th else "F.Cu"}{chr(34)} {chr(34)}{"*.Mask" if th else "F.Mask"}{chr(34)}{"" if th else " " + chr(34) + "F.Paste" + chr(34)}))')
        for h in f["holes"]: o.append(f'(pad "" np_thru_hole circle (at {h["x"]:.4f} {h["y"]:.4f}) (size {h["d"]} {h["d"]}) (drill {h["d"]}) (layers "*.Cu" "*.Mask"))')
        b = f.get("body") or dict(cx=0, cy=0, w=0, h=0); x0, x1 = min(xs + [b["cx"] - b["w"] / 2]) - .2, max(xs + [b["cx"] + b["w"] / 2]) + .2; y0, y1 = min(ys + [b["cy"] - b["h"] / 2]) - .2, max(ys + [b["cy"] + b["h"] / 2]) + .2
        o.append(f'(fp_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))')
        for s in f["silk"]: o.append(f'(fp_line (start {s["x1"]:.3f} {s["y1"]:.3f}) (end {s["x2"]:.3f} {s["y2"]:.3f}) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))')
        o.append(f'(model "${{KIPRJMOD}}/../../parts/{lc}/model.step" (offset (xyz {MODEL_AT.get(name, "0 0 0")})) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'); open(f"{D}/station.pretty/{name}.kicad_mod", "w").write("\n".join(o) + "\n)\n")
def zone(b, net, layer, pts, prio=0, clr=.2, solid=False):
    z = K.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(NN(net))); ol = z.Outline(); ol.NewOutline(); [ol.Append(V(*p)) for p in pts]; z.SetAssignedPriority(prio); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(.2)); z.SetThermalReliefGap(mm(.2)); z.SetThermalReliefSpokeWidth(mm(.3))
    z.SetPadConnection(K.ZONE_CONNECTION_FULL if solid else K.ZONE_CONNECTION_THERMAL); z.SetZoneName(f"{net} {b.GetLayerName(layer)}"); b.Add(z); return z
rect = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def netlist():                          # what KiCad itself reads from the schematic; must agree with circuit.py
    import subprocess, tempfile; f = tempfile.mktemp(suffix=".net"); subprocess.run([os.environ.get("KICAD_CLI", "kicad-cli"), "sch", "export", "netlist", "-o", f, D + "/station.kicad_sch"], check=True, capture_output=True)
    from make_sch import parse, uq
    out = {}; [out.__setitem__((uq(y[1][1]), uq(y[2][1])), uq(next(z[1] for z in n if z[0] == "name"))) for s in parse(open(f).read()) if s[0] == "nets" for n in s[1:] for y in n if y[0] == "node"]; os.remove(f)
    for p in C.PARTS:
        for k, v in p["conn"].items(): assert (out[p["ref"], k] == NN(v)) if v else out.get((p["ref"], k), "unconnected").startswith("unconnected"), (p["ref"], k, v, out.get((p["ref"], k)))
    return out
# supply current: parallel vias from the top copper to the power layer, joined to the pads by the areas below (up to 2.5 A at J1, 2.2 A to the phone)
VIAS = {"5V": [(12.2, 35.2), (12.2, 36.2), (12.2, 37.2), (13.1, 37.2), (21.3, 36.8), (22.2, 36.8), (22.2, 37.8), (77.6, 32.4), (77.6, 33.3), (77.6, 34.2)], "3V3": [(16.6, 29.8), (17.6, 29.8), (18.6, 29.8)], "3V3A": [(16.6, 25.5), (17.6, 25.5), (18.6, 25.5)],
        "GND": [(C.MX + x, C.MY + y) for x, y in ((0, 0), (.8, 0), (-.8, 0), (0, .8), (0, -.8))]}      # under the processor, in the gaps between the solder paste windows of its ground pad
AREAS = [("5V", rect(8.8, 34.4, 15.0, 39.4)), ("5V", rect(18.9, 36.3, 23.0, 39.4)), ("5V", rect(74.9, 31.6, 78.4, 35.6)), ("PHONE_5V", [(66.3, 37.0), (70.8, 37.0), (70.8, 34.5), (74.1, 34.5), (74.1, 35.5), (72.2, 35.5), (72.2, 42.6), (70.0, 42.6), (70.0, 39.4), (66.3, 39.4)]),
         ("3V3", rect(15.1, 29.3, 21.0, 31.8)), ("3V3A", rect(15.1, 25.0, 19.0, 27.5))]
WIDE = [(66.9, 38.92, 66.9, 37.25, .6), (66.9, 37.25, 71.0, 37.25, 1.4), (71.0, 37.25, 71.6, 35.1, 1.2), (71.6, 35.1, 73.46, 35.05, .7), (71.0, 37.25, 71.0, 41.85, 1.2)]
def put(b, p, NL):                       # one footprint with its nets
    l, n = p["fp"].split(":"); f = K.FootprintLoad(D + "/station.pretty" if l == "station" else f"{FP}/{l}.pretty", n); assert f, p["fp"]
    for z in list(f.Zones()): f.Remove(z)           # Sensirion's footprint forbids every track near its pads, which leaves them unreachable
    f.SetFPID(K.LIB_ID(l, n)); f.SetReference(p["ref"]); f.SetValue(p["val"]); b.Add(f); x, y, a = p["at"]; f.SetPosition(V(x, y)); f.SetOrientationDegrees(a); p["ref"] in C.JIG and f.Flip(V(x, y), K.FLIP_DIRECTION_LEFT_RIGHT); f.SetPath(K.KIID_PATH(f"/{U('s', p['ref'])}")); f.SetSheetname("/"); f.SetSheetfile("station.kicad_sch")
    if p["lcsc"]: f.SetField("LCSC", p["lcsc"]); [q.SetVisible(False) for q in f.GetFields() if q.GetName() == "LCSC"]
    f.Reference().SetLayer(K.B_Fab if p["ref"] in C.JIG else K.F_Fab); f.Value().SetVisible(False)
    if C.bare(p["ref"]): f.SetAttributes(f.GetAttributes() | K.FP_EXCLUDE_FROM_BOM | K.FP_EXCLUDE_FROM_POS_FILES)
    for pad in f.Pads():
        if (p["ref"], pad.GetNumber()) in NL: pad.SetNet(b.FindNet(NL[p["ref"], pad.GetNumber()]))
def place():
    special(); NL = netlist()
    if os.path.exists(PCB): os.remove(PCB)
    b = K.NewBoard(PCB); b.SetCopperLayerCount(4); ds = b.GetDesignSettings(); ds.SetBoardThickness(mm(1.6)); b.SetLayerName(K.In1_Cu, "GND"); b.SetLayerName(K.In2_Cu, "PWR"); b.SetLayerType(K.In1_Cu, K.LT_POWER); b.SetLayerType(K.In2_Cu, K.LT_POWER)
    for n in sorted({NN(n) for n in C.NETS} | set(NL.values())): b.Add(K.NETINFO_ITEM(b, n))
    nc = 0
    for p in C.PARTS: put(b, p, NL)
    for i, (x, y) in enumerate(C.HOLES):
        f = K.FootprintLoad(FP + "/MountingHole.pretty", "MountingHole_3.2mm_M3"); f.SetFPID(K.LIB_ID("MountingHole", "MountingHole_3.2mm_M3")); f.SetReference(f"H{i + 1}"); b.Add(f); f.SetPosition(V(x, y)); f.Reference().SetVisible(False); f.Value().SetVisible(False); f.SetAttributes(K.FP_EXCLUDE_FROM_BOM | K.FP_EXCLUDE_FROM_POS_FILES | K.FP_BOARD_ONLY)
    W, Hh, R = C.W, C.H, 3.0
    def edge(s): s.SetLayer(K.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
    for a, c in (((R, 0), (W - R, 0)), ((W, R), (W, Hh - R)), ((W - R, Hh), (R, Hh)), ((0, Hh - R), (0, R))): s = K.PCB_SHAPE(b, K.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); edge(s)
    q = R * (1 - math.sqrt(.5))
    for a, m_, c in (((0, R), (q, q), (R, 0)), ((W - R, 0), (W - q, q), (W, R)), ((W, Hh - R), (W - q, Hh - q), (W - R, Hh)), ((R, Hh), (q, Hh - q), (0, Hh - R))): s = K.PCB_SHAPE(b, K.SHAPE_T_ARC); s.SetArcGeometry(V(*a), V(*m_), V(*c)); edge(s)
    e = .4; zone(b, "GND", K.In1_Cu, rect(e, e, W - e, Hh - e))              # power layer: three regions that never overlap, so the router sees the truth
    zone(b, "3V3A", K.In2_Cu, [(e, e), (56.4, e), (56.4, 20.9), (27.0, 20.9), (27.0, 28.9), (e, 28.9)])
    zone(b, "3V3", K.In2_Cu, [(e, 29.3), (27.4, 29.3), (27.4, 21.3), (57.2, 21.3), (57.2, 24.8), (70.6, 24.8), (70.6, 42.2), (24.8, 42.2), (24.8, 34.3), (e, 34.3)])
    zone(b, "5V", K.In2_Cu, [(7.4, 34.7), (24.4, 34.7), (24.4, 42.6), (71.0, 42.6), (71.0, 24.4), (57.6, 24.4), (57.6, .8), (63.0, .8), (63.0, 8.0), (77.8, 8.0), (78.4, 32.0), (78.4, 45.6), (7.4, 45.6)])
    for net, pts in VIAS.items():
        for x, y in pts: v = K.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(mm(.6)); v.SetDrill(mm(.3)); v.SetNet(b.FindNet(NN(net))); v.SetLocked(True); b.Add(v)
    for x0, y0, x1, y1, w in WIDE:       # phone supply, up to 2.2 A: laid before routing so nothing cuts it
        t = K.PCB_TRACK(b); t.SetStart(V(x0, y0)); t.SetEnd(V(x1, y1)); t.SetWidth(mm(w)); t.SetLayer(K.F_Cu); t.SetNet(b.FindNet(NN("PHONE_5V"))); t.SetLocked(True); b.Add(t)
    for x in C.CX:                       # no bias track through the open solder mask below the tile connectors
        z = zone(b, "GND", K.F_Cu, rect(x - .9, 1.7, x + .9, 3.4)); z.SetNetCode(0); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(True); z.SetZoneName(f"keep {x}")
    f = b.FindFootprintByReference("U9"); c = f.GetPosition(); P = [q.GetBoundingBox() for q in f.Pads()]; h = min(min(abs(q.GetLeft() - c.x), abs(q.GetRight() - c.x)) for q in P) / 1e6 - .05; cx, cy = c.x / 1e6 - O, c.y / 1e6 - O      # humidity sensor: no copper under its body, between the two rows of pads
    z = zone(b, "GND", K.F_Cu, rect(cx - h, cy - .85, cx + h, cy + .85)); z.SetNetCode(0); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(True); z.SetZoneName("keep humidity")
    import cell; cell.stamp(b)
    ds.SetAuxOrigin(V(0, Hh)); K.SaveBoard(PCB, b); check(b)
def check(b):                            # courtyard overlaps and wire length before routing
    S = []
    for f in b.GetFootprints(): f.BuildCourtyardCaches(); f.GetReference() in C.JIG or S.append((f.GetReference(), f.GetCourtyard(K.F_CrtYd)))
    for i, (r1, a) in enumerate(S):
        for r2, c in S[i + 1:]:
            x = K.SHAPE_POLY_SET(a); x.BooleanIntersection(c)
            if x.Area() > 1e9: bb = x.BBox(); print(f"overlap {r1}-{r2} {bb.GetWidth()/1e6:.2f} x {bb.GetHeight()/1e6:.2f}", end="; ")
    t = 0
    for n in C.NETS:
        if n in ("GND", "3V3", "3V3A", "5V"): continue
        P = [p.GetPosition() for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == NN(n)]; done, todo = P[:1], P[1:]
        while todo: d, k = min((min(math.hypot(q.x - z.x, q.y - z.y) for z in done), i) for i, q in enumerate(todo)); t += d; done.append(todo.pop(k))
    print(f"\n{len(S)} footprints, signal ratsnest {t/1e6:.0f} mm")
def finish(b):
    for z in [z for z in b.Zones() if z.GetZoneName().startswith("pour")]: b.Remove(z)
    e = .4
    for t in b.GetTracks():              # JLC charges about $37 extra on five boards for holes below 0.3 mm
        if t.Type() == K.PCB_VIA_T and t.GetDrillValue() < mm(.3): t.SetDrill(mm(.3))
    for t in b.GetTracks():              # Freerouting leaves a few 0.09 mm necks at the 0.4 mm pitch pins
        if t.Type() != K.PCB_VIA_T and t.GetWidth() < mm(.13): t.SetWidth(mm(.13))
    for net, pts in AREAS: z = zone(b, net, K.F_Cu, pts, 5, .2, True); z.SetZoneName("pour area " + net)
    z = zone(b, "GND", K.In2_Cu, rect(e, e, C.W - e, C.H - e), 0); z.SetZoneName("pour in2"); z.SetIslandRemovalMode(K.ISLAND_REMOVAL_MODE_ALWAYS); [q.SetAssignedPriority(3) for q in b.Zones() if q.GetZoneName().endswith("PWR")]
    for l in (K.F_Cu, K.B_Cu): z = zone(b, "GND", l, rect(e, e, C.W - e, C.H - e)); z.SetZoneName("pour " + b.GetLayerName(l)); z.SetIslandRemovalMode(K.ISLAND_REMOVAL_MODE_ALWAYS)
    # stitching: a via wherever both outer pours are free on a 4 mm grid, so the ground layers act as one
    K.ZONE_FILLER(b).Fill(b.Zones()); gnd = b.FindNet("GND"); F = [z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if z.GetZoneName() in ("pour F.Cu", "pour B.Cu")]; vias = [t.GetPosition() for t in b.GetTracks() if t.Type() == K.PCB_VIA_T]; n = 0
    import cell; free = lambda p: p.y < mm(O + C.H - 1) and all(f.Contains(q) for f in F for q in [p] + [K.VECTOR2I(int(p.x + mm(.5) * math.cos(k * math.pi / 4)), int(p.y + mm(.5) * math.sin(k * math.pi / 4))) for k in range(8)]) and all(math.hypot(p.x - q.x, p.y - q.y) >= mm(1.5) for q in vias)
    strip = lambda x, y: C.CX[0] + cell.X0 - .5 < x < C.CX[2] + cell.X1 + .5 and y < cell.Y1 + .5;
    spots = [[V(4 * i + 1, 4 * j)] for i in range(1, int(C.W / 4)) for j in range(1, int(C.H / 4) + 1) if not strip(4 * i + 1, 4 * j)] + [[V(x + cell.X0 + .7 + .5 * i, 1 + .5 * j) for x in C.CX] for j in range(39) for i in range(28)]      # inside the channels: all three or none
    for S in spots:
        if len(S) == 3 and any(math.hypot(S[0].x - q.x, S[0].y - q.y) < mm(3) for q in vias): continue
        if all(free(p) for p in S):
            for p in S: v = K.PCB_VIA(b); v.SetPosition(p); v.SetWidth(mm(.5)); v.SetDrill(mm(.3)); v.SetNet(gnd); b.Add(v); vias.append(p); n += 1
    K.ZONE_FILLER(b).Fill(b.Zones()); print(n, "stitching vias"); import silk; silk.draw(b)
def neck(b):                             # the router leaves a few corners some hundredths of a millimetre too close to a pad, mostly the processor's: move those corners away by 0.03 mm
    u = [p for f in b.GetFootprints() for p in f.Pads() if p.IsOnLayer(K.F_Cu)]; T = [t for t in b.GetTracks() if t.Type() != K.PCB_VIA_T and t.GetLayer() == K.F_Cu and not t.IsLocked()]; move = {}
    for t in T:
        for p in u:
            if p.GetNetCode() == t.GetNetCode() or not p.GetEffectiveShape(K.F_Cu).Collide(t.GetEffectiveShape(K.F_Cu), max(p.GetOwnClearance(K.F_Cu), t.GetOwnClearance(K.F_Cu)) - 1000): continue
            q = p.GetBoundingBox()
            for e in (t.GetStart(), t.GetEnd()):
                dx, dy = e.x - min(max(e.x, q.GetLeft()), q.GetRight()), e.y - min(max(e.y, q.GetTop()), q.GetBottom()); d = (dx * dx + dy * dy) ** .5
                if 0 < d < K.FromMM(.25): move[(t.GetNetCode(), e.x, e.y)] = K.VECTOR2I(int(e.x + dx / d * 30000), int(e.y + dy / d * 30000))
    for t in T:
        for g, f in ((t.GetStart, t.SetStart), (t.GetEnd, t.SetEnd)):
            k = (t.GetNetCode(), g().x, g().y); k in move and f(move[k])
    print(len(move), "track corners moved away from pads")
if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "place"
    if a in ("celldsn", "cellses"): import cell; (cell.dsn if a == "celldsn" else cell.ses)(*sys.argv[2:])
    if a == "place": place()
    if a == "dsn":                                     # the test pulse line reaches all three amplifiers: the router keeps other lines 0.45 mm away from it
        import cell, shutil; r = sys.argv[2].replace(".dsn", ".kicad_pcb"); shutil.copy(PCB, r); j = json.load(open(D + "/station.kicad_pro")); n = j["net_settings"]; n["classes"].append({**n["classes"][0], "name": "Quiet", "clearance": .45, "priority": 2}); n["netclass_patterns"].append(dict(netclass="Quiet", pattern="/INJ_D")); json.dump(j, open(r.replace("_pcb", "_pro"), "w")); b = cell.rest(K.LoadBoard(r)); K.SaveBoard(r, b); b = K.LoadBoard(r); K.ZONE_FILLER(b).Fill(b.Zones()); print("dsn", K.ExportSpecctraDSN(b, sys.argv[2]))
        t = open(sys.argv[2]).read(); x, y = next(q["at"][:2] for q in C.PARTS if q["ref"] == "U9"); x, y = (x + O) * 1e3, (y + O) * 1e3; k = t.index("    (via "); open(sys.argv[2], "w").write(t[:k] + f'    (keepout "" (rect F.Cu {x - 300:.0f} {-y - 750:.0f} {x + 300:.0f} {-y + 750:.0f}))\n' + t[k:])      # KiCad leaves its own keep-out under the humidity sensor out of the router's file
    if a == "ses":
        import cell; r = K.LoadBoard(sys.argv[2].replace(".ses", ".kicad_pcb")); print("ses", K.ImportSpecctraSES(r, sys.argv[2])); b = K.LoadBoard(PCB); cell.merge(b, r); K.SaveBoard(PCB, b); b = K.LoadBoard(PCB); finish(b); b.GetDesignSettings().SetAuxOrigin(V(0, C.H)); K.SaveBoard(PCB, b); black()
    if a == "neck": b = K.LoadBoard(PCB); neck(b); neck(b); K.ZONE_FILLER(b).Fill(b.Zones()); K.SaveBoard(PCB, b); black()
    if a == "silk": import silk; b = K.LoadBoard(PCB); silk.draw(b); K.SaveBoard(PCB, b); black()
