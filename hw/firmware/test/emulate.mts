// Runs the compiled image (built with -DTEST_FAST=ON: 3 s minutes) in the rp2040js emulator with a model of the station board around it.
//   test/emulate.sh path/to/rp2040js build/muon3.uf2 [basic|scan|guard]
// The board model: bias supply with 50 ms lag, thermistors, comparators, test pulse, HP203B + SHT40 + LIS2DW12TR-MS + LTR-308 (and a BMP581 plugged in later), W25Q128 flash that must be erased before it is written.
import { readFileSync } from "node:fs";
import { Simulator } from "rp2040js/src/simulator.ts";
import { USBCDC } from "rp2040js/src/usb/cdc.ts";
import { bootromB1 } from "rp2040js/demo/bootrom.ts";
const [image, part = "basic"] = process.argv.slice(2); let failed = 0, checks = 0;
const ok = (c: boolean, what: string) => { checks++; if (!c) failed++; console.log((c ? "  ok    " : "  FAIL  ") + what); };
const near = (a: number, b: number, e: number, what: string) => ok(Math.abs(a - b) <= e, `${what}: ${a} (expected ${b} ± ${e})`);
let seed = 7; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) + .5) / 2147483648;
const crc8 = (p: number[]) => p.reduce((c, b) => { c ^= b; for (let i = 0; i < 8; i++) c = c & 128 ? (c << 1 ^ 0x31) & 255 : c << 1; return c; }, 255);

