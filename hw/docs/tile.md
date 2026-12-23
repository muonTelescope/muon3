# A moulded tile without fiber, for stations and CubeSats

A design study for 100,000 new tiles. It starts from a tile the group has already tested: **10 × 10 × 1 cm, polished, with a flat divot on top. A 6 × 6 mm light sensor is soldered to a board that sits flush with the tile, the
divot gives it clearance, and the whole tile is wrapped.** Nothing here has been built. The light values are simulated.

![Your tile and the suggested one](tri/tile_section.png)

## Why it suits large numbers

- **No fiber to lay, polish or align.** That was the slowest step of the fiber tile.
- **The board is also the lid,** so sensor, readout and cover go on in one move.
- **Faster pulses.** There is no fiber to spread the light out, so coincidence windows can be shorter.

The cost is light: a sensor on a 10 cm tile sees only a small part of it.

## What the simulation shows

![Light from each version](tri/tile_ideas.png)

| Change to the tested tile | Light, against the tested tile |
|---|---|
| Fill the divot with clear silicone | about 5 times (the model probably flatters this one) |
| Two 3 mm sensors instead of one 6 mm | half |
| Rounded divot instead of flat | 1.2 times |
| 5 mm thick instead of 10 mm | about the same in cast plastic, a quarter less in moulded |
| White wrap instead of mirror film | a third |
| Moulded plastic instead of cast | about 0.4 times |

- **A moulded copy of the tested tile should work,** at 10 to 30 photoelectrons, but with little to spare. Filling the divot raises that to 37 to 111.
- **Use mirror film.** White wrap or a white moulded shell would leave a moulded tile with only 3 to 10.
- **The sensor chip does not work here.** Its cells are far too small for a tile without fiber.

