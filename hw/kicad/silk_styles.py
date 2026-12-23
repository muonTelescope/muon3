"""Alternative silkscreens on copies of the board: silk_styles.py OUTDIR [name|airframe|grid ...]   (KiCad's Python, plus fontTools)
Never writes station/, the ordered board. "grid" is the choice for the next revision; its board is kept in next/. Text is drawn as shapes from Helvetica Neue and PT Mono (macOS), so tracking and knock-outs are exact.
Back coordinates are as you see the back: u to the right, v down. Front coordinates are the board's own."""
import json, math, os, sys
import pcbnew as K
import circuit as C
from fontTools.ttLib import TTCollection
from fontTools.pens.recordingPen import DecomposingRecordingPen
H_ = os.path.dirname(os.path.abspath(__file__)); PCB = H_ + "/station/station.kicad_pcb"; O = 50.; W, H = C.W, C.H; mm = K.FromMM
REV, DATE = "REV 0.1 DEV", "2026-12-22"; NEXT = "REV 0.2 DEV", "2026-12-23"      # the grid is meant for the revision after the ordered one
MINW, MINGAP = .15, .10      # thinnest line and gap to keep, mm
HN, PT = "/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Supplemental/PTMono.ttc"
FONT = {k: TTCollection(p).fonts[i] for k, (p, i) in dict(med=(HN, 10), bold=(HN, 1), mono=(PT, 0)).items()}
KERN = {k: (f["kern"].kernTables[0].kernTable if "kern" in f else {}) for k, f in FONT.items()}
def quad(p0, pts, n=6):                  # TrueType curve: off-curve points, last one on the curve
    out = []
    for i in range(len(pts) - 1):
        c = pts[i]; e = pts[i + 1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
        out += [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * d for a, b, d in zip(p0, c, e)) for t in [(k + 1) / n for k in range(n)]]; p0 = e
    return out
def glyph(font, ch, _c={}):
    if (font, ch) not in _c:
        f = FONT[font]; gs = f.getGlyphSet(); g = f.getBestCmap()[ord(ch)]; pen = DecomposingRecordingPen(gs); gs[g].draw(pen); cs, cur = [], []
        for op, a in pen.value:
            if op == "moveTo": cur = [a[0]]
            elif op == "lineTo": cur.append(a[0])
            elif op == "qCurveTo":
                if a[-1] is None: a = a[:-1]; m = ((a[0][0] + a[-1][0]) / 2, (a[0][1] + a[-1][1]) / 2); cur = [m]; a = (*a, m)
                cur += quad(cur[-1], a)
            elif op == "closePath" and len(cur) > 2: cs.append(cur)
        _c[font, ch] = (g, gs[g].width, cs)
    return _c[font, ch]