class Board {
  sim = new Simulator(); mcu: any = this.sim.rp2040; cdc: any; lines: any[] = []; text = ""; hv = 4; dividerBroken = false; pulseMv = [39, 41, 37]; dark = 0; watchdog = false; erases = 0; programs = 0; badProgram = 0; offset = [3, -7, 12]; level = [false, false, false]; held = -1; fired = Array(8).fill(0);
  constructor(flash?: Uint8Array) {
    const m = this.mcu; m.loadBootrom(bootromB1); m.logger = { debug() {}, info() {}, warn() {}, error: (n: string, t: string) => console.log("emulator:", n, t) };
    if (flash) m.flash.set(flash); else { m.flash.fill(0xFF); const u = readFileSync(image); for (let o = 0; o < u.length; o += 512) if (u.readUInt32LE(o) === 0x0A324655 && !(u.readUInt32LE(o + 8) & 1) && u.readUInt32LE(o + 12) >>> 24 === 0x10) m.flash.set(u.subarray(o + 32, o + 32 + u.readUInt32LE(o + 16)), u.readUInt32LE(o + 12) - 0x10000000); }
    m.pwm.gpioOnInput = function (i: number) { if (this.gpioDirection & 1 << i) return; for (const c of this.channels) if (c.pinB1 === i || c.pinB2 === i) c.gpioBChanged(); };   // the emulator has "&&" here, which disables edge counting
    for (const c of m.pwm.channels) Object.defineProperty(c, "gpioBValue", { get: () => [c.pinB1, c.pinB2].some((p: number) => p >= 0 && m.gpio[p]?.functionSelect === 4 && m.gpio[p].inputValue) });   // only pins assigned to PWM reach its counter (RP2040 datasheet, GPIO functions); the emulator also listens to the others
    m.watchdog && (m.watchdog.onWatchdogTrigger = () => { this.watchdog = true; }); for (const p of Object.values(m.peripherals) as any[]) if (p.onWatchdogTrigger) p.onWatchdogTrigger = () => { this.watchdog = true; };
    for (const g of [6, 7, 8]) m.gpio[g].addListener((v: number) => m.gpio[g].setInputValue(v === 1));      // the PIO reads its own gate pins back through the pad; the emulator leaves that out
    this.spi(); this.i2c(); m.gpio[2].setInputValue(true); m.gpio[4].setInputValue(true); for (const p of [21, 23, 25]) m.gpio[p].setInputValue(false);
    this.cdc = new USBCDC(m.usbCtrl); this.cdc.onSerialData = (b: Uint8Array) => { this.text += Buffer.from(b).toString("latin1"); let k; while ((k = this.text.indexOf("\n")) >= 0) { const l = this.text.slice(0, k); this.text = this.text.slice(k + 1); try { this.lines.push(JSON.parse(l)); } catch { console.log("not JSON:", l.slice(0, 200)); failed++; } } };
    m.gpio[14].addListener((s: number) => { if (s === 1) for (let i = 0; i < 3; i++) if (this.eff(i) < this.pulseMv[i]) this.hit(i, 60); });
    this.every(1e6, () => { for (let i = 0; i < 3; i++) { const l = this.held === i || this.eff(i) < (this.level[i] ? 3.5 : -3.5); if (l !== this.level[i]) { this.level[i] = l; this.pioSync(); m.gpio[[23, 21, 25][i]].setInputValue(l); this.quiet = false; } } });     // comparators with an offset of their own and 7 mV of hysteresis
    this.every(1e6, () => { const on = this.pin(9), to = on ? 83.67 - 30.6 * (m.pwm.channels[6].cc & 0xffff) / 6400 : 4; this.hv += (to - this.hv) * .02; m.adc.channelValues[0] = this.dividerBroken ? 0 : Math.round(this.hv * 75 / 2075 / 3.3 * 4095); });
    [21, 22, 23].forEach((t, i) => { const r = Math.exp(3950 * (1 / (t + 273.15) - 1 / 298.15)); m.adc.channelValues[1 + i] = Math.round(4095 * r / (1 + r)); });
    m.core.PC = 0x10000000;
  }
  pin(n: number) { return this.mcu.gpio[n].value === 1; }
  thr(i: number) { const c = this.mcu.pwm.channels, d = [c[0].cc & 0xffff, c[0].cc >>> 16, c[7].cc >>> 16][i] / 4096; return (1.5 - 3.3 * d) / 11.1 * 1e3; }
  eff(i: number) { return this.thr(i) - this.offset[i]; }
  trim(i: number) { const c = this.mcu.pwm.channels, d = [c[5].cc & 0xffff, c[5].cc >>> 16, c[6].cc >>> 16][i] / 6400; return Math.max(0, 3.3 * d - .62) / 22 * 47; }
  after(ns: number, f: () => void) { this.sim.clock.createAlarm(f).schedule(ns); }
  every(ns: number, f: () => void) { const a = this.sim.clock.createAlarm(() => { f(); a.schedule(ns); }); a.schedule(ns); }
  hit(i: number, delay: number, width = 200) { const g = this.mcu.gpio[[23, 21, 25][i]]; this.after(delay, () => { this.pioSync(); g.setInputValue(true); this.quiet = false; this.after(width, () => { this.pioSync(); g.setInputValue(false); this.quiet = false; }); }); }
  muon(p: number) { this.fired[p]++; for (let i = 0; i < 3; i++) if (p >> i & 1) this.hit(i, 1 + rnd() * 40, 100 + rnd() * 400); }
  // The emulator advances its PIO from a wall-clock timer and does not hold the delays of an instruction, it only adds them up. Here every state
  // machine runs in step with the simulated time (8 ns clocks) and gets its next instruction when the delay of the last one is over;
  // the time in which all gates wait for a hit and the judge polls three low gates is skipped.
  pioIdle() { const p = this.mcu.pio[0], [a, b, c, j] = p.machines; return a.waiting && b.waiting && c.waiting && a.pc === this.gatePc && b.pc === this.gatePc && c.pc === this.gatePc && !(p.pinValues & 0x1C0) && j.pc >= this.judgePc && j.pc < this.judgePc + 4 && j.x === 0; }
  widthIdle() { return this.mcu.pio[1].machines.slice(0, 3).every((m: any) => !m.enabled || m.waiting && !this.high(m)); }
  high(m: any) { return [23, 21, 25].some(g => this.mcu.gpio[g].inputValue); }
  quiet = false;                               // once everything waits, only a hit line can wake it: no need to look again before that
  idle() { return this.quiet || (this.quiet = this.mcu.pio[0].machines[3].enabled && this.pioIdle() && this.widthIdle()); }
  gatePc = 27; judgePc = 17; pt = 0; due = [0, 0, 0, 0]; due1 = [0, 0, 0, 0];
  pioSync() {                                  // up to now; also called right before a hit line changes, so hits are not rounded to whole processor instructions
    const p = this.mcu.pio[0], to = Math.floor((this.sim.clock as any).nanos / 8); let n = to - this.pt; const q = this.mcu.pio[1]; if (!p.machines[3].enabled || this.idle()) { this.pt = to; return; }
    for (; n > 0; n--) { this.pt++; p.machines.forEach((m: any, i: number) => { if (this.pt >= this.due[i]) { const c = m.cycles; m.step(); this.due[i] = this.pt + Math.max(1, m.cycles - c); } }); p.checkChangedPins(); q.machines.forEach((m: any, i: number) => { if (m.enabled && this.pt >= this.due1[i]) { const c = m.cycles; m.step(); this.due1[i] = this.pt + Math.max(1, m.cycles - c); } }); }
  }
  run(ms: number, until?: () => boolean) {
    const mcu = this.mcu, clock: any = this.sim.clock, end = clock.nanos + ms * 1e6, pio = mcu.pio[0]; let n = 0; pio.run = () => {}; mcu.pio[1].run = () => {};
    while (clock.nanos < end) {
      const busy = pio.machines[3].enabled && !this.idle();
      clock.tick(mcu.core.waiting ? busy ? 8 : Math.min(clock.nanosToNextAlarm, end - clock.nanos + 1) : mcu.core.executeInstruction() * 8);
      this.pioSync();
      if (until && ++n % 4096 === 0 && until()) return true;
    }
    return !until;
  }
  send(o: object) { for (const c of JSON.stringify(o) + "\n") this.cdc.sendSerialByte(c.charCodeAt(0)); }
  async(type: string, ms = 2000) { const k = this.lines.length; let r: any; this.run(ms, () => !!(r = this.lines.slice(k).find(l => l.type === type))); return r ?? {}; }
  ask(o: any, ms = 1500) { const id = 1 + Math.floor(rnd() * 1e6), k = this.lines.length; this.send({ id, ...o }); let r: any; this.run(ms, () => !!(r = this.lines.slice(k).find(l => l.type === "reply" && l.id === id))); return r ?? {}; }
  spi() {                                      // W25Q128 behind the SSI, for the boot ROM's flash routines
    const m = this.mcu, ssi = m.peripherals[0x18000], io = m.peripherals[0x40018], rd = ssi.readUint32.bind(ssi), wr = ssi.writeUint32.bind(ssi), reg = new Map<number, number>(); let rx: number[] = [], cmd: number[] = [], wel = false;
    const forced = () => (reg.get(0x0c) ?? 0) >> 8 & 3, id = [0xE6, 0x61, 0x38, 0x12, 0x34, 0x56, 0x78, 0x9A];
    const finish = () => {
      const [c, a, b, d] = cmd, at = (a << 16 | b << 8 | d) >>> 0; if (c === 6) wel = true;
      if (c === 0x20 && cmd.length >= 4 && wel) { m.flash.fill(0xFF, at & ~4095, (at & ~4095) + 4096); this.erases++; wel = false; }
      if (c === 0xD8 && cmd.length >= 4 && wel) { m.flash.fill(0xFF, at & ~65535, (at & ~65535) + 65536); wel = false; }
      if (c === 2 && cmd.length > 4 && wel) { cmd.slice(4).forEach((v, i) => { const p = (at & ~255) + (at + i & 255); if (v !== 0xFF && m.flash[p] !== 0xFF) this.badProgram++; m.flash[p] &= v; }); this.programs++; wel = false; }
      cmd = [];
    };
    io.readUint32 = (o: number) => reg.get(o) ?? 0; io.writeUint32 = (o: number, v: number) => { const was = forced(); reg.set(o, v >>> 0); if (was === 2 && forced() !== 2) finish(); };
    ssi.readUint32 = (o: number) => !forced() ? rd(o) : o === 0x28 ? 6 | (rx.length ? 8 : 0) : o === 0x20 ? 0 : o === 0x24 ? rx.length : o === 0x60 ? rx.shift() ?? 0 : rd(o);
    ssi.writeUint32 = (o: number, v: number) => {
      if (!forced() || o !== 0x60) { if (o === 8) rx = []; return wr(o, v); }
      if (forced() !== 2) { rx.push(0xFF); return; }
      const n = cmd.push(v & 255) - 1, c = cmd[0]; rx.push(n === 0 ? 0xFF : c === 0x9F ? [0xEF, 0x40, 0x18][n - 1] ?? 0 : c === 0x4B ? id[n - 5] ?? 0 : c === 5 ? (wel ? 2 : 0) : c === 0x35 ? 2 : 0xFF);
    };
  }
  i2c() {                                      // registers for those that have them; the HP203B and SHT40 answer the last command
    const bus = this.mcu.i2c[1], le = (v: number, n: number) => Array.from({ length: n }, (_, i) => Math.floor(v / 256 ** i) & 255), be = (v: number, n: number) => le(v, n).reverse(), sum = (v: number) => [...be(v, 2), crc8(be(v, 2))];
    const reg: Record<number, number[]> = { 0x46: Array(128).fill(0), 0x19: Array(128).fill(0), 0x53: Array(64).fill(0) }; let dev = 0, k = 0, p = 0; const out: Record<number, number[]> = { 0x76: [], 0x44: [] };
    reg[0x46][1] = 0x50; [...le(25.5 * 65536, 3), ...le(98186 * 64, 3)].forEach((v, i) => reg[0x46][0x1D + i] = v);
    reg[0x19][0x0F] = 0x11; [...le(0, 2), ...le(1428, 2), ...le(16322, 2)].forEach((v, i) => reg[0x19][0x28 + i] = v); reg[0x53][6] = 0xB1; le(75, 3).forEach((v, i) => reg[0x53][0x0D + i] = v);
    this.regs = reg; bus.onConnect = (ad: number) => { if (process.env.I2C) console.log("i2c", ad.toString(16), ((this.sim.clock as any).nanos / 1e6).toFixed(1)); dev = ad; k = 0; bus.completeConnect(ad === 0x76 || ad === 0x44 || ad in reg && (ad !== 0x46 || this.external)); };
    bus.onWriteByte = (v: number) => { if (process.env.I2C) console.log("  w", v.toString(16));
      if (dev === 0x76) { this.baroCmds.push(v); if (v === 0x40) this.baroAt = (this.sim.clock as any).nanos; if (v === 0x10) out[dev] = (this.sim.clock as any).nanos - this.baroAt >= 131.1e6 ? [...be(2450, 3), ...be(98286, 3)] : Array(6).fill(0); }
      else if (dev === 0x44) { if (v === 0xFD) out[dev] = [...sum(Math.round((24.1 + 45) / 175 * 65535)), ...sum(Math.round((42 + 6) / 125 * 65535))]; }
      else if (k++ === 0) p = dev === 0x19 ? v & 127 : v; else reg[dev][p++] = v;
      bus.completeWrite(true);
    };
    bus.onReadByte = () => bus.completeRead(dev === 0x76 || dev === 0x44 ? out[dev][k++] ?? 0 : reg[dev][p++]);
  }
  external = false; baroCmds: number[] = []; baroAt = 0;
  regs: any;
}

