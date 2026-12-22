"""Muon3 station, KiCad edition: parts, nets and hand placement (mm, y down, board 84 x 54). make_sch.py and make_pcb.py turn this into the
KiCad project in station/. Radio-free: RP2040 counts coincidences in PIO, the phone port is USB host (Android Open Accessory) and charger."""
W, H = 84.0, 54.0
CX = [16.5, 34.5, 52.5]                       # tile connectors
HOLES = [(3.5, 3.5), (W - 3.5, 3.5), (3.5, H - 3.5), (W - 3.5, H - 3.5)]
R4, R8 = "Resistor_SMD:R_0402_1005Metric", "Resistor_SMD:R_0805_2012Metric"
C4, C6, C8, C12 = "Capacitor_SMD:C_0402_1005Metric", "Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric", "Capacitor_SMD:C_1206_3216Metric"
S23, S235 = "Package_TO_SOT_SMD:SOT-23", "Package_TO_SOT_SMD:SOT-23-5"
RES = {("5.1k", R4): "C2906948", ("10k", R4): "C25744", ("1k", R4): "C11702", ("100", R4): "C25076", ("33", R4): "C25105", ("27", R4): "C384351", ("4.7k", R4): "C25900",
       ("36k", R4): "C453660", ("18k", R4): "C25762", ("3.9k", R4): "C51721", ("100k", R4): "C25741", ("12k", R4): "C25752", ("3.3k", R4): "C25890", ("6.8k", R4): "C25917",
       ("39k", R4): "C25783", ("75k", R4): "C25798", ("2.2", R8): "C17521", ("510k", R8): "C17733", ("1M", R8): "C17514", ("10k", R8): "C17414", ("47k", R8): "C17713"}
CAP = {("100n", C4): "C1525", ("1u", C4): "C52923", ("33p", C4): "C1562", ("1n", C4): "C1523", ("4.7p", C4): "C1569", ("1p", C4): "C1550", ("10u", C6): "C19702",
       ("10u", C8): "C15850", ("4.7u", C8): "C1779", ("100n 100V", C8): "C28233", ("1u 100V", C12): "C396779"}
PARTS, _n = [], {}
def add(ref, sym, fp, val, lcsc, conn, at, group):
    if not ref[-1].isdigit(): _n[ref] = _n.get(ref, 0) + 1; ref += str(_n[ref])
    assert ref not in [p["ref"] for p in PARTS], ref
    PARTS.append(dict(ref=ref, sym=sym, fp=fp, val=val, lcsc=lcsc, conn={str(k): v for k, v in conn.items()}, at=at, group=group)); return ref
def r(v, a, b, at, g, fp=R4): return add("R", "Device:R", fp, v, RES[v, fp], {1: a, 2: b}, at, g)
def c(v, a, b, at, g, fp=C4): return add("C", "Device:C", fp, v, CAP[v, fp], {1: a, 2: b}, at, g)
def tp(net, at, g): return add("TP", "Connector:TestPoint", "TestPoint:TestPoint_Pad_D1.0mm", net, "", {1: net}, at, g)
USBC = lambda ref, val, vbus, cc1, cc2, dp, dm, at, g: add(ref, "Connector:USB_C_Receptacle_USB2.0_16P", "station:USB_C_16P_ShouHan", val, "C2765186",
    {**dict.fromkeys("A4 A9 B4 B9".split(), vbus), **dict.fromkeys("A1 A12 B1 B12 SH".split(), "GND"), "A5": cc1, "B5": cc2, "A6": dp, "B6": dp, "A7": dm, "B7": dm, "A8": None, "B8": None}, at, g)

# ---- power: 5 V 3 A USB-C supply in; two equal regulators, so the noisy logic rail and the quiet analogue rail stay apart
g = "power"
USBC("J1", "5V IN", "5V", "CC1", "CC2", None, None, (17, H - 4.7, 0), g)
r("5.1k", "CC1", "GND", (14.4, 43.0, 90), g); r("5.1k", "CC2", "GND", (19.6, 43.0, 90), g)
c("10u", "5V", "GND", (10.0, 45.0, 90), g, C8)
for ref, out, y in (("U2", "3V3", 37.6), ("U3", "3V3A", 30.4)):
    add(ref, "Regulator_Linear:TLV75733PDBV", S235, "TLV75733", "C485517", {1: "5V", 2: "GND", 3: "5V", 4: None, 5: out}, (14.5, y, 0), g)
    c("1u", "5V", "GND", (11.4, y + .4, 90), g); c("10u", out, "GND", (18.0, y, 270), g, C6)