CAP = dict(med=.714, bold=.714, mono=.7)
class Ink:                               # everything printed on one side, as one area that can be added to and cut out of
    def __init__(s, back): s.p = K.SHAPE_POLY_SET(); s.back = back
    def pt(s, x, y): return mm((W - x if s.back else x) + O), mm(y + O)
    def poly(s, pts):
        q = K.SHAPE_POLY_SET(); q.NewOutline(); [q.Append(*s.pt(*a)) for a in pts]; return q
    def put(s, q, cut=False): s.p.BooleanSubtract(q) if cut else s.p.BooleanAdd(q)
    def area(s, pts, cut=False): s.put(s.poly(pts), cut)
    def rect(s, x0, y0, x1, y1, cut=False): s.area([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], cut)
    def line(s, x0, y0, x1, y1, w=.15, cut=False):
        d = math.hypot(x1 - x0, y1 - y0) or 1; a, b = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2; s.area([(x0 + a, y0 + b), (x1 + a, y1 + b), (x1 - a, y1 - b), (x0 - a, y0 - b)], cut)
    def dash(s, x0, y0, x1, y1, w=.15, on=.8, off=.5):
        d = math.hypot(x1 - x0, y1 - y0); t = 0
        while t < d: e = min(d, t + on); s.line(*(x0 + (x1 - x0) * t / d, y0 + (y1 - y0) * t / d, x0 + (x1 - x0) * e / d, y0 + (y1 - y0) * e / d), w); t += on + off
    def frame(s, x0, y0, x1, y1, w=.2): [s.line(*q, w) for q in ((x0 - w / 2, y0, x1 + w / 2, y0), (x1, y0, x1, y1), (x1 + w / 2, y1, x0 - w / 2, y1), (x0, y1, x0, y0))]
    def corners(s, x0, y0, x1, y1, n=1.4, w=.2):
        for x, y, a, b in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): s.line(x - a * w / 2, y, x + a * n, y, w); s.line(x, y, x, y + b * n, w)
    def disc(s, x, y, r, cut=False, n=40): s.area([(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)], cut)
    def ring(s, x, y, r, w=.2): q = Ink(s.back); q.disc(x, y, r + w / 2); q.disc(x, y, r - w / 2, True); s.put(q.p)
    def width(s, t, cap, font="med", track=0.):
        track = track or .025 * (cap < 1.25 and font != "mono"); font = "bold" if font == "med" and cap < 1.25 else font; em = cap / CAP[font]; g = [glyph(font, c) for c in t]; k = KERN[font]; return em / 1000 * (sum(a[1] for a in g) + sum(k.get((a[0], b[0]), 0) for a, b in zip(g, g[1:]))) + track * em * (len(t) - 1)
    def shape(s, t, x, y, cap, font="med", track=0., align="l"):       # y is the baseline
        track = track or .025 * (cap < 1.25 and font != "mono"); font = "bold" if font == "med" and cap < 1.25 else font; em = cap / CAP[font]; w = s.width(t, cap, font, track); x -= dict(l=0, c=w / 2, r=w)[align]; q = Ink(s.back); prev = None
        for c in t:
            g, adv, cs = glyph(font, c); x += KERN[font].get((prev, g), 0) * em / 1000 if prev else 0; prev = g
            sg = lambda p: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))
            out = sg(max(cs, key=lambda p: abs(sg(p)))) > 0 if cs else 0          # the largest outline is solid; those that turn the other way are holes
            for hole in (False, True): [q.area([(x + u * em / 1000, y - v * em / 1000) for u, v in p], hole) for p in cs if ((sg(p) > 0) != out) == hole]
            x += adv * em / 1000 + track * em
        return q.p, w
    def text(s, t, x, y, cap, font="med", track=0., align="l", cut=False): q, w = s.shape(t, x, y, cap, font, track, align); s.put(q, cut); return w
    def block(s, L, x, y, cap, lead=1.55, **k): [s.text(t, x, y + i * cap * lead, cap, **k) for i, t in enumerate(L)]
    def plate(s, t, x, y, cap, font="bold", px=.6, py=.5, align="l", track=.02):     # solid label, text cut out; x, y as for text
        w = s.width(t, cap, font, track); x0 = x - dict(l=0, c=w / 2, r=w)[align]; s.rect(x0 - px, y - cap - py, x0 + w + px, y + py); s.text(t, x0, y, cap, font, track, cut=True); return w + 2 * px
    def hatch(s, x0, y0, x1, y1, step=1.6, w=.8):                                       # diagonal warning stripes
        h = y1 - y0; q = Ink(s.back); x = x0 - h
        while x < x1: q.area([(x, y1), (x + w, y1), (x + w + h, y0), (x + h, y0)]); x += step
        m = s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); q.p.BooleanIntersection(m); s.put(q.p)
LOGO = json.load(open(H_ + "/logo.json"))
def logo(k, x, y, s):                    # hairlines of the drawing get heavier when it is small
    q = Ink(k.back); [q.area([(x + s * a, y + s * b) for a, b in p], i == 1) for i, p in enumerate(LOGO)]; q.p.Inflate(mm(.032), K.CORNER_STRATEGY_ROUND_ALL_CORNERS, 2000); k.put(q.p)
