"""Muon3 station, KiCad edition: parts, nets and hand placement (mm, y down, board 79 x 46). make_sch.py and make_pcb.py turn this into the
KiCad project in station/. Radio-free: RP2040 counts coincidences in PIO, the phone port is USB host (Android Open Accessory) and charger."""
W, H = 79.0, 46.0
CX = [15.7, 30.94, 46.18]                     # tile connectors: 15.24 mm apart, so the three bias pads also meet the 2.54 mm jig grid at the same place in every channel
HOLES = [(3.5, 3.5), (W - 3.5, 3.5), (3.5, H - 3.5), (W - 3.5, H - 3.5)]
R4, R8 = "Resistor_SMD:R_0402_1005Metric", "Resistor_SMD:R_0805_2012Metric"
C4, C6, C8, C12 = "Capacitor_SMD:C_0402_1005Metric", "Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric", "Capacitor_SMD:C_1206_3216Metric"
S23, S235 = "Package_TO_SOT_SMD:SOT-23", "Package_TO_SOT_SMD:SOT-23-5"
RES = {("5.1k", R4): "C25905", ("10k", R4): "C25744", ("1k", R4): "C11702", ("27", R4): "C384351",
       ("18k", R4): "C25762", ("3.9k", R4): "C51721", ("100k", R4): "C25741", ("12k", R4): "C25752", ("3.3k", R4): "C25890", ("6.8k", R4): "C25917",
       ("39k", R4): "C25783", ("75k", R4): "C25798", ("22k", R4): "C25768", ("330", R4): "C25104", ("2.2", R8): "C17521", ("510k", R8): "C17733", ("1M", R8): "C17514", ("10k", R8): "C17414", ("47k", R8): "C17713"}
CAP = {("100n", C4): "C1525", ("1u", C4): "C52923", ("33p", C4): "C1562", ("470p", C4): "C1537", ("4.7p", C4): "C1569", ("1p", C4): "C1550", ("10u", C6): "C19702",
       ("10u", C8): "C15850", ("100n 100V", C8): "C28233", ("1u 100V", C12): "C396779"}
PARTS, _n = [], {}
BARE = set()                                  # footprints with no part to buy or place, besides the test pads
TAG = (51.0, 29.4, 0); CLIP = (TAG[0] - 6.63, TAG[1] - 2.54, TAG[0] + 4.04, TAG[1] + 2.54)      # programming port; the outline its TC2030-CLIP covers on the underside
bare = lambda ref: ref.startswith("TP") or ref in BARE
def add(ref, sym, fp, val, lcsc, conn, at, group):
    if not ref[-1].isdigit(): _n[ref] = _n.get(ref, 0) + 1; ref += str(_n[ref])
    assert ref not in [p["ref"] for p in PARTS], ref
    PARTS.append(dict(ref=ref, sym=sym, fp=fp, val=val, lcsc=lcsc, conn={str(k): v for k, v in conn.items()}, at=at, group=group)); return ref
def r(v, a, b, at, g, fp=R4): return add("R", "Device:R", fp, v, RES[v, fp], {1: a, 2: b}, at, g)
def c(v, a, b, at, g, fp=C4): return add("C", "Device:C", fp, v, CAP[v, fp], {1: a, 2: b}, at, g)
def tp(net, at, g): return add("TP", "Connector:TestPoint", "TestPoint:TestPoint_Pad_D1.0mm", net, "", {1: net}, at, g)
JIG = {}                                      # pads on the bare underside for a pin jig, all on one 2.54 mm grid that starts at the first mounting hole
def jig(net, i, j, g): JIG[add("TP", "Connector:TestPoint", "TestPoint:TestPoint_Pad_D1.5mm", net, "", {1: net}, (round(3.5 + 2.54 * i, 3), round(3.5 + 2.54 * j, 3), 0), g)] = (i, j)
USBC = lambda ref, val, vbus, cc1, cc2, dp, dm, at, g: add(ref, "Connector:USB_C_Receptacle_USB2.0_16P", "station:USB_C_16P_ShouHan", val, "C2765186",
    {**dict.fromkeys("A4 A9 B4 B9".split(), vbus), **dict.fromkeys("A1 A12 B1 B12 SH".split(), "GND"), "A5": cc1, "B5": cc2, "A6": dp, "B6": dp, "A7": dm, "B7": dm, "A8": None, "B8": None}, at, g)

