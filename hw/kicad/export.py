"""station/station.kicad_pcb -> ../out/tri: gerbers zip, bom.csv, cpl.csv (JLC) and board.json (geometry for the case, heat, airflow and trace simulations).
Run with KiCad's Python (see make_pcb.py)."""
import csv, glob, json, math, os, shutil, subprocess, zipfile
import pcbnew as K
import circuit as C
from make_pcb import PCB, D, H, O, SPECIAL
OUT = os.path.abspath(H + "/../out/tri"); G = OUT + "/gerber"; CLI = os.environ.get("KICAD_CLI", "kicad-cli"); P = {p["ref"]: p for p in C.PARTS}
mm = lambda v: v / 1e6; xy = lambda p: [round(mm(p.x) - O, 4), round(mm(p.y) - O, 4)]
def jlc_place(f, p):                     # position and rotation at which JLC's own footprint (hw/parts) lands on this footprint's pads
    lc = p["lcsc"]; x0, y0 = xy(f.GetPosition()); a0 = f.GetOrientationDegrees(); pj = f"{H}/../parts/{lc}/part.json"
    if not os.path.exists(pj): return x0, y0, a0, 0 if p["fp"].startswith(("Resistor", "Capacitor")) else None
    cen = lambda L: ((min(q[1] for q in L) + max(q[1] for q in L)) / 2, (min(q[2] for q in L) + max(q[2] for q in L)) / 2); poly = p["fp"].split(":")[1]
    J = json.load(open(pj)); e = [(q["num"], q["x"], q["y"]) for q in J["footprint"]["pads"]]; pins = J.get("pins") or {}
    if p["sym"].split(":")[0] == "Diode" or p["sym"] == "Device:LED":            # two-pin diodes: KiCad's pad 1 is the cathode, JLC's is usually the anode, so match them by function
        if len(e) == 2: assert sorted(pins.values()) == ["A", "K"], f"{p['ref']} {lc}: JLC does not name anode and cathode: {pins}"; e = [({"K": "1", "A": "2"}[pins[n]], x, y) for n, x, y in e]
    mine = [(q.GetNumber(), *xy(q.GetPosition())) for q in f.Pads() if q.GetNumber()]
    if "U.FL" in poly: e = [("2" if n != "1" else n, x, y) for n, x, y in e]
    if "JST_SH" in poly: e = [("MP" if n not in "1234" else n, x, y) for n, x, y in e]
    if poly.startswith("USB_C"): from_ = {v: k for k, t in SPECIAL[poly][1].items() for v in t}; mine = [("SH" if n == "SH" else from_.get(n, n), x, y) for n, x, y in mine]; e = [("SH" if n in ("13", "14") else n, x, y) for n, x, y in e]
    names = {m[0] for m in mine} & {q[0] for q in e}; mine = [m for m in mine if m[0] in names]; e = [q for q in e if q[0] in names]; (ax, ay), (bx, by), best = cen(mine), cen(e), []
    for r in (0, 90, 180, 270):
        c, s = round(math.cos(math.radians(r))), round(math.sin(math.radians(r))); R = lambda x, y: (x * c + y * s, -x * s + y * c); E = [(n, *R(x - bx, y - by)) for n, x, y in e]
        best.append((sum(min(math.hypot(x - ax - ex, y - ay - ey) for m, ex, ey in E if m == n) for n, x, y in mine) / len(mine), r, ax - R(bx, by)[0], ay - R(bx, by)[1]))
    err, r, x, y = min(best); return x, y, r, round(err, 2) if len(names) > 1 else None
