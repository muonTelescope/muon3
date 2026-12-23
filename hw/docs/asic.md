# Chip concepts and first simulations

An idea for a later generation, not part of the present board. One chip would amplify, time, sample and count the pulses of up to eight tiles. Any small controller could then read finished
events. **Only the input amplifier and one sampling cell have been simulated at transistor level, without layout. Nothing has been laid out or built.**

Three versions are described here:

| | Smaller readout chip | Chip with the light sensor inside | Full readout chip |
|---|---|---|---|
| Suggested for | stations with sPHENIX tiles, for better data rather than lower cost | several hundred thousand new tiles; research | other labs that need waveforms |
| Light sensor | the ones already on the tiles | built in, one chip per tile | separate |
| Channels | 8 | 1 | 8 |
| Process | GF180MCU, open files | a foundry with light-sensor cells, under a secrecy agreement | GF180MCU, open files |
| First chips | $8,000 for 1,000 | €12,000 for 50 | $11,000 for 1,000 |

## Smaller readout chip

It drops everything the stations can do without. It needs about 3.0 to 3.9 mm², so it fits a half slot (5.0 mm²) instead of a full one. A quarter slot has room for only two or three channels.

| Feature | Decision | Why |
|---|---|---|
| Input amplifier, baseline correction | keep | the core of the chip |
| Two thresholds, start and end time | keep | hits, time over threshold, small and large pulses |
| Peak height, with one shared converter | keep | follows each tile's gain |
| Dark-current meter | keep | nearly free; finds light leaks and aging sensors |
| Coincidences, hit and live-time counters, small event memory | keep | lets any controller read the chip slowly |
| Test pulse, thermometer | keep | small, and needed for checks |
| Pause input | keep | one pin; marks counts taken while a radio transmits |
| Ring sampler and a converter per channel | **drop** | about a third of each channel's area and the hardest block. 200 MS/s helps timing, which the stations don't need |
| Bias trim | **drop** | covers too little; the board's trims stay |
| GPS input, muon-decay timing | **drop** | the controller can time both from the hit output |
| Third threshold | **drop** | peak height already covers it |
| Radio, high voltage, processor | stay outside | see below |

**What is lost:** without the sampler the chip can't count single photoelectrons, so calibration has to rely on the muon peak, dark current and temperature.

## Chip with the light sensor inside

![Block diagram of the sensor chip](tri/sensor_chip_blocks.png)

