"""One channel is routed once and copied three times, so every channel has the same copper to the micrometre.
  make_pcb.py celldsn DIR   writes DIR/cell.dsn: channel 1 alone, in its own 15.24 mm strip, with ports where shared nets enter
  make_pcb.py cellses DIR   reads DIR/cell.ses and writes cell.json: tracks and vias relative to the tile connector
The bias copper in cell.json was then moved by hand to keep 0.4 mm everywhere, so a new cellses needs the same care.
stamp() places the copies. rest() gives the router a board without the strips, so nothing else can enter them, and merge() joins both. check_cells.py proves the result."""
import json, os, re, shutil
import pcbnew as K
import circuit as C
F = os.path.dirname(os.path.abspath(__file__)) + "/cell.json"; X0, X1, Y1 = -8.45, 6.79, 20.45        # the strip, relative to the tile connector
HV_Y, INJ_Y, TAIL = 1.2, 9.8955, .4; PORTS = {"TRIM1": -6.09, "HIT1": -.8, "VPWM1": 2.49, "VREF": 4.3}            # enter from below, on the front
def dsn(d):
    import make_pcb as M
    b = K.NewBoard(d + "/cell.kicad_pcb"); b.SetCopperLayerCount(4); b.GetDesignSettings().SetBoardThickness(K.FromMM(1.6)); b.SetLayerName(K.In1_Cu, "GND"); b.SetLayerName(K.In2_Cu, "PWR"); b.SetLayerType(K.In1_Cu, K.LT_POWER); b.SetLayerType(K.In2_Cu, K.LT_POWER)
    P = [p for p in C.PARTS if p["group"] == "ch1"]; NL = {(p["ref"], k): M.NN(v) for p in P for k, v in p["conn"].items()}; x = C.CX[1]
    for n in sorted(set(NL.values())): b.Add(K.NETINFO_ITEM(b, n))
    for p in P: M.put(b, p, NL)
    a = [(x + X0, 0), (x + X1, 0), (x + X1, Y1 + .4), (x + X0, Y1 + .4)]
    for p, q in zip(a, a[1:] + a[:1]): s = K.PCB_SHAPE(b, K.SHAPE_T_SEGMENT); s.SetStart(M.V(*p)); s.SetEnd(M.V(*q)); s.SetLayer(K.Edge_Cuts); s.SetWidth(K.FromMM(.05)); b.Add(s)
    for net, l in (("GND", K.In1_Cu), ("3V3A", K.In2_Cu)): M.zone(b, net, l, a)
    z = M.zone(b, "GND", K.F_Cu, M.rect(x - .9, 1.7, x + .9, 3.4)); z.SetNetCode(0); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(True)
    for i, (net, px, py, l) in enumerate([(n, x + v, Y1, K.F_Cu) for n, v in PORTS.items()] + [("HV", x + X0 + .15, HV_Y, K.B_Cu), ("HV", x + X1 - .15, HV_Y, K.B_Cu), ("INJ_D", x + 5.3755, INJ_Y, K.B_Cu)]):
        port(b, f"P{i}", net, px, py, l)
    K.SaveBoard(d + "/cell.kicad_pcb", b); shutil.copy(M.D + "/station.kicad_pro", d + "/cell.kicad_pro"); b = K.LoadBoard(d + "/cell.kicad_pcb"); K.ZONE_FILLER(b).Fill(b.Zones()); print("cell dsn", K.ExportSpecctraDSN(b, d + "/cell.dsn"))
def port(b, ref, net, px, py, l):
    import make_pcb as M
    f = K.FOOTPRINT(b); f.SetReference(ref); q = K.PAD(f); q.SetNumber("1"); q.SetShape(K.PAD_SHAPE_CIRCLE); q.SetAttribute(K.PAD_ATTRIB_SMD); q.SetSize(K.VECTOR2I(K.FromMM(.25), K.FromMM(.25))); q.SetLayerSet(_ls(l)); f.Add(q); b.Add(f); f.SetPosition(M.V(px, py)); q.SetNet(b.FindNet(M.NN(net)))
def _ls(l): s = K.LSET(); s.AddLayer(l); return s
def ses(d):
    import make_pcb as M
    b = K.LoadBoard(d + "/cell.kicad_pcb"); print("cell ses", K.ImportSpecctraSES(b, d + "/cell.ses")); x = C.CX[1] + M.O; tr, vi = [], []; loc = lambda n: re.sub("1$", "{i}", n.lstrip("/")); R = lambda v: round(v, 4)
    for t in b.GetTracks():
        n = loc(t.GetNetname())
        if t.Type() == K.PCB_VIA_T: p = t.GetPosition(); vi.append([n, R(p.x / 1e6 - x), R(p.y / 1e6 - M.O), .6 if n[:2] == "HV" else .5])
        else: a, c = t.GetStart(), t.GetEnd(); tr.append([n, "FB"[t.GetLayer() == K.B_Cu], R(a.x / 1e6 - x), R(a.y / 1e6 - M.O), R(c.x / 1e6 - x), R(c.y / 1e6 - M.O), max(R(t.GetWidth() / 1e6), .13)])
    for n, v in PORTS.items(): tr.append([loc(n), "F", v, Y1, v, Y1 + .35, .15])
    for v, w in ((X0 + .15, X0), (X1 - .15, X1)): tr.append(["HV", "B", v, HV_Y, w, HV_Y, .25])
    b.BuildConnectivity(); K.SaveBoard(d + "/cell.kicad_pcb", b); json.dump(dict(tracks=sorted(tr), vias=sorted(vi)), open(F, "w"), indent=0); print(len(tr), "tracks,", len(vi), "vias, open:", b.GetConnectivity().GetUnconnectedCount(False))
