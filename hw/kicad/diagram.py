"""Labelled board map and block diagram, drawn over KiCad's own render of the routed board.   python3 diagram.py   -> ../docs/tri/{board_map,board_blocks,firmware,wiring,channel,network,probes,tile_shapes,layers,asic_blocks,sensor_chip_blocks,tile_section}.png and schematic.pdf
Needs kicad-cli, magick and rsvg-convert."""
import base64, html, os, subprocess, tempfile
import circuit as C
H = os.path.dirname(os.path.abspath(__file__)); DOC = H + "/../docs/tri"; T = tempfile.mkdtemp(); F = 'font-family="Helvetica, Arial, sans-serif"'
COL = dict(sig="#2F80ED", bias="#E5484D", pwr="#E08A00", mcu="#8E4EC6", phone="#1E9E5A", env="#0E9AA7"); INK, MUT, FIB = "#16181D", "#5B616E", "#17A34A"
NAME = dict(sig="Muon signal", bias="High voltage", pwr="Power", mcu="Controller", phone="Phone", env="Weather and motion")
R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
AREAS = [("sig", R(x - 8.9, .7, x + (6.9 if x < 46 else 5.7), 20.4)) for x in C.CX] + [("sig", R(14.4, 21.3, 25.2, 25.8)), ("sig", R(25.6, 20.7, 36.0, 24.8)), ("env", R(.4, 20.7, 7.7, 28.3)), ("sig", R(.4, 29.2, 7.7, 37.3)), ("pwr", R(8.4, 26.2, 24.1, 45.6)), ("env", R(24.4, 37.0, 40.4, 44.2)), ("env", R(25.4, 29.4, 30.6, 34.6)), ("bias", [(57.0, .7), (78.5, .7), (78.5, 26.6), (65.8, 26.6), (65.8, 23.0), (53.4, 23.0), (53.4, 19.9), (57.0, 19.9), (57.0, 14.6), (53.4, 14.6), (53.4, 8.4), (57.0, 8.4)]),
    ("mcu", [(31.0, 25.2), (36.4, 25.2), (36.4, 21.2), (50.2, 21.2), (50.2, 27.0), (70.4, 27.0), (70.4, 31.6), (55.3, 31.6), (55.3, 41.7), (44.6, 41.7), (44.6, 36.6), (31.0, 36.6)]), ("phone", [(55.7, 32.2), (71.2, 32.2), (71.2, 28.6), (78.6, 28.6), (78.6, 45.6), (58.2, 45.6), (58.2, 38.6), (55.7, 38.6)])]
# badge position (mm), colour, name, part, use
K = [(12.4, 1.5, "sig", "Tile connectors (3)", "U.FL", "One coax per tile: signal in on the pin, bias out on the shell"), (19.8, 10.2, "sig", "Amplifiers (3)", "GS8051", "Turn each flash of light into a voltage pulse"),
     (12.2, 17.4, "sig", "Comparators (3)", "LMV7219", "Fire when a pulse passes the threshold you set"), (7.9, 6.6, "sig", "Tile bias trims (3)", "MMBT5551", "Lower each tile's bias by 0-5.7 V to match its sensor"), (25.8, 22.0, "sig", "Baseline", "LMV321", "Steady 1.5 V reference the pulses are measured from"), (1.4, 36.4, "sig", "Tile thermometer port", "JST-SH", "One temperature sensor per tile, to correct its gain"),
     (35.2, 24.0, "sig", "Tile lights (3)", "HIT 0-2", "Each flashes when its tile sees part of a muon candidate"),
     (61.0, 7.4, "bias", "Bias supply", "MC34063A", "Boosts 5 V to 53-84 V for the light sensors"), (57.6, 1.5, "bias", "Voltage limit", "LMV321", "Stops the boost above 91 V, without any software"), (60.4, 22.6, "bias", "Fuse", "0.2 A, resets itself", "Limits a shorted converter; the rest keeps running"), (76.2, 5.0, "bias", "Bias test point", "", "Pad on the back, at this spot. Do not touch"),
     (17.0, 43.6, "pwr", "Power input", "USB-C", "5 V 3 A supply for the board and the phone"), (9.4, 31.9, "pwr", "3.3 V logic regulator", "TLV75733", "Feeds the controller, sensors and memory"), (9.4, 27.2, "pwr", "3.3 V analogue regulator", "TLV75733", "Separate quiet supply for the amplifiers"),
     (38.5, 31.2, "mcu", "Controller", "RP2040", "Finds coincidences in hardware, counts, sets thresholds. No radio"), (50.1, 38.6, "mcu", "Program and data memory", "W25Q128, 16 MB", "Holds the firmware and 12 weeks of minutes"), (44.8, 22.2, "mcu", "Clock", "12 MHz crystal", "Times the coincidence window"), (56.4, 28.2, "mcu", "BOOT button", "", "Hold at power-up to load new firmware"), (46.7, 29.4, "mcu", "Debug port", "TC2030-NL", "A Tag-Connect cable plugs in here; its clip goes on from behind"), (69.6, 30.6, "mcu", "Status light", "", "One flash: counting. Two: bias off. Fast: fault"),
     (64.5, 43.6, "phone", "USB port", "USB-C", "Data to an Android phone or a computer; charges the phone"), (74.6, 39.2, "phone", "Phone power switch", "SY6280", "Turns charging on and off, limits the current"), (56.7, 37.6, "phone", "Surge protection", "USBLC6", "Protects the data lines"),
     (35.6, 38.4, "env", "Air pressure", "HP203B", "Corrects muon rates for weather. A BMP581 on the port replaces it"), (39.6, 42.6, "env", "Tilt and movement", "LIS2DW12TR-MS", "Checks the station is level and undisturbed"),
     (24.6, 42.4, "env", "Humidity", "SHT40", "Humidity and temperature inside the case"), (26.2, 32.4, "env", "Light", "LTR-308", "Shows an open case or a light leak"), (1.4, 21.6, "env", "Sensor port", "I2C", "Extra sensors: better barometer, magnetometer")]
