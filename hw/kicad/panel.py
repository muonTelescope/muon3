"""station/station.kicad_pcb -> ../out/tri/panel_kicad (10 boards, 2 x 5) and ../out/tri/panel: Gerbers, bom.csv, cpl.csv for JLC's "Panel by Customer". Run with KiCad's Python after export.py.
Follows JLC's guides: 5 mm rails, 2 mm gaps, 5 mouse bites of 0.6 mm at 0.95 mm pitch per tab, 1 mm fiducials 3.85 mm from the edge, at most 10 designs and 250 x 250 mm.
The second column is turned 180 degrees, so tabs meet where no ceramic capacitor above 0402 size is closer than 2.5 mm: snapping a tab bends the board and can crack them."""
import csv, glob, json, math, os, shutil, subprocess, zipfile
import pcbnew as K
import circuit as C
from make_pcb import PCB, H as HERE, O
W, H, NX, NY, GAP, RAIL, TAB = C.W, C.H, 2, 5, 2.0, 5.0, 5.0; mm = K.FromMM; X0 = RAIL + GAP; PW, PH = 2 * X0 + NX * W + (NX - 1) * GAP, NY * H + (NY - 1) * GAP
LEFT, RIGHT, ROW = (11.0, 39.5), (18.0, 28.0), 40.0                     # tab centres in board coordinates: left edge, right edge, top and bottom edge
DIR = HERE + "/../out/tri/panel_kicad"; OUTP = HERE + "/../out/tri/panel"; TARGET = DIR + "/panel.kicad_pcb"; CLI = os.environ.get("KICAD_CLI", "kicad-cli")
V = lambda x, y: K.VECTOR2I(mm(x + O), mm(y + O))
def at(col, row, x, y):                  # board coordinates -> panel coordinates
    if col: x, y = W - x, H - y
    return X0 + col * (W + GAP) + x, row * (H + GAP) + y
def poly(pts):
    s = K.SHAPE_POLY_SET(); s.NewOutline(); [s.Append(V(*p)) for p in pts]; return s
def rect(x0, y0, x1, y1): return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def rounded(x0, y0, x1, y1, r):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)): pts += [(cx + r * math.cos(math.radians(a0 + 7.5 * k)), cy + r * math.sin(math.radians(a0 + 7.5 * k))) for k in range(13)]
    return poly(pts)