def stamp(b):
    import make_pcb as M
    J = json.load(open(F)); pads = [p for f in b.GetFootprints() for p in f.Pads()]
    for i, x in enumerate(C.CX):
        T = [t for t in J["tracks"] if i or not (t[0] == "INJ_D" and t[1] == "B" and t[2] == X0)]                 # test pulse line: straight across the back of all three, ends at the first
        while i == 0:                    # the bias line ends at the first channel: drop the part that would only lead to a neighbour
            hv = [t for t in T if t[0] == "HV"]; ends = lambda p, l, me: any(t is not me and t[1] == l and p in (tuple(t[2:4]), tuple(t[4:6])) for t in hv) or any(v[0] == "HV" and (v[1], v[2]) == p for v in J["vias"]) or any(q.GetNetname() == "/HV" and q.HitTest(M.V(x + p[0], p[1])) for q in pads) or p == (X1, HV_Y)
            dead = [t for t in hv if not (ends(tuple(t[2:4]), t[1], t) and ends(tuple(t[4:6]), t[1], t))]
            if not dead: break
            T = [t for t in T if t not in dead]
        for n, l, ax, ay, bx, by, w in T: t = K.PCB_TRACK(b); t.SetStart(M.V(x + ax, ay)); t.SetEnd(M.V(x + bx, by)); t.SetWidth(K.FromMM(w)); t.SetLayer(K.F_Cu if l == "F" else K.B_Cu); t.SetNet(b.FindNet(M.NN(n.format(i=i)))); t.SetLocked(True); b.Add(t)
        for n, px, py, w in J["vias"]: v = K.PCB_VIA(b); v.SetPosition(M.V(x + px, py)); v.SetWidth(K.FromMM(w)); v.SetDrill(K.FromMM(.3)); v.SetNet(b.FindNet(M.NN(n.format(i=i)))); v.SetLocked(True); b.Add(v)
    for n, y, w in (("/HV", HV_Y, .25), ("/INJ_D", INJ_Y, .2)): t = K.PCB_TRACK(b); t.SetStart(M.V(C.CX[2] + X1, y)); t.SetEnd(M.V(C.CX[2] + X1 + TAIL, y)); t.SetWidth(K.FromMM(w)); t.SetLayer(K.B_Cu); t.SetNet(b.FindNet(n)); t.SetLocked(True); b.Add(t)
def rest(b):                             # the board as the router sees it: the three strips are cut out of it and only their connection points remain
    import make_pcb as M
    x0, x1, y1 = C.CX[0] + X0 - .1, C.CX[2] + X1 + .1, Y1 + .15; ref = {p["ref"] for p in C.PARTS if p["group"] in ("ch0", "ch1", "ch2")}
    inn = lambda p: x0 - .2 < p.x / 1e6 - M.O < x1 + .2 and p.y / 1e6 - M.O < Y1 + .5
    gone = [f for f in b.GetFootprints() if f.GetReference() in ref] + [t for t in b.GetTracks() if inn(t.GetStart())] + [d for d in b.GetDrawings() if d.GetLayer() == K.Edge_Cuts] + [z for z in b.Zones() if z.GetZoneName().startswith("keep")]      # collect first: KiCad's lists break once something was removed
    for g in gone: b.Delete(g)
    e = .22; a = [(e, e), (x0, e), (x0, y1), (x1, y1), (x1, e), (C.W - e, e), (C.W - e, C.H - e), (e, C.H - e)]
    for p, q in zip(a, a[1:] + a[:1]): s = K.PCB_SHAPE(b, K.SHAPE_T_SEGMENT); s.SetStart(M.V(*p)); s.SetEnd(M.V(*q)); s.SetLayer(K.Edge_Cuts); s.SetWidth(K.FromMM(.05)); b.Add(s)
    P = [(re.sub("1$", str(i), n), x + v, Y1 + .35, K.F_Cu) for i, x in enumerate(C.CX) for n, v in PORTS.items()] + [("HV", C.CX[2] + X1 + TAIL, HV_Y, K.B_Cu), ("INJ_D", C.CX[2] + X1 + TAIL, INJ_Y, K.B_Cu)]
    for i, (net, px, py, l) in enumerate(P): port(b, f"P{i}", net, px, py, l)
    return b
def merge(b, r):                         # routed rest -> real board
    import make_pcb as M
    inside = lambda p: C.CX[0] + X0 - .1 < p.x / 1e6 - M.O < C.CX[2] + X1 + .1 and p.y / 1e6 - M.O < Y1 + .36
    new = list(r.GetTracks())
    for t in [t for t in b.GetTracks() if not inside(t.GetStart())]: b.Delete(t)
    for t in new:
        if t.Type() == K.PCB_VIA_T: v = K.PCB_VIA(b); v.SetPosition(t.GetPosition()); v.SetWidth(t.GetWidth(K.F_Cu)); v.SetDrill(t.GetDrillValue())
        else: v = K.PCB_TRACK(b); v.SetStart(t.GetStart()); v.SetEnd(t.GetEnd()); v.SetWidth(t.GetWidth()); v.SetLayer(t.GetLayer())
        v.SetNet(b.FindNet(t.GetNetname())); b.Add(v)
