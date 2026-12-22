// Tri board floorplan, y down. Top edge: three identical channel cells (U.FL at the edge). Bias boost top right, away from the
// inputs' summing nodes; ESP32-S3 on the right edge, antenna end at x = W; USB-C and microSD on the bottom edge.
import type { Floorplan } from "../place.ts";
import { CH } from "./design.ts";
export const W = 84, H = 54;
export const CELLS = { groups: CH.map(i => `ch${i}`), pitch: 18, box: { x0: 7.6, y0: 0.6, x1: 25.4, y1: 21.6 } };
export const JACK_X = CH.map(i => CELLS.box.x0 + CELLS.pitch * i + 8.9), JACK_Y = 3.0;
export const MOUNT_HOLES = [{ x: 3.5, y: 3.5 }, { x: W - 3.5, y: 3.5 }, { x: 3.5, y: H - 3.5 }, { x: W - 3.5, y: H - 3.5 }];
export const ANTENNA = { x0: W - 7.4, y0: 24.5, x1: W, y1: 45.5 };
const boxes = CH.map(i => ({ x0: CELLS.box.x0 + CELLS.pitch * i, y0: CELLS.box.y0, x1: CELLS.box.x1 + CELLS.pitch * i, y1: CELLS.box.y1 }));
const V = (process.env.ENV_POS ?? "40,33,44,34,27,48").split(",").map(Number);
const ENV = { baro: { x: V[0], y: V[1] }, accel: { x: V[2], y: V[3] }, rht: { x: V[4], y: V[5] } };
export const floorplan: Floorplan = {
  fixed: {
    ...Object.fromEntries(CH.map(i => [`J${2 + i}`, { x: JACK_X[i], y: JACK_Y, rot: 0 }])),
    U1: { x: W - 16.45, y: 35, rot: 270 },
    J1: { x: 17, y: H - 4.7, rot: 0 },
    J6: { x: 38, y: H - 8.2, rot: 0 },
    J5: { x: 3.4, y: 40, rot: 270 }, J7: { x: 3.4, y: 31, rot: 270 }, J8: { x: 3.4, y: 22, rot: 270 },
  },
  groups: {
    ...Object.fromEntries(CH.map(i => [`ch${i}`, { x: JACK_X[i], y: 12 }])),
    hv: { x: 72, y: 13 }, usb: { x: 17, y: 42 }, rails: { x: 11, y: 36 }, mcu: { x: 53, y: 40 }, sd: { x: 38, y: 36 },
    ...ENV, ports: { x: 9, y: 25 }, ntc: { x: 10, y: 31 }, dac: { x: 24, y: 28 }, inj: { x: 34, y: 25 }, logic: { x: 44, y: 28 },
  },
  keepouts: [
    ...MOUNT_HOLES.map(h => ({ x0: h.x - 3.5, y0: h.y - 3.5, x1: h.x + 3.5, y1: h.y + 3.5, why: "M3 hole" })),
    { ...ANTENNA, why: "ESP32 antenna", copper: true },
    ...boxes.map((b, k) => ({ ...b, why: `cell ${k}`, cell: CELLS.groups[k] })),
  ],
  cells: CELLS, orthogonal: true,
};
