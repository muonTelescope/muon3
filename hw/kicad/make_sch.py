"""circuit.py -> station/station.kicad_sch + station.kicad_sym + station.kicad_pro.   python3 make_sch.py   (KiCad 10 stock symbols, embedded)"""
import json, os, re, uuid
import circuit as C
H = os.path.dirname(os.path.abspath(__file__)); D = H + "/station"; SYM = os.environ.get("KICAD_SYMBOLS", "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols")
U = lambda *a: str(uuid.uuid5(uuid.NAMESPACE_URL, "muon3/station/" + "/".join(map(str, a)))); ROOT = U("root")
def parse(s):
    st, cur = [], []
    for t in re.finditer(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+', s):
        t = t[0]
        if t == "(": st.append(cur); cur = []
        elif t == ")": x = cur; cur = st.pop(); cur.append(x)
        else: cur.append(t)
    return cur[0]
def dump(x, d=0): return x if isinstance(x, str) else "(" + " ".join(dump(y, d + 1) for y in x) + ")" + ("\n" if d < 4 else "")
q = lambda s: '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'; uq = lambda s: s.strip('"')
_libs = {}
def lib(n):
    if n not in _libs: _libs[n] = {uq(s[1]): s for s in parse(open(f"{SYM}/{n}.kicad_sym" if n != "station" else f"{D}/station.kicad_sym").read()) if s[0] == "symbol"}
    return _libs[n]
def box(name, left, right, ref="U"):     # simple rectangular symbol for parts KiCad has no symbol for: (number, name, type)
    h = max(len(left), len(right)) * 2.54; w = 10.16; o = [f'(symbol {q(name)} (pin_names (offset 1.016)) (in_bom yes) (on_board yes)']
    for k, v, y in (("Reference", ref, h / 2 + 2.54), ("Value", name, h / 2 + 5.08), ("Footprint", "", 0), ("Datasheet", "", 0)): o.append(f'(property "{k}" {q(v)} (at 0 {y} 0) {"(hide yes) " if not v else ""}(effects (font (size 1.27 1.27))))')
    o.append(f'(symbol {q(name + "_0_1")} (rectangle (start {-w} {h / 2 + 1.27}) (end {w} {-h / 2 - 1.27}) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol {q(name + "_1_1")}')
    for side, L in ((-1, left), (1, right)):
        for i, (n, nm, ty) in enumerate(L): o.append(f'(pin {ty} line (at {side * (w + 2.54)} {round((len(L) - 1) / 2 * 2.54 - i * 2.54 + (0 if len(L) % 2 else 1.27), 2)} {0 if side < 0 else 180}) (length 2.54) (name {q(nm)} (effects (font (size 1.27 1.27)))) (number {q(n)} (effects (font (size 1.27 1.27)))))')
    return "".join(o) + "))"
P, I, O, B, N = "power_in", "input", "output", "bidirectional", "no_connect"
CUSTOM = [box("SY6280AAC", [("5", "IN", P), ("4", "EN", I), ("2", "GND", P)], [("1", "OUT", "power_out"), ("3", "ISET", "passive")]),
          box("BMP581", [("10", "VDD", P), ("1", "VDDIO", P), ("6", "CSB", I), ("2", "SCK", I), ("4", "SDI", B)], [("5", "SDO", B), ("7", "INT", O), ("3", "VSS", P), ("8", "VSS", P), ("9", "VSS", P)]),
          box("AHT20", [("2", "VDD", P), ("3", "SCL", I), ("4", "SDA", B)], [("5", "GND", P), ("1", "NC", N), ("6", "NC", N)]),
          box("LIS2DW12", [("9", "VDD", P), ("10", "VDD_IO", P), ("2", "CS", I), ("1", "SCL", I), ("4", "SDA", B), ("3", "SA0", B)], [("6", "GND", P), ("7", "RES", P), ("8", "GND", P), ("5", "NC", N), ("12", "INT1", O), ("11", "INT2", O)]),
          box("MC34063A", [("6", "VIN", P), ("7", "IPK", I), ("8", "DRC", "passive"), ("1", "SWC", "passive")], [("2", "SWE", "passive"), ("3", "TCAP", "passive"), ("5", "FB", I), ("4", "GND", P)]),
          box("LMV321", [("1", "+", I), ("3", "-", I), ("2", "V-", P)], [("4", "OUT", O), ("5", "V+", P)])]
def resolve(lid):                        # flatten "extends" and rename to the library id
    n, s = lid.split(":"); L = lib(n); x = L[s]; e = next((y for y in x if y[0] == "extends"), None)
    if e:
        base = L[uq(e[1])]; own = {y[1]: y for y in x if y[0] == "property"}; b = uq(base[1])
        body = [own.pop(y[1], y) if y[0] == "property" else y for y in base[2:]]; x = ["symbol", x[1]] + body + list(own.values())
        x = [["symbol", q(uq(y[1]).replace(b, s, 1))] + y[2:] if isinstance(y, list) and y[0] == "symbol" else y for y in x]
    return ["symbol", q(lid)] + x[2:]
def pins(sym):
    out = []
    for u in sym:
        if isinstance(u, list) and u[0] == "symbol" and uq(u[1]).rsplit("_", 1)[1] in ("0", "1"):
            for p in u:
                if isinstance(p, list) and p[0] == "pin":
                    g = {y[0]: y for y in p if isinstance(y, list)}; out.append((uq(g["number"][1]), float(g["at"][1]), float(g["at"][2]), int(float(g["at"][3])) % 360 if len(g["at"]) > 3 else 0, p[1]))
    return out
def rng(sym): X = pins(sym); return min(p[1] for p in X), max(p[1] for p in X), min(p[2] for p in X), max(p[2] for p in X)
TITLES = {"power": "Power: 5 V 3 A USB-C in, two regulators", "mcu": "RP2040: coincidences in PIO, no radio", "phone": "Phone port: USB host (Android accessory) and 1.5 A charger", "sd": "microSD", "sensors": "Pressure, tilt, humidity, I2C port",
          "ntc": "Tile thermometers", "bias": "Bias 53 to 84 V", "vref": "1.5 V baseline and test pulse", "ch0": "Channel 0", "ch1": "Channel 1", "ch2": "Channel 2"}
COLS = [["mcu", "bias"], ["phone", "power", "sensors", "sd", "ntc"], ["ch0", "ch1", "ch2", "vref"]]     # A1 sheet, three columns
GR = 1.27; sn = lambda v: round(round(v / 2.54) * 2.54, 2)
def main():
    os.makedirs(D, exist_ok=True); open(D + "/station.kicad_sym", "w").write('(kicad_symbol_lib (version 20241209) (generator "muon3")\n' + "\n".join(CUSTOM) + "\n)\n")
    used, body, flags = {}, [], set()
    def label(net, x, y, a, k): body.append(f'(label {q(net)} (at {x:g} {y:g} {a}) (effects (font (size 1.27 1.27)) (justify {"right" if a in (180, 270) else "left"} bottom)) (uuid "{U("l", k)}"))')
    def place(lid, ref, val, fp, x, y, extra=(), hide=False, power=False):
        used.setdefault(lid, resolve(lid)); s = used[lid]; X0, X1, Y0, Y1 = rng(s); up = -max(Y1, 0) - 6.35 if not power else 0; small = lid.startswith("Device:") and lid != "Device:Crystal_GND24" or power
        ps = [("Reference", ref, (x + 2.54, y - 1.27) if small else (x, y + up), hide), ("Value", val, (x + 2.54, y + 1.27) if small else (x, y + up + 2.54), power), ("Footprint", fp, (x, y), True), ("Datasheet", "", (x, y), True)] + [(k, v, (x, y), True) for k, v in extra]
        body.append(f'(symbol (lib_id {q(lid)}) (at {x:g} {y:g} 0) (unit 1) (exclude_from_sim no) (in_bom {"no" if power or ref.startswith("TP") else "yes"}) (on_board yes) (dnp no) (uuid "{U("s", ref)}")' +
            "".join(f' (property {q(k)} {q(v)} (at {a:g} {b:g} 0) {"(hide yes) " if h else ""}(effects (font (size 1.27 1.27)){" (justify left)" if small else ""}))' for k, v, (a, b), h in ps) +
            "".join(f' (pin {q(p[0])} (uuid "{U("p", ref, p[0], i)}"))' for i, p in enumerate(pins(s))) + f' (instances (project "station" (path "/{ROOT}" (reference {q(ref)}) (unit 1)))))')
        return pins(s)
    npwr = 0
    for ci, g in [(i, g) for i, c in enumerate(COLS) for g in c]:
        if g == COLS[ci][0]: top = 15
        x0, y0, w = 15 + 272 * ci, top, 264; cx, cy, rowh = x0 + 6, y0 + 14, 0; ps = [p for p in C.PARTS if p["group"] == g]; ps.sort(key=lambda p: (len(p["conn"]) <= 2, ))
        for p in ps:
            s = resolve(p["sym"]); X0, X1, Y0, Y1 = rng(s); lab = lambda sel: max([len(n) * 1.15 + 3 for n in sel if n and n != "GND"] + [2.54]); PN = pins(s); by = lambda a: [p["conn"].get(n) for n, _, _, r, _ in PN if r == a]
            L, R, T, Bt = lab(by(0)), lab(by(180)), lab(by(270)), lab(by(90)); W = (X1 - X0) + L + R + 5; Hh = (Y1 - Y0) + T + Bt + 12
            if len(p["conn"]) <= 2: W = max(W, 6.35 + max(6, len(p["val"]) * 1.3))
            if cx + W > x0 + w: cx, cy, rowh = x0 + 6, cy + rowh, 0
            x, y = sn(cx + L - X0 + 1), sn(cy + T + Y1 + 5); place(p["sym"], p["ref"], p["val"], p["fp"], x, y, [("LCSC", p["lcsc"])] if p["lcsc"] else []); seen = {}
            assert {n for n, *_ in PN} >= set(p["conn"]), (p["ref"], set(p["conn"]) - {n for n, *_ in PN})
            for n, px, py, rot, ty in PN:
                X, Y = round(x + px, 3), round(y - py, 3); net = p["conn"].get(n)
                if (X, Y) in seen: assert seen[X, Y] == net, (p["ref"], n, net, seen[X, Y]); continue
                seen[X, Y] = net; a = {0: 180, 180: 0, 90: 270, 270: 90}[rot]
                if net is None: ty == "no_connect" or body.append(f'(no_connect (at {X:g} {Y:g}) (uuid "{U("nc", p["ref"], n)}"))')
                elif net == "GND": npwr += 1; place("power:GND", f"#PWR{npwr:03d}", "GND", "", X, Y, hide=True, power=True)
                else: label(net, X, Y, a, (p["ref"], n))
            cx += W; rowh = max(rowh, Hh)
        yb = cy + rowh + 2; body.append(f'(rectangle (start {x0} {y0}) (end {x0 + w} {yb:g}) (stroke (width 0.2) (type dash)) (fill (type none)) (uuid "{U("r", g)}"))'); body.append(f'(text {q(TITLES[g])} (exclude_from_sim no) (at {x0 + 2} {y0 + 4} 0) (effects (font (size 2.5 2.5) (bold yes)) (justify left)) (uuid "{U("t", g)}"))'); top = yb + 6; print(g, round(yb), end="  ")
    for i, n in enumerate(["5V", "GND", "3V3A" if 0 else None, "HV_FB" if 0 else None]):
        if n: x, y = 30 + 15.24 * i, 570; x = sn(x); place("power:PWR_FLAG", f"#FLG{i + 1:02d}", "PWR_FLAG", "", x, y, hide=True, power=True); label(n, x, y, 270, ("flag", n))
    paper = '(paper "A1")'
    L = "".join(dump(used[k], 2) for k in used)
    open(D + "/station.kicad_sch", "w").write(f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{ROOT}") {paper}\n(title_block (title "Muon3 station") (date "2026-12-22") (rev "D") (comment 1 "Generated by hw/kicad/make_sch.py from circuit.py"))\n(lib_symbols {L})\n' + "\n".join(body) + f'\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no))\n')
    hv = ["HV", "HV_RAW", "HV_SW", "HV_FB_MID", "HV_MON_MID", "HVJ0", "HVJ1", "HVJ2"]; cls = lambda n, w, cl, vd=.6, vh=.3, pr=0: dict(name=n, clearance=cl, track_width=w, via_diameter=vd, via_drill=vh, microvia_diameter=.3, microvia_drill=.1, diff_pair_gap=.2, diff_pair_width=.2, diff_pair_via_gap=.25, bus_width=12, wire_width=6, line_style=0, pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)", priority=pr)
    pro = dict(meta=dict(filename="station.kicad_pro", version=3), board=dict(design_settings=dict(rules=dict(min_clearance=.127, min_track_width=.127, min_via_diameter=.45, min_through_hole_diameter=.2, min_via_annular_width=.1, min_copper_edge_clearance=.3, min_hole_to_hole=.25, min_hole_clearance=.2, min_resolved_spokes=1))),
               net_settings=dict(meta=dict(version=4), classes=[cls("Default", .15, .13, .5, .25, 2147483647), cls("Power", .4, .15, .6, .3, 1), cls("HV", .25, .4, .6, .3, 0)], netclass_patterns=[dict(netclass="HV", pattern="/" + n) for n in hv] + [dict(netclass="Power", pattern="/" + n) for n in ("5V", "PHONE_5V", "HV_IPK")]),
               schematic=dict(legacy_lib_dir="", legacy_lib_list=[]), libraries=dict(pinned_footprint_libs=[], pinned_symbol_libs=[]), text_variables={})
    json.dump(pro, open(D + "/station.kicad_pro", "w"), indent=2)
    open(D + "/sym-lib-table", "w").write('(sym_lib_table (version 7) (lib (name "station") (type "KiCad") (uri "${KIPRJMOD}/station.kicad_sym") (options "") (descr "")))\n'); open(D + "/fp-lib-table", "w").write('(fp_lib_table (version 7) (lib (name "station") (type "KiCad") (uri "${KIPRJMOD}/station.pretty") (options "") (descr "")))\n')
if __name__ == "__main__": main()
