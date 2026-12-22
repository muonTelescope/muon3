# Muon3: a low-cost cosmic-ray muon station

Muons made by cosmic rays high in the atmosphere pass through us all the time. Muon3 counts them with **three stacked scintillator tiles**
and **one small circuit board**, with **an old Android phone as its display and mobile connection**.

**The long-term goal is watching space weather.** Solar storms change how many cosmic rays reach the ground, so a network of steady stations can
support radiation monitoring, and possibly meteorology and other open research. Muon3 is designed for Georgia State University's
[gLOWCOST](https://cosmic.gsu.edu/) network and reuses the scintillator tiles of the sPHENIX experiment's inner hadronic calorimeter.
**That calorimeter holds 6,144 tiles, enough for up to 2,048 stations.**

| | |
|---|---|
| ![The station](hw/docs/tri/hero.jpg) | ![Simulated muons crossing the station](hw/docs/tri/sim_muons.jpg) |

*Left: the station. Right: muon tracks from the Geant4 simulation, drawn in the same CAD model.*

> **Status, 2026-12-22: designed and simulated, not built.** The firmware is written and passes its
> tests in an emulator, but has never run on a real board. There is no hardware measurement. The Android app does not exist yet.
> Every number below is a simulation result or an estimate unless it says otherwise; board prices are [adjusted from JLCPCB quotes](#5-cost). See [open questions](#8-open-questions).

| | |
|---|---|
| Detector | 3 sPHENIX tiles, 7 mm thick, 75 mm apart, each read by one Hamamatsu S12572-33-015P light sensor (SiPM) |
| Tile supply | 512 tiles of each of 12 shapes; one frame design fits them all |
| Board | 79 × 46 mm, 4 layers, black, 178 parts, all on one side, designed in KiCad |
| Phone | Android (modelled: Pixel 4), charged and connected by one USB-C cable. An iPhone fits and charges, but gets no data |
| Other sensors | air pressure, humidity, temperature, tilt, light, three tile thermometers; a port for more |
| Coincidences | in the RP2040's PIO hardware: all seven patterns of three tiles, 120 ns window |
| Storage | 16 MB flash chip: about 12 weeks of one-minute records, read out over USB |
| Radio | none on the board: Wi-Fi and Bluetooth caused trouble before |
| Muon rate, smallest tile | 158 per minute in either adjacent pair, 62 per minute in all three tiles |
| Hourly statistical error | 1.0 % |
| Board cost | about $12.50 each at 100 and $30 each for five, before shipping and tax. Estimated from a JLCPCB quote for the [previous parts list](#5-cost) |
| Frame | 2020 aluminium extrusion, 19 small printed parts, M5 screws |

**Video:** a two-minute [tour for builders](video/station-guide/muon3_station_guide.mp4) with narration.

**Contents:** 1. [How it works](#1-how-it-works) · 2. [The board](#2-the-board) · 3. [Tiles and frame](#3-tiles-and-frame) · 4. [Simulations](#4-simulations) ·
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
5. **Coincidence.** Noise and natural radioactivity usually hit one tile. A muon goes straight through several. The RP2040's PIO, a small
   hardware engine that runs beside the processor, reports which tiles fired within about 0.12 µs of each other. That window is one number in the [program](hw/firmware/coinc.pio), adjustable in 8 ns steps.
6. **Count.** Every event is stored as one of seven patterns (one tile, a pair, or all three), so busy software cannot lose counts.
7. **Store and send.** Every minute the counts and sensor readings go into the flash chip. The phone displays and uploads them.

![Block diagram](hw/docs/tri/board_blocks.png)

---

## 2. The board

![The board](hw/docs/tri/board.jpg)

| Close up | Back, with the test pads |
|---|---|
| ![Close view of the sensors and controller](hw/docs/tri/macro.jpg) | ![Back of the board](hw/docs/tri/board_back.jpg) |

*Rendered from the KiCad files, with every track, via, solder-mask opening and label.*

![What is where on the board](hw/docs/tri/board_map.png)

*Drawn by [hw/kicad/diagram.py](hw/kicad/diagram.py) over KiCad's own picture of the routed board.*

| Block | Part | Why this one |
|---|---|---|
| Tile input ×3 | U.FL jack, about 150 mm of coax | equal short cables; the bias stays inside the closed case |
| Amplifier ×3 | GS8051, 39 kΩ ‖ 4.7 pF | $0.28 and in stock; accepts the 1.5 V baseline on a 3.3 V supply |
| Comparator ×3 | LMV7219 | fast, with built-in hysteresis; one threshold per tile |
| Controller | RP2040 | $0.76 against $3.22 for the ESP32-S3; no radio; its PIO finds the coincidences; can act as USB host |
| Baseline and thresholds | LMV321 buffer and three PWM pins | replaces a $1.66 DAC. Range 0 to 27 p.e., ripple below 0.01 p.e. in simulation |
| Phone port | USB-C, SY6280 power switch, USBLC6 protection | data and up to 1.5 A of charging on one cable |
| Bias | MC34063 boost, set by PWM, 53 to 84 V | quiet, and a firmware crash cannot raise the voltage |
| Bias limit | LMV321 comparator and BSS123 | stops the boost at 91 V (89 to 94 V with part tolerances) with no software; also stops it if the 3.3 V reference is lost |
| Tile trim ×3 | MMBT5551 on each tile's 47 kΩ resistor | lowers that tile's bias by 0 to 5.7 V, to match its sensor |
| Self-test | 1 pF charge injection into each input | tests the whole chain with no tile attached |
| Tile temperature | connector for three thermistors | SiPM gain follows tile temperature, not the board's |
| Storage | W25Q128, 16 MB flash | holds the program and about 12 weeks of data, so no microSD card is needed |
| Air pressure | HP203B | JLCPCB's Economic assembly accepts it. Good for hourly changes, but it may drift 1.5 hPa a year ([comparison](#which-pressure-sensor)) |
| Humidity, temperature | SHT40, next to the case's air inlet | Economic assembly; shows damp and case temperature |
| Tilt | LIS2DW12TR-MS accelerometer | $0.38; records whether the station is level or was moved. Its pins differ from ST's LIS2DW12 |
| Light | LTR-308 | $0.30; shows an open case or a light leak, either of which can cause false counts |
| Converter fuse | resettable, 0.2 A | $0.04; meant to trip if the boost transistor shorts |
| Test pads | 2.54 mm grid on the back | a pin jig can power, program and test a board without cables |
| I²C port | JST-SH, STEMMA QT / Qwiic pinout | plug in more sensors with no board change. A BMP581 barometer there is found and used automatically |

- **Four layers:** signals, an unbroken ground plane, power, signals. The power layer has a separate quiet area under the amplifiers.
- **KiCad 10 checks:** 0 schematic errors, 0 layout errors, 0 unconnected nets, and the layout matches the schematic exactly. The warnings are
  almost all about libraries the command line does not load; the rest are cosmetic, plus two about sensor address pins
  tied straight to a supply.
- **USB ports:** pads, pegs and shell slots follow the maker's drawing. JLCPCB's library has the slots for the shell legs 0.4 mm shorter, so do not swap that footprint in.
- **No vias in solder pads,** so it needs no filled vias.
- **54 different parts,** and all of them allow Economic assembly. Seven values were merged with others already on the board, because JLCPCB charges about $1.55 per different part per order.
- **The bias reaches 84 V, and up to 94 V in a fault.** Keep the case closed when it is powered.
- **A shorted boost transistor** draws 0.5 to 0.7 A in simulation, and the fuse trips at 0.5 A. That is close, so test it on a prototype.

### Setting the bias

SiPMs differ from one another, and their operating voltage rises by about 60 mV per °C. The board handles this in two steps:

1. **One shared supply** sets the voltage for the tile that needs the most. The firmware moves it with the tile thermometers.
2. **Three trims** lower the other tiles one by one. This also evens out tiles whose fiber or sensor is less well aligned.

- **What is measured:** the shared voltage only. Each trim is calculated from its setting, so measure it once per board during calibration.
- **After a damaged tile:** each 10 µA of dark current lowers that tile's bias by about 0.5 V, plus a smaller drop shared by all three.
- **Status:** the correction is written and works in the emulator. The 60 mV per °C is a datasheet value, so check it on a real tile.

### Firmware

![What the firmware does](hw/docs/tri/firmware.png)

| Job | How |
|---|---|
| Count | hardware sorts events into the seven tile patterns, so a busy processor loses none |
| Bias | ramps slowly, follows the tile thermometers, switches off on a fault, and stays off until each tile's voltage is entered |
| Calibrate | test pulses check the electronics; a threshold scan finds the size of one photoelectron |
| Watch the tiles | records how long each tile's muon pulses last, so fading light output shows up over months |
| Store | one record a minute with a checksum; a power cut can only cost the minute being written |
| Talk | plain text messages over USB, to a computer today and to a phone once the app exists |

- **Data format:** the CSV starts with the same 19 columns as the existing iOS app's, then adds this board's extra readings.
- **From a computer:** `hw/firmware/muon3.py download out.csv` reads all stored minutes through the PHONE port. Use a USB-A to USB-C cable.
- **Tested:** 316 checks of the arithmetic, bias control and log on a computer, and 79 checks of the whole program in an emulator with imitated hits, sensors and
  faults. All pass. Three real bugs were found this way and fixed.
- **Not tested:** anything on real hardware, including USB to a real phone.

The [firmware guide](hw/firmware/README.md) covers loading, commands and messages.

### The phone

| Pixel 4 | iPhone 16 |
|---|---|
| ![Pixel 4 on the stand](hw/docs/tri/phone.jpg) | ![iPhone 16 on the stand](hw/docs/tri/iphone.jpg) |

*The screen shows a design image from the existing iOS app.*

The board acts as the USB host and supplies 5 V. The phone sees an *accessory*, using
[Android Open Accessory](https://source.android.com/docs/core/interaction/accessories/protocol). An ordinary app may then talk to it after the user taps
"allow". No rooting is needed, and the phone charges over the same cable.

| | Pixel 4 or another Android phone | iPhone 16 |
|---|---|---|
| Fits the holder | yes | yes |
| Charges from the station | yes, up to 1.5 A | yes |
| Data over USB | yes, by design | **no**: Apple requires accessory makers to join its MFi program |
| App | not written yet | [gLowCost-iOs](https://github.com/muonTelescope/gLowCost-iOs) exists, but it uses Bluetooth, which this board does not have |

- **Not tried on a real phone yet.** Test accessory mode and charging together on a Pixel 4 first.
- **The app should reuse the iOS app's data packet and record format,** so that both apps' data can be combined.
- **What the phone adds:** a screen, a mobile connection, GPS time and position, and on some phones a barometer and magnetometer.
- **Check old phones.** Batteries swell when kept charged and warm. The station can switch charging off, so hold the battery at a middle level.

### Why KiCad

The board used to be TypeScript with a home-made router. That router is gone. The board is now an ordinary KiCad project,
[hw/kicad/station](hw/kicad/station), that anyone can open and edit.

| Option | Verdict |
|---|---|
| **KiCad + [Freerouting](https://github.com/freerouting/freerouting)** | **used.** Free and well known. Routed the current board completely in 38 seconds, 81 with clean-up |
| [tscircuit](https://github.com/tscircuit/tscircuit) | pleasant for writing circuits as code. Given the same circuit and full freedom, it made a board 74 % larger with 382 spacing errors and 2 shorts ([comparison](hw/archive/tscircuit/README.md)) |
| atopile | not tested |

The parts list and hand-chosen placement are in [circuit.py](hw/kicad/circuit.py). Running `hw/kicad/route.sh` **overwrites** changes made
in the KiCad editor, so choose one way of working before editing by hand.

### Sensors for space weather

A solar storm typically changes the muon rate by a few percent or less, and the weather changes it by as much. A station must therefore record the weather too.

| Quantity | Why it matters | Where |
|---|---|---|
| Air pressure | the largest correction: about −0.1 to −0.2 % per hPa for muons, fitted at each site ([−0.14](https://arxiv.org/pdf/1908.00146), [−0.17](https://arxiv.org/pdf/2602.07490) measured elsewhere) | on the board |
| Tile temperature | changes the light sensor's gain | thermistor on each tile |
| Upper-air temperature | also changes the muon rate and **cannot be measured from the ground** | weather-model data, added later |
| Humidity, case temperature | warns of damp and overheating | on the board |
| Tilt | a tilted stack looks at a different part of the sky | on the board |
| Light | a light leak causes false counts | on the board |
| Time | storms are compared between stations | from the phone: GPS or network |

**Considered and left off:**

- **GPS module** (ATGM336H, about $1.70 plus antenna). Only useful for matching single showers between stations; one-minute counts can use the phone's time.
- **Magnetometer** (MMC5603, $0.20). Storms do disturb the Earth's field, but the board's own currents would swamp it. It can go on the I²C port,
  about a metre away.

#### Which pressure sensor?

| | HP203B, on the board | BMP581, for an external board |
|---|---|---|
| Absolute accuracy | ±1.5 hPa | ±0.3 hPa |
| Relative accuracy | ±0.5 hPa | ±0.06 hPa |
| Drift per year | ±1.5 hPa | ±0.1 hPa |
| False change in muon rate from one year's drift | roughly 0.2 % | roughly 0.01 to 0.02 % |
| JLCPCB assembly | Economic | Standard only |

*Datasheet values: [HP203B](https://www.radiomag.com.de/datasheets/hp203b-datasheet.pdf), [BMP581](https://www.bosch-sensortec.com/products/environmental-sensors/pressure-sensors/Bmp581).*

A solar storm lasts hours to days, so the HP203B's slow drift matters little there. It does matter for trends over months. **Stations used for long-term
science should get the external BMP581,** or have their pressure compared with a weather station regularly. A magnetometer can share that external board.

The board warms the air around it, so its temperature and humidity readings describe the case, not the room. For real weather data, put a second
sensor outside on the I²C port.

---

## 3. Tiles and frame

### How many stations the calorimeter can make

The inner calorimeter has 32 sectors, each with 8 rows of 24 tiles: **6,144 tiles, each with its own light sensor**. The 24 tiles of a row are 12 shapes, used
once on each side of the middle, so there are **512 of each shape**. A tile from the other side is the same shape turned over. The 512 is
worked out from the row and the 12 shapes in the geometry files, not quoted from sPHENIX.

| Usable tiles | Stations with three equal tiles | If leftovers are mixed |
|---|---|---|
| all 6,144 | **2,040** | 2,048 |
| 90 % | 1,836 | 1,843 |
| 80 % | 1,632 | 1,638 |
| 50 % | 1,020 | 1,024 |

Shapes and simulated performance, with 75 mm spacing, the default 10 p.e. threshold and no roof. Rates are per minute. "Either pair" is the main
measurement:

| Tile | Front / rear edge, mm | Area, cm² | Rail, mm | Light, p.e. | Adjacent pair /min | Triple /min | Either pair /min | Hourly error | Stations |
|---|---|---|---|---|---|---|---|---|---|
| 01 | 106 / 121 | 216 | 200 | 38 | 110 | 62 | 158 | 1.03 % | 170 |
| 02 | 111 / 126 | 226 | 200 | 37 | 115 | 65 | 165 | 1.00 % | 170 |
| 03 | 106 / 121 | 218 | 200 | 37 | 109 | 61 | 158 | 1.03 % | 170 |
| 04 | 112 / 128 | 229 | 200 | 37 | 117 | 66 | 167 | 1.00 % | 170 |
| 05 | 116 / 132 | 236 | 200 | 37 | 121 | 68 | 173 | 0.98 % | 170 |
| 06 | 120 / 137 | 245 | 300 | 36 | 126 | 73 | 179 | 0.97 % | 170 |
| 07 | 126 / 143 | 257 | 300 | 36 | 133 | 77 | 189 | 0.94 % | 170 |
| 08 | 133 / 151 | 271 | 300 | 36 | 142 | 84 | 201 | 0.91 % | 170 |
| 09 | 140 / 160 | 287 | 300 | 33 | 149 | 88 | 210 | 0.89 % | 170 |
| 10 | 149 / 170 | 305 | 400 | 36 | 161 | 96 | 225 | 0.86 % | 170 |
| 11 | 144 / 164 | 295 | 400 | 36 | 151 | 89 | 214 | 0.88 % | 170 |
| 12 | 187 / 213 | 381 | 400 | 32 | 205 | 125 | 284 | 0.77 % | 170 |

- **Use one shape within a station.** Stations of the same shape can be compared directly. Different shapes need one scale factor each.
- **Little voltage sorting is needed.** The three tiles of a station only have to be within about 5 V of each other. The supply is set for the tile that
  needs the most, and the trims lower the other two.
- **The count comes from the 2017 [design review](https://indico.bnl.gov/event/3387/contributions/9794/attachments/8780/10760/The_sPHENIX_Inner_HCAL.pdf).**
  A Georgia State poster gives 6,360 tiles, which may include spares. Confirm the number, and that the tiles are free to use, with the sPHENIX team.

### One frame for all 12 shapes

![All 12 tile shapes in the same frame](hw/docs/tri/family.jpg)

Every tile has parallel front and rear edges exactly 191 mm apart. Only the slant and width differ. So the frame grips just those two
edges: the posts slide along the rails to the tile's corners, and the clips slide along the posts to any spacing.

| Exploded | Lid off |
|---|---|
| ![Exploded view](hw/docs/tri/exploded.jpg) | ![Lid off, cables plugged in](hw/docs/tri/open.jpg) |

| Part | Quantity |
|---|---|
| 2020 extrusion, 200 mm (4 posts, 2 ties) | 6, for every shape |
| 2020 extrusion, rails | 2: 200 mm for tiles 01–05, 300 mm for 06–09, 400 mm for 10–12 |
| 2020 corner brackets | 8 |
| M5 × 8 button-head screws and slot-6 T-nuts | 33 of each |
| Printed: clips with a stop, plain clips, sensor caps, case base, lid, phone foot, phone hook | 6, 6, 3, 1, 1, 1, 1 |
| M3 heat-set inserts and M3 × 16 screws, for the case | 4 of each |
| U.FL coax, 200 mm (check the length on tiles 10–12) | 3 |

- **Why 2020 and not 1515:** it is easier to find, its brackets come as cheap kits, and it needs one hex key. The weight saved by 1515 does not
  matter here.
- **Everything prints on a 220 mm printer.** The old all-printed stand could not do that for the longer tiles.
- **Checked:** the model was built for all 12 shapes with the Pixel 4 and its holder, and SolidCraft found no colliding parts in any of them. The iPhone 16
  was checked earlier on tiles 01, 04, 07 and 12, with the previous case. Stiffness has not been simulated.
- **The phone** stands on the front left post, the one farthest from the amplifiers. The top hook slides to fit phones up to 76 mm wide and 12 mm deep.

The model is [hw/case/tri/model.py](hw/case/tri/model.py): `TILE=1..12` picks the shape and `PITCH=75` the spacing and `PHONE=pixel4`, `iphone16` or `none` the phone.

---

## 4. Simulations

### Muons through the stack (Geant4)

![Muon rates, spacing and false counts](hw/docs/tri/sim_rates.png)

The rates of all 12 shapes are in the [tile table](#how-many-stations-the-calorimeter-can-make). In short, one station counts 158 to 284 muons per
minute in either pair, which gives an hourly error of 1.0 to 0.8 %. Averaging 100 stations would bring that to about 0.1 %, if each one is
stable and well corrected.

- **The absolute rates are uncertain by about 15 %,** because of the muon flux model. Comparisons between tiles or spacings are more reliable.
- **A concrete roof costs little:** 20 cm removes 0 to 3 %, depending on the tile.
- **At 10 p.e. the triple keeps 99 % of muons on tile 01** and 96 % on tile 12.
- **Closer tiles count more** but accept a wider range of directions. 75 mm is a compromise.
- Light per muon comes from 111 to 175 full optical simulations per tile shape. The rates use a separate, faster simulation of the whole stack.

**Noise sets the threshold.** The right-hand plot shows how often sensor noise alone would fake a pair. A healthy sensor (1 to 2 MHz of dark
counts) is quiet from about 7 p.e. A noisy one, for example after years in the beam (20 MHz), fakes about 7 pairs per
minute at 10 p.e. and almost none at 12. The old logic gates would have let through nearly four times as many.

### Pulses and bias (ngspice), coincidences (PIO model)

![Amplifier pulses, coincidence window and bias range](hw/docs/tri/sim_signals.png)

| Check | Result |
|---|---|
| Pulse height | 4.9 mV per p.e., linear up to 300 p.e. |
| Double counting | none from 1 to 300 p.e. |
| Electronic noise | 0.09 p.e. |
| Threshold error without calibration | 0.74 p.e. (one sigma), so **calibrate every channel** |
| Coincidence window | about ±120 ns; hits up to 104 ns apart always count as one event |
| Wrong patterns | none in 2,100 simulated events |
| Counted at 3,000 hits per second per tile | 99.9 % |
| Smallest pulses | a 10.5 p.e. pulse fires 102 ns later than a typical one, so it still counts. Estimated loss below 0.1 % |
| Threshold setting | 0 to 27 p.e. below the baseline; ripple below 0.01 p.e. |
| Bias range | 53 to 84 V at the supply |
| Bias ripple | 40 to 60 mV at the converter, about 0.001 p.e. after the filters |
| Tile trim | 0 to 5.7 V, about 0.005 p.e. of noise; drifts about 4 mV/°C |
| Bias limit | acts at 91 V; highest peak 95 V with worst tolerances and a stuck driver. Capacitors and transistor are rated 100 V |
| Converter pickup | about 0.3 p.e. in tile 2, about 0.1 p.e. or less in tiles 0 and 1. **No shield needed** at a 10 p.e. threshold |
| Supply drop, from the routed copper | 1 mV to the RP2040; 52 mV from the power input to the phone port at 1.5 A |
| Crosstalk into the inputs | up to 0.9 p.e. on all tiles together, from a trim line beside the test-pulse line. Harmless at 10 p.e., but it could blur single-photoelectron calibration |
| Converter current through the fuse | 7 mA average, 62 mA peak; the fuse holds 0.2 A |

### Heat and airflow

| Board temperature, worst case | Air through the case, worst case |
|---|---|
| ![Heat map of the board](hw/docs/tri/sim_heat.jpg) | ![Air flow through the case](hw/docs/tri/sim_air.jpg) |

Board heat was simulated on the new copper for typical use (0.27 W, phone charging at 0.5 A) and a worst case (1.21 W, phone drawing 2.2 A).

| Board, with 30 °C air inside the case | Typical | Worst case |
|---|---|---|
| Hottest spot on the board | 35 °C | 54 °C |
| Phone power switch chip | 35 °C | 77 °C |
| 3.3 V regulator chip | 41 °C | 73 °C |
| RP2040 chip | 36 °C | 54 °C |

- **Vents help.** In the worst case the air inside averages 18.5 K above the room with vents and 23 K without them. In typical use the board makes a fifth of
  that heat, so the case stays much cooler.
- **So add the two effects.** In a 20 °C room the worst case gives about 38 °C air in the case, and the parts run about 8 °C hotter than in the table.
- **The tiles need their own thermometers.** The board is much warmer than the tiles, so its temperature can't be used to correct SiPM gain.
- **Limits of the airflow model.** It leaves out radiation and heat spreading in the board, so its local hot spots are too hot. Only its averages
  are used here.

### What the simulations changed

| Finding | Change |
|---|---|
| The first amplifier values counted pulses above about 130 p.e. twice | 33 kΩ ‖ 2.7 pF became 39 kΩ ‖ 4.7 pF |
| KiCad found 3.3 V pins landing on the wrong part of the split power layer | the areas no longer overlap, so the router sees the real copper |
| All phone current ran through a few narrow tracks | wide copper areas and parallel vias at the power input and switch |
| The first compact layout cut the phone's 5 V track, leaving one via to carry up to 2.2 A | that track is now laid first, wide and on one layer |
| A trim line beside the test-pulse line put 1.7 p.e. into all tiles | the test-pulse line was moved away: 0.9 p.e. |
| The emulator showed the bias refusing to start right after its voltage was entered | the firmware now updates its plan at once |
| The emulator showed the pressure sensor never being read, because of a leftover bus error | the firmware clears that error after every failed address |
| A 5 p.e. threshold is unsafe for noisy tiles | default raised to 10 p.e. |
| Earlier designs held the amplifiers at 2.5 V, outside their input range | baseline moved to 1.5 V |

---

## 5. Cost

**These quotes are for the previous parts list.** It had a BMP581, AHT20 and ST accelerometer, and no light sensor or fuse. With the current parts I expect
**about $12.50 each at 100** and, because five boards can now use Economic assembly, **about $30 each for five**. Get a new quote before ordering.

**Quoted by JLCPCB on 2026-12-22:** 4 layers, 1.6 mm, lead-free solder finish, parts on the top side, Standard assembly,
every sensor of that version fitted. Prices are in US dollars, ex-works, before shipping, tax and coupons. Nothing was ordered.

| Quote | Boards | Parts | Assembly and fees | Total | Each |
|---|---|---|---|---|---|
| 5 single boards | $13.10 | $65.64 | $133.53 | $212.27 | **$42.45** |
| 100 boards, as 10 panels of 10 | $84.25 | $865.01 | $283.71 | $1232.97 | **$12.33** |

- **Fixed fees dominate small batches:** $81 of the $212 is for loading 52 different parts. The current board has 54.
- **Via holes are 0.3 mm.** JLCPCB charged about $37 more per five boards for 0.25 mm.

**Landed in Germany (estimate).** JLCPCB's DDP shipping means it collects the tax with the order.

| | 5 boards | 100 boards |
|---|---|---|
| Boards, from the quotes | $212 | $1233 |
| UPS Express Saver (DDP), 0.6 kg and 4.7 kg | $30 | $62 |
| German VAT, 19 % | $46 | $246 |
| Carrier's tax-handling fee, €15.70 minimum | $18 | $18 |
| **Total** | **$306, $61 each** | **$1559, $16 each** |

Shipping is read between JLCPCB's prices for nearby weights. Customs duty is not included, because JLCPCB doesn't state a rate for assembled boards. Checkout shows the real figures.
JLCPCB's [tax FAQ](https://jlcpcb.com/help/article/eu-customs-reform-faq) and [customs page](https://jlcpcb.com/help/article/Customs,-Duties-and-Taxes) disagree on who collects VAT above €150, so check that line before paying.

**The 10-board panel** (`bun run tri:panel`) is 174 × 238 mm: 2 × 5 boards, 5 mm rails, tooling holes, fiducials and snap-off tabs kept at least 2.5 mm from large ceramic capacitors.

![Panel of ten boards](hw/docs/tri/panel.png)

**Economic assembly.** The old pressure, humidity and tilt sensors needed Standard assembly or X-ray. Every part on the current list is marked as allowed for
Economic assembly in JLCPCB's parts data. That should save roughly $60 to $70 on an order of five, and little at 100.

**Checking stock automatically:** JLCPCB has an official [API](https://api.jlcpcb.com/) for boards and parts, which you have to apply for. Its pages list no assembly quotes.
tscircuit's free [parts index](https://jlcsearch.tscircuit.com/) needs no account, but has no assembly-type field and misses most of these sensors.

At 100 boards the dearest parts are the 16 MB flash ($1.44), humidity sensor ($1.21), RP2040 ($0.85), three amplifiers ($0.83) and pressure sensor ($0.81).

**Frame:** roughly $25 of metal per station at retail prices, mostly brackets. This is a guess from online listings, and buying for many
stations should cost much less.
Tiles, coax, thermistors, the USB supply, the phone and the frame are extra.

---

## 6. Build one

**Before ordering,** settle the [open questions](#8-open-questions), especially the tile connector.

1. **Order the board.** Generate the files (section 7), then upload `muon3-tri-gerbers.zip`, `bom.csv` and `cpl.csv` from `hw/out/tri/` to JLCPCB:
   4 layers, 1.6 mm, 0.3 mm vias, black solder mask, Economic assembly on the top side for five boards. **Check every pin-1 mark in the placement preview:**
   the four new sensors have not been through it yet. For 100 or more, upload the files from `hw/out/tri/panel/` instead, choose "Panel by Customer"
   (2 × 5), rails "Added by Customer", and "Complete File" for the parts.
2. **Print the parts** from `hw/out/tri/case/` and press the 4 inserts into the case base with a soldering iron.
3. **Load the firmware and check the board on its own,** with no tile attached. The [firmware guide](hw/firmware/README.md) shows how. Look for 3.3 V on both
   supplies and a 1.5 V baseline, then run `muon3.py pulse`: every channel should see the test pulses. With example voltages entered, switch the bias on, compare it with a
   meter, and store the reading with `muon3.py set hv_measured`.
4. **Build the frame.** Bolt the two ties between the rails, then stand the posts on the rails with the screws loose. Fit the clips 75 mm apart, those
   with a stop at the two sharp corners. Slide in the wrapped tiles, push the posts against them and tighten everything.
5. **Mount the case and phone.** Mount the case on the rear post nearest the sensors. Plug in the three coax cables through the slot, connect the thermistors and close the lid.
   Bolt the phone foot and hook to the front left post, and run a USB-C cable from the phone to the port marked PHONE.
6. **Calibrate.** Enter the voltages from the tiles' labels with `muon3.py setup`, switch the bias on and, in the dark, run `muon3.py scan --save`.
   The count rate falls in steps one photoelectron apart, and the firmware keeps each threshold at 10 p.e.
7. **Find the plateau.** Vary each tile's voltage a little around its label and pick a point where the coincidence rate barely changes.

---

## 7. Regenerate everything

The board is a KiCad project written by Python scripts, and the frame is a Python script, so both rebuild from the command line.

```bash
cd hw
bun run tri && bun run tri:drc     # board: schematic, layout, routing, checks; Gerbers, BOM, placement → out/tri/
bun run tri:panel                  # 10-board panel for larger orders → out/tri/panel/
python3 kicad/diagram.py           # the labelled board map, block diagram and firmware diagram
bun run tri:sim                    # supply drop, crosstalk, pulses, bias, dark noise, board heat, plots → out/tri/sim/
bun run tri:case                   # SolidCraft frame → out/tri/case/ (STEP, STL)
bun run tri:cost                   # cost estimate
python3 tools/tile_inventory.py    # tile shapes, rates and station count
```

This needs [Bun](https://bun.sh), KiCad 10, Freerouting 2.6 (see [route.sh](hw/kicad/route.sh)), SolidCraft, ngspice, and Python 3 with numpy, scipy and matplotlib. The heavier simulations need Linux.
Each script explains its options at the top.

| Simulation | Tool | Script |
|---|---|---|
| Muon rates and tracks | Geant4 | `sim/geant4/stack3.cc`, `sim/geant4/scripts/run_stack3.py` |
| Light in one tile | Geant4 | `sim/geant4/hcal_tile.cc` |
| Pulses, thresholds, bias | ngspice | `hw/sim/tri_afe.py` |
| Coincidences | clock-by-clock model of the PIO program | `hw/sim/tri_pio.py`, `hw/firmware/coinc.pio` |
| Bias ripple, limit, trims, faults | Python, step by step; ngspice for the trim | `hw/sim/tri_bias.py`, `tri_limit.py`, `tri_trim.py`, `tri_fuse.py`, `tri_bias_compare.py` |
| Converter pickup and shielding | 3-D electrostatic solve and magnetic dipole | `hw/sim/tri_pickup.py` |
| Supply drop, crosstalk | Python, on the routed copper | `hw/sim/tri_traces.py` |
| Dark noise | Monte Carlo in Python | `hw/sim/tri_dark.py` |
| Radio pickup (earlier ESP32 board) | openEMS | `hw/sim/tri_rf.py` |
| Board heat | 2-D solver, KiTherm | `hw/sim/tri_thermal2d.py`, `hw/sim/tri_thermal.py` |
| Airflow | OpenFOAM | `hw/sim/tri_airflow.py` |
| Renders of the station | Blender | `hw/case/tri/render.py`, with the board from `hw/case/tri/relief.sh` |
| Renders of the simulations | Blender | `hw/case/tri/sim_tracks.py`, `hw/case/tri/sim_fields.py`, `hw/case/tri/render_sims.py` |
| Plots and colour bars | matplotlib | `hw/sim/tri_figures.py` |
| Firmware in an emulator | rp2040js | `hw/firmware/test/emulate.sh` |
| Video | Blender, ffmpeg | `video/station-guide/` |

---

## 8. Open questions

Settled on 2026-12-22: the goal is long-term space weather monitoring, the whole inner calorimeter is the tile source, and air pressure is measured on the board.
The first stations stand indoors in labs and schools, are built by university students and use one used Android model. Data goes to an open server and, in
its own format, to the GSU network. The aim is several hundred stations within about a year of a working prototype. Prototypes will be checked beside a GSU
station, against each other and against neutron monitors.

1. **How many tiles will really be available, and when?** The count above assumes all of them, and other groups may want some.
2. **Do the real sensor boards take a U.FL cable?** They may have a different connector. The design keeps U.FL for now, so each tile may need a small
   adapter or a new sensor board. The public [2017 test board](https://github.com/sPHENIXTileTest/sipmDaughterBoard) used 2 mm pins.
3. **Who runs the open data server, and will GSU accept our records?** The firmware already writes the iOS app's
   columns first, so confirm that GSU can read them.
4. **How much did the beam damage the sensors?** Measure the dark current of a sample from several places before sorting all 6,144.
5. **Which shapes go where?** Large tiles count faster. Matching shapes at paired sites make comparisons easier.
6. **Which phone model?** Phones are cheapest bought used in one batch of a single model. The Pixel 4 stopped at Android 13, so it gets no security updates.

**Known risks**

- **USB accessory mode with charging has not been tried on a real phone,** and the Android app does not exist yet.
- **The firmware has only run in an emulator.** Expect some fixes on the first real board.
- A phone's own radio is now the nearest transmitter, about 0.2 m from the amplifiers. Its effect has not been simulated.
- Tiles that spent time in the beam may be noisy. Measure the dark current of a few before relying on the default threshold.
- U.FL is rated for 60 V AC and this design puts up to 84 V DC on it, 94 V in a fault. That needs a sign-off.
- The fiber loop follows the published design. GSU's own drawings may differ, which would change the light yield.
- **The light sensor sits under the lid,** so it can only show light inside the case, not a leak in a tile's wrapping.
- JLCPCB had every part for 100 boards on 2026-12-22. Stock and prices change, so requote before ordering.

---

## 9. Earlier designs and repository map

None of these was built. They are documented in [hw/docs/earlier_designs.md](hw/docs/earlier_designs.md), including the data for all 12 tile shapes.

| Design | In short |
|---|---|
| Rev D | four tiles, one 337 × 40 mm board behind the stack, about $35.57 landed at 100 |
| Rev E, modular | four small detector boards and an ESP32-S3 + FPGA controller, a snap-fit printed frame, and lamp and planter enclosure ideas |
| Bench board | four channels on 150 × 70 mm with an FPGA and many test points |
| Wright layouts | five architectural three-tile stands |

The complete old branches are kept as Git tags. To look at one, run for example `git switch --detach archive/rev-e-modular`.

| Tag | What it holds |
|---|---|
| `archive/rev-e-modular` | Rev E: board code, FPGA design with tests, unfinished firmware, frame and lamp models. Not in `master` |
| `archive/2026-11-27-wip` | a pointer to an archived version of the `docs` repository. Not in `master` |
| `archive/bench-board`, `archive/tscircuit-board-as-code` | older states of work that is also in the history of `master` |

| Path | What is there |
|---|---|
| `hw/kicad/` | the station board: KiCad project, the scripts that write it, export, 10-board panel and diagrams |
| `hw/archive/tscircuit/` | the same board in tscircuit, as a finished [comparison](hw/archive/tscircuit/README.md). Not for ordering |
| `hw/firmware/` | the RP2040 firmware, its tests, a [guide](hw/firmware/README.md) and `muon3.py` for computers |
| `hw/src/` | circuits of the earlier boards. Their TypeScript router was removed; commit `856340f` can still build them |
| `hw/case/tri/` | the frame and case, and all render scripts |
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
