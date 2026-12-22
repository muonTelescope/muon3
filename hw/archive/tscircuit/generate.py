"""Writes the station board as tscircuit code from the KiCad board's parts, nets and rules (out/tri/board.json), to compare the two tools.
same.tsx keeps the KiCad placement and lets tscircuit route it. auto.tsx fixes only the connectors, holes and button; tscircuit places and routes the rest."""
import json, re, os
H = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(H + "/../../out/tri/board.json")); W, HH = B["w"], B["h"]
HV = {"HV", "HV_RAW", "HV_SW", "HV_FB_MID", "HV_MON_MID", "HV_LIM_MID", "HVJ0", "HVJ1", "HVJ2"}; PW = {"5V", "5VB", "PHONE_5V", "HV_IPK"}
net = lambda n: ("V" + n) if n[0].isdigit() else n
FIX = {"J1", "J2", "J3", "J4", "J5", "J7", "J9", "SW1"}
fp = {}
def usb(ref, lc):
    f = fp.setdefault(lc, json.load(open(f"{H}/../../parts/{lc}/part.json"))["footprint"])
    return [p for p in f["pads"] if p["layer"] == "multi"], f["holes"]
def value(v):
    v = v.split()[0].replace("u", "uF").replace("n", "nF").replace("p", "pF"); return v
def part(P, auto, free=False):
    ref, cx, cy = P["ref"], P["x"], P["y"]; pads = [p for p in B["pads"] if p["ref"] == ref]; out, con, lab = [], {}, []
    multi, holes = usb(ref, P["lcsc"]) if ref in ("J1", "J9") else ([], [])
    for i, p in enumerate(pads, 1):
        x, y = p["x"] - cx, -(p["y"] - cy)
        if p["layer"] == "multi":
            m = min(multi, key=lambda m: (m["x"] - x) ** 2 + (m["y"] + y) ** 2)
            out.append(f'<platedhole portHints={{["pin{i}"]}} shape="pill" pcbX={{{x:.4f}}} pcbY={{{y:.4f}}} holeWidth={{{m["drill"]:.3f}}} holeHeight={{{m["drillLen"]:.3f}}} outerWidth={{{m["w"]:.3f}}} outerHeight={{{m["h"]:.3f}}} />')
        else:
            xs = [q[0] for q in p["poly"]]; ys = [q[1] for q in p["poly"]]; x, y = (min(xs) + max(xs)) / 2 - cx, cy - (min(ys) + max(ys)) / 2
            out.append(f'<smtpad portHints={{["pin{i}"]}} shape="rect" layer="{"bottom" if p["layer"] == "bottom" else "top"}" pcbX={{{x:.4f}}} pcbY={{{y:.4f}}} width={{{max(xs)-min(xs):.4f}}} height={{{max(ys)-min(ys):.4f}}} />')
        if not p["net"].startswith("unconnected"): con[f"pin{i}"] = "net." + net(p["net"])
    out += [f'<hole pcbX={{{h["x"]:.4f}}} pcbY={{{-h["y"]:.4f}}} diameter={{{h["d"]:.3f}}} />' for h in holes]
    k = "resistor" if re.match(r"R\d", ref) else "capacitor" if re.match(r"C\d", ref) else "chip"
    a = f'name="{ref}"' + (f' resistance="{value(P["value"])}"' if k == "resistor" else f' capacitance="{value(P["value"])}"' if k == "capacitor" else f' manufacturerPartNumber="{P["mpn"]}"')
    if P["lcsc"]: a += f' supplierPartNumbers={{{{ jlcpcb: ["{P["lcsc"]}"] }}}}'
    if not free and (not auto or ref in FIX): a += f' pcbX={{{cx-W/2:.4f}}} pcbY={{{HH/2-cy:.4f}}}'
    return f'    <{k} {a} connections={{{json.dumps(con)}}} footprint={{<footprint>{"".join(out)}</footprint>}} />'
def nets():
    nets = sorted({p["net"] for p in B["pads"] if not p["net"].startswith("unconnected")}); o = []
    for n in nets:
        x = ' isGroundNet' if n == "GND" else ' isPowerNet' if n in ("3V3", "3V3A", "5V") else ''
        x += ' nominalTraceWidth="0.25mm" minTraceClearance="0.4mm"' if n in HV else ' nominalTraceWidth="0.4mm" minTraceClearance="0.15mm"' if n in PW else ''
        o.append(f'    <net name="{net(n)}"{x} />')
    return o
POURS = "\n".join(f'    <copperpour layer="{l}" connectsTo="net.GND" boardEdgeMargin="0.3mm"{u} />' for l, u in (("inner1", " unbroken"), ("top", ""), ("bottom", "")))
def head(size): return f'''// Written by generate.py. Do not edit.
export default () => (
  <board {size} thickness="1.6mm" borderRadius="3mm" schematicDisabled routeRemaining autorouterVersion="latest"
    minTraceWidth="0.15mm" minTraceToPadEdgeClearance="0.13mm" minViaHoleDiameter="0.3mm" minViaPadDiameter="0.5mm" minBoardEdgeClearance="0.3mm">
'''
def board(auto):
    o = nets() + [part(P, auto) for P in B["parts"]] + [f'    <hole pcbX={{{h["x"]-W/2}}} pcbY={{{HH/2-h["y"]}}} diameter={{3.2}} />' for h in B["holes"]] + [POURS]
    return head(f'width="{W}mm" height="{HH}mm" layers={{4}}') + "\n".join(o) + "\n  </board>\n)\n"
for n, a in (("same", False), ("auto", True)): open(f"{H}/{n}.tsx", "w").write(board(a))
s = open(f"{H}/same.tsx").read(); a = 'minTraceToPadEdgeClearance="0.13mm"'; assert a in s
open(f"{H}/same_wide.tsx", "w").write(s.replace(a, 'minTraceToPadEdgeClearance="0.18mm" minViaEdgeToPadEdgeClearance="0.18mm" minViaHoleEdgeToViaHoleEdgeClearance="0.4mm" autorouterEffortLevel="2x"'))
print(len(B["parts"]), "parts written")
