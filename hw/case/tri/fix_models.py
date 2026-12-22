"""Point the board file's 3D models at this machine and fill gaps with KiCad's own library models (for renders only).
  python3 fix_models.py in.kicad_pcb out.kicad_pcb MODEL_DIR KICAD_3D_DIR"""
import math, os, re, sys
src, dst, MD, KD = sys.argv[1:5]; s = open(src, encoding="utf8").read()
LIB = {"C100023": ("Package_SO.3dshapes/SOIC-8_3.9x4.9mm_P1.27mm", "ic"), "C478093": ("Package_SO.3dshapes/MSOP-10_3x3mm_P0.5mm", "ic"), "C135260": ("Inductor_SMD.3dshapes/L_APV_ANR4030", "2"),
       "C13832": ("Capacitor_SMD.3dshapes/C_1206_3216Metric", "2"), "C17414": ("Resistor_SMD.3dshapes/R_0805_2012Metric", "2"), "C2286": ("LED_SMD.3dshapes/LED_0603_1608Metric", "2"),
       "C3015531": ("Diode_SMD.3dshapes/D_MiniMELF", "2"), "C7420334": ("Diode_SMD.3dshapes/D_SOD-323", "2"), "C78755": ("Package_TO_SOT_SMD.3dshapes/SOT-23", "sot"), "C8545": ("Package_TO_SOT_SMD.3dshapes/SOT-23", "sot")}
parts = re.split(r"(?=\(footprint )", s); out = [parts[0]]; miss = set()
for b in parts[1:]:
    m = re.search(r'\(model "[^"]*/parts/(C\d+)/model\.step".*', b)
    if m:
        c = m[1]
        ref = (re.search(r'"Reference" "([^"]+)"', b) or re.search(r'fp_text reference "([^"]+)"', b) or [0, ""])[1]
        off = lambda x: re.sub(r'(\(model .*?\(offset\s*\(xyz) [-\d.]+ [-\d.]+', lambda g: f"{g[1]} {x} 0", b, flags=re.S)
        if c == "C160404": b = off(-1.5)                                   # connector model starts at pin 1
        elif ref[:1] not in ("J", "") and ref not in ("U1", "U5"): b = off(0)   # library metadata puts some bodies 1-4 mm off their pads
        if os.path.exists(f"{MD}/parts/{c}/model.step"): b = re.sub(r'\(model "[^"]*/parts/', lambda _: '(model "C:/Users/sawaiz/muon3/models/parts/', b)
        elif c in LIB:
            f, kind = LIB[c]; kind = LIB[c][1]
            P = {p[0]: (float(p[1]), float(p[2])) for p in re.findall(r'\(pad "([^"]*)".*?\(at ([-\d.]+) ([-\d.]+)', b, re.S)}; q = P.get("1", (0, 0)); a = 0.0
            if kind == "ic": a = math.degrees(math.atan2(-q[1], q[0])) ; a = round((a - math.degrees(math.atan2(1.9, -2.6))) / 90) * 90
            if kind == "2": a = round(math.degrees(math.atan2(-q[1], q[0])) / 90) * 90 - 180
            if kind == "sot": z = P.get("3", (1, 0)); a = round(math.degrees(math.atan2(-z[1], z[0])) / 90) * 90
            ext = next((e for e in (".step", ".STEP") if os.path.exists(f"{KD}/{f}{e}")), None)
            if not ext: miss.add(f)
            b = re.sub(r'\(model "[^"]*".*?\(rotate\s*\(xyz [^)]*\)\s*\)\s*\)', lambda _: f'(model "${{KICAD10_3DMODEL_DIR}}/{f}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 {-a:g})))', b, flags=re.S)
        else: miss.add(c)
    out.append(b)
open(dst, "w", encoding="utf8").write("".join(out)); print("missing:", miss)