c("10u", "3V3", "GND", (20.0, 37.6, 270), g, C6)
tp("5V", (22.6, 40.6, 0), g); tp("3V3", (22.6, 38.0, 0), g); tp("3V3A", (20.6, 30.0, 0), g); tp("GND", (22.6, 35.4, 0), g)

# ---- controller
g = "mcu"; MX, MY = 60.0, 33.4
GP = {n: p for n, p in zip(range(30), [2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 27, 28, 29, 30, 31, 32, 34, 35, 36, 37, 38, 39, 40, 41])}
GPIO = {0: "SD_CS", 1: "PHONE_EN", 2: "PCC1", 3: "PB1", 4: "PCC2", 5: "PB2", 6: "LED", 7: None, 8: None, 9: None, 10: None, 11: None,       # 9-11: PIO gates, nothing connected
        12: "HV_PWM", 13: "HV_EN", 14: "INJ", 15: "VPWM2", 16: "VPWM0", 17: "VPWM1", 18: "SDA", 19: "SCL", 20: "SD_MISO", 21: "HIT1", 22: "SD_SCK", 23: "HIT0",
        24: "SD_MOSI", 25: "HIT2", 26: "HV_MON", 27: "NTC0", 28: "NTC1", 29: "NTC2"}                                                     # HITs: PWM slices 2, 3, 4 B count edges in hardware
add("U1", "MCU_RaspberryPi:RP2040", "Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm", "RP2040", "C2040",
    {**{GP[k]: v for k, v in GPIO.items()}, **dict.fromkeys((1, 10, 22, 33, 42, 49, 48, 44), "3V3"), 43: "3V3A", 45: "1V1", 23: "1V1", 50: "1V1", 19: "GND", 57: "GND",
     20: "XIN", 21: "XOUT", 24: "SWCLK", 25: "SWDIO", 26: "RUN", 46: "UDM", 47: "UDP", 51: "QD3", 52: "QCK", 53: "QD0", 54: "QD2", 55: "QD1", 56: "QSS"}, (MX, MY, 180), g)