**It is possible.** Several foundries offer cells that detect single photons (SPADs), and DESY has built a [chip that combines them with their readout](https://arxiv.org/html/2402.12305v2). Such cells break
down at about 18 V in DESY's chip, so the 84 V supply would go. Each cell gives a digital yes or no, which removes the amplifier, baseline, peak height and converter too. A tile would need one
low-voltage digital cable.

![Muon efficiency and false pairs](tri/sensor_chip.png)

The simulation scales the present 36 photoelectrons to a chip with 2.4 × 1.2 mm of cells, enough for both fiber ends. Dark counts come from X-FAB's
[announcement](https://www.xfab.com/news/details/article/x-fab-makes-major-enhancements-to-its-180-nm-apd-and-spad-devices-with-boosted-photon-detection-performance-and-increased-active-area):
13 a second per µm², with cells filling 33 % of the area.

| Light detected | Muons seen by one tile, 8 photons needed |
|---|---|
| 8 % | 92 % |
| **12 % (my guess)** | **99.4 %** |
| 17 % | 99.98 % |

The announcement gives 42 % per cell at 405 nm but nothing at the fiber's 500 nm, so the light detected is an assumption.

**Heat is the main risk.** I assumed that dark counts double every 10 °C.

| False pairs a minute, 8 photons needed | Room temperature | 10 °C warmer |
|---|---|---|
| All cells on | 0.7 | 2,300 |
| Noisiest cells off | almost none | 0.01 |

Real pairs come at about 110 a minute. Switching off noisy cells is therefore a must. I assumed that a tenth of the cells make two thirds of the dark counts.

**Cost.** Two joined blocks on X-FAB's shared XH018 run measure 3.12 × 1.52 mm, the size this chip needs. They cost [€12,000 for 50 chips in 2027](https://europractice-ic.com/schedules-prices-2027/),
or €11,200 with the discount, before extra process options and mounting. That is €240 a tile. Larger numbers need a mask set of our own, probably well over $100,000 (a guess).

**Obstacles**

- **The sPHENIX tiles already have sensors.** 6,144 of them come free, so replacing them costs money and hours and gains little.
- **The light-sensor cells may not be offered on the shared run.** They are not in the published list of extra options for XH018. X-FAB has to confirm.
- **The open GF180MCU process has no such cells.** I found no measured ones either. Test cells could go on a test chip, but might not work.
- **The chip has to touch the fiber ends,** so it needs a clear, flat cover instead of an ordinary package.

## Making 100,000 with moulded tiles

**Goal, set on 23 December 2026: 100,000 tiles, enough for about 33,000 three-tile stations. At this number neither custom chip pays for itself. Use bought sensors and ordinary parts.**

| 100,000 tiles, middle estimate | Total | Likely range |
|---|---|---|
| Moulded tiles with fiber, wrapping and mould | $0.90 million | $0.73 to 1.07 million |
| Sensor, readout and mounting | $0.57 million | $0.41 to 0.73 million |
| **Together** | **$1.46 million** | $1.23 to 1.69 million |

This leaves out salaries, shipping, spares, and the station boards, frames and phones. The smaller 8-channel readout chip wouldn't help either: it would replace about $90,000 of amplifier parts and
cost roughly $140,000 to make, before any design work.

New tiles come without sensors, so the choice opens up again. The comparison below covers the electronics on one tile: sensor, readout and mounting. Most prices are ranges I assumed, not quotes.

![Cost per tile against quantity](tri/volume_cost.png)

| Middle estimate per tile | 100,000 tiles | 300,000 tiles | 1 million tiles |
|---|---|---|---|
| Bought sensor, ordinary parts | **$5.60** | **$5.50** | $5.40 |
| Sensor chip, design work free | $5.90 | $3.60 | $2.70 |
| Sensor chip, design work paid | $13.40 | $6.00 | **$3.50** |

- **Break-even** is near 110,000 tiles if the design work is free, and near 360,000 if it is paid for. The likely range of the second figure is 200,000 to 820,000.
- **Bought sensors get much cheaper in bulk.** A CEPC cost review expects [about 20 RMB, roughly $3, for a 3 × 3 mm sensor](https://indico.ihep.ac.cn/event/26179/contributions/190445/attachments/90951/118373/RefTDR-cost-feedback_discussion.pdf).
  A similar onsemi part costs about $23 today in small numbers. A bulk quote is the most useful number to get.
- **Chip prices** assume a mask set of $100,000 to $400,000 and wafers at $2,000 to $5,000, within [published](https://www.tompwservice.com/pricing) [ranges](https://siliconanalysts.com/guide/foundry-engagement).
  One wafer gives roughly 4,000 good chips, so 100,000 chips are only about 25 wafers.

**The chip also sees less light.** With its noisiest cells off and 8 photons needed, compared with a modern bought sensor that detects about 35 % of the light:

| Tile | Sensor chip | Bought sensor |
|---|---|---|
| as bright as today's | 98 % of muons | over 99.9 % |
| 20 % dimmer | 94 % | over 99.9 % |
| 30 % dimmer | 88 % | over 99.9 % |

Moulded polystyrene gives [about 30 % less light than cast scintillator](https://arxiv.org/html/2209.15327). The sPHENIX tiles aren't cast either, so the loss against them may be smaller. It has to be measured.

### The tile (fiber version)

A [tile without fiber](tile.md), with the sensor facing the plastic, is simpler to make and is now the preferred starting point.

- **Moulding is proven for small tiles.** CALICE and others mould 3 to 6 cm tiles by the thousand. A tile of 15 × 15 cm needs a moulding trial, because thick plastic shrinks unevenly.
- **Keep the fiber.** Without one, light falls off roughly with [the square root of the tile's area](https://www.arxiv.org/pdf/2102.08499). A
  [15 × 15 cm tile read directly](https://zenodo.org/records/7704377/files/AIDAinnova-MS33.pdf) needed four 6 × 6 mm sensors, 50 times the area of the chip's cells, for 230 photoelectrons.
- **Use one square shape,** with the fiber groove, sensor pocket and alignment pins moulded in. Stations no longer need twelve calorimeter shapes.
- **Cost:** about $6 to $10 a tile, plus roughly $50,000 to $140,000 for the mould. Laying the fiber and wrapping are the largest part, at $2 to $5. All assumed, except the fiber, which starts from a
  [2019 quote of $1.08 to $2.59 a metre](https://hallaweb.jlab.org/experiment/PVDIS/SoLID/EC/meetings/20200730/JLAB-082319.pdf).

**The assembly work costs as much as the sensor,** so simplifying it saves more than a custom chip would.

### Suggested route

1. Mould a trial tile and measure its light with a bought sensor.
2. Get quotes for 100,000 sensors from several makers.
3. Build the first 1,000 to 10,000 with a bought sensor and ordinary parts on a small board in each tile.
4. Look at a sensor chip again only if the goal grows to several hundred thousand tiles, or a chip group wants to design it as research.

## Full readout chip

The version with every feature discussed. Everything from here on describes it.

![Block diagram](tri/asic_blocks.png)

### Choices made

| Question | Choice (23 December 2026) |
|---|---|
| Channels | 8, on a full wafer.space slot |
| Ring sampler | adjustable, up to 1 billion samples a second (GS/s) |
| Users | the muon stations and other labs |
| Design | our own group, with open tools |
| First step | simulate one channel. **Done, see below** |
| Left off the chip | high voltage, radio, processor |

### Specification

| Block | Target | Basis |
|---|---|---|
| Process | GF180MCU, 3.3 V and 5 V supplies | open design files |
| Input | sensors around 320 pF, about 37 Ω | simulated |
| Range | 1 to 800 photoelectrons (p.e.), proportional within 2 % | simulated |
| Noise | 0.66 p.e. at any instant; 0.19 p.e. after summing 60 ns of samples | simulated |
| Dark current | works up to 100 µA per tile, and measures it | working: simulated. Meter: to design |
| Fine bias trim | about 1.4 V on a typical chip, 1.1 V on the fastest or slowest | simulated |
| Gain | adjustable for other sensors | to design |
| Thresholds | 3 per channel, with automatic baseline correction | to design |
| Ring sampler | 2 banks of 256 cells per channel, 50 MS/s to 1 GS/s. The banks can be joined | one cell simulated |
| Converter | 12 bits, 1 MS/s, one per channel | to design |
| Peak hold | pulse height without reading the waveform | to design |
| Coincidences | any choice of tiles, adjustable window, random-coincidence count, live time | logic, to design |
| Second pulse | caught within about 10 µs, for muon decays | logic, to design |
| Event memory | about 64 events from three tiles: time, tiles, height, width, charge. Waveform on request | needs 2 KB; see the area estimate |
| Outside signals | GPS pulse in; pause during radio transmissions | logic, to design |
| Self-checks | test pulse, temperature, stuck channel | to design |
| Controller link | SPI and two interrupt lines | logic, to design |
| Power | 12 mW per channel for the amplifier; the whole chip perhaps 0.2 to 0.3 W | amplifier simulated, rest a guess |

### What the simulation shows

![Timing, pulse and trim range](tri/asic_plots.png)

1. **Sampling at 200 MS/s is enough for sPHENIX tiles.** Timing then reaches 0.8 ns for a typical muon and stays there up to 4 GS/s, because the fiber releases its light over about 9 ns.
   The 1 GS/s setting is for other labs' faster detectors.
2. **Single photoelectrons should be countable,** which allows automatic calibration. This needs the summed samples: at any one instant the noise is too high. The present board is quieter at
   any instant, because it is much slower.
3. **The on-chip trim can't replace the board's.** It covers 1.1 to 1.4 V; the board covers 5.7 V. Tiles would have to be sorted into groups, or the high-voltage trims stay.
4. **A sampling cell follows its input in under 0.5 ns,** fast enough for 1 GS/s if several cells track at once. Opening its switch shifts the stored voltage by −6 to +23 mV,
   depending on the level. The shift is smooth, so calibration can remove most of it.
5. **Leakage from the cells is unknown.** The models show almost none, and no change with temperature, which is not believable. A test chip has to measure it.

The amplifier was checked at five process corners and at 0, 27 and 60 °C. With the trim at 3 V, the summed noise stays between 0.19 and 0.24 p.e.

**Not simulated:** layout, pads and protection, differences between neighboring transistors, noise between channels, the sampling clock, and the driver for the sampling cells.

### How many channels fit

A full slot leaves 12.9 mm² for circuits. Memory size comes from the open memory layout; most other areas are my assumptions.

| Sampler, per channel | One channel | Half slot, 5.0 mm² | Full slot, 12.9 mm² |
|---|---|---|---|
| none | 0.44–0.64 mm² | 5–7 | 17–25 |
| 2 × 128 cells | 0.53–0.78 mm² | 4–6 | 14–20 |
| **2 × 256 cells** | **0.63–0.92 mm²** | **2–4** | **11–16** |
| 2 × 512 cells | 0.82–1.20 mm² | 2–3 | 8–12 |
| 2 × 1024 cells, like two DRS4 banks | 1.20–1.76 mm² | 0–1 | 5–7 |

Eight channels with 2 × 256 cells need about 7.3 to 9.7 mm². That leaves room for blocks that come out larger than planned. A quarter slot (1.7 mm²) can't hold even the shared blocks.

**Reading out:** converting 256 samples takes 0.26 ms. Sending all eight waveforms over a 20 MHz SPI link takes about 1.2 ms. The second bank keeps recording meanwhile, so at a few
coincidences a second almost nothing is lost.

#### Compared with DRS4

| | DRS4 | This chip |
|---|---|---|
| Channels | 9 | 8 |
| Cells per channel | 1024 | 512 |
| Speed | 0.7 to 5 GS/s, 6 for selected chips | 0.05 to 1 GS/s |
| Converter, thresholds, coincidences | outside | inside |

DRS4 figures are from its [datasheet](https://dpnc.unige.ch/~bravar/exp/DRS/DRS4_rev09.pdf).

### Cost and time

| | |
|---|---|
| One run: [full slot](https://wafer.space/price), 1,000 chips on tiny boards | $8,000 + $1,500 + $1.50 each = **$11,000** |
| Two runs and test boards | about $25,000 to $35,000 (estimate, no salaries) |
| Time to a working chip | about two years or more for a first analog design (estimate) |

It would not make stations cheaper. All the sPHENIX tiles make about 2,040 stations, and the chip replaces only a few dollars of parts in each.

## Next steps

1. Measure real tiles on the five boards: pulse shape, dark current and spread of bias voltages. These numbers set the specification.
2. Add the thresholds, baseline correction and peak hold to the simulation, with random differences between transistors.
3. Lay out one channel of the smaller chip and simulate it again with its wiring.
4. Make a small test chip with one channel before paying for a half slot. Spare corners could hold a few sampling cells and experimental light cells.

## Files

| | |
|---|---|
| `hw/sim/asic_sampling.py` | timing against sampling speed, and the area estimate |
| `hw/sim/asic_channel.py` | amplifier and sampling cell with the foundry's transistor models |
| `hw/sim/asic_figure.py` | plots for the full chip |
| `hw/sim/volume_cost.py` | cost per tile at volume, light from moulded tiles |
| `hw/sim/sensor_chip.py` | built-in light sensor: muons seen, false pairs; area of the smaller chip |

The channel simulation needs ngspice 46 and the [GF180MCU models](https://github.com/fossi-foundation/globalfoundries-pdk-libs-gf180mcu_fd_pr).