def gerbers(pcb, g, z):                 # origin at the board's lower left corner, the same as cpl.csv
    subprocess.run([CLI, "pcb", "export", "gerbers", "--no-x2", "--subtract-soldermask", "--use-drill-file-origin", "-l", "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.SilkS,B.SilkS,Edge.Cuts", "-o", g, pcb], check=True, capture_output=True)
    subprocess.run([CLI, "pcb", "export", "drill", "--drill-origin", "plot", "--excellon-separate-th", "--excellon-oval-format", "alternate", "-o", g + "/", pcb], check=True, capture_output=True)
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf: [zf.write(f, os.path.basename(f)) for f in sorted(glob.glob(g + "/*")) if not f.endswith(".gbrjob")]   # JLC reads the layer from the Protel extension
def main():
    b = K.LoadBoard(PCB); shutil.rmtree(G, ignore_errors=True); os.makedirs(G)
    gerbers(PCB, G, OUT + "/muon3-tri-gerbers.zip")
    lines, cpl, parts, bad = {}, [], [], []
    for f in b.GetFootprints():
        r = f.GetReference(); p = P.get(r); x, y = xy(f.GetPosition())
        if not p: continue
        f.BuildCourtyardCaches(); bb = f.GetCourtyard(K.F_CrtYd).BBox() if r not in C.JIG else f.GetBoundingBox(False); m = {}
        if p["lcsc"]:
            lines.setdefault(p["lcsc"], (p["val"], f.GetFPID().GetUniStringLibItemName(), []))[2].append(r); jx, jy, rot, err = jlc_place(f, p); cpl.append([r, f"{jx:.3f}mm", f"{C.H - jy:.3f}mm", "Top", int(round(rot)) % 360])
            if err is None or err > .35: bad.append((r, p["lcsc"], err))
            pj = f"{H}/../parts/{p['lcsc']}/part.json"; m = json.load(open(pj)) if os.path.exists(pj) else {}
        parts.append(dict(ref=r, lcsc=p["lcsc"] or "TP", value=p["val"], mpn=m.get("mpn", p["val"]), x=x, y=y, rot=f.GetOrientationDegrees(), x0=round(mm(bb.GetLeft()) - O, 3), y0=round(mm(bb.GetTop()) - O, 3), x1=round(mm(bb.GetRight()) - O, 3), y1=round(mm(bb.GetBottom()) - O, 3)))
    key = lambda s: (s.rstrip("0123456789"), int("0" + s.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")))
    with open(OUT + "/bom.csv", "w") as fo: w = csv.writer(fo); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"]); [w.writerow([v, ",".join(sorted(R, key=key)), fp, lc]) for lc, (v, fp, R) in lines.items()]
    with open(OUT + "/cpl.csv", "w") as fo: w = csv.writer(fo); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]); w.writerows(sorted(cpl, key=lambda c: key(c[0])))
    L = {K.F_Cu: 0, K.In1_Cu: 1, K.In2_Cu: 2, K.B_Cu: 3}; nn = lambda t: t.GetNetname().lstrip("/"); tr, vi, pads, pours = [], [], [], []
    for t in b.GetTracks():
        if t.Type() == K.PCB_VIA_T: vi.append(dict(net=nn(t), x=xy(t.GetPosition())[0], y=xy(t.GetPosition())[1], d=mm(t.GetWidth(K.F_Cu)), drill=mm(t.GetDrillValue())))
        else: tr.append(dict(net=nn(t), layer=L[t.GetLayer()], w=mm(t.GetWidth()), a=xy(t.GetStart()), b=xy(t.GetEnd())))
    for f in b.GetFootprints():
        for q in f.Pads():
            if not q.GetNumber(): continue
            s = K.SHAPE_POLY_SET(); q.TransformShapeToPolygon(s, K.B_Cu if f.GetReference() in C.JIG else K.F_Cu, 0, 5000, K.ERROR_INSIDE); o = s.Outline(0); pads.append(dict(ref=f.GetReference(), num=q.GetNumber(), net=nn(q), layer="multi" if q.HasHole() else "bottom" if f.GetReference() in C.JIG else "top", x=xy(q.GetPosition())[0], y=xy(q.GetPosition())[1], poly=[xy(o.CPoint(i)) for i in range(o.PointCount())]))
    for z in b.Zones():
        s = z.GetFilledPolysList(z.GetLayer()); pours += [dict(net=nn(z), layer=L[z.GetLayer()], poly=[xy(s.Outline(k).CPoint(i)) for i in range(s.Outline(k).PointCount())], holes=[[xy(s.Hole(k, h).CPoint(i)) for i in range(s.Hole(k, h).PointCount())] for h in range(s.HoleCount(k))]) for k in range(s.OutlineCount())]
    json.dump(dict(w=C.W, h=C.H, thickness=1.6, holes=[dict(x=x, y=y) for x, y in C.HOLES], clip=C.CLIP, tag=C.TAG, jack_x=C.CX, antenna=None, parts=parts, mcu={v: f"GPIO{k}" for k, v in C.GPIO.items() if v}, tracks=tr, vias=vi, pads=pads, pours=pours), open(OUT + "/board.json", "w"))
    print(len(lines), "BOM lines,", len(cpl), "placed parts,", len(tr), "tracks,", len(vi), "vias; pads that do not match JLC's footprint:", bad)
if __name__ == "__main__": main()
