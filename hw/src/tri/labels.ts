// Tri board silkscreen: names next to every jack, chip and test pad; bias warning; quick reference on the bottom.
import type { Board } from "../board.ts";
import type { Part } from "../circuit.ts";
import { text, line, label, around } from "../silk.ts";
import { clipSilkOverPads } from "../labels.ts";
import { pt } from "../geom.ts";
import { W, H, CELLS } from "./floorplan.ts";
import { CH, P } from "./design.ts";
export function labels(b: Board, date: string) {
  const missed: string[] = [], opt = { align: "center", avoidSilk: true } as const;
  const box = (p: Part) => { const c = b.courtyard(p, 0.1), x = c.map(q => q.x), y = c.map(q => q.y); return { x0: Math.min(...x), y0: Math.min(...y), x1: Math.max(...x), y1: Math.max(...y) }; };
  const near = (p: Part | undefined, s: string, h = 1.0) => { if (!p) return;
    const q = box(p), w = s.length * 5.2 * h / 12, c = around(q, h, 2 * w);
    for (const r of [0, 0.8, 1.6, 2.6, 4]) for (const x of [q.x0 + w, (q.x0 + q.x1) / 2, q.x1 - w, q.x0 - w / 2, q.x1 + w / 2, q.x0 - w - 0.4, q.x1 + w + 0.4]) for (const y of [q.y0 - 0.5 * h - 0.3 - r, q.y1 + 0.5 * h + 0.3 + r]) c.push(pt(x, y));
    if (p.info.footprint.pads.length > 20 || p.ref === "J6") c.push(pt((q.x0 + q.x1) / 2 - 4, (q.y0 + q.y1) / 2 + 6), pt((q.x0 + q.x1) / 2, (q.y0 + q.y1) / 2));
    if (!label(b, s, c, h, opt)) missed.push(s); };
  const ref = (r: string) => b.parts.find(p => p.ref === r);
  for (const i of CH) {
    const x0 = CELLS.box.x0 + CELLS.pitch * i;
    if (!label(b, `TILE${i}`, [pt(x0 + 3.2, 1.8), pt(x0 + 14.6, 1.8), pt(x0 + 3.2, 3.6), pt(x0 + 14.6, 3.6), pt(x0 + 3.2, 5.4)], 1.2, opt)) missed.push(`TILE${i}`);
    if (i) for (let y = 7; y < CELLS.box.y1; y += 2) line(b, pt(x0 - 0.1, y), pt(x0 - 0.1, y + 1), 0.15);
  }
  near(ref("J1"), "USB-C 5V"); near(ref("J5"), "TILE TEMP"); near(ref("J7"), "I2C"); near(ref("J8"), "GNSS"); near(ref("J6"), "MICROSD"); if (!label(b, "ESP32-S3", [pt(60, 23.2), pt(62, 23.6), pt(70, 47), pt(66, 47), pt(72, 48), pt(66, 50.5), pt(72, 51)], 1.2, opt)) missed.push("ESP32-S3");
  for (const p of b.parts) {
    if (p.lcsc === "TP") near(p, p.value);
    if (p.ref.startsWith("SW")) near(p, "BOOT");
    if (p.value === "STATUS") near(p, "STAT");
    if (p.lcsc === P.and4) near(p, "COINC"); if (p.lcsc === P.dac) near(p, "DAC"); if (p.lcsc === P.baro) near(p, "BARO"); if (p.lcsc === P.accel) near(p, "TILT"); if (p.lcsc === P.rht) near(p, "RH");
    if (p.lcsc === P.mc34063) near(p, "BIAS 83V!");
  }
  const B = (s: string, y: number, h = 1.0) => text(b, s, pt(W / 2, y), h, { align: "center", layer: "bottom" });
  B(`MUON3 TRI  REV B  ${date}`, 7, 1.8);
  ["TILE SHELLS CARRY UP TO 83V BIAS: NEVER GROUND OR TOUCH", "VREF 1.5V   VTH = VREF - 10PE   HV = HVMON X 27.7",
    "INJ = 8PE ON ALL 3 CHANNELS", "COINC: C01 C12 C02 C012 TO PCNT, HITS TO MCPWM CAPTURE"].forEach((s, i) => B(s, 12 + 2.8 * i));
  B("JLCJLCJLCJLC", H - 5);
  clipSilkOverPads(b);
  if (missed.length) console.log(`  silk: no free spot for ${missed.join(", ")}`);
}
