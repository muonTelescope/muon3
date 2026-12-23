# Ten million telescopes with four panels

A thought experiment with numbers: what would the design look like, and cost, if every step were automated? Ten million telescopes need **40 million panels.** Nearly all prices are my assumed ranges, not quotes, so the total
could easily be off by half.

## Result

**About $24 for each telescope, delivered: roughly $240 million in all.** The assumed ranges give $22 to 27, but they do not cover surprises.

![Where the money goes](tri/mass_cost.png)

## The best panel

I compared 90 combinations of panel size, thickness and sensor size, all moulded, with the divot filled with silicone and at least 8 photoelectrons at the cautious end of the [light model](tile.md).

| Panel | Thickness | Sensor | Cost per telescope | Muons a minute through all four | Cost per muon a minute |
|---|---|---|---|---|---|
| 5 cm | 5 mm | 2 mm | $19 | 7 | $2.80 |
| 7.5 cm | 10 mm | 2 mm | $21 | 23 | $0.90 |
| **10 cm** | **5 mm** | **3 mm** | **$24** | **52** | **$0.47** |
| 15 cm | 5 mm | 6 mm | $43 | 147 | $0.29 |
| 20 cm | 7 mm | 6 mm | $51 | 292 | $0.17 |

Panels are 20 mm apart, 60 mm from first to last. **10 cm is the best size for a small, cheap unit. For the most muons per dollar, make fewer and larger ones:** a 20 cm telescope costs twice as much and counts over five times as many.

## Why four panels help

- **Any three of four can count as a muon.** At the cautious light level each panel sees 95 % of muons, which gives about 98 % with three of four, against 80 % if all four must fire.
- **Each panel checks the others.** When three fire, the fourth should too, so the telescope measures its own efficiency all the time.
- **Cheap sensors become usable.** Random noise almost never hits three or four panels at once, even at 40 °C. With only two panels, the same sensors at the same threshold would give more false pairs than muons.
- **Rough direction,** from which panels fired.

## Whole system