for x, y, a in ((65.2, 36.2, 0), (65.2, 31.6, 0), (59.0, 28.0, 90), (54.9, 32.2, 180), (54.9, 36.9, 180), (59.4, 38.6, 270)): c("100n", "3V3", "GND", (x, y, a), g)   # pins 1, 10, 22, 33, 42, 48/49
c("100n", "3V3A", "GND", (55.9, 38.9, 270), g); c("1u", "3V3", "GND", (57.1, 38.9, 270), g); c("1u", "1V1", "GND", (58.2, 39.1, 270), g); c("100n", "1V1", "GND", (60.5, 38.6, 270), g); c("100n", "1V1", "GND", (57.9, 28.0, 90), g)
r("10k", "3V3", "RUN", (56.0, 27.6, 90), g); r("4.7k", "3V3", "SDA", (50.4, 30.6, 0), g); r("4.7k", "3V3", "SCL", (50.4, 29.4, 0), g)
tp("RUN", (56.4, 24.8, 0), g); tp("SWDIO", (54.0, 24.8, 0), g); tp("SWCLK", (51.6, 24.8, 0), g)
r("1k", "LED", "LED_A", (69.4, 28.6, 0), g); add("D", "Device:LED", "LED_SMD:LED_0603_1608Metric", "STATUS", "C2286", {1: "GND", 2: "LED_A"}, (72.6, 28.6, 180), g)
add("Y1", "Device:Crystal_GND24", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", "12MHz", "C9002", {1: "XIN", 2: "GND", 3: "XO", 4: "GND"}, (62.8, 25.2, 180), g)
r("1k", "XOUT", "XO", (60.2, 27.6, 90), g); c("33p", "XIN", "GND", (65.8, 25.8, 90), g); c("33p", "XO", "GND", (59.8, 24.8, 270), g)
add("U4", "Memory_Flash:W25Q16JVSS", "Package_SO:SOIC-8_5.3x5.3mm_P1.27mm", "W25Q16JV", "C131025", {1: "QSS", 2: "QD1", 3: "QD2", 4: "GND", 5: "QD0", 6: "QCK", 7: "QD3", 8: "3V3"}, (71.6, 40.8, 180), g)
c("100n", "3V3", "GND", (65.6, 43.6, 90), g); r("1k", "QSS", "BOOT", (77.0, 38.6, 270), g)
add("SW1", "Switch:SW_Push", "station:SW_TS-1088", "BOOT", "C720477", {1: "BOOT", 2: "GND"}, (79.4, 35.0, 90), g)

# ---- phone port: USB host + switched, current-limited 5 V. 36k offers default current and reads as a clean low; PBx high adds 18k = 12k: 1.5 A
g = "phone"
USBC("J9", "PHONE", "PHONE_5V", "PCC1", "PCC2", "PDP", "PDM", (60, H - 4.7, 0), g)
add("U5", "Power_Protection:USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", "USBLC6", "C2687116", {1: "PDM", 6: "PDM", 3: "PDP", 4: "PDP", 5: "PHONE_5V", 2: "GND"}, (53.0, 43.6, 90), g)
r("27", "UDM", "PDM", (58.6, 41.8, 270), g); r("27", "UDP", "PDP", (59.8, 41.8, 270), g)
add("U6", "station:SY6280AAC", S235, "SY6280AAC", "C55136", {1: "PHONE_5V", 2: "GND", 3: "PHONE_ISET", 4: "PHONE_EN", 5: "5V"}, (69.6, 47.8, 0), g)
r("3.9k", "PHONE_ISET", "GND", (69.6, 50.6, 0), g); r("100k", "PHONE_EN", "GND", (72.9, 49.6, 0), g); c("10u", "5V", "GND", (73.6, 46.6, 0), g, C8); c("4.7u", "PHONE_5V", "GND", (66.5, 50.8, 270), g, C8)
r("36k", "3V3", "PCC1", (62.6, 41.8, 270), g); r("18k", "PB1", "PCC1", (61.4, 41.8, 270), g); r("36k", "3V3", "PCC2", (63.8, 41.8, 270), g); r("18k", "PB2", "PCC2", (65.6, 41.0, 270), g)

# ---- microSD
g = "sd"
add("J6", "Connector:Micro_SD_Card", "station:microSD_ShouHan_TF_PUSH", "microSD", "C393941", {1: None, 2: "SD_CS", 3: "SD_MOSI", 4: "3V3", 5: "SD_SCK", 6: "GND", 7: "SD_MISO", 8: None, "SH": "GND"}, (38, H - 8.2, 0), g)
r("10k", "3V3", "SD_CS", (47.8, 38.6, 270), g); r("10k", "3V3", "SD_MISO", (49.0, 38.6, 270), g); c("10u", "3V3", "GND", (36.0, 36.6, 180), g, C6)

# ---- environment sensors and the port for more
g = "sensors"
add("U7", "station:BMP581", "station:BMP581", "BMP581", "C5362283", {1: "3V3", 2: "SCL", 3: "GND", 4: "SDA", 5: "GND", 6: "3V3", 7: None, 8: "GND", 9: "GND", 10: "3V3"}, (41.5, 31.6, 0), g); c("100n", "3V3", "GND", (41.5, 29.6, 0), g)
add("U8", "station:LIS2DW12", "Package_LGA:LGA-12_2x2mm_P0.5mm", "LIS2DW12", "C189624", {1: "SCL", 2: "3V3", 3: "GND", 4: "SDA", 5: None, 6: "GND", 7: "GND", 8: "GND", 9: "3V3", 10: "3V3", 11: None, 12: None}, (45.8, 31.6, 0), g); c("100n", "3V3", "GND", (45.8, 29.4, 0), g)
add("U9", "station:AHT20", "station:AHT20", "AHT20", "C2757850", {1: None, 2: "3V3", 3: "SCL", 4: "SDA", 5: "GND", 6: None}, (26.4, 48.6, 0), g); c("100n", "3V3", "GND", (26.4, 45.6, 0), g)
JST = lambda ref, val, n, y: add(ref, "Connector_Generic_MountingPin:Conn_01x04_MountingPin", "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal", val, "C160404", {1: n[0], 2: n[1], 3: n[2], 4: n[3], "MP": "GND"}, (3.5, y, 270), g)
JST("J7", "I2C", ("GND", "3V3", "SDA", "SCL"), 31.0)
g = "ntc"; JST("J5", "TILE TEMP", ("NTC0", "NTC1", "NTC2", "GND"), 40.0)
for i in range(3): r("10k", "3V3A", f"NTC{i}", (9.0, 24.6 + 1.2 * i, 0), g); c("100n", f"NTC{i}", "GND", (11.4, 24.6 + 1.2 * i, 0), g)

# ---- bias boost, 53 to 84 V: HV = 1.25 + 1.02M (1.25/18k + (1.25 - Vtrim)/110k)
g = "bias"
add("U10", "station:MC34063A", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "MC34063A", "C100023", {1: "5V", 2: "HV_GATE", 3: "HV_CT", 4: "GND", 5: "HV_FB", 6: "5V", 7: "HV_IPK", 8: "5V"}, (69.6, 15.4, 0), g)
c("10u", "5V", "GND", (64.0, 18.6, 0), g, C8); c("100n", "5V", "GND", (74.4, 16.0, 0), g); c("1n", "HV_CT", "GND", (64.8, 16.4, 180), g)
r("2.2", "5V", "HV_IPK", (74.45, 12.6, 90), g, R8); add("L1", "Device:L", "Inductor_SMD:L_APV_ANR4030", "150u", "C135260", {1: "HV_IPK", 2: "HV_SW"}, (69.8, 9.9, 180), g)
add("Q", "Transistor_FET:BSS123", S23, "BSS123", "C78755", {1: "HV_GATE", 2: "GND", 3: "HV_SW"}, (64.6, 11.4, 0), g); r("1k", "HV_GATE", "GND", (64.4, 14.2, 180), g)
add("D", "Diode:LL4148", "Diode_SMD:D_MiniMELF", "LL4148", "C3015531", {1: "HV_RAW", 2: "HV_SW"}, (69.4, 5.9, 180), g)
c("1u 100V", "HV_RAW", "GND", (71.0, 3.2, 180), g, C12); c("100n 100V", "HV_RAW", "GND", (74.6, 6.6, 90), g, C8)
r("10k", "HV_RAW", "HV", (78.0, 9.0, 0), g, R8); c("1u 100V", "HV", "GND", (79.6, 11.6, 180), g, C12)
r("510k", "HV_RAW", "HV_FB_MID", (76.6, 14.9, 270), g, R8); r("510k", "HV_FB_MID", "HV_FB", (76.6, 18.6, 270), g, R8); r("18k", "HV_FB", "GND", (74.2, 19.8, 180), g)
r("1M", "HV", "HV_MON_MID", (80.4, 15.2, 270), g, R8); r("1M", "HV_MON_MID", "HV_MON", (80.4, 18.9, 270), g, R8); r("75k", "HV_MON", "GND", (80.4, 21.4, 0), g); c("100n", "HV_MON", "GND", (80.4, 22.6, 0), g)
r("100k", "HV_TRIM", "HV_FB", (74.2, 21.0, 0), g); c("1u", "HV_TRIM", "GND", (71.8, 21.0, 180), g); r("10k", "HV_PWM", "HV_TRIM", (71.8, 22.2, 0), g); r("10k", "3V3", "HV_PWM", (69.4, 22.2, 0), g)
add("D", "Diode:LL4148", "Diode_SMD:D_MiniMELF", "LL4148", "C3015531", {1: "HV_FB", 2: "HV_OFF"}, (70.6, 19.3, 0), g)
r("10k", "3V3", "HV_OFF", (66.8, 22.2, 0), g); add("Q", "Transistor_FET:2N7002", S23, "2N7002", "C8545", {1: "HV_EN", 2: "GND", 3: "HV_OFF"}, (73.6, 24.8, 180), g); r("100k", "HV_EN", "GND", (77.0, 24.8, 270), g)
tp("HV", (82.4, 8.0, 0), g)

# ---- 1.5 V baseline, buffered once for all channels
g = "vref"
r("12k", "3V3A", "VREF_D", (24.2, 25.4, 270), g); r("10k", "VREF_D", "GND", (25.4, 25.4, 90), g); c("1u", "VREF_D", "GND", (26.6, 25.4, 270), g)
add("U11", "station:LMV321", S235, "LMV321", "C7972", {1: "VREF_D", 2: "GND", 3: "VREF", 4: "VREF", 5: "3V3A"}, (30.0, 25.2, 0), g); c("100n", "3V3A", "GND", (33.2, 24.4, 0), g); tp("VREF", (33.4, 26.6, 0), g)
r("10k", "INJ", "INJ_D", (43.6, 24.6, 180), g); r("1k", "INJ_D", "GND", (43.6, 25.8, 180), g)          # 0.30 V x 1 pF = 8 p.e. on all channels

# ---- three identical channels. VTH = VREF - (VREF - Vpwm) x 1k/11.1k: 0 to 27 p.e. below the baseline
for i, x in enumerate(CX):
    g = f"ch{i}"; sig, tia, vf, vt = f"SIG{i}", f"TIA{i}", f"VREF{i}", f"VTH{i}"
    add(f"J{2 + i}", "Connector:Conn_Coaxial", "Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical", f"TILE {i}", "C88374", {1: sig, 2: f"HVJ{i}"}, (x, 3.0, 90), g)
    r("47k", "HV", f"HVJ{i}", (x - 7.0, 4.2, 90), g, R8); c("100n 100V", f"HVJ{i}", "GND", (x - 4.4, 4.2, 270), g, C8)
    add("D", "Diode:BAV99", S23, "BAV99", "C2500", {1: "GND", 2: "3V3A", 3: sig}, (x + 4.8, 4.8, 180), g)
    c("4.7p", tia, sig, (x + .2, 6.6, 0), g); r("39k", tia, sig, (x + .2, 7.8, 0), g); c("1p", "INJ_D", sig, (x + 2.8, 7.8, 180), g)
    add(f"U{12 + 2 * i}", "Amplifier_Operational:OPA356xxDBV", S235, "GS8051", "C157721", {1: tia, 2: "GND", 3: vf, 4: sig, 5: "3V3A"}, (x + .2, 10.7, 90), g)
    c("100n", "3V3A", "GND", (x - 2.9, 9.5, 180), g); c("100n", vf, "GND", (x + 3.0, 11.8, 0), g); r("100", "VREF", vf, (x + 3.0, 13.0, 180), g)
    add(f"U{13 + 2 * i}", "Comparator:LMV7219M5", S235, "LMV7219", "C20613263", {1: f"CMP{i}", 2: "GND", 3: vt, 4: tia, 5: "3V3A"}, (x + .2, 16.0, 90), g)
    c("100n", "3V3A", "GND", (x - 2.9, 14.8, 180), g); c("100n", vt, "GND", (x + 3.0, 16.8, 0), g); r("1k", "VREF", vt, (x + 3.0, 15.4, 180), g)
    r("6.8k", f"VPWMF{i}", vt, (x + 3.0, 18.0, 180), g); c("1u", f"VPWMF{i}", "GND", (x + 5.8, 18.6, 270), g); r("3.3k", f"VPWM{i}", f"VPWMF{i}", (x + 3.0, 19.3, 0), g)
    r("33", f"CMP{i}", f"HIT{i}", (x - .8, 19.4, 270), g); tp(tia, (x - 3.4, 12.2, 0), g)
NETS = sorted({n for p in PARTS for n in p["conn"].values() if n})
