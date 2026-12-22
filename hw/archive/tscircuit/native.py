"""Writes native.tsx: the station the way tscircuit is meant to be used. Modules (one channel, used three times), tscircuit's own footprints for ordinary
parts, no positions, no board size, no holes: tscircuit decides all of it. native_modules.tsx is the same, but every module is placed and routed by itself first."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../../kicad")
import circuit as C, generate as G
OWN = {"R_0402": "0402", "R_0805": "0805", "C_0402": "0402", "C_0603": "0603", "C_0805": "0805", "C_1206": "1206", "Fuse_0805": "0805", "SOT-23-5": "sot23_5", "SOT-23": "sot23", "SOIC-8_3.9": "soic8", "LED_0603": "0603"}
B = {p["ref"]: p for p in G.B["parts"]}; MODS = {"power": "Power", "mcu": "Controller", "sensors": "Sensors", "ntc": "TileTemperature", "phone": "PhonePort", "bias": "BiasSupply", "vref": "Baseline", "ch0": "Channel"}
def native(p, ch):
    ref, fp = p["ref"], p["fp"].split(":")[1]; own = next((v for k, v in sorted(OWN.items(), key=lambda q: -len(q[0])) if fp.startswith(k)), None)
    name = f"{{`{ref}_${{i}}`}}" if ch else f'"{ref}"'; tn = lambda n: G.net(n)
    if own:
        k = "resistor" if ref[0] == "R" else "capacitor" if ref[0] == "C" else "chip"
        con = {f"pin{a}": "net." + tn(b) for a, b in p["conn"].items() if b}; v = p["val"]
        a = f'resistance="{G.value(v)}"' if k == "resistor" else f'capacitance="{G.value(v)}"' if k == "capacitor" else f'manufacturerPartNumber="{B[ref]["mpn"]}"'
        s = f'<{k} name={name} {a} footprint="{own}" supplierPartNumbers={{{{ jlcpcb: ["{p["lcsc"]}"] }}}} connections={{{json.dumps(con)}}} />'
    else: s = G.part(B[ref], True, free=True).strip().replace(f'name="{ref}"', f"name={name}")
    if ch: s = re.sub(r'"net\.([A-Z_]+?)0"', r"`net.\1${i}`", s)
    return "    " + s
def write(fn, sub):
    o = ["// Written by native.py. Do not edit."]
    for g, name in MODS.items():
        ch = g == "ch0"; ps = [native(p, ch) for p in C.PARTS if p["group"] == g and p["ref"] in B]; a = " subcircuit exposeNets routeRemaining autorouterVersion=\"latest\"" if sub else ""
        o.append(f'const {name} = ({"{ i }: { i: number }" if ch else ""}) => (\n  <group name={"{`Channel${i}`}" if ch else chr(34) + name + chr(34)}{a} pack>\n' + "\n".join(ps) + "\n  </group>\n)\n")
    o.append(G.head('layers={4}').replace("export default", "export default") + "\n".join(G.nets()) + "\n" + "\n".join(f"    <{n} />" if g != "ch0" else "    {[0, 1, 2].map(i => <Channel key={i} i={i} />)}" for g, n in MODS.items()) + "\n" + G.POURS + "\n  </board>\n)\n"); open(f"{H}/{fn}", "w").write("\n".join(o))
write("native.tsx", False); write("native_modules.tsx", True); print(len(C.PARTS), "parts in", len(MODS), "modules")