| Part | Choice at this scale |
|---|---|
| Panel | moulded polystyrene scintillator, 100 × 100 × 5 mm, divot and corner posts moulded in |
| Sensor | 3 × 3 mm, about 30 V, in clear silicone |
| Wrap | die-cut mirror film with a black outer layer, closed by the panel's own small board |
| Readout | one custom 4-channel chip: amplifiers, thresholds, pulse width, coincidences, bias control |
| Controller | Wi-Fi microcontroller such as the [ESP32-C3, about $1.12 at 1,000](https://www.lcsc.com/product-detail/microcontrollers-mcu-mpu-soc_espressif-systems-esp32-c3_C2838500.html) |
| Extra sensors | pressure and temperature, needed to correct the counts |
| Power | USB-C, about 0.7 W |
| Case | two moulded shells, four panels slide in, no screws |

- **No phone.** Setup runs in a web page. A cellular version adds a module, which costs [$15 or more at western distributors](https://www.mouser.com/c/rf-wireless/wireless-modules/cellular-modules/?m=Quectel), plus a data plan.
- **Wi-Fi has caused noise before.** Send once an hour and ignore hits during the burst, a fraction of a second.
- **A custom readout chip pays here.** It costs about $1 per telescope including design, against several dollars of ordinary parts.
- **Light sensor and readout on one chip comes out about equal** ($24.50 a telescope). Its cells catch less light, so it needs about 2.6 times the silicon. Bought or licensed sensors carry less risk.

## Making them

At 85 % running time, two years of production means **45 panels and 11 telescopes every minute,** day and night.

1. **Mix and mould.** 2,100 tonnes of plastic. A 5 mm panel cools in about 33 s, so two or three machines with 16-cavity moulds are enough.
2. **Inspect** each panel by camera, with no polishing or machining.
3. **Dispense silicone,** place the panel board with its sensor, fold the film, close.
4. **Flash test** every panel with a light pulse, and store its gain in the telescope's memory.
5. **Stack** four panels and the main board into the case, and snap it shut.
6. **Muon test,** 30 minutes on a conveyor or rack with power, about 340 telescopes at a time.
7. **Pack and ship** by the pallet to regional centers.

| Needed in total | Amount | Concern |
|---|---|---|
| Plastic | 2,100 t | none, a common material |
| PPO, the main light-making additive | about 21 t | **supply unknown; ask makers early** |
| Mirror film | about 1 km² | price and supply need a quote |
| Sensor wafers, 200 mm | about 15,000 | small beside the [7.9 million a month](https://www.semi.org/zh/products-services/market-data/200mm-fab-outlook) made worldwide, but only a few makers have the process |

## What makes it cheaper

1. **Cheaper sensors,** $5 of the $24. A smaller sensor needs more light, so moulded plastic quality matters.
2. **Ship boxes of 20 to schools** instead of one to each home: saves perhaps $3.
3. **Leave out the power supply** and use any USB port: saves about $1.35.
4. **Cheaper mirror film,** $1.76. White wrap costs less but loses too much light.

Together these could bring it near **$17 to 19.**

## Running it

- **Data:** 160 bytes a minute from each adds up to about 840 TB a year. That is manageable, and hourly uploads keep the servers small.
- **Power:** about 7 MW for all of them.
- **Updates, support and lost units** will probably cost more over ten years than the data storage.

## Is ten million sensible?

**Not for space weather alone.** 1,000 of these telescopes already count about 52,000 muons a minute, which is a 0.4 % measurement every minute. After that, pressure, temperature and calibration limit the result, not the number of
muons. A few thousand well-placed, well-calibrated telescopes would do most of that science. Ten million only makes sense for something that needs one in every school or neighborhood, such as teaching, or very local maps of the air.

## Could they be satellites?

**No, not ten million. They would destroy each other and everything else in low orbit.** There are about [15,800 working satellites](https://newspaceeconomy.ca/2026/11/22/esa-orbital-census-november-2026/) today, so this would be over 600 times as many.

| 10 cm satellites, 500 to 600 km up, none steering | Collisions among themselves a year |
|---|---|
| 1,000 | 0.0002 |
| 10,000 | 0.02 |
| 100,000 | 2 |
| 1 million | 160 |
| **10 million** | **about 16,000, or 43 a day** |

A large broadband satellite in the same layer would be hit about once a year. This is a simple gas model of the first year. It leaves out the debris from each collision, which would make things much worse.

| Cost of 10 million at 1 kg each, 10,000 t | |
|---|---|
| Satellites, at an assumed $100 to 400 each | $1 to 4 billion |
| Launch at about [$3,000 a kg](https://orbitalradar.com/space-economy/launch-cost-trends), today's large rocket | $30 billion, almost 600 launches |
| Launch at the [$200 a kg hoped for from Starship](https://www.orbitalintel.org/launch/starship-launch-cost/) | $2 billion, about 100 launches |

They would also fall back and need replacing every few years.

**What one satellite sees:** four 9 cm panels would count very roughly 300 to 1,000 particles a minute outside the radiation belts, against about 50 on the ground. Most are protons arriving from space, seen before the atmosphere changes
them, so each satellite is worth much more than a ground telescope. The particle intensity here is my assumption.

**What I would do instead:**

1. **One CubeSat** to prove the tile, then **20 to 100** in several orbits. That already covers all latitudes several times a day.
2. **Put the detector on other people's satellites.** A few hundred grams on part of a large constellation gives thousands of points with no new objects in orbit.
3. **Keep the large numbers on the ground** and compare both. Space shows what arrives, the ground shows what gets through.

The numbers come from `hw/sim/orbit_swarm.py`.

## Route

| Step | Quantity | What to use |
|---|---|---|
| Prove the panel | 10 | your existing tiles, machined samples |
| Pilot | 1,000 | trial mould, bought sensors, ordinary parts |
| First product | 100,000 panels | one production mould, bought sensors |
| Scale up | 1 million telescopes | custom readout chip, first automated line |
| Full scale | 10 million telescopes | second line, long-term sensor and film contracts |

Each step should pay for itself before the next. The script is `hw/sim/mass_cost.py`, using light from `sim/tile_light/scan.py`.
