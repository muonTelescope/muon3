// Muon3 tri: 3-channel low-cost station board for reclaimed sPHENIX tiles (S12572-33-015P, 59–79 V).
//   tile -> U.FL (bias on the shell) -> GS8051 TIA -> LMV7219 -> HIT0..2
//   74LVC08: C01 = HIT0·HIT1, C12 = HIT1·HIT2, C02 = HIT0·HIT2, C012 = C01·HIT2 (fourth gate), all in one chip
//   ESP32-S3: C01/C12/C02/C012 on the four PCNT units (hardware counters), HIT0..2 on MCPWM capture (12.5 ns stamps)
//   One MCP4728 sets the 1.5 V baseline and the three thresholds, so they drift together; bias trim is an ESP32 PWM.
import { Circuit } from "../circuit.ts";

export const P = {
  esp32: "C2913204",     // ESP32-S3-WROOM-1-N8R2: PCB antenna, quad PSRAM
  opa: "C157721",        // GS8051-TR: GBW 150 MHz, VCM −0.2 V … VDD−1.2 V, 4.9 nV/√Hz [DS REV_V2 p.4]
  cmp: "C20613263",      // LMV7219M5: VCM … VCC−1.2 V (−1.3 over temperature), 7 mV hysteresis [DS 6.5]
  dac: "C478093",        // MCP4728, 0x60
  and4: "C6053",         // 74LVC08APW
  ams1117: "C6186", ldo33: "C485517", usblc6: "C2687116", usbc: "C2765186",
  ufl: "C88374", ntcjack: "C160404", sd: "C393941",
  baro: "C5362283",      // BMP581, 0x46: ±0.5 Pa/K offset, ±10 Pa/year drift, 0.08 Pa noise
  rht: "C2757850",       // AHT20, 0x38: humidity + temperature
  accel: "C189624",      // LIS2DW12, 0x18: tilt of the stack, knocks
  mc34063: "C100023", bss123: "C78755", n2n7002: "C8545", l150u: "C135260", ll4148: "C3015531",
  bav99: "C2500", led: "C2286", button: "C720477",
};
export const CH = [0, 1, 2];
/** nets that may sit on any free GPIO: the pin swapper picks the shortest assignment */
export const SWAP = /^(HIT\d|C\d+|SD_\w+|SDA|SCL|INJ|HV_PWM|LED_STATUS|GNSS_\w+)$/;