# ---- power: 5 V 3 A USB-C supply in; two equal regulators, so the noisy logic rail and the quiet analogue rail stay apart
g = "power"
USBC("J1", "5V IN", "5V", "CC1", "CC2", None, None, (17, H - 4.7, 0), g)
r("5.1k", "CC1", "GND", (14.4, 35.0, 90), g); r("5.1k", "CC2", "GND", (19.6, 35.0, 90), g)
c("10u", "5V", "GND", (10.0, 37.0, 90), g, C8)
for ref, out, y in (("U2", "3V3", 32.0), ("U3", "3V3A", 27.7)):
    add(ref, "Regulator_Linear:TLV75733PDBV", S235, "TLV75733", "C485517", {1: "5V", 2: "GND", 3: "5V", 4: None, 5: out}, (14.5, y, 0), g)
    c("1u", "5V", "GND", (11.4, y + .4, 90), g); c("10u", out, "GND", (18.0, y, 270), g, C6)
c("10u", "3V3", "GND", (20.0, 32.0, 270), g, C6)
for k, n in enumerate(("5V", "GND", "3V3", "3V3A", "BOOT")): jig(n, 11 + k, 16, g)
for k, n in enumerate(("SWCLK", "SWDIO", "RUN")): jig(n, 11 + k, 7, g)
BARE.add(add("J10", "Connector:Conn_ARM_SWD_TagConnect_TC2030-NL", "Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical", "TC2030-NL", "", {1: "3V3", 2: "SWDIO", 3: "RUN", 4: "SWCLK", 5: "GND", 6: None}, TAG, "mcu"))    # cable from above, retaining clip from below

# ---- controller
g = "mcu"; MX, MY = 38.5, 31.2
GP = {n: p for n, p in zip(range(30), [2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 27, 28, 29, 30, 31, 32, 34, 35, 36, 37, 38, 39, 40, 41])}
GPIO = {0: "LED", 1: "PHONE_EN", 2: "PCC1", 3: "PB1", 4: "PCC2", 5: "PB2", 6: None, 7: None, 8: None, 9: "HV_EN", 10: "TRIM0", 11: "TRIM1",       # 6-8: PIO gates, nothing connected
        12: "HV_PWM", 13: "TRIM2", 14: "INJ", 15: "VPWM2", 16: "VPWM0", 17: "VPWM1", 18: "SDA", 19: "SCL", 20: "LED0", 21: "HIT1", 22: "LED1", 23: "HIT0",
        24: "LED2", 25: "HIT2", 26: "HV_MON", 27: "NTC0", 28: "NTC1", 29: "NTC2"}                                                     # HITs: PWM slices 2, 3, 4 B count edges in hardware, so no PWM output may use those slices
add("U1", "MCU_RaspberryPi:RP2040", "Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm", "RP2040", "C2040",
    {**{GP[k]: v for k, v in GPIO.items()}, **dict.fromkeys((1, 10, 22, 33, 42, 49, 48, 44), "3V3"), 43: "3V3A", 45: "1V1", 23: "1V1", 50: "1V1", 19: "GND", 57: "GND",
     20: "XIN", 21: "XOUT", 24: "SWCLK", 25: "SWDIO", 26: "RUN", 46: "UDM", 47: "UDP", 51: "QD3", 52: "QCK", 53: "QD0", 54: "QD2", 55: "QD1", 56: "QSS"}, (MX, MY, 180), g)