def text(x, y, s, z, c=INK, w=400, a="start"): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{z}" fill="{c}" font-weight="{w}" text-anchor="{a}" {F}>{html.escape(s)}</text>'
def out(name, w, h, body): p = f"{T}/{name}.svg"; open(p, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="#fff"/>{body}</svg>'); subprocess.run(["rsvg-convert", "--unlimited", p, "-o", f"{DOC}/{name}.png"], check=True)
def board_map():
    subprocess.run(["kicad-cli", "pcb", "render", "-o", T + "/b.png", "--side", "top", "-w", "2600", "--height", "1800", "--background", "transparent", "--zoom", "1.4", H + "/station/station.kicad_pcb"], check=True, capture_output=True); subprocess.run(["magick", T + "/b.png", "-trim", "+repage", T + "/c.png"], check=True)
    s, ox, oy = 20.0, 60, 120; X, Y = lambda x: ox + s * x, lambda y: oy + s * y; b = text(ox, 58, "Muon3 station board: what is where", 38, w=700) + text(ox, 94, f"{C.W:g} x {C.H:g} mm, 4 layers, all parts on this side, test pads for a jig on the back. Numbers match the list below.", 22, MUT)
    b += f'<image x="{X(0)}" y="{Y(0)}" width="{s*C.W}" height="{s*C.H}" preserveAspectRatio="none" xlink:href="data:image/png;base64,{base64.b64encode(open(T + "/c.png", "rb").read()).decode()}"/>'
    for c, p in AREAS: b += f'<polygon points="{" ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in p)}" fill="{COL[c]}" fill-opacity=".20" stroke="{COL[c]}" stroke-width="4" stroke-linejoin="round"/>'
    for i, (x, y, c, *_) in enumerate(K): b += f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="20" fill="{COL[c]}" stroke="#fff" stroke-width="3"/>' + text(X(x), Y(y) + 8, str(i + 1), 22, "#fff", 700, "middle")
    cols = [["sig", "pwr"], ["bias", "mcu"], ["phone", "env"]]; top = Y(C.H) + 62; bot = 0
    for ci, g in enumerate(cols):
        x, y = ox + ci * 570, top
        for c in g:
            b += f'<rect x="{x}" y="{y-20}" width="24" height="24" rx="5" fill="{COL[c]}"/>' + text(x + 36, y, NAME[c], 26, w=700); y += 40
            for i, (_, _, k, n, part, use) in enumerate(K):
                if k != c: continue
                b += f'<circle cx="{x+15}" cy="{y-7}" r="15" fill="{COL[c]}"/>' + text(x + 15, y, str(i + 1), 17, "#fff", 700, "middle") + f'<text x="{x+42}" y="{y}" font-size="21" fill="{INK}" {F}><tspan font-weight="700">{html.escape(n)}</tspan>' + (f'<tspan dx="9" fill="{MUT}">{html.escape(part)}</tspan>' if part else "") + "</text>"
                ws, line = use.split(), ""; y += 25
                for q in ws:
                    if len(line) + len(q) > 48: b += text(x + 42, y, line.strip(), 19, MUT); y += 24; line = ""
                    line += " " + q
                b += text(x + 42, y, line.strip(), 19, MUT); y += 36
            y += 22
        bot = max(bot, y)
    out("board_map", 1800, int(bot), b)
def bx(x, y, w, h, c, t, *l): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{COL[c]}" fill-opacity=".11" stroke="{COL[c]}" stroke-width="3"/>' + text(x + w / 2, y + (h - 26 * len(l)) / 2 + 9, t, 24, w=700, a="middle") + "".join(text(x + w / 2, y + (h - 26 * len(l)) / 2 + 36 + 25 * i, q, 19, MUT, a="middle") for i, q in enumerate(l))
def ar(pts, c, w=3, lab=None, at=None, two=False):
    i = COL[c][1:]; m = f'marker-end="url(#a{i}{w})"' + (f' marker-start="url(#a{i}{w})"' if two else ""); return f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{COL[c]}" stroke-width="{w}" {m}/>' + (text(*at, lab, 18, MUT, a="middle") if lab else "")
DEFS = "<defs>" + "".join(f'<marker id="a{c[1:]}{w}" markerUnits="userSpaceOnUse" markerWidth="{z}" markerHeight="{z}" refX="{z*.85}" refY="{z/2}" orient="auto-start-reverse"><path d="M0,0 L{z},{z/2} L0,{z} z" fill="{c}"/></marker>' for c in COL.values() for w, z in ((3, 15), (7, 26))) + "</defs>"
def blocks():
    b = text(50, 58, "How the board works", 38, w=700) + text(50, 94, "Thick arrows: the path of a muon pulse. Thin arrows: power, control and data.", 22, MUT)
    b = DEFS + b
    y = 330; h = 130
    b += bx(50, y, 210, h, "sig", "3 tiles", "scintillator and", "light sensor") + bx(350, y, 220, h, "sig", "3 amplifiers", "GS8051", "4.9 mV/photoelectron") + bx(660, y, 220, h, "sig", "3 comparators", "LMV7219", "pulse over threshold?") + bx(1010, 270, 330, 250, "mcu", "RP2040", "finds 2- and 3-tile hits", "in its PIO hardware,", "counts, logs, controls bias", "no Wi-Fi or Bluetooth")
    b += ar([(260, 395), (346, 395)], "sig", 7, "coax", (303, 378)) + ar([(570, 395), (656, 395)], "sig", 7) + ar([(880, 395), (1006, 395)], "sig", 7, "3 hit lines", (940, 378))
    b += bx(50, 140, 520, 100, "bias", "Bias supply 53-84 V", "MC34063A, 0.2 A fuse, 91 V limit,", "separate 0-5.7 V trim for each tile") + ar([(155, 240), (155, 326)], "bias", 3, "bias", (190, 290)) + ar([(1090, 270), (1090, 190), (574, 190)], "bias", 3, "voltage and trims set, voltage read back", (830, 178))
    b += ar([(1010, 490), (770, 490), (770, 464)], "sig", 3, "3 thresholds (PWM)", (870, 482)) + bx(350, 540, 220, 84, "sig", "1.5 V baseline", "LMV321") + ar([(460, 540), (460, 464)], "sig")
    b += bx(1450, 140, 300, 150, "phone", "Phone (Pixel 4)", "display, mobile network,", "GPS, upload by app", "(app not written yet)") + bx(1450, 350, 300, 84, "mcu", "Flash memory", "16 MB: 12 weeks of minutes") + ar([(1340, 392), (1446, 392)], "mcu", 3, two=True) + ar([(1270, 270), (1270, 215), (1446, 215)], "phone", 3, "USB data", (1350, 203), True)
    b += bx(1010, 610, 330, 130, "env", "On-board sensors", "pressure, humidity, tilt, light;", "port for better ones") + ar([(1175, 610), (1175, 524)], "env", 3, "I2C", (1200, 575)) + bx(660, 610, 220, 84, "sig", "3 thermometers", "one per tile") + ar([(880, 652), (985, 652), (985, 512), (1006, 512)], "sig")
    b += bx(50, 800, 300, 100, "pwr", "Power input", "USB-C, 5 V 3 A supply") + bx(480, 760, 330, 74, "pwr", "Analogue 3.3 V", "amplifiers, comparators") + bx(480, 866, 330, 74, "pwr", "Logic 3.3 V", "controller, sensors, memory") + bx(1010, 800, 330, 100, "phone", "Phone power switch", "SY6280, 1.5 A, current limited")
    b += ar([(350, 850), (415, 850), (415, 797), (476, 797)], "pwr") + ar([(415, 850), (415, 903), (476, 903)], "pwr") + ar([(415, 850), (1006, 850)], "pwr", 3, "5 V", (900, 840)) + ar([(1340, 850), (1775, 850), (1775, 215), (1754, 215)], "phone", 3, "charging, on the same cable as the data", (1560, 838)) + ar([(200, 800), (200, 700), (20, 700), (20, 190), (46, 190)], "pwr", 3, "5 V", (110, 690))
    out("board_blocks", 1800, 980, b)
def firmware():
    b = DEFS + text(50, 58, "What the firmware does", 38, w=700) + text(50, 94, "The top row runs in the RP2040's hardware, so a busy processor loses no counts. The rest is one program loop.", 22, MUT)
    b += bx(50, 150, 230, 130, "sig", "3 hit lines", "from the", "comparators") + bx(360, 150, 260, 130, "mcu", "3 gates (PIO)", "stretch every hit", "to 160 ns") + bx(700, 150, 260, 130, "mcu", "Judge (PIO)", "which tiles fired", "within 120 ns?") + bx(1040, 150, 290, 130, "mcu", "Event list (DMA)", "4096 events in memory,", "one of 7 patterns each") + bx(1410, 150, 340, 130, "mcu", "Counters", "7 patterns and 3 edge counts,", "read every 2 ms")
    for x0, x1 in ((280, 356), (620, 696), (960, 1036), (1330, 1406)): b += ar([(x0, 215), (x1, 215)], "sig" if x0 == 280 else "mcu", 7)
    b += ar([(165, 280), (165, 330), (1580, 330), (1580, 284)], "sig", 3, "every single edge, counted in the PWM hardware", (870, 322))
    b += bx(50, 400, 420, 190, "bias", "Every 0.1 s: bias", "read voltage and tile temperatures,", "move the supply 60 mV per degree,", "trim each tile, switch off on a fault,", "3 retries, 5 minutes apart")
    b += bx(530, 400, 380, 190, "env", "Every second: sensors", "pressure, humidity, tilt, light;", "one live line for the screen")
    b += bx(970, 400, 360, 190, "mcu", "Every minute: record", "128 bytes with a checksum:", "counts, pulse widths, bias,", "weather, dead time, quality flags")
    b += ar([(1580, 284), (1580, 495), (1334, 495)], "mcu", 3, "counts", (1455, 484)) + ar([(470, 495), (526, 495)], "bias") + ar([(910, 495), (966, 495)], "env")
    b += bx(970, 680, 360, 150, "mcu", "Flash log", "122,816 minutes, oldest overwritten;", "a power cut loses at most", "the unfinished minute") + ar([(1150, 590), (1150, 676)], "mcu", 7)
    b += bx(1410, 680, 340, 150, "phone", "USB", "phone: Android accessory mode", "computer: serial port", "text lines (JSON) and CSV rows") + ar([(1330, 755), (1406, 755)], "mcu", 7)
    b += bx(50, 680, 860, 150, "sig", "Calibration, on command", "pulse: test pulses find each amplifier's height and check threefold coincidences", "scan: sweeps the thresholds in the dark and finds the size of one photoelectron", "set: stores tile voltages, thresholds and trims in flash, twice") + ar([(1410, 800), (1370, 800), (1370, 870), (480, 870), (480, 834)], "phone", 3, "commands", (1000, 862))
    out("firmware", 1800, 910, b)
def wiring():
    b = DEFS + text(50, 58, "Station wiring", 38, w=700) + text(50, 94, "Everything that is plugged in when a station is built. The circled numbers are the order to connect them, with the power off.", 22, MUT)
    for i, y in enumerate((150, 300, 450)):
        b += bx(50, y, 330, 110, "sig", "") + text(274, y + 38, f"Tile {('top', 'middle', 'bottom')[i]}", 24, w=700, a="middle") + text(274, y + 65, "scintillator, fiber,", 19, MUT, a="middle") + text(274, y + 90, "sensor, U.FL cable", 19, MUT, a="middle")
        P = tile(1); f = lambda u, v: (62 + v * .58, y + 55 + (u - 60.4) * .58); b += f'<polygon points="{" ".join("%.1f,%.1f" % f(*q) for q in P["hull_xy"])}" fill="#fff" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>' + fiber(P, f, 2.5) + '<circle cx="%.1f" cy="%.1f" r="5.5" fill="%s"/>' % (*f(65.9, 189), COL["sig"])
        b += ar([(380, y + 40), (806, y + 40)], "sig", 7, "U.FL coax: signal on the pin, up to 84 V on the shell" if i == 0 else None, (594, y + 26)) + ar([(380, y + 80), (700, y + 80), (700, 640), (806, 640)] if i < 2 else [(380, y + 80), (700, y + 80)], "env", 3, "thermistor on the tile" if i == 0 else None, (540, y + 104))
    b += f'<rect x="810" y="130" width="420" height="640" rx="18" fill="{COL["mcu"]}" fill-opacity=".08" stroke="{COL["mcu"]}" stroke-width="4"/>' + text(1020, 740, "Station board, in its case", 24, w=700, a="middle")
    for y, t in ((190, "TILE 2"), (340, "TILE 1"), (490, "TILE 0")): b += f'<rect x="822" y="{y-24}" width="130" height="48" rx="8" fill="#fff" stroke="{COL["sig"]}" stroke-width="3"/>' + text(887, y + 8, t, 21, w=700, a="middle")
    b += f'<rect x="822" y="616" width="150" height="48" rx="8" fill="#fff" stroke="{COL["env"]}" stroke-width="3"/>' + text(897, 648, "TILE TEMP", 21, w=700, a="middle")
    for y, t, c in ((210, "PHONE", "phone"), (450, "I2C", "env"), (640, "5V 3A IN", "pwr")): b += f'<rect x="1068" y="{y-24}" width="150" height="48" rx="8" fill="#fff" stroke="{COL[c]}" stroke-width="3"/>' + text(1143, y + 8, t, 21, w=700, a="middle")
    b += bx(1450, 140, 300, 140, "phone", "Android phone", "screen, internet, time", "charged by the station") + ar([(1222, 210), (1446, 210)], "phone", 7, "USB-C, plain USB 2", (1334, 192), True)
    b += bx(1450, 380, 300, 140, "env", "Optional sensors", "better barometer (BMP581),", "magnetometer, outdoor sensor") + ar([(1222, 450), (1446, 450)], "env", 3, "4-wire JST-SH", (1334, 436), True)
    b += bx(1450, 570, 300, 140, "pwr", "USB-C supply", "5 V, 3 A", "connect this last") + ar([(1446, 640), (1222, 640)], "pwr", 7, "USB-C", (1334, 622))
    for x, y, n, c in ((770, 222, 1, "sig"), (420, 380, 2, "env"), (1410, 240, 3, "phone"), (1410, 480, 4, "env"), (1410, 670, 5, "pwr")): b += f'<circle cx="{x}" cy="{y}" r="19" fill="{COL[c]}" stroke="#fff" stroke-width="3"/>' + text(x, y + 8, str(n), 22, "#fff", 700, "middle")
    b += text(50, 826, "The tiles' own cables are about 77 mm long, so each needs a U.FL extension. Insulate the joint: its outside carries the bias voltage. Match TILE numbers and thermistor numbers.", 21, MUT)
    out("wiring", 1800, 860, b)
def channel():
    b = DEFS + text(50, 58, "One of the three identical channels", 38, w=700) + text(50, 94, "Blue: the pulse. Red: high voltage. Numbers are simulated for a typical muon of 36 photoelectrons (p.e.).", 22, MUT); y = 330
    for x, w, t, l in ((50, 190, "Light sensor", ("S12572-015", "320 pF")), (330, 190, "Input", ("U.FL jack", "BAV99 clamp")), (610, 220, "Amplifier", ("GS8051", "39 kΩ and 4.7 pF")), (920, 210, "Pulses only", ("100 nF and 10 kΩ", "blocks steady current")), (1220, 210, "Comparator", ("LMV7219", "7 ns")), (1520, 230, "RP2040", ("PIO and counters",))): b += bx(x, y, w, 130, "mcu" if t == "RP2040" else "sig", t, *l)
    for x0, x1, t in ((240, 326, "1.3 pC"), (520, 606, ""), (830, 916, "−176 mV"), (1130, 1216, ""), (1430, 1516, "0.46 µs")): b += ar([(x0, y + 65), (x1, y + 65)], "sig", 7, t or None, ((x0 + x1) / 2, y + 45))
    b += bx(330, 130, 300, 110, "bias", "Bias filter and trim", "47 kΩ, 100 nF; MMBT5551", "takes 0 to 5.7 V off") + ar([(80, 185), (326, 185)], "bias", 3, "shared bias, 53-84 V", (200, 172)) + ar([(425, 240), (425, 326)], "bias", 3, "on the shell", (482, 290))
    b += bx(610, 560, 220, 100, "sig", "1.5 V baseline", "LMV321, one for all") + ar([(720, 560), (720, 464)], "sig") + ar([(830, 610), (1025, 610), (1025, 464)], "sig")
    b += bx(1200, 560, 250, 100, "mcu", "Threshold", "PWM, filtered", "0 to 27 p.e.") + ar([(1325, 560), (1325, 464)], "mcu") + bx(330, 560, 190, 100, "mcu", "Test pulse", "1 pF injects", "8 p.e.") + ar([(425, 560), (425, 464)], "mcu")
    b += ar([(1635, 460), (1635, 610), (1454, 610)], "mcu", 3, "sets it", (1560, 598))
    b += text(50, 720, "36 p.e. × 36.8 fC = 1.3 pC. The amplifier turns each photoelectron into 4.9 mV, and the pulse stays below the 10 p.e. threshold for about 0.46 µs, which the RP2040 also records.", 21, MUT)
    out("channel", 1800, 760, b)
def network():
    b = DEFS + text(50, 58, "From one muon to open data", 38, w=700) + text(50, 94, "Colored boxes are designed and tested in simulation. Grey boxes are planned and do not exist yet.", 22, MUT)
    G = lambda x, y, w, h, t, *l: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#F3F4F6" stroke="#9AA0AC" stroke-width="3" stroke-dasharray="10 7"/>' + text(x + w / 2, y + (h - 26 * len(l)) / 2 + 9, t, 24, w=700, a="middle") + "".join(text(x + w / 2, y + (h - 26 * len(l)) / 2 + 36 + 25 * i, q, 19, MUT, a="middle") for i, q in enumerate(l))
    b += bx(50, 190, 300, 150, "sig", "Station", "counts muons, reads weather,", "keeps 12 weeks of minutes") + G(500, 190, 300, 150, "Android app", "live display, daily upload,", "network time") + G(950, 190, 320, 150, "Open data server", "raw and corrected rates,", "station and calibration history") + G(1420, 130, 330, 100, "GSU network", "same record format") + G(1420, 300, 330, 100, "Anyone", "free download")
    for p, t, at in (([(350, 265), (496, 265)], "USB", (423, 250)), ([(800, 265), (946, 265)], "internet", (873, 250)), ([(1270, 235), (1345, 235), (1345, 180), (1416, 180)], None, None), ([(1270, 295), (1345, 295), (1345, 350), (1416, 350)], None, None)): b += ar(p, "sig", 7, t, at)
    b += G(950, 440, 320, 110, "Corrections", "air pressure, upper-air", "temperature, tile gain") + ar([(1110, 440), (1110, 344)], "env", 3) + G(500, 440, 300, 110, "Outside data", "weather models,", "neutron monitors") + ar([(800, 495), (946, 495)], "env", 3)
    b += bx(50, 440, 300, 110, "phone", "Or a computer", "reads the station over USB", "with muon3.py (written)") + ar([(200, 340), (200, 436)], "phone", 3)
    out("network", 1800, 600, b)
def tile(t):
    import json; return json.load(open(f"{H}/../../sim/geant4/gdml/mesh/InnerHCalTile{t:02d}_EJ200_mesh.json"))["params"]
def fiber(P, f, w): return f'<polyline points="{" ".join("%.1f,%.1f" % f(*q) for q in P["fiber_path_xy"])}" fill="none" stroke="{FIB}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
def tiles():
    b = text(50, 58, "The 12 tile shapes", 38, w=700) + text(50, 94, "Drawn to scale. All are 191 mm between the parallel edges and 7 mm thick. Green: the 1 mm fiber loop used in the simulations. Blue: where it meets the light sensor.", 22, MUT); s = 1.5; x = 50; y = 150; row = 0
    for t in range(1, 13):
        P = tile(t); h = P["hull_xy"]; X0 = min(q[0] for q in h); Y1 = max(q[1] for q in h); w = (max(q[0] for q in h) - X0) * s
        if x + w > 1760: x = 50; y += 191 * s + 95
        fx = (P["fiber_exit"]["left"][0] + P["fiber_exit"]["right"][0]) / 2; b += f'<polygon points="{" ".join(f"{x+(u-X0)*s:.1f},{y+(Y1-v)*s:.1f}" for u, v in h)}" fill="#E9EEF6" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>{fiber(P, lambda u, v: (x + (u - X0) * s, y + (Y1 - v) * s), 3.5)}<circle cx="{x+(fx-X0)*s:.1f}" cy="{y+4}" r="8" fill="{COL["sig"]}"/>'
        q = P["fiber_path_xy"]; k = [q[i-1][0] * q[i][1] - q[i][0] * q[i-1][1] for i in range(len(q))]; cx, cy = (sum((q[i-1][j] + q[i][j]) * k[i] for i in range(len(q))) / 3 / sum(k) for j in (0, 1)); cx, cy = x + (cx - X0) * s, y + (Y1 - cy) * s; b += text(cx, cy - 7, f"{t:02d}", 34, w=700, a="middle") + text(cx, cy + 18, f"{abs(sum(h[i][0]*h[i-1][1]-h[i-1][0]*h[i][1] for i in range(4)))/200:.0f} cm²", 20, MUT, a="middle") + text(x + (h[0][0] + h[1][0] - 2 * X0) / 2 * s, y + 191 * s + 28, f"{h[1][0]-h[0][0]:.0f} mm", 19, MUT, a="middle") + text(x + (h[2][0] + h[3][0] - 2 * X0) / 2 * s, y - 10, f"{h[2][0]-h[3][0]:.0f} mm", 19, MUT, a="middle"); x += w + 34
    y += 191 * s + 78; b += text(50, y, "The loops follow the published sPHENIX design, not GSU's drawings, so real grooves may differ. On the two test tiles the sensor sits nearer a corner than shown here.", 21, MUT)
    out("tile_shapes", 1800, int(y + 34), b)
def probes():
    """Where to put scope, logic analyzer and meter during bring-up -> ../docs/tri/probes.png, used by ../docs/bringup.md"""
    import json; pads = {(p["ref"], str(p["num"])): (p["x"], p["y"]) for p in json.load(open(H + "/../out/tri/board.json"))["pads"]}; P = {p["ref"]: p for p in C.PARTS}
    tp = {p["val"]: p["at"][:2] for p in C.PARTS if p["ref"].startswith("TP")}; no = {p["val"]: p["ref"] for p in C.PARTS if p["ref"].startswith("TP")}
    jack = lambda k: P[f"J{2 + k}"]["at"][:2]
    top = [("bias", [pads["C33", "1"]], "Boost output (C33)", "53-84 V, sawtooth of 40-60 mV"), ("bias", [pads["L1", "2"]], "Boost switch (L1)", "0-85 V square wave. x10 probe only"), ("bias", [jack(k) for k in range(3)], "Tile connector shells", "53-84 V when the bias is on"),
           ("sig", [tp[f"TIA{k}"] for k in range(3)], "Amplifier outputs: TP11, TP13, TP15", "1.5 V at rest, pulses go down"), ("sig", [pads[r, "2"] for r in ("R48", "R57", "R66")], "Hit lines 0, 1, 2 (R48, R57, R66, lower end)", "3.3 V while a pulse is over threshold"),
           ("sig", [pads["R40", "1"]], "Test pulse (R40, right end)" if pads["R40", "1"][0] > pads["R40", "2"][0] else "Test pulse (R40, left end)", "3.3 V, 20 us long, 100 in a row"),
           ("mcu", [P["J10"]["at"][:2]], "Tag-Connect debug port", "cable from this side, clip from the back"), ("mcu", [P["SW1"]["at"][:2]], "BOOT button", "hold at power-up to load firmware"), ("mcu", [P["D1"]["at"][:2]], "Status light", "2 flashes: bias off. 1 flash: counting"),
           ("env", [P["J7"]["at"][:2]], "I2C port", "GND, 3.3 V, SDA, SCL: sniff the sensors here"), ("pwr", [P["J1"]["at"][:2]], "5V IN", "supply"), ("phone", [P["J9"]["at"][:2]], "PHONE", "computer or phone")]
    bot = [("pwr", [tp["5V"]], no["5V"] + "  5V", "supply input"), ("pwr", [tp["GND"]], no["GND"] + "  GND", "ground for every probe"), ("pwr", [tp["3V3"]], no["3V3"] + "  3V3", "3.23-3.37 V"), ("pwr", [tp["3V3A"]], no["3V3A"] + "  3V3A", "3.23-3.37 V"), ("sig", [tp["VREF"]], no["VREF"] + "  VREF", "1.5 V baseline"),
           ("mcu", [tp["SWCLK"]], no["SWCLK"] + "  SWCLK", "Debug Probe SC"), ("mcu", [tp["SWDIO"]], no["SWDIO"] + "  SWDIO", "Debug Probe SD"), ("mcu", [tp["RUN"]], no["RUN"] + "  RUN", "to GND: reset"), ("mcu", [tp["BOOT"]], no["BOOT"] + "  BOOT", "same as the button"), ("mcu", [tp[f"LED{k}"] for k in range(3)], "TP17-TP19  tile lights", "low while a light is on"),
           ("bias", [tp["HV"]], no["HV"] + "  HV", "shared bias, up to 84 V"), ("bias", [tp[f"HVJ{k}"] for k in range(3)], "TP12, TP14, TP16  BIAS 0, 1, 2", "each tile's own bias, up to 84 V")]
    s, ox, W = 17.0, 50, 2060; b = text(ox, 56, "Where to probe during bring-up", 38, w=700) + text(ox, 92, "Red numbers carry high voltage once the bias is on. With the bias off they sit near 4.5 V.", 22, MUT); y0 = 150
    for side, L, name, first in (("top", top, "Front", 1), ("bottom", bot, "Back, as you see it when the board is turned over", 1 + len(top))):
        subprocess.run(["kicad-cli", "pcb", "render", "-o", f"{T}/{side}.png", "--side", side, "-w", "2600", "--height", "1800", "--background", "transparent", "--zoom", "1.4", H + "/station/station.kicad_pcb"], check=True, capture_output=True); subprocess.run(["magick", f"{T}/{side}.png", "-trim", "+repage", f"{T}/{side}c.png"], check=True)
        X, Y = (lambda x: ox + s * x) if side == "top" else (lambda x: ox + s * (C.W - x)), lambda y: y0 + s * y
        b += text(ox, y0 - 16, name, 26, w=700) + f'<image x="{ox}" y="{y0}" width="{s*C.W}" height="{s*C.H}" preserveAspectRatio="none" opacity=".8" xlink:href="data:image/png;base64,{base64.b64encode(open(f"{T}/{side}c.png", "rb").read()).decode()}"/>'
        for i, (c, pts, n, use) in enumerate(L):
            for x, y in pts: b += f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="17" fill="{COL[c]}" stroke="#fff" stroke-width="3"/>' + text(X(x), Y(y) + 7, str(first + i), 19, "#fff", 700, "middle")
            x, y = ox + s * C.W + 40, y0 + 18 + i * 65; b += f'<circle cx="{x+16}" cy="{y}" r="17" fill="{COL[c]}"/>' + text(x + 16, y + 7, str(first + i), 19, "#fff", 700, "middle") + text(x + 46, y + 1, n, 22, w=700) + text(x + 46, y + 27, use, 20, MUT)
        y0 += s * C.H + 80
    out("probes", W, y0 - 40, b)
def asic():
    b = DEFS + text(50, 58, "Proposed 8-channel front-end chip", 38, w=700) + text(50, 94, "Everything fast happens inside. High voltage, radio and processor stay outside.", 22, MUT)
    b += f'<rect x="300" y="125" width="1150" height="800" rx="22" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="10 8"/>' + text(325, 165, "CHIP: 3.9 x 5.1 mm, 180 nm", 24, w=700)
    b += f'<rect x="325" y="190" width="1100" height="395" rx="16" fill="{COL["sig"]}" fill-opacity=".05"/>' + text(345, 225, "8 identical channels", 22, COL["sig"], 700)
    b += bx(40, 270, 200, 110, "sig", "Light sensors", "up to 8 tiles", "clamp diodes outside") + bx(350, 270, 230, 110, "sig", "Input amplifier", "37 ohm, to 800 p.e.", "adjustable gain")
    b += bx(660, 270, 250, 110, "sig", "Ring sampler", "2 banks of 256 cells", "50 MS/s to 1 GS/s") + bx(1000, 270, 200, 110, "sig", "Converter", "12 bits, 1 MS/s", "one per channel")
    b += bx(350, 440, 230, 110, "bias", "Fine bias trim", "1.4 V range, and a", "dark-current meter") + bx(660, 440, 250, 110, "sig", "3 thresholds", "baseline correction", "start and end of pulse") + bx(1000, 440, 200, 110, "sig", "Peak hold", "height without", "reading the waveform")
    b += ar([(240, 325), (346, 325)], "sig", 6) + ar([(580, 325), (656, 325)], "sig", 6) + ar([(910, 325), (996, 325)], "sig", 5) + ar([(465, 440), (465, 384)], "bias") + ar([(620, 325), (620, 495), (656, 495)], "sig") + ar([(910, 495), (996, 495)], "sig") + ar([(1100, 440), (1100, 384)], "sig")
    b += bx(350, 640, 230, 110, "env", "Shared", "clock and references", "temperature, test pulse") + bx(660, 640, 250, 110, "mcu", "Coincidence logic", "choose tiles and window", "counts hits and live time") + bx(1000, 640, 400, 110, "mcu", "Event memory", "time, tiles, height, width, charge", "waveform when wanted")
    b += ar([(785, 550), (785, 636)], "mcu") + ar([(910, 695), (996, 695)], "mcu") + ar([(1200, 325), (1310, 325), (1310, 636)], "sig", 5)
    b += bx(1000, 800, 400, 95, "mcu", "SPI and two interrupt lines", "works with any small controller") + ar([(1200, 750), (1200, 796)], "mcu") + bx(1530, 790, 240, 115, "phone", "Controller", "nRF9151, RP2350", "or RP2040") + ar([(1400, 848), (1526, 848)], "mcu", 5, None, None, True)
    b += bx(1530, 620, 240, 100, "bias", "Bias supply", "53-84 V, outside") + bx(350, 800, 230, 95, "env", "Outside signals in", "GPS pulse, radio pause") + ar([(580, 848), (785, 848), (785, 754)], "env") + ar([(1650, 790), (1650, 724)], "bias")
    out("asic_blocks", 1800, 960, b)
def sensor_chip():
    b = DEFS + text(50, 58, "A chip with the light sensor inside", 38, w=700) + text(50, 94, "One chip sits on each tile. Every cell answers yes or no, so photons are counted, not measured.", 22, MUT)
    b += bx(40, 270, 210, 120, "sig", "Tile fiber", "both ends, 1 mm each", "pressed on the chip") + f'<rect x="330" y="130" width="1000" height="560" rx="22" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="10 8"/>' + text(355, 170, "CHIP: about 3.1 x 1.5 mm, 180 nm with light-sensor cells", 24, w=700)
    b += bx(365, 230, 260, 200, "sig", "Light cells", "2.4 x 1.2 mm", "about 3,000 cells", "noisy ones switched off") + bx(720, 270, 240, 120, "mcu", "Photon counter", "photons in 50 ns", "hit at 8 or more") + bx(1050, 270, 245, 120, "mcu", "Hit record", "time, photon count", "hits and dark counts")
    b += bx(365, 520, 260, 110, "bias", "Cell voltage", "follows temperature", "low voltage, not 84 V") + bx(720, 520, 240, 110, "env", "Self-check", "thermometer", "test hits") + bx(1050, 520, 245, 110, "mcu", "Digital link", "one cable, 3.3 V", "power, data, hit line")
    b += ar([(250, 330), (361, 330)], "sig", 6) + ar([(625, 330), (716, 330)], "sig") + ar([(960, 330), (1046, 330)], "mcu") + ar([(1172, 390), (1172, 516)], "mcu") + ar([(495, 520), (495, 434)], "bias") + ar([(840, 520), (840, 394)], "env")
    b += bx(1430, 510, 300, 130, "phone", "Station controller", "RP2040 or nRF9151", "finds coincidences") + ar([(1295, 575), (1426, 575)], "mcu", 5, None, None, True)
    out("sensor_chip_blocks", 1800, 730, b)
def tile_section():
    r = lambda x, y, w, h, c, o=1, st="none": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" fill-opacity="{o}" stroke="{st}" stroke-width="2"/>'
    b = DEFS + text(50, 58, "A tile without fiber: yours, and what I would change", 38, w=700) + text(50, 94, "Cut through the middle. Thickness is drawn larger than life.", 22, MUT); Y = 250
    for x0, t, new in ((60, "The tile you tested", 0), (940, "Suggested tile", 1)):
        b += text(x0, 160, t, 28, w=700); W = 800; b += r(x0, Y, W, 210, COL["sig"], .16, COL["sig"])
        for sx in ((x0 + 400,) if not new else (x0 + 200, x0 + 600)):
            q = 0 if new else 26; b += r(sx - 62 - q, Y - 1, 124 + 2 * q, 58, "#FBE3A6" if new else "#FFFFFF", 1, "#C99A1E" if new else COL["sig"]) + r(sx - 36 - q, Y, 72 + 2 * q, 40, "#3B4252") + r(sx - 26 - q, Y + 40, 52 + 2 * q, 7, COL["mcu"])
        b += r(x0 + (304 if not new else -8), Y - (20 if not new else 32), 192 if not new else W + 16, 20, COL["phone"], .85)
        m = (f'M {x0+300} {Y-6} H {x0-8} V {Y+218} H {x0+W+8} V {Y-6} H {x0+500}' if not new else f'M {x0+134} {Y-6} H {x0-8} V {Y+218} H {x0+W+8} V {Y-6} H {x0+666} M {x0+266} {Y-6} H {x0+534}'); b += f'<path d="{m}" fill="none" stroke="#7A828E" stroke-width="7"/>'
    L = lambda x, y, x1, y1, t, *l: text(x, y, t, 23, w=700) + "".join(text(x, y + 28 + 25 * i, q, 20, MUT) for i, q in enumerate(l)) + f'<line x1="{x1}" y1="{y1}" x2="{x+10}" y2="{y-26}" stroke="{INK}" stroke-width="2"/>'
    b += L(60, 540, 130, 468, "Mirror film", "keeps light in; white wrap", "gives about a third as much") + L(330, 540, 450, 306, "Air in the divot", "light bounces back at", "the plastic surface") + L(610, 540, 494, 293, "One sensor", "6 mm, soldered to", "the flush board")
    b += L(940, 540, 1105, 306, "Clear silicone fill", "replaces the air: several", "times more light") + L(1240, 540, 1512, 293, "Two 3 mm sensors", "both must fire, so noise", "from one is ignored") + L(1540, 540, 1690, 236, "Board covers the tile", "over the mirror film, as", "the lid and the mount")
    out("tile_section", 1800, 630, b)
def layers():
    b = text(50, 58, "The four copper layers", 38, w=700) + text(50, 94, "Seen from the front. The second layer is one unbroken ground plane, so every signal has its return path right below it.", 22, MUT); s = 860
    for i, (l, t, c) in enumerate((("F", "1  Front: parts and signals", "#C83434"), ("In1", "2  Ground", "#4D7F4D"), ("In2", "3  Power areas", "#B07A00"), ("B", "4  Back: signals and test pads", "#2F6FC4"))):
        f = f"{T}/{l}.svg"; subprocess.run(["kicad-cli", "pcb", "export", "svg", "--mode-single", "--black-and-white", "--layers", f"{l}.Cu,Edge.Cuts", "--page-size-mode", "2", "--exclude-drawing-sheet", "-o", f, H + "/station/station.kicad_pcb"], check=True, capture_output=True); subprocess.run(["rsvg-convert", "-w", "1720", f, "-o", f"{T}/{l}.png"], check=True); subprocess.run(["magick", f"{T}/{l}.png", "-background", "white", "-flatten", "-fill", c, "-opaque", "black", "-fuzz", "60%", "-fill", c, "-opaque", "black", f"{T}/{l}c.png"], check=True)
        x, y = 30 + (i % 2) * 890, 170 + (i // 2) * 570; b += text(x + 6, y - 14, t, 25, c, 700) + f'<image x="{x}" y="{y}" width="{s}" height="{s*46/79:.0f}" xlink:href="data:image/png;base64,{base64.b64encode(open(f"{T}/{l}c.png", "rb").read()).decode()}"/>'
    out("layers", 1800, 1270, b)
def schematic(): subprocess.run(["kicad-cli", "sch", "export", "pdf", "-o", DOC + "/schematic.pdf", H + "/station/station.kicad_sch"], check=True, capture_output=True)
if __name__ == "__main__": board_map(); blocks(); firmware(); wiring(); channel(); network(); tiles(); probes(); layers(); asic(); sensor_chip(); tile_section(); schematic()