**How far to trust it.** The model is checked against [published tests of small divot tiles](https://www.arxiv.org/pdf/2102.08499): after fitting one scale factor it agrees with nine mirror-film measurements to about 18 %. For a
[15 cm tile with four sensors](https://zenodo.org/records/7704377/files/AIDAinnova-MS33.pdf), whose wrapping I don't know, it is three times too bright. So every value is given as a range from a third of the model to the full model.
The tested tile's sensor was 6 mm wide. Its wrap and divot size are my assumptions: mirror film, 12 mm across and 2 mm deep. The moulded plastic is assumed 30 % dimmer and less clear.

## One tile for both uses

A [1U CubeSat](https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf) is 10 cm wide on the outside, with 8.5 mm rails at the corners, so a 10 × 10 cm tile does not fit inside. Suggested common tile:

| | |
|---|---|
| Size | 90 × 90 × 10 mm, corners cut back about 10 mm for rails and stack rods |
| Plastic | moulded polystyrene scintillator, about 85 g |
| Sensors | two 3 × 3 mm, 45 mm apart, or one 6 × 6 mm in the center; low-voltage type (about 30 V) |
| Coupling | clear silicone in both divots |
| Wrap | die-cut mirror film, then a black layer |
| Board | 90 × 90 mm, on top of the mirror film, which opens only at the sensors; carries readout, thermometer and a test LED |
| Light | two 3 mm sensors: 24 to 71 photoelectrons together. One 6 mm sensor: 46 to 137 |

One mould then serves both uses. It needs a decision between the two sensor layouts:

| | One 6 mm sensor | Two 3 mm sensors |
|---|---|---|
| Light, divot filled | **46 to 137** | 24 to 71 |
| Light, air in the divot | **12 to 37** | too little when moulded |
| If a sensor fails | tile is lost | **tile still works** |
| Pulse speed | slower, because a larger sensor has several times the capacitance | **faster** |
| Noise in orbit | about the same | about the same |
| Cost per tile | about $16 | about $16 |

**For mass-produced ground stations, use one 3 × 3 mm sensor with the divot filled** (next section). **For CubeSats use two of them,** because nobody can repair a tile in orbit.

## Cheapest sensor for ground stations

**A 3 mm sensor in clear silicone sees as much light as a 6 mm sensor behind air:** 10 to 29 photoelectrons against 10 to 30, on a moulded 10 × 10 × 1 cm tile. So the silicone buys a sensor a quarter of the size.

| Sensor | Public price | Light, moulded, divot filled | |
|---|---|---|---|
| **onsemi MICROFC-30035, 3 mm** | **[$12.05 at 3,000](https://www.digikey.com/en/products/detail/onsemi/MICROFC-30035-SMT-TR/9742616)** | **10 to 29** | **cheapest that works** |
| onsemi MICROFC-60035, 6 mm | [$16.78 at 3,000](https://www.digikey.com/en/products/detail/onsemi/MICROFC-60035-SMT-TR/9742618) | 37 to 111 | best light per dollar; works without silicone |
| Broadcom AFBR-S4N66P014M, 6 mm | [$48.11 at 100](https://www.findchips.com/search/fb-r-s) | about as above | too expensive |
| Hamamatsu S13360-1325PE, 1.3 mm | [$13.21 at 850, in 2016](https://arxiv.org/pdf/2002.09830) | 2 to 5 | too little light |
| Joinbon JSP-TP6050, 6 mm | [no public price](https://www.ray-quant.com/en/show-55.html) | about as 6 mm above | ask for a quote |

Large orders should cost far less. The CEPC project expects about [20 RMB, or $3, for a packaged 3 × 3 mm sensor](https://indico.ihep.ac.cn/event/26179/contributions/190445/attachments/90951/118373/RefTDR-cost-feedback_discussion.pdf) in very large numbers, half of it packaging. At 100,000 pieces I assume $2 to 6.

- **Needs three tiles that must all fire.** With so little light the threshold is about 4 photoelectrons. Two tiles alone would give too many false pairs, especially in a warm room.
- **Ask for quotes** from onsemi, Hamamatsu, Broadcom, Joinbon and NDL for 100,000 pieces of 3 × 3 mm, delivered on reels, with the breakdown voltage sorted into narrow groups.

## What space changes

- **Radiation damages the sensors.** In orbit, one mission saw dark current grow by [about 100 µA a year per 6 mm sensor](https://arxiv.org/abs/2205.10506). In another, the energy threshold went from [about 20 to 70 keV in under three and a half years](https://arxiv.org/html/2411.00607v1) in another.
- **Two sensors that must agree tolerate as much damage as one large one,** with half the light. The table shows the photoelectrons needed to keep noise under 100 hits a second. It uses a 20 ns window and starts from
  0.5 million dark counts a second for a 3 mm sensor and 2 million for a 6 mm one.

| Dark counts | One 6 mm sensor, sees 46 to 137 | Two 3 mm sensors, each sees 12 to 35 |
|---|---|---|
| new | 4 | 2 |
| 10 times | 7 | 3 |
| 100 times | 17 | 6 |
| 500 times | 45 | 14 |

Both layouts cope with 100 times the noise. At 500 times both are at their limit. How much a mission collects depends on orbit, shielding and years, and has to be worked out for each one.

- **Other help against damage:** a 2 to 2.5 mm lead-alloy shield behind the sensors, as [GRBAlpha](https://arxiv.org/html/2411.00607v1) used; a cold spot for the sensors; a heater to anneal them now and then.
- **Materials** must lose [no more than 1.0 % of their mass in vacuum](https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf). Use space-grade silicone and black polyimide film, not vinyl tape or hot glue.
- **Heat cycles:** plastic expands several times more than a circuit board, about 0.2 mm at the tile's edge over 60 °C. Fix the board at the center and let soft pads hold the edges.
- **It counts differently up there.** Most hits are protons and electrons, not muons. Three layers can separate particles that pass straight through. A single layer can't.
- **It can log more:** a CubeSat passes through the radiation belts, so the counters need room for much higher rates.

## More improvements

1. **Test LED on every board.** A short flash checks sensor, coupling and gain without opening the tile, on the ground and in orbit.
2. **Snap-fit frame** that presses the board onto the tile, holds the film and blocks light at the edges. No wrapping by hand.
3. **Moulded-in corner posts,** so tiles stack at a fixed distance and need no separate frame.
4. **Digital output from each tile:** a small controller per tile and one cable that chains them. No coax and no high voltage in the cable.
5. **Closer layers.** Tiles 20 mm apart see about 80 pairs a minute at 10 × 10 cm, against 44 at 75 mm.
6. **Automatic test of every tile** with a flash and an hour of muons, with the results stored in the tile's memory.
7. **A 10 mm thick tile takes about 2 minutes to cool in the mould,** a 5 mm tile about 30 seconds. Light is a quarter lower when moulded, so a thinner tile is worth a trial with the divot filled (29 to 86 photoelectrons, moulded). It leaves less energy per muon, so it separates muons from background less well.

## Counting rate

Muon pairs a minute through two level tiles, from a simple model:

| Tile | 20 mm apart | 75 mm apart |
|---|---|---|
| 9 × 9 cm | 64 | – |
| 10 × 10 cm | 81 | 44 |
| 14.7 × 14.7 cm, about today's area | – | 124 |
| 20 × 20 cm, four tiles a layer | – | 268 |

## Cost

| Per 10 × 10 cm tile at 100,000 | Middle estimate | Likely range |
|---|---|---|
| Moulded tile, wrapped | $4.90 | $3.90 to 5.80 |
| Cast, cut, milled and polished tile, wrapped | $19 | $15 to 23 |
| Moulded tile with one 6 mm sensor and board | $16.50 | $12.80 to 20.20 |
| Moulded tile with two 3 mm sensors and board | $15.90 | $12.60 to 19.20 |
| **Moulded tile with one 3 mm sensor and board** | **$11.00** | $9.10 to 12.90 |

For 100,000 tiles that is about **$1.1 million with one 3 mm sensor,** or $1.6 million with either of the others, plus roughly $100,000 for the mould. At today's public price of $12.05 a sensor, the first figure would be about $1.9 million. These are assumed prices, not quotes. I assumed $5 to 14 for a 6 mm sensor and $2 to 6 for a 3 mm one in bulk. The fiber tile came to about $14 for more than twice the area, so per
square centimetre this tile costs more. It wins on simplicity and on fitting a CubeSat.

## Test first

1. Take one of the existing 10 cm tiles and measure its muon signal as it is.
2. Fill the divot with clear silicone and measure again. **This settles the largest uncertainty for a few dollars.**
3. Repeat with mirror film and white wrap, and with two 3 mm sensors.
4. Mill one moulded or extruded polystyrene sample to the same shape and compare.
5. Only then pay for a mould.

For 10 million telescopes, see the [mass-production study](ten-million.md).

## Files

`sim/tile_light/tile_light.cc` follows the light, `check.py` compares it with the published tiles, `ideas.py` makes the tables and plot, and `scan.py` covers all sizes.
