# Muon3: a low-cost cosmic-ray muon station

Muons made by cosmic rays high in the atmosphere pass through us all the time. Muon3 counts them with **three stacked scintillator tiles**
and **one small circuit board**. The muon rate changes with air pressure, temperature and space weather, so many identical stations make a useful
network. Muon3 is designed for Georgia State University's [gLOWCOST](https://cosmic.gsu.edu/) network and reuses tiles from the
sPHENIX experiment's inner hadronic calorimeter.

| | |
|---|---|
| ![The station](hw/docs/tri/hero.jpg) | ![Simulated muons crossing the station](hw/docs/tri/sim_muons.jpg) |

*Left: the station. Right: muon tracks from the Geant4 simulation, drawn in the same CAD model.*

> **Status, 2026-12-22: designed and simulated, not built.** There is no hardware measurement, no JLC quote and no firmware yet.
> Every number below is a simulation result or an estimate unless it says otherwise. See [open questions](#8-open-questions).

| | |
|---|---|
| Detector | 3 sPHENIX tiles, 7 mm thick, 75 mm apart, each read by one Hamamatsu S12572-33-015P light sensor (SiPM) |
| Board | 84 × 54 mm, 4 layers, 129 parts, all on one side |
| Coincidences | in hardware, by one $0.10 logic chip: three tile pairs and the triple |
| Muon rate, smallest tile | 158 per minute in either adjacent pair, 62 per minute in all three tiles |
| Hourly statistical error | 1.0 % |
| Board cost | about $13.30 ex-works at 100 boards, $33 each for the first five |
| Stand | 9 printed parts, about 260 g of filament, 12 screws |

**Contents:** 1. [How it works](#1-how-it-works) · 2. [The board](#2-the-board) · 3. [The stand](#3-the-stand) · 4. [Simulations](#4-simulations) ·
5. [Cost](#5-cost) · 6. [Build one](#6-build-one) · 7. [Regenerate everything](#7-regenerate-everything) · 8. [Open questions](#8-open-questions) ·
9. [Earlier designs and repository map](#9-earlier-designs-and-repository-map)

---

## 1. How it works

![Light in one tile, simulated in Geant4](hw/docs/tri/sim_photons.jpg)

*One muon in tile 01. Only a small sample of the photons is drawn: about 1 in 200 of the blue ones and 1 in 12 of the green ones.*

1. **Flash.** A muon crossing a tile leaves about 1.5 MeV and makes roughly 13 000 blue photons.
2. **Collection.** A looped optical fiber absorbs some of that light and re-emits it as green light, which it guides to the SiPM. On average
   32 to 38 photons are detected. These are called **photoelectrons (p.e.)**.
3. **Pulse.** An amplifier turns each photoelectron into 4.9 mV, so a typical muon gives a pulse of about 180 mV.
4. **Decision.** A comparator fires when the pulse passes the threshold, 10 p.e. by default. That is high enough to ignore the sensor's own noise.
5. **Coincidence.** Noise and natural radioactivity usually hit one tile. A muon goes straight through several. Logic gates report when two or
   three tiles fire within about 0.45 µs.
6. **Count.** The ESP32-S3's hardware counters count the coincidences, and its capture inputs time each tile's hits in 12.5 ns steps.

```text
 tile ─ coax ─► U.FL ─► amplifier ─► comparator ─► HIT 0, 1, 2 ─┬─► 74LVC08 ─► pairs 0-1, 1-2, 0-2, triple ─► ESP32-S3 counters
   ×3        (bias on     GS8051       LMV7219                  └────────────────────────────────────────► ESP32-S3 capture
              the shell)     ▲            ▲
                             └── MCP4728 ─┘  baseline and thresholds from one chip, so they drift together
 USB-C 5 V ─► 3.3 V digital + 3.3 V analog        MC34063 boost ─► 52–83 V SiPM bias, set by the ESP32
```

---

## 2. The board

![The board](hw/docs/tri/board.jpg)

| Block | Part | Why this one |
|---|---|---|
| Tile input ×3 | U.FL jack, about 150 mm of coax | equal short cables; the bias stays inside the closed case |
| Amplifier ×3 | GS8051, 39 kΩ ‖ 4.7 pF | $0.28 and in stock; accepts the 1.5 V baseline on a 3.3 V supply |
| Comparator ×3 | LMV7219 | fast, with built-in hysteresis; one threshold per tile |
| Coincidence | 74LVC08, four AND gates | $0.10, and it keeps counting correctly when the software is busy |
| Computer | ESP32-S3-WROOM-1-N8R2 | Wi-Fi, USB and hardware counters in one module |
| Baseline and thresholds | MCP4728 | four matched outputs |
| Bias | MC34063 boost, trimmed by PWM | one shared voltage, so group tiles by the voltage on their label |
| Self-test | 1 pF charge injection into each input | tests the whole chain with no tile attached |
| Tile temperature | connector for three thermistors | SiPM gain follows tile temperature, not the board's |
| Storage | microSD | keeps data when the network is down |
| Air pressure | footprint for a barometer, **not fitted** | see [open questions](#8-open-questions) |

| Top view | Routed copper |
|---|---|
| ![Top view](hw/docs/tri/board_top.jpg) | ![Routed copper](hw/docs/tri/routed.png) |

- **Four layers are enough.** Layer 2 is an unbroken ground plane. Six layers were considered, but no check called for them.
- **KiCad 10 design check:** 0 errors and 0 unconnected nets. Of the 132 warnings, 129 are about a missing footprint library and 3 about
  silkscreen at the board edge.
- **No vias in solder pads,** so it needs no filled vias.
- **The bias reaches 83 V.** Keep the case closed when it is powered.

---

## 3. The stand

| Exploded | Lid off |
|---|---|
| ![Exploded view](hw/docs/tri/exploded.jpg) | ![Lid off, cables plugged in](hw/docs/tri/open.jpg) |

The tiles slide into slots in two side frames. The rear panel also forms the back of the electronics case, so the three cables run straight
from the sensors to the board. There are no threaded rods and no glue.

| Part | Quantity |
|---|---|
| Printed: side frame, front bar, sensor cap, rear panel, lid | 2, 2, 3, 1, 1 (about 260 g of ABS) |
| M3 heat-set inserts | 12 |
| M3 × 10 screws, frame | 8 |
| M3 × 16 screws, lid | 4 |
| U.FL coax, about 150 mm | 3 |

The model is built in SolidCraft from [hw/case/tri/model.py](hw/case/tri/model.py), and its interference check finds no colliding parts. It is
parametric: `TILE=1..12` picks the tile shape and `PITCH=75` the spacing. **Only tile 01 has been checked.** The steepest shapes (about 7 and
up) probably need a printer bed larger than 220 mm.

---

## 4. Simulations

### Muons through the stack (Geant4)

![Muon rates, spacing and false counts](hw/docs/tri/sim_rates.png)

Muons per minute with 75 mm spacing, the default 10 p.e. threshold and no roof:

| Tile | Light per muon | One tile | One adjacent pair | Triple | Either adjacent pair | Hourly error |
|---|---|---|---|---|---|---|
| 01, smallest | 38 p.e. | 193 | 109 | 62 | 158 | 1.03 % |
| 06 | 36 p.e. | 218 | 126 | 72 | 179 | 0.97 % |
| 09 | 33 p.e. | 253 | 149 | 88 | 211 | 0.89 % |
| 12, largest | 32 p.e. | 336 | 203 | 125 | 284 | 0.77 % |

- **The absolute rates are uncertain by about 15 %,** because of the muon flux model. Comparisons between tiles or spacings are more reliable.
- **A concrete roof costs little:** 20 cm removes 0 to 3 %, depending on the tile.
- **At 10 p.e. the triple keeps 99 % of muons on tile 01** and 96 % on tile 12.
- **Closer tiles count more** but accept a wider range of directions. 75 mm is a compromise.
- Light per muon comes from 111 to 175 full optical simulations per tile shape. The rates use a separate, faster simulation of the whole stack.

**Noise sets the threshold.** The right-hand plot shows how often sensor noise alone would fake a pair. A healthy sensor (1 to 2 MHz of dark
counts) is quiet from about 7 p.e. A noisy one, for example after years in the beam (20 MHz), still fakes about 26 pairs per minute at 10 p.e.
and needs about 12.

### Pulses, logic and bias (ngspice)

![Amplifier pulses, coincidence logic and bias range](hw/docs/tri/sim_signals.png)

| Check | Result |
|---|---|
| Pulse height | 4.9 mV per p.e., linear up to 300 p.e. |
| Double counting | none from 1 to 300 p.e. |
| Electronic noise | 0.09 p.e. |
| Threshold error without calibration | 0.74 p.e. (one sigma), so **calibrate every channel** |
| Coincidence window | about ±0.45 µs for typical pulses |
| Bias range | 52.2 to 83.1 V |
| Supply drop to the ESP32 | 66 mV at a 0.6 A peak, from the routed copper |

### Heat and airflow

| Board temperature, worst case | Air through the case, worst case |
|---|---|
| ![Heat map of the board](hw/docs/tri/sim_heat.jpg) | ![Air flow through the case](hw/docs/tri/sim_air.jpg) |

Two cases were simulated: typical use (0.72 W) and a pessimistic worst case with Wi-Fi sending nonstop (1.92 W).

| Board, with 30 °C air inside the case | Typical | Worst case |
|---|---|---|
| Hottest spot on the board | 44 °C | 68 °C |
| ESP32 module | 47 °C | 78 °C |
| 3.3 V regulator chip | 49 °C | 75 °C |

- **Cooling is the main uncertainty.** With 30 % weaker cooling the hottest spot reaches 48 °C and 79 °C instead.
- **The vents help.** In the worst case the air inside averages 20 K above the room with vents and 28 K without them.
- **Add the two effects together.** In a 25 °C room the worst case gives about 45 °C air inside the case and about 83 °C at the hottest spot on the
  board. Typical use stays far cooler.
- **The tiles need their own thermometers.** The board is much warmer than the tiles, so its temperature can't be used to correct SiPM gain.
- **A second solver agrees broadly.** KiTherm, a 3-D model run for the worst case, gives 76 °C at the ESP32 and 85 °C at the regulator. It leaves
  out radiation, vias and signal tracks, so it should read high. The regulator runs hottest, so it is the first part to watch on a real board.
- **Limits of the airflow model.** It leaves out radiation and heat spreading in the board, so its local hot spots are too hot. Only its averages
  are used here.

### Wi-Fi pickup (openEMS)

![Radio field over the board](hw/docs/tri/sim_radio.jpg)

*Strength of the 2.44 GHz field 2 mm above the board, as height and colour. The peak at the right is the ESP32's antenna. The three ridges
at the back are the tile cables.*

At full Wi-Fi power (100 mW) the three amplifier inputs pick up 1.5, 2.2 and 3.3 mV. That is less than one photoelectron, and far above the
frequencies the amplifier passes. The antenna in the model is simplified and the mesh has not been refined, so treat this as a rough check.

### What the simulations changed

| Finding | Change |
|---|---|
| The first amplifier values counted pulses above about 130 p.e. twice | 33 kΩ ‖ 2.7 pF became 39 kΩ ‖ 4.7 pF |
| The ESP32's supply ran through a thin inner trace and dropped 97 mV | wider power traces, now 66 mV |
| A 5 p.e. threshold is unsafe for noisy tiles | default raised to 10 p.e. |
| Earlier designs held the amplifiers at 2.5 V, outside their input range | baseline moved to 1.5 V |

---

## 5. Cost

Estimated from listed part prices and assumed JLC fees. **This is not a quote.**

| Batch | Parts | Boards | Assembly | Ex-works | Landed |
|---|---|---|---|---|---|
| 5 | $68 | $22 | $76 | $167 ($33.30 each) | $45.58 each in Berlin |
| 100 | $975 | $216 | $139 | $1330 ($13.30 each) | $19.94 each in the US with 45 % duty, $13.75 duty-free |

At 100 boards the parts cost $9.75 per board. The largest items are the ESP32-S3 ($3.22), MCP4728 ($1.66), six 10 µF capacitors ($1.22), three
amplifiers ($0.83) and three comparators ($0.75). Tiles, coax, thermistors, the USB supply and the printed stand are extra.

---

## 6. Build one

**Before ordering,** settle the [open questions](#8-open-questions), especially the tile connector, and get a JLC quote.

1. **Order the board.** Generate the files (section 7), then upload `muon3-tri-gerbers.zip`, `bom.csv` and `cpl.csv` from `hw/out/tri/` to JLCPCB:
   4 layers, 1.6 mm, assembly on the top side. Check part rotations in the preview.
2. **Print the stand** from `hw/out/tri/case/` and press the 12 inserts in with a soldering iron.
3. **Check the board on its own,** on USB power with no tile attached: 3.3 V on both supplies, a 1.5 V baseline and 52 to 83 V of bias.
4. **Slide in the wrapped tiles,** then fit the front bars and the rear panel.
5. **Mount the board,** plug in the three coax cables through the slot, connect the thermistors and close the lid.
6. **Calibrate each tile.** In the dark, sweep its threshold: the count rate falls in steps one photoelectron apart. Set the threshold to 10 p.e.
7. **Find the plateau.** Vary the bias around the labelled voltage and pick a point where the coincidence rate barely changes.

Steps 3, 6 and 7 need firmware, which does not exist yet.

---

## 7. Regenerate everything

The board is TypeScript code and the stand is a Python script, so both rebuild from the command line.

```bash
cd hw
bun run tri && bun run tri:drc     # board: Gerbers, BOM, placement, KiCad file → out/tri/
bun run tri:sim                    # supply drop, crosstalk, pulses, bias, dark noise, board heat, plots → out/tri/sim/
bun run tri:case                   # SolidCraft stand → out/tri/case/ (STEP, STL)
bun run tri:cost                   # cost estimate
```

This needs [Bun](https://bun.sh), KiCad 10, SolidCraft, ngspice, and Python 3 with numpy, scipy and matplotlib. The heavier simulations need Linux.
Each script explains its options at the top.

| Simulation | Tool | Script |
|---|---|---|
| Muon rates and tracks | Geant4 | `sim/geant4/stack3.cc`, `sim/geant4/scripts/run_stack3.py` |
| Light in one tile | Geant4 | `sim/geant4/hcal_tile.cc` |
| Pulses, logic, bias | ngspice | `hw/sim/tri_afe.py` |
| Supply drop, crosstalk | ngspice on the routed copper | `hw/sim/tri_traces.py` |
| Dark noise | Monte Carlo in Python | `hw/sim/tri_dark.py` |
| Wi-Fi pickup | openEMS | `hw/sim/tri_rf.py` |
| Board heat | 2-D solver, KiTherm | `hw/sim/tri_thermal2d.py`, `hw/sim/tri_thermal.py` |
| Airflow | OpenFOAM | `hw/sim/tri_airflow.py` |
| Renders of the station | Blender | `hw/case/tri/render.py` |
| Renders of the simulations | Blender | `hw/case/tri/sim_tracks.py`, `hw/case/tri/sim_fields.py`, `hw/case/tri/render_sims.py` |
| Plots and colour bars | matplotlib | `hw/sim/tri_figures.py` |

---

## 8. Open questions

These need a decision or a measurement. The first three could change the board or the stand.

1. **What is the main goal?** Matching the existing network, watching space weather and teaching lead to different tile sizes and spacings.
2. **Which tile shape, and how many are available?** One shape everywhere makes stations comparable. Larger tiles count faster but may not fit a
   220 mm printer.
3. **What connector and wiring do the real tile sensor boards have?** The design assumes U.FL with the bias on the shell.
4. **Where will stations stand, and where does the data go?** This decides Wi-Fi or cable, the enclosure, and the data format and server.
5. **How should air pressure be measured?** The rate depends on it, so it must be recorded. The choices are a sensor on the board or a nearby
   weather station.

**Known risks**

- Tiles that spent time in the beam may be noisy. Measure the dark current of a few before relying on the default threshold.
- U.FL is rated for 60 V AC and this design puts up to 83 V DC on it. That needs a sign-off.
- The fiber loop follows the published design. GSU's own drawings may differ, which would change the light yield.
- The parts search no longer reports stock for many small parts. Only the main chips are confirmed in stock.

---

## 9. Earlier designs and repository map

None of these was built. They are documented in [hw/docs/earlier_designs.md](hw/docs/earlier_designs.md), including the data for all 12 tile shapes.

| Design | In short |
|---|---|
| Rev D | four tiles, one 337 × 40 mm board behind the stack, about $35.57 landed at 100 |
| Bench board | four channels on 150 × 70 mm with an FPGA and many test points |
| Wright layouts | five architectural three-tile stands |

| Path | What is there |
|---|---|
| `hw/src/tri/` | the 3-channel board: circuit, floorplan, labels, build. The shared router and exporters are in `hw/src/` |
| `hw/case/tri/` | the stand, and all render scripts |
| `hw/sim/` | electronics, heat, airflow and radio simulations; `tri_*` belong to this design |
| `hw/docs/` | images used in the documentation |
| `hw/parts/` | one folder per part: footprint and data. Datasheets and 3D models are downloaded on demand |
| `hw/tools/` | parts download, cost model and the Rev D test script |
| `hw/out/` | generated files, not tracked by git |
| `sim/geant4/` | the Geant4 programs and tile shapes |
| `cad/sphenix_hcal/` | sPHENIX tile geometry and the fiber-loop generator |
| `tools/`, `video/`, `figures/` | helper scripts, the project videos and older plots |
| `reference_documentation/` | archived repositories, publications and reviews |

## License

See [LICENSE](LICENSE). Datasheets and 3D models belong to their manufacturers and are downloaded on demand, not redistributed.