JB = {p["val"]: (W - p["at"][0], p["at"][1]) for p in C.PARTS if p["ref"] in C.JIG}
ALIAS = {"HVJ0": "BIAS 0", "HVJ1": "BIAS 1", "HVJ2": "BIAS 2"}
CLIP = (W - C.CLIP[2], C.CLIP[1], W - C.CLIP[0], C.CLIP[3])
def pads(k, cap=1.):                     # names of the pin-jig pads; every second one is raised, with a leader
    for n, (x, y) in JB.items():
        t = ALIAS.get(n, n[3:] if n.startswith("LED") else n)
        if n in ("SWDIO", "3V3A", "GND"): k.text(t, x, y - 2.9, cap, align="c"); k.line(x, y - 2.65, x, y - 1.0); continue
        k.text(t, x + (.55 if n == "HV" else .5 if n in ("VREF", "SWCLK") else 0), y + 1.25 + cap if n[:3] in ("HVJ", "LED", "VRE") else y - 1.2, cap, align="c")
def finish(b, k, layer):                 # keep off pads and holes, drop slivers, report what a printer could lose, add to the board
    keep = K.SHAPE_POLY_SET()
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(K.B_Mask if k.back else K.F_Mask) or p.HasHole(): p.TransformShapeToPolygon(keep, K.B_Cu if k.back else K.F_Cu, mm(.15), 5000, K.ERROR_OUTSIDE)
    for x, y in C.HOLES: q = Ink(False); q.disc(x, y, 1.6 + .35); keep.BooleanAdd(q.p)
    q = Ink(False); e = .35; q.rect(e, e, W - e, H - e); k.p.BooleanIntersection(q.p); keep.Simplify(); k.p.BooleanSubtract(keep); k.p.Simplify(); a0 = k.p.Area()
    o = K.SHAPE_POLY_SET(k.p); r = mm(MINW / 2 - .004); o.Deflate(r, K.CORNER_STRATEGY_ROUND_ALL_CORNERS, 2000); o.Inflate(r, K.CORNER_STRATEGY_ROUND_ALL_CORNERS, 2000); lost = K.SHAPE_POLY_SET(k.p); lost.BooleanSubtract(o); lost.Deflate(mm(.02), K.CORNER_STRATEGY_ROUND_ALL_CORNERS, 2000)
    holes = lambda q: sum(q.HoleCount(i) for i in range(q.OutlineCount())); n0 = holes(k.p)
    g = K.SHAPE_POLY_SET(k.p); r = mm(MINGAP / 2); g.Inflate(r, K.CORNER_STRATEGY_ROUND_ALL_CORNERS, 2000); g.Deflate(r, K.CORNER_STRATEGY_ROUND_ALL_CORNERS, 2000); n1 = holes(g); shut = g; shut.BooleanSubtract(k.p); shut.Deflate(mm(.03), K.CORNER_STRATEGY_ROUND_ALL_CORNERS, 2000)
    spots = lambda s: [(round(W - (s.Outline(i).BBox().GetCenter().x / 1e6 - O) if k.back else s.Outline(i).BBox().GetCenter().x / 1e6 - O, 1), round(s.Outline(i).BBox().GetCenter().y / 1e6 - O, 1)) for i in range(s.OutlineCount())]
    print("  back" if k.back else "  front", f"ink {a0 / 1e12:.0f} mm2; thinner than {MINW} mm: {lost.Area() / a0 * 100:.2f} %, larger ones at {[q for i, q in enumerate(spots(lost)) if lost.Outline(i).Area() > 3e9]}; enclosed holes {n0}, still open if every gap under {MINGAP} mm fills in: {n1}; narrow notches: {len(spots(shut))}")
    k.p.Fracture()
    for i in range(k.p.OutlineCount()):
        one = K.SHAPE_POLY_SET(); one.AddOutline(k.p.Outline(i)); s = K.PCB_SHAPE(b, K.SHAPE_T_POLY); s.SetPolyShape(one); s.SetLayer(layer); s.SetWidth(0); s.SetFilled(True); b.Add(s)
