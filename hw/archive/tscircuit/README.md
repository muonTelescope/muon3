# The same board in tscircuit

> **Archived on 2026-12-22.** The comparison is finished and nothing here is maintained. The scripts read the current KiCad board, so later board changes may break them.

![KiCad with Freerouting against tscircuit](../../docs/tri/kicad_vs_tscircuit.png)

An experiment to compare tscircuit with KiCad and Freerouting. **The board to order is still the KiCad one** in `hw/kicad/station`.

`generate.py` turns the KiCad board's parts, pads, nets and spacing rules into tscircuit code:

- `same.tsx`: KiCad's placement, routed by tscircuit
- `same_wide.tsx`: the same with wider spacing targets and twice the router effort
- `auto.tsx`: only connectors, mounting holes and the BOOT button are fixed; tscircuit places and routes the rest

`native.py` writes a clean design with no positions or board size taken from KiCad:

- `native.tsx`: grouped into modules, with one tile channel used three times. tscircuit chooses the placement, size and routing
- `native_modules.tsx`: the same, with each module routed separately

```bash
python3 generate.py
bun add tscircuit@0.0.3384
bunx tsci build same.tsx --ignore-errors --disable-parts-engine --pcb-svgs
bunx tsci export dist/same/circuit.json -f kicad_pcb -o station.kicad_pcb
```

Not carried over: the 3.3 V and 5 V copper areas, silkscreen and the schematic drawing. The missing power areas account for part of tscircuit's extra copper length.

## Clean design, 2026-12-22

Same circuit and parts as the current KiCad board, checked in KiCad with the same spacing rules. tscircuit was version 0.0.3384.

| | KiCad + Freerouting | tscircuit, free | 5× router effort | 10× router effort | modules routed separately |
|---|---|---|---|---|---|
| Board size, mm | 79 × 46 | 98 × 64.5 | 98 × 64.5 | 98 × 64.5 | 75 × 88 |
| Unconnected | 0 | 0 | 0 | 0 | **60** |
| Shorts | 0 | **2** | **1** | **2** | **1** |
| Spacing errors | 0 | **382** | **348** | **385** | **52** |
| Copper length, mm | 1977 | 3459 | 3459 | 3459 | not compared |
| Vias | 273 | 389 | 389 | 389 | 141 |
| Build time | 81 s to route, placement not timed | 6 min | 12 min | 14 min | 2 min |

![KiCad's board and tscircuit's clean design](../../docs/tri/tscircuit_native.png)

- **More time did not help.** At 5× and 10× effort the board size, copper length and via count stayed the same, and the errors barely moved.
- **182 of the 382 spacing errors are on high-voltage nets,** which need 0.4 mm because they carry up to 84 V.
- **tscircuit's own checker reported only a few of these errors,** so check its boards in KiCad.
- **The modules helped the placement.** An earlier version without them put the USB ports in the middle of the board.
- **Fixing the connectors on a 79 × 46 mm board failed** (`auto.tsx`): the placement step gave up and nothing was routed.

## KiCad's placement, 2026-12-22

These runs used the previous version of the board (commit `c9c7959`).


| | KiCad + Freerouting | tscircuit | tscircuit, wider spacing |
|---|---|---|---|
| Unconnected | 0 | 0 | 0 |
| Shorts | 0 | 0 | **1** (SCL to ground) |
| Spacing errors | 0 | **193** | **198** |
| of those, on high-voltage nets | 0 | 58, smallest gap 0.135 mm | 118, smallest gap 0.180 mm |
| Copper length | 1896 mm | 2793 mm | 2571 mm |
| Vias | 265 | 370 | 362 |
| Build time | under a minute to route | 3 min | 6 min |

The rule for high-voltage nets is 0.4 mm, because they carry up to 84 V.

![Copper of both boards](../../docs/tri/tscircuit_compare.png)

- **"Build finished successfully" is not a check.** The first build reported success with nothing routed. Boards with more than 50 connections need `routeRemaining`.
- **The spacing given per net was not kept** (`minTraceClearance`), which matters most for the bias supply.
- **`tsci search --jlcpcb` found none of** BMP581, HP203B, AHT20, SHT40 or LIS2DW12.
- **`tsci quote estimate` failed** on this board: "Inner layer inner1 only supports copper gerbers".
- **What worked well:** code in, complete routing in minutes, and clean export to KiCad, Gerber and 3D.