const t0 = Date.now(), b = new Board();
ok(b.run(3000, () => b.lines.length > 0), "starts, enumerates as a serial port and talks"); let s = b.ask({ op: "status" });
console.log("  " + JSON.stringify(s)); ok(s.ok && s.flash_mb === 16 && s.bias === "off" && !b.pin(9), "16 MB flash found, bias off at first power-up");
ok(b.ask({ op: "hv", on: 1 }).ok === false, "refuses the bias before the tile voltages are entered"); ok(b.ask({ op: "set", key: "vop25", tile: 0, value: 95 }).ok === false, "refuses 95 V");
const vop = [68, 69, 66.5]; vop.forEach((value, tile) => ok(b.ask({ op: "set", key: "vop25", tile, value }).ok, `tile ${tile}: ${value} V stored`)); ok(b.ask({ op: "set", key: "label", value: "Lab 3" }).ok, "label stored");
ok(b.ask({ op: "time", epoch: 1798000000 }).ok, "clock set"); ok(b.ask({ op: "hv", on: 1 }).ok, "bias requested");
ok(b.run(12000, () => b.lines.some(l => l.event === "bias on")), "bias ramps, settles and reports on"); b.run(6000); s = b.ask({ op: "status" });      // this test image waits 1 s, not 30 s, before it reports "on": let the slow correction (2.5 s) finish
near(b.hv, 69 + 1.5 + .06 * -3, .15, "shared supply, tile 1 at 22 C"); near(b.trim(0), 1 + .06, .06, "trim 0, V"); near(b.trim(1), 0, .02, "trim 1, V"); near(b.trim(2), 2.5 - .06, .06, "trim 2, V"); for (let i = 0; i < 3; i++) near(b.eff(i), 48.9, .7, `threshold ${i} after its offset of ${b.offset[i]} mV is removed, mV`); ok(!(s.warn & 24), "no stuck input, all offsets found");
if (part === "basic") {
  await b.async("minute", 4000); b.fired.fill(0); const first = b.lines.length; let on = true; const next = () => { if (!on) return; b.muon([1, 1, 2, 2, 4, 4, 3, 6, 5, 7][Math.floor(rnd() * 10)]); b.after(2000 - Math.log(rnd()) * 4e6, next); }; b.after(1e6, next);
  b.run(5900); on = false; b.run(300); const rows = b.lines.slice(first).filter(l => l.type === "minute").map(l => l.csv.split(",")); const sum = (k: number) => rows.reduce((q, r) => q + +r[k], 0), H = 36;
  ok(rows.length === 2, "two minutes recorded"); for (let p = 1; p < 8; p++) near(sum(H + p - 1), b.fired[p], 0, `pattern ${p.toString(2).padStart(3, "0")}`); for (let i = 0; i < 3; i++) near(sum(44 + i), [1, 2, 3, 4, 5, 6, 7].reduce((q, p) => q + (p >> i & 1 ? b.fired[p] : 0), 0), 0, `edges of tile ${i}`);
  const ring = b.mcu.dma.channels.map((c: any) => c.writeAddr).find((x: number) => x >= 0x20000000 && x < 0x20042000) & ~16383, ch = b.mcu.dma.channels.findIndex((c: any) => (c.writeAddr & ~16383) === ring);
  const together = (d: number) => { let n = 0; for (let k = 0; k < 40; k++) { const at = b.mcu.dma.channels[ch].writeAddr, t = 1000 + rnd() * 100; b.hit(0, t); b.hit(1, t + d); b.run(.003); if ((b.mcu.readUint32(at) & 7) === 3) n++; } return n; };
  near(together(90), 40, 0, "pairs 90 ns apart that count as coincidences, of 40"); near(together(150), 0, 0, "pairs 150 ns apart that do, of 40");
  console.log("  " + rows[1].join(",")); ok(rows.every(r => r[12] === "1"), "minutes count as physics"); near(+rows[1][17], 24.1, .01, "air temperature"); near(+rows[1][18], 982.86, .01, "pressure"); near(+rows[1][23 + 1], 42, .1, "humidity"); near(+rows[1][25], 5, .1, "tilt"); near(+rows[1][30], 21, .2, "tile 0 temperature");
  ok(b.regs[0x19][0x20] === 0x17 && b.regs[0x19][0x23] === 0x80 && b.regs[0x53][0] === 2 && b.regs[0x53][5] === 4 && s.sensors === 15, "four sensors found and configured");
  near(+rows[1][52], 2.5, .01, "light, lux"); ok(rows[1][53] === "HP203B", "barometer named in the record"); for (let i = 0; i < 3; i++) near(+rows[1][49 + i], 300, 60, `median pulse width of tile ${i}, ns (sent: 100 to 500)`);
  b.external = true; for (let i = 0; i < 2; i++) { const n = b.lines.length; b.run(4000, () => b.lines.slice(n).some(l => l.type === "minute")); }      // plugged into the I2C port while running
  { const r = b.lines.filter(l => l.type === "minute").pop().csv.split(","); ok(r[53] === "BMP581", `external barometer found and preferred (${r[53]})`); near(+r[18], 981.86, .01, "its pressure"); }
  b.send({ id: 9, op: "pulse" }); const pr = await b.async("pulse_result", 6000); console.log("  " + JSON.stringify(pr)); pr.height_mv?.forEach((h: number, i: number) => near(h, b.pulseMv[i], 1, `test pulse height ${i}, mV`)); near(pr.triples, 100, 0, "threefold coincidences from 100 test pulses");
  const L = b.ask({ op: "log" }); ok(L.next >= 3 && L.capacity === (3840 - 2) * 32, `log holds ${L.next} of ${L.capacity} records`); const k = b.lines.length; b.send({ op: "read" }); b.run(1500, () => b.lines.slice(k).some(l => l.type === "end")); const got = b.lines.slice(k).filter(l => l.type === "row"); ok(got.length >= L.next && got.every((r, i) => r.index === i && r.csv), "all rows read back over USB");
  const live = new Map(b.lines.filter(l => l.type === "minute").map(l => [l.csv.split(",")[21] + l.csv.split(",")[9], l.csv])); ok(got.filter(r => live.get(r.csv.split(",")[21] + r.csv.split(",")[9]) === r.csv).length >= L.next, "rows equal the live ones");
  b.mcu.gpio[2].setInputValue(false); b.run(900); ok(b.pin(1) && b.pin(3) && b.pin(5), "phone attached: 5 V on, 1.5 A offered"); b.run(80); const dark = [20, 22, 24].every(p => b.pin(p)); b.muon(5); b.run(6); ok(dark && !b.pin(20) && b.pin(22) && !b.pin(24), "tile lights: 0 and 2 flash for a coincidence of tiles 0 and 2"); b.run(80); ok([20, 22, 24].every(p => b.pin(p)), "and go out again"); const hits2 = b.mcu.pwm.channels[3].timer.counter; b.muon(7); b.run(5); ok(b.mcu.pwm.channels[3].timer.counter === hits2 + 1 && !b.watchdog, "still counting in host mode");
  b.mcu.gpio[2].setInputValue(true); b.run(900); ok(!b.pin(1), "phone removed: 5 V off");
  b.dividerBroken = true; b.run(4000); ok(!b.pin(9), "bias divider broken: bias switched off"); ok(b.badProgram === 0, `flash: ${b.programs} pages written, ${b.erases} sectors erased, none written without erasing`); ok(!b.watchdog, "watchdog never fired");
  const c = new Board(b.mcu.flash); c.run(3000, () => c.lines.length > 0); s = c.ask({ op: "status" }); ok(s.label === "Lab_3" && s.vop25?.[1] === 69 && s.log?.[1] >= L.next && s.bias === "off", `after a restart: settings kept, log continues at ${s.log?.[1]}`);
} else if (part === "guard") {
  { const n = b.lines.length; b.held = 1; b.run(2600); ok(b.lines.slice(n).some(l => l.event === "input stuck" && l.tiles === 2), "input 1 held on: reported"); b.held = -1; b.run(3000, () => b.lines.slice(n).some(l => l.type === "minute")); const at = b.lines.findIndex((l, i) => i >= n && l.event === "input stuck"), rows = b.lines.map((l, i) => ({ l, i })).filter(q => q.i >= n && q.l.type === "minute").map(q => ({ late: q.i > at, r: q.l.csv.split(",") })); console.log("  minutes: " + rows.map(q => `${q.late ? "after" : "before"} detection, physics ${q.r[12]}, warnings ${q.r[48]}`).join("; ")); const q = rows.find(q => q.late)?.r ?? []; ok(q[12] === "0" && (+q[48] & 8) === 8, "the minute in which it is detected is kept, but not as physics"); b.run(2200); ok(!(b.ask({ op: "status" }).warn & 8), "warning gone afterwards"); }
  { const before = b.trim(2); ok(b.ask({ op: "hv", on: 0 }).ok, "bias off"); let low = 9; for (let i = 0; i < 8; i++) { b.run(50); if (b.hv > 20) low = Math.min(low, b.trim(2)); } ok(low > before - .05, "trims stay while the supply drains"); b.run(3600); near(b.trim(2), 0, .01, "and are released afterwards, V");
    ok(b.ask({ op: "set", key: "vop25", tile: 1, value: 0 }).ok && !b.ask({ op: "hv", on: 1 }).ok, "bias refused with one voltage missing"); ok(b.ask({ op: "set", key: "present", tile: 1, value: 0 }).ok && b.ask({ op: "hv", on: 1 }).ok, "accepted once that tile is marked absent"); ok(b.run(12000, () => b.lines.slice(-40).some(l => l.event === "bias on")), "bias on with two tiles");
    s = b.ask({ op: "status" }); ok(s.absent === 2 && (s.warn & 64) === 64, "absent tile shown in the status"); b.ask({ op: "set", key: "present", tile: 1, value: 1 }); ok(b.ask({ op: "set", key: "vop25", tile: 1, value: 69 }).ok, "tile 1 back"); b.run(2500); }
} else {
  b.dark = 1; for (let i = 0; i < 3; i++) { const pe = [4.6, 4.9, 5.2][i]; const tick = () => { const x = b.eff(i); let r = 0; for (let j = 1; j < 9; j++) r += 1.5e5 * .22 ** (j - 1) * .5 * (1 - Math.tanh((x - j * pe) / .5)); if (r > 20) { b.hit(i, 1, 100); b.after(400 - Math.log(rnd()) * 1e9 / r, tick); } else b.after(2e5, tick); }; b.after(1e6, tick); }
  ok(b.ask({ op: "set", key: "present", tile: 2, value: 0 }).ok, "tile 2 marked absent");
  b.send({ id: 9, op: "scan", from: 2, to: 24, step: .4, save: 1 }); ok(b.run(1000, () => b.lines.some(l => l.type === "reply" && l.id === 9 && l.ok)), "scan accepted"); const r = await b.async("scan_result", 14000); console.log("  " + JSON.stringify(r)); r.mv_pe?.forEach((v: number, i: number) => near(v, [4.6, 4.9, 0][i], .2, `photoelectron size, tile ${i}, mV` + (i === 2 ? " (absent)" : ""))); ok(r.saved === true && r.complete === true, "saved, although one tile is absent"); s = b.ask({ op: "status" }); near(s.mv_pe[1], r.mv_pe[1], .01, "stored size, tile 1"); near(s.mv_pe[2], 4.89, .001, "tile 2 keeps its old one"); near(b.eff(0), 10 * r.mv_pe[0], .8, "threshold 0 set again, from the new size, mV"); ok(!b.watchdog, "watchdog never fired");
}
console.log(`${checks} checks, ${failed} failed; ${(b.sim.clock.nanos / 1e9).toFixed(1)} s emulated in ${((Date.now() - t0) / 1e3).toFixed(0)} s`); process.exit(failed ? 1 : 0);