export async function build(): Promise<Circuit> {
  const c = new Circuit();
  c.reserve("J1", "J2", "J3", "J4", "J5", "J6", "J7", "J8", "U1");

  c.group = "usb";
  await c.add("J", P.usbc, { VBUS: "5V", GND: "GND", EH: "GND", CC1: "CC1", CC2: "CC2",
    Dp1: "USB_DP", Dp2: "USB_DP", Dn1: "USB_DN", Dn2: "USB_DN", SBU1: "NC_SBU1", SBU2: "NC_SBU2" }, { ref: "J1" });
  await c.r("5.1k", "CC1", "GND"); await c.r("5.1k", "CC2", "GND");
  await c.add("U", P.usblc6, { "I/O1": "USB_DP", "I/O2": "USB_DN", VBUS: "5V", GND: "GND" });
  await c.c("10u", "5V", "GND", "0805", 10);

  c.group = "rails";
  await c.add("U", P.ams1117, { VIN: "5V", GND: "GND", VOUT: "3V3" });
  await c.c("10u", "5V", "GND", "0805", 10); await c.c("22u", "3V3", "GND", "0805", 10);
  await c.add("U", P.ldo33, { IN: "5V", EN: "5V", GND: "GND", OUT: "3V3A", NC: "NC_LDO" });
  await c.c("1u", "5V", "GND"); await c.c("10u", "3V3A", "GND", "0603");

  c.group = "mcu";
  await c.add("U", P.esp32, {
    GND: "GND", "3V3": "3V3", EN: "ESP_EN", IO0: "BOOT", IO19: "USB_DN", IO20: "USB_DP",
    IO1: "HV_MON", IO2: "NTC0", IO4: "NTC1", IO5: "NTC2",           // ADC1 (usable with Wi-Fi on)
    IO7: "HV_EN",
    IO6: "HV_PWM", IO15: "INJ", IO16: "HIT0", IO17: "HIT1", IO18: "HIT2", IO8: "C01", IO9: "C12", IO10: "C02", IO11: "C012",
    IO12: "SD_CS", IO13: "SD_MOSI", IO14: "SD_SCK", IO21: "SD_MISO", IO47: "SDA", IO48: "SCL", IO38: "LED_STATUS", IO40: "GNSS_TX", IO41: "GNSS_PPS",
    TXD0: "TXD0", RXD0: "RXD0",
  }, { ref: "U1" });
  await c.c("100n", "3V3", "GND"); await c.c("10u", "3V3", "GND", "0603");
  await c.r("10k", "3V3", "ESP_EN"); await c.c("1u", "ESP_EN", "GND");
  await c.r("10k", "3V3", "BOOT");
  await c.add("SW", P.button, { "1": "BOOT", "2": "GND" }, { value: "BOOT" });
  await c.r("1k", "LED_STATUS", "LED_A"); await c.add("D", P.led, { A: "LED_A", K: "GND" }, { value: "STATUS" });
  await c.r("4.7k", "3V3", "SDA"); await c.r("4.7k", "3V3", "SCL");
  c.tp("ESP_EN", { label: "EN" }); c.tp("TXD0", { label: "TX" }); c.tp("RXD0", { label: "RX" });

  // microSD, SPI mode
  c.group = "sd";
  await c.add("J", P.sd, SD_PINS, { ref: "J6", value: "microSD" });
  await c.r("10k", "3V3", "SD_CS"); await c.r("10k", "3V3", "SD_MISO"); await c.c("10u", "3V3", "GND", "0603");

  // environment: pressure and tilt next to each other, humidity by the USB edge where the case takes in cool air
  c.group = "baro";
  await c.add("U", P.baro, { VDD: "3V3", VDDIO: "3V3", CSB: "3V3", VSS: "GND", SDO: "GND", SCK: "SCL", SDI: "SDA", INT: "NC_BARO" }, { value: "BMP581" });
  await c.c("100n", "3V3", "GND");
  c.group = "accel";
  await c.add("U", P.accel, { VDD: "3V3", VDDIO: "3V3", CS: "3V3", "SDO/SA0": "GND", "SCL/SPC": "SCL", "SDA/SDI/SDO": "SDA", GND: "GND", RES: "GND", NC: "NC_ACC", INT1: "NC_INT1", INT2: "NC_INT2" }, { value: "LIS2DW12" });
  await c.c("100n", "3V3", "GND");
  c.group = "rht";
  await c.add("U", P.rht, { VDD: "3V3", GND: "GND", SCL: "SCL", SDA: "SDA", "1": "NC_RHT1", "6": "NC_RHT6" }, { value: "AHT20" });
  await c.c("100n", "3V3", "GND");
  // J7: STEMMA QT / Qwiic pinout for any further I2C sensor. J8: GNSS receiver, 3.3 V, its TX and its 1 pulse per second.
  c.group = "ports";
  await c.add("J", P.ntcjack, { "1": "GND", "2": "3V3", "3": "SDA", "4": "SCL", "5": "GND", "6": "GND" }, { ref: "J7", value: "I2C" });
  await c.add("J", P.ntcjack, { "1": "GND", "2": "3V3", "3": "GNSS_TX", "4": "GNSS_PPS", "5": "GND", "6": "GND" }, { ref: "J8", value: "GNSS" });

  // tile thermistors: one 4-way JST-SH harness (NTC0, NTC1, NTC2, GND), 10k B3950 beads taped to the SiPM boards
  c.group = "ntc";
  await c.add("J", P.ntcjack, { "1": "NTC0", "2": "NTC1", "3": "NTC2", "4": "GND", "5": "GND", "6": "GND" }, { ref: "J5", value: "TILE TEMP" });
  for (const i of CH) { await c.r("10k", "3V3A", `NTC${i}`); await c.c("100n", `NTC${i}`, "GND"); }

  // bias: MC34063 boost as in Rev D. Trim: PWM -> 10k/1µ -> 100k into FB. The 10k pull-up makes an unconfigured pin the LOW end.
  //   HV = 1.25 + 1.02M·(1.25/18k + (1.25 − Vtrim)/110k) = 83.7 V (0 %) … 53.1 V (100 %)
  c.group = "hv";
  await c.add("U", P.mc34063, { VCC: "5V", SWC: "5V", DRC: "5V", IPK: "HV_IPK", SWE: "HV_GATE", TCAP: "HV_CT", COMP: "HV_FB", GND: "GND" });
  await c.c("10u", "5V", "GND", "0805", 10); await c.c("100n", "5V", "GND");
  await c.r("2.2", "5V", "HV_IPK", "0805");
  await c.c("1n", "HV_CT", "GND");
  await c.l("150u", "HV_IPK", "HV_SW", P.l150u);
  await c.add("Q", P.bss123, { G: "HV_GATE", S: "GND", D: "HV_SW" });
  await c.r("1k", "HV_GATE", "GND");
  await c.add("D", P.ll4148, { A: "HV_SW", K: "HV_RAW" });
  await c.c("1u", "HV_RAW", "GND", "1206", 100); await c.c("100n", "HV_RAW", "GND", "0805", 100);
  await c.r("10k", "HV_RAW", "HV", "0805"); await c.c("1u", "HV", "GND", "1206", 100);
  await c.r("510k", "HV_RAW", "HV_FB_MID", "0805"); await c.r("510k", "HV_FB_MID", "HV_FB", "0805");
  await c.r("=18k", "HV_FB", "GND");
  await c.r("10k", "3V3", "HV_PWM"); await c.r("10k", "HV_PWM", "HV_TRIM_F"); await c.c("1u", "HV_TRIM_F", "GND"); await c.r("=100k", "HV_TRIM_F", "HV_FB");
  await c.r("10k", "3V3", "HV_OFF"); await c.add("D", P.ll4148, { A: "HV_OFF", K: "HV_FB" });
  await c.add("Q", P.n2n7002, { G: "HV_EN", S: "GND", D: "HV_OFF" }); await c.r("100k", "HV_EN", "GND");
  await c.r("1M", "HV", "HV_MON_MID", "0805"); await c.r("1M", "HV_MON_MID", "HV_MON", "0805"); await c.r("75k", "HV_MON", "GND"); await c.c("100n", "HV_MON", "GND");
  c.tp("HV", { label: "HV" });

  c.group = "dac";
  await c.add("U", P.dac, { VDD: "3V3A", VSS: "GND", SCL: "SCL", SDA: "SDA", "LDAC#": "GND", "RDY/BSY#": "NC_RDY",
    VOUTA: "VREF", VOUTB: "VTH0", VOUTC: "VTH1", VOUTD: "VTH2" });
  await c.decouple("3V3A", ["100n", "1u"]);
  c.tp("VREF", { label: "VREF" }); c.tp("3V3A", { label: "3V3A" }); c.tp("3V3", { label: "3V3" }); c.tp("GND", { label: "GND" });

  c.group = "inj";
  await c.r("10k", "INJ", "INJ_D"); await c.r("1k", "INJ_D", "GND");   // 0.30 V × 1 pF = 8 p.e. per edge (basic values)

  c.group = "logic";
  await c.add("U", P.and4, { "1": "HIT0", "2": "HIT1", "3": "C01", "4": "HIT1", "5": "HIT2", "6": "C12",
    "9": "HIT0", "10": "HIT2", "8": "C02", "12": "C01", "13": "HIT2", "11": "C012", "7": "GND", "14": "3V3" });
  await c.c("100n", "3V3", "GND");

  for (const i of CH) {
    c.group = `ch${i}`;
    await c.add("J", P.ufl, { "1": `SIG${i}`, "2": `HVJ${i}`, "3": `HVJ${i}` }, { ref: `J${2 + i}`, value: `TILE ${i}` });
    await c.r("47k", "HV", `HVJ${i}`, "0805"); await c.c("100n", `HVJ${i}`, "GND", "0805", 100);
    await c.add("D", P.bav99, { "1": "GND", "2": "3V3A", "3": `SIG${i}` });
    await c.add("U", P.opa, { "IN-": `SIG${i}`, "IN+": `VREFF${i}`, OUT: `TIA${i}`, VDD: "3V3A", VSS: "GND" });
    await c.c("100n", "3V3A", "GND");
    await c.r("=39k", `TIA${i}`, `SIG${i}`); await c.c("=4.7p", `TIA${i}`, `SIG${i}`); // 33k/2.7p rings with the GS8051 and double-counts above ~130 p.e. [SIM tri_afe.py]
    await c.r("100", "VREF", `VREFF${i}`); await c.c("100n", `VREFF${i}`, "GND");
    await c.c("=1p", "INJ_D", `SIG${i}`);
    await c.r("1k", `VTH${i}`, `VTHF${i}`); await c.c("100n", `VTHF${i}`, "GND");
    await c.add("U", P.cmp, { "IN-": `TIA${i}`, "IN+": `VTHF${i}`, OUT: `CMP${i}`, VCC: "3V3A", GND: "GND" });
    await c.c("100n", "3V3A", "GND");
    await c.r("33", `CMP${i}`, `HIT${i}`);
    c.tp(`TIA${i}`, { label: `TIA${i}` });
  }
  return c;
}
// microSD contacts: 1 DAT2, 2 CD/DAT3 (CS), 3 CMD (MOSI), 4 VDD, 5 CLK, 6 VSS, 7 DAT0 (MISO), 8 DAT1; 10-13 shell
export const SD_PINS: Record<string, string> = { "2": "SD_CS", "3": "SD_MOSI", "4": "3V3", "5": "SD_SCK", "6": "GND", "7": "SD_MISO", "1": "NC_SD1", "8": "NC_SD8", "9": "NC_SDCD", "10": "GND", "11": "GND", "12": "GND", "13": "GND" };

if (import.meta.main) {
  const c = await build(), issues = c.check();
  console.log(`${c.parts.length} parts, ${c.nets().size} nets, ${new Set(c.parts.filter(p => !p.dnp && p.lcsc !== "TP").map(p => p.lcsc)).size} LCSC lines`);
  for (const s of issues) console.log("  !", s);
}