for x, y, a in ((43.7, 34, 0), (43.7, 29.4, 0), (37.5, 25.8, 90), (33.4, 30, 180), (33.4, 34.7, 180), (37.9, 36.4, 270)): c("100n", "3V3", "GND", (x, y, a), g)   # pins 1, 10, 22, 33, 42, 48/49
c("100n", "3V3A", "GND", (34.4, 36.7, 270), g); c("1u", "3V3", "GND", (35.6, 36.7, 270), g); c("1u", "1V1", "GND", (36.7, 36.9, 270), g); c("100n", "1V1", "GND", (39, 36.4, 270), g); c("100n", "1V1", "GND", (36.4, 25.8, 90), g)
r("10k", "3V3", "RUN", (34.5, 25.4, 90), g); r("5.1k", "3V3", "SDA", (28.9, 28.4, 0), g); r("5.1k", "3V3", "SCL", (28.9, 27.2, 0), g)
r("1k", "3V3", "LED_A", (65.3, 28.6, 0), g); add("D", "Device:LED", "LED_SMD:LED_0603_1608Metric", "STATUS", "C2286", {1: "LED", 2: "LED_A"}, (68.5, 28.6, 180), g)   # lit while LED is low
add("Y1", "Device:Crystal_GND24", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", "12MHz", "C9002", {1: "XIN", 2: "GND", 3: "XO", 4: "GND"}, (41.3, 23, 180), g)
r("1k", "XOUT", "XO", (38.7, 25.4, 90), g); c("33p", "XIN", "GND", (44.3, 23.6, 90), g); c("33p", "XO", "GND", (38.3, 22.6, 270), g)
add("U4", "Memory_Flash:W25Q128JVS", "Package_SO:SOIC-8_5.3x5.3mm_P1.27mm", "W25Q128JV", "C97521", {1: "QSS", 2: "QD1", 3: "QD2", 4: "GND", 5: "QD0", 6: "QCK", 7: "QD3", 8: "3V3"}, (50.1, 38.6, 180), g)
c("100n", "3V3", "GND", (44.1, 41.4, 90), g); r("1k", "QSS", "BOOT", (52.4, 34.6, 0), g)
add("SW1", "Switch:SW_Push", "station:SW_TS-1088", "BOOT", "C720477", {1: "BOOT", 2: "GND"}, (60.4, 29.6, 0), g)

# ---- phone port: USB host + switched, current-limited 5 V. 39k (36k +-20 % allowed) offers default current and reads as a clean low; PBx high adds 18k = 12.3k: 1.5 A
g = "phone"
USBC("J9", "PHONE", "PHONE_5V", "PCC1", "PCC2", "PDP", "PDM", (64.5, H - 4.7, 0), g)
add("U5", "Power_Protection:USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", "USBLC6", "C2687116", {1: "PDM", 6: "PDM", 3: "PDP", 4: "PDP", 5: "PHONE_5V", 2: "GND"}, (57.5, 35.6, 90), g)
r("27", "UDM", "PDM", (63.1, 33.8, 270), g); r("27", "UDP", "PDP", (64.3, 33.8, 270), g)
add("U6", "station:SY6280AAC", S235, "SY6280AAC", "C55136", {1: "PHONE_5V", 2: "GND", 3: "PHONE_ISET", 4: "PHONE_EN", 5: "5V"}, (74.6, 36.0, 0), g)
r("3.9k", "PHONE_ISET", "GND", (78.0, 37.0, 90), g); r("100k", "PHONE_EN", "GND", (72.6, 29.6, 0), g); c("10u", "5V", "GND", (75.0, 32.6, 180), g, C8); c("10u", "PHONE_5V", "GND", (71.0, 42.8, 270), g, C8)
r("39k", "3V3", "PCC1", (67.1, 33.8, 270), g); r("18k", "PB1", "PCC1", (65.9, 33.8, 270), g); r("39k", "3V3", "PCC2", (68.3, 33.8, 270), g); r("18k", "PB2", "PCC2", (70.1, 33.0, 270), g)

# ---- environment sensors and the port for more
g = "sensors"
add("U7", "station:HP203B", "station:HP203B", "HP203B", "C138665", {1: None, 2: "GND", 3: "3V3", 4: None, 5: "SCL", 6: "SDA", 7: None, 8: "3V3"}, (32.4, 41.2, 0), g); c("100n", "3V3", "GND", (32.4, 38.0, 0), g)    # address 0x76
add("U8", "station:LIS2DW12TR-MS", "Package_LGA:LGA-12_2x2mm_P0.5mm", "LIS2DW12TR-MS", "C50385411", {1: "3V3", 2: "SDA", 3: "3V3", 4: "GND", 5: None, 6: None, 7: "3V3", 8: "GND", 9: "GND", 10: "3V3", 11: None, 12: "SCL"}, (37.5, 41.0, 0), g); c("100n", "3V3", "GND", (37.5, 38.8, 0), g)    # not ST's pinout! address 0x19
add("U9", "Sensor_Humidity:SHT4x", "Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad", "SHT40", "C2848306", {1: "SDA", 2: "SCL", 3: "3V3", 4: "GND"}, (26.4, H - 5.4, 0), g); c("100n", "3V3", "GND", (26.4, 38.4, 0), g)    # address 0x44
add("U19", "station:LTR-308ALS", "station:LTR-308ALS", "LTR-308ALS", "C492382", {1: "3V3", 2: None, 3: "GND", 4: "SCL", 5: None, 6: "SDA"}, (28.6, 32.6, 0), g); c("100n", "3V3", "GND", (28.6, 30.4, 0), g)    # address 0x53
JST = lambda ref, val, n, y: add(ref, "Connector_Generic_MountingPin:Conn_01x04_MountingPin", "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal", val, "C160404", {1: n[0], 2: n[1], 3: n[2], 4: n[3], "MP": "GND"}, (3.5, y, 270), g)
JST("J7", "I2C", ("GND", "3V3", "SDA", "SCL"), 23.8)
g = "ntc"; JST("J5", "TILE TEMP", ("NTC0", "NTC1", "NTC2", "GND"), 33.2)
for i in range(3): r("10k", "3V3A", f"NTC{i}", (9.0, 22.2 + 1.2 * i, 0), g); c("100n", f"NTC{i}", "GND", (11.4, 22.2 + 1.2 * i, 0), g)

# ---- bias boost, 53 to 84 V: HV = 1.25 + 1.02M (1.25/18k + (1.25 - Vtrim)/110k)
g = "bias"
add("F1", "Device:Polyfuse", "Fuse:Fuse_0805_2012Metric", "200mA", "C883102", {1: "5V", 2: "5VB"}, (58.8, 20.9, 0), g)    # holds 0.2 A, trips at 0.5 A: a shorted Q (about 0.7 A) cannot burn
add("U10", "station:MC34063A", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "MC34063A", "C100023", {1: "5VB", 2: "HV_DRV", 3: "HV_CT", 4: "GND", 5: "HV_FB", 6: "5VB", 7: "HV_IPK", 8: "5VB"}, (64.6, 15.4, 0), g)
c("10u", "5VB", "GND", (59, 18.6, 0), g, C8); c("100n", "5VB", "GND", (69.4, 16, 0), g); c("470p", "HV_CT", "GND", (59.8, 16.4, 180), g)
r("2.2", "5VB", "HV_IPK", (69.45, 12.6, 90), g, R8); add("L1", "Device:L", "Inductor_SMD:L_APV_ANR4030", "150u", "C135260", {1: "HV_IPK", 2: "HV_SW"}, (64.8, 9.9, 180), g)
add("Q", "Transistor_FET:BSS123", S23, "BSS123", "C78755", {1: "HV_GATE", 2: "GND", 3: "HV_SW"}, (59.6, 11.4, 0), g); r("1k", "HV_DRV", "GND", (59.4, 14.2, 180), g); r("330", "HV_DRV", "HV_GATE", (55.6, 13.4, 180), g)
add("D", "Diode:BAV21", "Diode_SMD:D_SOD-323", "BAV21WS", "C7420334", {1: "HV_RAW", 2: "HV_SW"}, (64.4, 5.9, 180), g)
c("1u 100V", "HV_RAW", "GND", (66, 3.2, 180), g, C12); c("100n 100V", "HV_RAW", "GND", (69.6, 6.6, 90), g, C8)
r("10k", "HV_RAW", "HV", (73, 9, 0), g, R8); c("1u 100V", "HV", "GND", (74.6, 11.6, 180), g, C12)
r("510k", "HV_RAW", "HV_FB_MID", (71.6, 14.9, 270), g, R8); r("510k", "HV_FB_MID", "HV_FB", (71.6, 18.6, 270), g, R8); r("18k", "HV_FB", "GND", (69.2, 19.8, 180), g)
r("1M", "HV", "HV_MON_MID", (75.4, 15.2, 270), g, R8); r("1M", "HV_MON_MID", "HV_MON", (75.4, 18.9, 270), g, R8); r("75k", "HV_MON", "GND", (75.4, 21.4, 0), g); c("100n", "HV_MON", "GND", (75.4, 22.6, 0), g)
r("100k", "HV_TRIM", "HV_FB", (69.2, 21, 0), g); c("1u", "HV_TRIM", "GND", (66.8, 21, 180), g); r("10k", "HV_PWM", "HV_TRIM", (66.8, 22.2, 0), g); r("10k", "3V3", "HV_PWM", (64.4, 22.2, 0), g)
add("D", "Diode:BAV21", "Diode_SMD:D_SOD-323", "BAV21WS", "C7420334", {1: "HV_FB", 2: "HV_OFF"}, (65.6, 19.3, 0), g)
r("10k", "3V3", "HV_OFF", (61.8, 22.2, 0), g); add("Q", "Transistor_FET:BSS123", S23, "BSS123", "C78755", {1: "HV_EN", 2: "GND", 3: "HV_OFF"}, (68.6, 24.8, 180), g); r("100k", "HV_EN", "GND", (72, 24.8, 270), g)
jig("HV", 29, 2, g)
# hardware limit, no software: U18 compares HV_RAW x 75k/2.075M with 3V3A and grounds the switch gate above 91 V (88.6 to 94 V with 1 % parts). Runs from 5 V, so losing 3V3A also stops the boost
r("1M", "HV_RAW", "HV_LIM_MID", (70.2, 1.7, 180), g, R8); r("1M", "HV_LIM_MID", "HV_LIM", (70.2, 3.75, 0), g, R8); r("75k", "HV_LIM", "GND", (59.4, 6.3, 180), g); c("470p", "HV_LIM", "GND", (59.4, 7.4, 180), g)
add("U18", "station:LMV321", S235, "LMV321", "C7972", {1: "HV_LIM", 2: "GND", 3: "3V3A", 4: "HV_STOP", 5: "5V"}, (59.4, 3.8, 0), g); c("100n", "5V", "GND", (59.4, 1.4, 0), g)
add("Q", "Transistor_FET:BSS123", S23, "BSS123", "C78755", {1: "HV_STOP", 2: "GND", 3: "HV_GATE"}, (55.4, 10.6, 0), g)

# ---- 1.5 V baseline, buffered once for all channels
g = "vref"
r("12k", "3V3A", "VREF_D", (15.2, 23.6, 270), g); r("10k", "VREF_D", "GND", (16.4, 23.6, 90), g); c("1u", "VREF_D", "GND", (17.6, 23.6, 270), g)
add("U11", "station:LMV321", S235, "LMV321", "C7972", {1: "VREF_D", 2: "GND", 3: "VREF", 4: "VREF", 5: "3V3A"}, (21.0, 23.4, 0), g); c("100n", "3V3A", "GND", (24.2, 22.6, 0), g); jig("VREF", 8, 8, g)
r("10k", "INJ", "INJ_D", (54.9, 17.2, 180), g); r("1k", "INJ_D", "GND", (54.9, 16.0, 180), g)          # 0.30 V x 1 pF = 8 p.e. on all channels

# ---- three identical channels. VTH = VREF - (VREF - Vpwm) x 1k/11.1k: 0 to 27 p.e. below the baseline
for i, x in enumerate(CX):
    g = f"ch{i}"; sig, tia, vf, vt = f"SIG{i}", f"TIA{i}", f"VREF{i}", f"VTH{i}"
    add(f"J{2 + i}", "Connector:Conn_Coaxial", "Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical", f"TILE {i}", "C88374", {1: sig, 2: f"HVJ{i}"}, (x, 3.0, 90), g)
    r("47k", "HV", f"HVJ{i}", (x - 7.0, 4.2, 90), g, R8); c("100n 100V", f"HVJ{i}", "GND", (x - 4.4, 4.2, 270), g, C8)
    add("D", "Diode:BAV99", S23, "BAV99", "C2500", {1: "GND", 2: "3V3A", 3: sig}, (x + 4.8, 4.8, 180), g)
    c("4.7p", tia, sig, (x + .2, 6.6, 0), g); r("39k", tia, sig, (x + .2, 7.8, 0), g); c("1p", "INJ_D", sig, (x + 2.8, 7.8, 180), g)
    add(f"U{12 + 2 * i}", "Amplifier_Operational:OPA356xxDBV", S235, "GS8051", "C157721", {1: tia, 2: "GND", 3: vf, 4: sig, 5: "3V3A"}, (x + .2, 10.7, 90), g)
    c("100n", "3V3A", "GND", (x - 2.9, 9.5, 180), g); c("100n", vf, "GND", (x + 3.0, 11.8, 0), g); r("330", "VREF", vf, (x + 3.0, 13.0, 180), g)
    add(f"U{13 + 2 * i}", "Comparator:LMV7219M5", S235, "LMV7219", "C20613263", {1: f"CMP{i}", 2: "GND", 3: vt, 4: f"CIN{i}", 5: "3V3A"}, (x + .2, 16.0, 90), g)
    c("100n", "3V3A", "GND", (x - 2.9, 14.8, 180), g); c("100n", vt, "GND", (x + 3.0, 16.8, 0), g); r("1k", "VREF", vt, (x + 3.0, 15.4, 180), g)
    r("6.8k", f"VPWMF{i}", vt, (x + 3.0, 18.0, 180), g); c("1u", f"VPWMF{i}", "GND", (x + 5.8, 18.6, 270), g); r("3.3k", f"VPWM{i}", f"VPWMF{i}", (x + 3.0, 19.3, 0), g)
    r("27", f"CMP{i}", f"HIT{i}", (x - .8, 19.4, 270), g); tp(tia, (x - 3.4, 12.2, 0), g)
    jig(f"HVJ{i}", (2, 8, 14)[i], 1, g)                                                        # each tile's own bias: the trims are measured once per board
    # tile trim: the transistor draws 0 to 0.12 mA through this tile's 47k and lowers its bias by 0 to 5.7 V
    add("Q", "Transistor_BJT:MMBT5551L", S23, "MMBT5551", "C152516", {1: f"TRIMF{i}", 2: f"TRIME{i}", 3: f"HVJ{i}"}, (x - 7.0, 8.4, 90), g); r("22k", f"TRIME{i}", "GND", (x - 6.6, 11.4, 0), g)
    r("10k", f"TRIM{i}", f"TRIMF{i}", (x - 6.6, 13.8, 180), g); c("1u", f"TRIMF{i}", "GND", (x - 6.6, 12.6, 0), g)
# ---- one light per tile on the last free pins, each with a pad on the back: lit while the pin is low, like STATUS
for i in range(3):
    x = 27.9 + 3.2 * i; add("D", "Device:LED", "LED_SMD:LED_0603_1608Metric", f"HIT {i}", "C2286", {1: f"LED{i}", 2: f"LED{i}_A"}, (x, 22.2, 180), "mcu"); r("1k", "3V3", f"LED{i}_A", (x, 23.85, 0), "mcu"); jig(f"LED{i}", 9 + i, 8, "mcu")
# ---- the comparator sees only the pulses: C + R (1 ms) keep dark current, up to 30 uA of it, and amplifier offset from shifting the threshold. Last, so that no other part is renumbered
for i, x in enumerate(CX):
    c("100n", f"TIA{i}", f"CIN{i}", (x + .2, 13.35, 0), f"ch{i}"); r("10k", "VREF", f"CIN{i}", (x + 3.0, 14.2, 180), f"ch{i}")
NETS = sorted({n for p in PARTS for n in p["conn"].values() if n})