def main():
    os.makedirs(DIR, exist_ok=True); shutil.rmtree(OUTP, ignore_errors=True); os.makedirs(OUTP + "/gerber")
    for e in ("kicad_pro", "kicad_dru"):
        if os.path.exists(PCB.replace("kicad_pcb", e)): shutil.copy(PCB.replace("kicad_pcb", e), TARGET.replace("kicad_pcb", e))
    lib = os.path.dirname(PCB) + "/fp-lib-table"
    if os.path.exists(lib): open(DIR + "/fp-lib-table", "w").write(open(lib).read().replace("${KIPRJMOD}/", "${KIPRJMOD}/../../../kicad/station/"))
    a, b = K.LoadBoard(PCB), K.NewBoard(TARGET); b.SetCopperLayerCount(4); b.GetDesignSettings().SetBoardThickness(mm(1.6))
    for l in (K.In1_Cu, K.In2_Cu): b.SetLayerName(l, a.GetLayerName(l)); b.SetLayerType(l, K.LT_POWER)
    shape = rect(0, 0, RAIL, PH); shape.BooleanAdd(rect(PW - RAIL, 0, PW, PH)); bites = []
    for col in range(NX):
        for row in range(NY):
            n = col * NY + row + 1; nets = {}
            def net(i):
                s = i.GetNetname()
                if s and s not in nets: nets[s] = K.NETINFO_ITEM(b, f"B{n}{s if s.startswith('/') else '/' + s}"); b.Add(nets[s])
                return nets.get(s)
            def put(i):
                d = i.Duplicate(False) if isinstance(i, (K.FOOTPRINT, K.ZONE)) else i.Duplicate(); d = d.Cast() if hasattr(d, "Cast") else d; b.Add(d)
                if isinstance(i, K.FOOTPRINT):
                    for p, q in zip(i.Pads(), d.Pads()):
                        if p.GetNetname(): q.SetNet(net(p))
                    d.SetReference(f"{i.GetReference()}_{n}"); d.SetPath(K.KIID_PATH())
                elif isinstance(i, (K.PCB_TRACK, K.ZONE)) and i.GetNetname(): d.SetNet(net(i))
                if col: d.Rotate(V(W / 2, H / 2), K.EDA_ANGLE(180.0, K.DEGREES_T))
                d.Move(K.VECTOR2I(mm(X0 + col * (W + GAP)), mm(row * (H + GAP))))
            for i in a.GetFootprints(): put(i)
            for i in a.GetTracks(): put(i)
            for i in a.Zones(): put(i)
            for i in a.GetDrawings():
                if i.GetLayer() != K.Edge_Cuts: put(i)
            x, y = at(0, row, 0, 0); x += col * (W + GAP); shape.BooleanAdd(rounded(x, y, x + W, y + H, 3.0))
            for ys, e, s in ((LEFT, 0, -1), (RIGHT, W, 1)):
                for yy in ys:
                    p, q = at(col, row, e, yy - TAB / 2), at(col, row, e + s * GAP, yy + TAB / 2); xs = sorted((p[0], q[0])); yq = sorted((p[1], q[1])); shape.BooleanAdd(rect(xs[0] - .5, yq[0], xs[1] + .5, yq[1]))
                    bites += [at(col, row, e if e else -.1, yy + .95 * k) for k in range(-2, 3)]
            for yy, s in ((0, -1), (H, 1)):
                px, py = at(col, row, ROW, yy); up = py + (s if not col else -s) * GAP
                if 0 < up < PH: ys_ = sorted((py, up)); shape.BooleanAdd(rect(px - TAB / 2, ys_[0] - .5, px + TAB / 2, ys_[1] + .5)); bites += [(px + .95 * k, py) for k in range(-2, 3)]
    shape.Simplify(); shape.Inflate(mm(.8), K.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000); shape.Deflate(mm(.8), K.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000); shape.Simplify()      # rounds inside corners to what a router bit can cut
    assert shape.OutlineCount() == 1, "the panel falls apart"
    for ring in [shape.Outline(0)] + [shape.Hole(0, h) for h in range(shape.HoleCount(0))]:
        m = ring.PointCount()
        for k in range(m): s = K.PCB_SHAPE(b, K.SHAPE_T_SEGMENT); s.SetLayer(K.Edge_Cuts); s.SetWidth(mm(.1)); s.SetStart(ring.CPoint(k)); s.SetEnd(ring.CPoint((k + 1) % m)); b.Add(s)
    def fp(ref, x, y, hole=0, pad=1.0, mask=0.):
        f = K.FOOTPRINT(b); f.SetReference(ref); f.Reference().SetVisible(False); f.Value().SetVisible(False); f.SetAttributes(K.FP_EXCLUDE_FROM_BOM | K.FP_EXCLUDE_FROM_POS_FILES | K.FP_BOARD_ONLY); p = K.PAD(f)
        p.SetShape(K.PAD_SHAPE_CIRCLE); p.SetSize(K.VECTOR2I(mm(hole or pad), mm(hole or pad)))
        if hole: p.SetAttribute(K.PAD_ATTRIB_NPTH); p.SetDrillSize(K.VECTOR2I(mm(hole), mm(hole))); p.SetLayerSet(K.PAD.UnplatedHoleMask())
        else: p.SetAttribute(K.PAD_ATTRIB_SMD); L = K.LSET(); L.AddLayer(K.F_Cu); L.AddLayer(K.F_Mask); p.SetLayerSet(L); p.SetLocalSolderMaskMargin(mm(mask))
        f.Add(p); b.Add(f); f.SetPosition(V(x, y))
    for k, (x, y) in enumerate(sorted({(round(x, 3), round(y, 3)) for x, y in bites})): fp(f"MB{k + 1}", x, y, .6)
    for k, (x, y) in enumerate(((2.5, 5), (PW - 2.5, 5), (2.5, PH - 5), (PW - 2.5, PH - 5))): fp(f"TH{k + 1}", x, y, 2.0)
    for k, (x, y) in enumerate(((3.85, 12), (PW - 3.85, 12), (3.85, PH - 12), (PW - 3.85, PH - 20))): fp(f"FID{k + 1}", x, y, 0, 1.0, .5)      # the fourth is off the pattern, so a turned panel is noticed
    b.GetDesignSettings().SetAuxOrigin(V(0, PH)); K.SaveBoard(TARGET, b)
    r = subprocess.run([CLI, "pcb", "drc", "--refill-zones", "--save-board", "--severity-error", "--format", "json", "-o", OUTP + "/drc.json", TARGET], capture_output=True, text=True); d = json.load(open(OUTP + "/drc.json")); kinds = {}
    for v in d["violations"]: kinds[v["type"]] = kinds.get(v["type"], 0) + 1
    print("panel DRC errors:", kinds or 0, "| unconnected:", len(d["unconnected_items"]))
    import export; export.gerbers(TARGET, OUTP + "/gerber", OUTP + "/muon3-tri-panel10-gerbers.zip")
    one = list(csv.DictReader(open(HERE + "/../out/tri/cpl.csv"))); bom = list(csv.DictReader(open(HERE + "/../out/tri/bom.csv")))
    with open(OUTP + "/cpl.csv", "w") as f:
        w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for col in range(NX):
            for row in range(NY):
                for q in one:
                    x, y = at(col, row, float(q["Mid X"][:-2]), H - float(q["Mid Y"][:-2])); w.writerow([f"{q['Designator']}_{col * NY + row + 1}", f"{x:.3f}mm", f"{PH - y:.3f}mm", "Top", (int(q["Rotation"]) + 180 * col) % 360])
    with open(OUTP + "/bom.csv", "w") as f:
        w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"]); [w.writerow([q["Comment"], ",".join(f"{r}_{n}" for n in range(1, NX * NY + 1) for r in q["Designator"].split(",")), q["Footprint"], q["LCSC Part #"]]) for q in bom]
    print(f"panel {PW:g} x {PH:g} mm, {NX * NY} boards, {len(bites)} mouse bites, {len(one) * NX * NY} placements")
if __name__ == "__main__": main()