# ---------------------------------------------------------------- backs
def back_name(k):                        # one: the product name, very large, and almost nothing else
    logo(k, 6.9, 1.5, 6.2)
    k.plate("DANGER   84 V ON TILE CONNECTOR SHELLS", 72.2, 3.1, 1.0, align="r")
    k.text("Muon3", 3.0, 18.9, 8.9, "med", -.035)
    k.block(["COSMIC-RAY MUON", "STATION"], 3.7, 23.4, 1.1); k.block(["[STN]", "[" + REV + "]"], 3.7, 29.5, 1.1, 1.8, font="mono")
    k.block(["THREE-LAYER MUON", "COINCIDENCE COUNTER", "BUILT TO WATCH SPACE", "WEATHER FROM THE", "GROUND"], 58.2, 13.0, 1.1)
    k.block(["GSU-NPG", "SAWAIZ", DATE], 58.2, 23.2, 1.1)
    for i, t in enumerate(("SN", "TILES")): y = 30.2 + 3.9 * i; k.text(t, 58.2, y + 2.1, 1.1); k.rect(63.2, y, 76.2, y + 3.1)
    k.corners(*CLIP); k.text("CLIP", (CLIP[0] + CLIP[2]) / 2, CLIP[3] + 1.75, 1.0, align="c")
    k.block(["UPDATE: HOLD BOOT,", "POWER 5 V IN, USB-A", "CABLE TO PHONE PORT"], 37.5, 35.4, 1.0)
    k.block(["GITHUB.COM/", "MUONTELESCOPE/MUON3", "CERN-OHL-S-2.0"], 37.5, 29.2, 1.0); pads(k)
def stencil(k, t, x, y, cap, w=.5, bridge=.9):   # outlined numerals with stencil breaks
    q, wd = k.shape(t, x, y, cap, "bold", .02); a = K.SHAPE_POLY_SET(q); a.Deflate(mm(w), K.CORNER_STRATEGY_ALLOW_ACUTE_CORNERS, 2000); q.BooleanSubtract(a); s = Ink(k.back); s.put(q)
    s.rect(x - 1, y - cap * .5 - bridge / 2, x + wd + 1, y - cap * .5 + bridge / 2, True); k.put(s.p); return wd
def back_airframe(k):                    # two: service markings, as on an aircraft skin
    k.hatch(7.0, .8, 72.0, 2.6); t = "DANGER   84 V ON TILE CONNECTOR SHELLS"; w = k.width(t, 1.2, "bold", .03) / 2 + 1.2; k.rect(39.5 - w, .5, 39.5 + w, 2.9, True); k.text(t, 39.5, 2.3, 1.2, "bold", .03, "c")
    logo(k, 4.0, 11.0, 7.6); k.text("Muon3", 13.2, 17.2, 4.6, "med", -.03); k.block(["COSMIC-RAY MUON STATION", "GSU-NPG   SAWAIZ"], 4.4, 21.6, 1.1)
    w = stencil(k, "0.1", 58.0, 19.6, 8.6); k.text("REV", 74.6, 12.1, 1.1, align="l"); k.text("DEV", 74.6, 19.6, 1.1)
    k.dash(57.2, 9.0, 57.2, 21.2, .2, 1.2, .8)
    k.rect(58.4, 25.2, 76.6, 37.0); k.rect(58.7, 25.5, 76.3, 36.7, True); k.rect(58.4, 25.2, 76.6, 27.4); k.text("STATION IDENTITY", 59.1, 26.85, 1.1, "bold", .02, cut=True); k.text(DATE, 59.1, 36.0, 1.0)
    for i, t in enumerate(("SN", "TILES")): y = 28.0 + 3.4 * i; k.text(t, 59.1, y + 1.95, 1.1, "bold"); k.rect(63.9, y, 75.7, y + 2.8)
    x0, y0, x1, y1 = CLIP; [k.dash(*q, .2, .9, .55) for q in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1))]
    k.area([(x0 - .7, 29.4), (x0 - 2.3, 28.5), (x0 - 2.3, 30.3)]); k.area([(x1 + .7, 29.4), (x1 + 2.3, 28.5), (x1 + 2.3, 30.3)]); k.text("DEBUG CLIP", (x0 + x1) / 2, y1 + 1.8, 1.0, "bold", align="c")
    k.plate("UPDATE", 4.9, 27.7, 1.1); k.block(["1  HOLD BOOT", "2  POWER 5 V IN", "3  USB-A CABLE TO", "    PHONE PORT"], 4.4, 30.2, 1.0)
    for x in (22.6, 54.0): k.ring(x, 39.6, 1.25, .18); k.line(x - 2, 39.6, x + 2, 39.6); k.line(x, 37.6, x, 41.6); k.area([(x, 39.6)] + [(x + 1.25 * math.cos(math.radians(a)), 39.6 + 1.25 * math.sin(math.radians(a))) for a in range(0, 91, 9)]); k.area([(x, 39.6)] + [(x + 1.25 * math.cos(math.radians(a)), 39.6 + 1.25 * math.sin(math.radians(a))) for a in range(180, 271, 9)])
    k.block(["GITHUB.COM/", "MUONTELESCOPE/MUON3", "CERN-OHL-S-2.0"], 37.5, 32.0, 1.0); pads(k)
