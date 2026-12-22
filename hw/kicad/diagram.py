"""Labelled board map and block diagram, drawn over KiCad's own render of the routed board.   python3 diagram.py   -> ../docs/tri/board_map.png, board_blocks.png
Needs kicad-cli, magick and rsvg-convert."""
import base64, html, os, subprocess, tempfile
import circuit as C
H = os.path.dirname(os.path.abspath(__file__)); DOC = H + "/../docs/tri"; T = tempfile.mkdtemp(); F = 'font-family="Helvetica, Arial, sans-serif"'
COL = dict(sig="#2F80ED", bias="#E5484D", pwr="#E08A00", mcu="#8E4EC6", phone="#1E9E5A", env="#0E9AA7"); INK, MUT = "#16181D", "#5B616E"
NAME = dict(sig="Muon signal", bias="High voltage", pwr="Power", mcu="Controller", phone="Phone", env="Weather and motion")
R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
AREAS = [("sig", R(x - 8.9, .7, x + (6.9 if x < 46 else 5.7), 20.4)) for x in C.CX] + [("sig", R(14.4, 21.3, 26.4, 25.8)), ("env", R(.4, 20.7, 7.7, 28.3)), ("sig", R(.4, 29.2, 7.7, 37.3)), ("pwr", R(8.4, 26.2, 24.1, 45.6)), ("env", R(24.4, 37.0, 40.4, 44.2)), ("env", R(25.4, 29.4, 30.6, 34.6)), ("bias", [(57.0, .7), (78.5, .7), (78.5, 26.6), (65.8, 26.6), (65.8, 23.0), (53.4, 23.0), (53.4, 19.9), (57.0, 19.9), (57.0, 14.6), (53.4, 14.6), (53.4, 8.4), (57.0, 8.4)]),
    ("mcu", [(31.0, 21.2), (50.2, 21.2), (50.2, 27.0), (70.4, 27.0), (70.4, 31.6), (55.3, 31.6), (55.3, 41.7), (44.6, 41.7), (44.6, 36.6), (31.0, 36.6)]), ("phone", [(55.7, 32.2), (71.2, 32.2), (71.2, 28.6), (78.6, 28.6), (78.6, 45.6), (58.2, 45.6), (58.2, 38.6), (55.7, 38.6)])]
# badge position (mm), colour, name, part, use
K = [(12.4, 1.5, "sig", "Tile connectors (3)", "U.FL", "One coax per tile: signal in on the pin, bias out on the shell"), (19.8, 10.2, "sig", "Amplifiers (3)", "GS8051", "Turn each flash of light into a voltage pulse"),
     (12.2, 17.4, "sig", "Comparators (3)", "LMV7219", "Fire when a pulse passes the threshold you set"), (7.9, 6.6, "sig", "Tile bias trims (3)", "MMBT5551", "Lower each tile's bias by 0-5.7 V to match its sensor"), (25.8, 22.0, "sig", "Baseline", "LMV321", "Steady 1.5 V reference the pulses are measured from"), (1.4, 36.4, "sig", "Tile thermometer port", "JST-SH", "One temperature sensor per tile, to correct its gain"),
     (61.0, 7.4, "bias", "Bias supply", "MC34063A", "Boosts 5 V to 53-84 V for the light sensors"), (57.6, 1.5, "bias", "Voltage limit", "LMV321", "Stops the boost above 91 V, without any software"), (60.4, 22.6, "bias", "Fuse", "0.2 A, resets itself", "Limits a shorted converter; the rest keeps running"), (76.2, 5.0, "bias", "Bias test point", "", "Pad on the back, at this spot. Do not touch"),
     (17.0, 43.6, "pwr", "Power input", "USB-C", "5 V 3 A supply for the board and the phone"), (9.4, 31.9, "pwr", "3.3 V logic regulator", "TLV75733", "Feeds the controller, sensors and memory"), (9.4, 27.2, "pwr", "3.3 V analogue regulator", "TLV75733", "Separate quiet supply for the amplifiers"),
     (38.5, 31.2, "mcu", "Controller", "RP2040", "Finds coincidences in hardware, counts, sets thresholds. No radio"), (50.1, 38.6, "mcu", "Program and data memory", "W25Q128, 16 MB", "Holds the firmware and 12 weeks of minutes"), (44.8, 22.2, "mcu", "Clock", "12 MHz crystal", "Times the coincidence window"), (56.4, 28.2, "mcu", "BOOT button", "", "Hold at power-up to load new firmware"), (69.6, 30.6, "mcu", "Status light", "", "One flash: counting. Two: bias off. Fast: fault"),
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
if __name__ == "__main__": board_map(); blocks(); firmware()