def back_grid(k):                        # three: a range grid. Its lines are the pin-jig grid, so every test pad has an address
    G = [75.5 - 5.08 * i for i in range(15)]; V = [3.5 + 5.08 * j for j in range(9)]
    for x in G: k.line(x, .4, x, H - .4)
    for y in V: k.line(.4, y, W - .4, y)
    def clear(x0, y0, x1, y1): k.rect(x0, y0, x1, y1, True)
    cell = lambda x0, y0, x1, y1: clear(x0 + .08, y0 + .08, x1 - .08, y1 - .08)
    x0, y0, x1, y1 = 9.46, 3.5, 34.86, 8.58; cell(x0, y0, x1, y1); k.rect(x0 + .5, y0 + .5, x1 - .5, y1 - .5); k.text("DANGER 84 V", 14.5, 5.95, 1.35, "bold", .02, cut=True); k.text("TILE CONNECTOR SHELLS", 14.5, 7.55, 1.0, cut=True)
    k.area([(12.4, 4.35), (14.2, 7.6), (10.6, 7.6)], True); k.area([(12.4, 4.95), (13.68, 7.3), (11.12, 7.3)]); k.rect(12.27, 5.65, 12.53, 6.6, True); k.rect(12.25, 6.8, 12.55, 7.08, True)
    cell(4.38, 8.58, 34.86, 23.82); k.text("Muon3", 5.6, 15.9, 4.6, "med", -.035); k.block(["COSMIC-RAY MUON STATION", "GSU-NPG   SAWAIZ", "CERN-OHL-S-2.0"], 5.9, 19.4, 1.1, 1.55); logo(k, 26.1, 9.2, 8.2)
    cell(4.38, 23.82, 19.62, 33.98); k.block(["[" + NEXT[0] + "]", "[" + NEXT[1] + "]"], 5.2, 25.9, 1.1, 1.7, font="mono")
    for i, t in enumerate(("SN", "TILES")): y = 28.6 + 2.65 * i; k.text(t, 5.4, y + 1.7, 1.1); k.rect(10.6, y, 19.1, y + 2.3)
    cell(19.62, 23.82, 39.94, 33.98); cell(34.86, 13.66, 55.18, 33.98); k.corners(*CLIP); k.text("DEBUG CLIP", (CLIP[0] + CLIP[2]) / 2, 25.9, 1.0, align="c")
    k.block(["UPDATE: HOLD BOOT,", "POWER 5 V IN, USB-A", "CABLE TO PHONE PORT"], 37.2, 29.6, 1.0); clear(53.2, 22.6, 58.4, 26.6)
    cell(24.7, 33.98, 55.18, 39.06); k.block(["HV = HVMON X 27.7, LIMIT 91 V", "VREF 1.5 V, TRIM 0-5.7 V", "GITHUB.COM/MUONTELESCOPE/MUON3"], 25.4, 35.5, 1.0, 1.5)
    cell(55.18, 33.98, 75.5, 39.06); k.block(["I2C   GND 3V3 SDA SCL", "TEMP   0  1  2  GND"], 56.3, 35.8, 1.0, 1.6)
    clear(55.18 + .08, 8.58 + .08, 75.5 - .08, 33.98 - .08); hits = []                    # three tiles and one muon
    for i in range(3):
        cy = 13.6 + 7.4 * i; a = [(57.6, cy + 1.5), (67.6, cy + 1.5), (73.2, cy - 1.9), (63.2, cy - 1.9)]
        for p, q in zip(a, a[1:] + a[:1]): k.line(*p, *q, .22)
        for p, q in ((a[0], a[1]), (a[1], a[2])): k.line(p[0], p[1] + .75, q[0], q[1] + .75, .22)
        for p in a[:3]: k.line(*p, p[0], p[1] + .75, .22)
        hits.append((67.9 - 1.75 * i, cy - .2))
    (ax, ay), (bx, by) = hits[0], hits[2]; f = lambda y: ax + (bx - ax) * (y - ay) / (by - ay)
    for y0, y1 in ((9.0, 13.4), (15.9, 20.8), (23.3, 28.2), (30.7, 33.2)): k.line(f(y0), y0, f(y1), y1, .3)
    for i, (x, y) in enumerate(hits): k.rect(x - 1.25, y - 1.05, x + 1.25, y + 1.05, True); k.corners(x - 1.0, y - .8, x + 1.0, y + .8, .5, .18); k.disc(x, y, .3); k.text(str(i), 74.4, y + .5, 1.0, "mono", align="c")
    clear(9.2, 38.1, 9.7, 45.0); clear(19.4, 38.1, 19.9, 45.0); clear(65.1, 39.2, 65.6, 40.9)      # grid lines that would only graze a USB tab
    for n, (x, y) in JB.items():
        if n[:2] in ("HV",): clear(x - 2.6, y - 1.0, x + 2.6, y + 2.64) if n != "HV" else clear(.4, y - 1.0, 3.9, y + 2.4)
        elif y > 40: clear(x - 1.27 - .8 * (n in ("BOOT", "5V")), 39.9, x + 1.27 + .5 * (n in ("BOOT", "5V")), 45.3)
    pads(k); [k.text(chr(65 + i), x + .3, 1.75, 1.0, "mono") for i, x in enumerate(reversed(G)) if 5 < x < 74]; [k.text(str(j + 1), 77.4, y - .35, 1.0, "mono", align="c") for j, y in enumerate(V) if 5 < y < 42]
# ---------------------------------------------------------------- front: what each thing does, not its part number
NAME = {"J1": "5 V IN", "J9": "PHONE", "J5": "TEMP", "J7": "I2C", "J10": "SWD", "U1": "RP2040", "U4": "FLASH", "SW1": "BOOT", "D1": "STATUS", "U7": "BARO", "U8": "TILT", "U9": "RH", "U19": "LIGHT", "U10": "BIAS", "U18": "91 V LIMIT", "U11": "VREF", "U2": "3V3", "U3": "3V3A"}; MORE = {"F1": "FUSE", "U6": "PHONE 5 V"}
def front(b, k, style):
    court, busy = {}, []; bb_ = lambda bb, g=0.: (bb.GetLeft() / 1e6 - O - g, bb.GetTop() / 1e6 - O - g, bb.GetRight() / 1e6 - O + g, bb.GetBottom() / 1e6 - O + g); hit = lambda a, c: a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]
    for f in b.GetFootprints():
        r = f.GetReference()
        if r in C.JIG: continue
        f.BuildCourtyardCaches(); c = f.GetCourtyard(K.F_CrtYd); court[r] = bb_(c.BBox()) if c.OutlineCount() else bb_(f.GetBoundingBox(False))
        busy += [bb_(p.GetBoundingBox(), .17) for p in f.Pads()] + [bb_(g.GetBoundingBox(), .1) for g in f.GraphicalItems() if g.GetLayer() == K.F_Fab and not isinstance(g, K.PCB_TEXT)]
        for g in list(f.GraphicalItems()):                     # part outlines go; pin 1 marks stay
            if g.GetLayer() == K.F_SilkS:
                if not isinstance(g, K.PCB_TEXT) and g.GetShape() == K.SHAPE_T_POLY: busy.append(bb_(g.GetBoundingBox(), .08))
                else: f.Delete(g) if not isinstance(g, K.PCB_TEXT) else g.SetVisible(False) if hasattr(g, "SetVisible") else None
    miss, F_ = [], "bold"
    def spot(q, s, cap, shifts=(0.,), near=(.1, .4, .8, 1.3, 1.9, 2.6), plate=False):
        px, py = (min(.5, .4 * cap), min(.4, .3 * cap)) if plate else (0, 0); w, h = k.width(s.replace("{i}", "0"), cap, F_, .02 if plate else 0) + 2 * px, cap + 2 * py; x0, y0, x1, y1 = q; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        opts = [(g + .25 * abs(d), cx + d, y) for g in near for d in (0, -.7, .7, -1.5, 1.5, -2.5, 2.5, -3.5, 3.5) for y in (y0 - g - h / 2, y1 + g + h / 2)] + [(g + .25 * abs(d) + .05, x, cy + d) for g in near for d in (0, -.6, .6, -1.2, 1.2, -2, 2) for x in (x0 - g - w / 2, x1 + g + w / 2)]
        for _, x, y in sorted(opts):
            R = [(x + d - w / 2, y - h / 2, x + d + w / 2, y + h / 2) for d in shifts]
            if all(a[0] > .6 and a[1] > .6 and a[2] < W - .6 and a[3] < H - .6 and not any(hit(a, o) for o in busy) for a in R):
                for i, (d, a) in enumerate(zip(shifts, R)):
                    t = s.replace("{i}", str(i)); (k.plate(t, x + d, y + cap / 2, cap, F_, px, py, "c") if plate else k.text(t, x + d, y + cap / 2, cap, F_, align="c")); busy.append((a[0] - .15, a[1] - .15, a[2] + .15, a[3] + .15))
                return
        miss.append(s)
    D = [x - C.CX[0] for x in C.CX]; ch0 = lambda t: next(p["ref"] for p in C.PARTS if p["group"] == "ch0" and t(p)); lab = {"name": "Tile {i}", "airframe": "TILE {i}", "grid": "Tile {i}"}[style]
    spot(court["J2"], lab, 1.5, D) if style != "airframe" else spot(court["J2"], lab, 1.0, D, plate=True)
    for r, s in (("U12", "AMP"), ("U13", "COMP"), (ch0(lambda p: p["ref"][0] == "Q"), "TRIM")): spot(court[r], s, .9, D)
    for i in range(3): spot(court[next(p["ref"] for p in C.PARTS if p["val"] == f"HIT {i}")], str(i), 1.)
    big = ("J1", "J9", "J5", "J7", "U1", "U10", "SW1", "J10")
    for r in sorted(NAME, key=lambda r: r not in big): spot(court[r], NAME[r], 1.2 if r in big else .9, plate=style == "airframe" and r in ("J1", "J9", "SW1"))
    if style == "grid":                                        # the back's grid, as ticks along the edges
        [spot(court[q], t, .9) for q, t in MORE.items()]; q = court[next(p["ref"] for p in C.PARTS if p["val"] == "HIT 0")]; spot((q[0], q[1], q[0], q[3]), "HIT", .9)
        T = [(x, y0, x, y0 + 1.3) for x in [3.5 + 5.08 * i for i in range(15)] for y0 in (.4, H - 1.7)] + [(x0, y, x0 + 1.3, y) for y in [3.5 + 5.08 * j for j in range(9)] for x0 in (.4, W - 1.7)]
        for t in T: any(hit((t[0] - .25, t[1] - .25, t[2] + .25, t[3] + .25), o) for o in busy) or k.line(*t, .15)
    if miss: print("  no room for:", miss)
if __name__ == "__main__":
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
    for st in sys.argv[2:] or ("name", "airframe", "grid"):
        print(st); b = K.LoadBoard(PCB)
        for d in [d for d in b.GetDrawings() if d.GetLayer() in (K.F_SilkS, K.B_SilkS)]: b.Delete(d)
        k = Ink(False); front(b, k, st); finish(b, k, K.F_SilkS); k = Ink(True); globals()["back_" + st](k); finish(b, k, K.B_SilkS); K.SaveBoard(f"{out}/{st}.kicad_pcb", b)
