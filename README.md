# Muon3: a low-cost cosmic-ray muon station

Muons made by cosmic rays high in the atmosphere pass through us all the time. Muon3 counts them with **three stacked scintillator tiles**, **one small
circuit board** and **an old Android phone** as its screen and internet connection.

**The long-term goal is to watch space weather.** Solar storms change how many cosmic rays reach the ground, so a network of steady stations can support
radiation monitoring, and possibly meteorology and other open research. Muon3 is designed for Georgia State University's
[gLOWCOST](https://cosmic.gsu.edu/) network. It reuses the scintillator tiles of the sPHENIX experiment's inner hadronic calorimeter, which holds
**6,144 tiles, enough for up to 2,048 stations**.

| | |
|---|---|
| ![The station](hw/docs/tri/hero.jpg) | ![Simulated muons crossing the station](hw/docs/tri/sim_muons.jpg) |

*Left: the station. Right: muon tracks from the Geant4 simulation, drawn in the same CAD model.*

> **Status, 23 December 2026: designed and simulated, not built.** The board files are ready to order (REV 0.2 DEV). The firmware passes its tests in an
> emulator but has never run on a real board. The Android app and the data server do not exist yet. **Every number here is a simulation result or an estimate
> unless it says otherwise.** Prices come from [JLCPCB quotes](#7-cost).

### At a glance

| | |
|---|---|
| Detector | 3 sPHENIX tiles, 7 mm thick, 75 mm apart, each read by one Hamamatsu S12572-33-015P light sensor (SiPM) |
| Muon rate, smallest tile | 158 per minute in either adjacent pair, 62 per minute in all three |
| Hourly statistical error | 1.0 % for one station |
| Coincidences | all seven patterns of three tiles, sorted in hardware, 120 ns window |
| Board | 79 × 46 mm, 4 layers, 190 parts on one side, KiCad |
| Board price | **$33.06** each for five green boards, $23.75 for ten; about $12 each for 100 black ones. Before shipping and tax |
| Phone | Android, charged and connected by one USB-C cable. An iPhone fits and charges, but gets no data |
| Other sensors | air pressure, humidity, temperature, tilt, light, three tile thermometers, and a port for more |
| Storage | about 12 weeks of one-minute records on the board |
| Radio | none on the board, because Wi-Fi and Bluetooth caused trouble before |
| Frame | aluminium extrusion, 19 small printed parts, M5 screws; one design for all 12 tile shapes |

**Contents:** 1. [How it works](#1-how-it-works) · 2. [The board](#2-the-board) · 3. [Firmware, phone and data](#3-firmware-phone-and-data) ·
4. [Weather sensors](#4-weather-sensors) · 5. [Tiles and frame](#5-tiles-and-frame) · 6. [Simulations](#6-simulations) · 7. [Cost](#7-cost) ·
8. [Build one](#8-build-one) · 9. [Regenerate everything](#9-regenerate-everything) · 10. [Open questions and risks](#10-open-questions-and-risks) ·
11. [Earlier designs and repository map](#11-earlier-designs-and-repository-map)

**Just want to…** order the board? [Section 8](#8-build-one). Use the software? [Firmware guide](hw/firmware/README.md). Read the circuit?
[Schematic (PDF)](hw/docs/tri/schematic.pdf). Know what could go wrong? [Section 10](#10-open-questions-and-risks).

---

## 1. How it works

![Light in one tile, simulated in Geant4](hw/docs/tri/sim_photons.jpg)

*One muon in tile 01. Only a small sample of the light is drawn: about 1 in 200 of the blue photons and 1 in 12 of the green ones.*

1. **Flash.** A muon crossing a tile leaves about 1.5 MeV and makes roughly 13 000 blue photons.
2. **Collection.** A looped optical fiber absorbs some of that light, re-emits it as green light and guides it to the SiPM. On average 32 to 38 photons
   are detected, depending on the tile shape. These are called **photoelectrons (p.e.)**.
3. **Pulse.** An amplifier turns each photoelectron into 4.9 mV, so a typical muon gives a pulse of about 180 mV.
4. **Decision.** A comparator fires when the pulse passes the threshold, 10 p.e. by default. That is high enough to ignore the sensor's own noise.
5. **Coincidence.** Noise and natural radioactivity usually hit one tile. A muon goes straight through several. The controller (RP2040) has small hardware
   engines beside its processor, called PIO. They report which tiles fired within about 0.12 µs of each other. The window is one number in
   [coinc.pio](hw/firmware/coinc.pio), adjustable in 8 ns steps.
6. **Count.** Each event is stored as one of seven patterns: one tile, a pair, or all three. Busy software cannot lose counts.
7. **Store and send.** Once a minute, the counts and sensor readings go into the flash chip, ready to be read out over USB.

![The path of a pulse through one channel](hw/docs/tri/channel.png)

![Block diagram of the board](hw/docs/tri/board_blocks.png)

### What a solar storm would look like

![Simulated example of a solar storm in the muon rate](hw/docs/tri/sim_storm.png)

*This is an invented example, not data: a 3 % dip that recovers over days, with the counting noise expected for tile 01.*

One station shows such a storm only after averaging over several hours. A hundred stations show its shape hour by hour. The example leaves out weather effects and
differences between stations, which must be corrected first. That is why the station also measures [pressure and temperature](#4-weather-sensors).

---

## 2. The board

![The board, front](hw/docs/tri/board.jpg)

| Close up | Back, with the test pads |
|---|---|
| ![Close view of the sensors and controller](hw/docs/tri/macro.jpg) | ![Back of the board](hw/docs/tri/board_back.jpg) |

*Rendered from the KiCad files, with every track, via, solder-mask opening and label. These show REV 0.1.*

**REV 0.2 DEV is the version to order.** It has the same circuit, tracks and parts as REV 0.1, with new printing: a grid on the back that lines up with the test pads, and labels that say what each part does.
Part numbers such as U12 are no longer printed, so use the board map below to find them. The first five boards will be green, not black as shown.

| REV 0.2 front | REV 0.2 back |
|---|---|
| ![REV 0.2 front](hw/docs/tri/silk_grid_front.jpg) | ![REV 0.2 back](hw/docs/tri/silk_grid.jpg) |

![What is where on the board](hw/docs/tri/board_map.png)

**Design files:** [REV 0.2 board](hw/kicad/next) · [KiCad project with schematic, REV 0.1 printing](hw/kicad/station) · [schematic (PDF)](hw/docs/tri/schematic.pdf) · [parts and placement as code](hw/kicad/circuit.py)

<details>
<summary><b>Every block, its part, and why it was chosen</b></summary>

| Block | Part | Why this one |
|---|---|---|
| Tile input ×3 | U.FL jack, bias on the sleeve | matches the cables on the real tiles |
| Amplifier ×3 | GS8051, 39 kΩ ‖ 4.7 pF | $0.28 and in stock; accepts the 1.5 V baseline on a 3.3 V supply |
| Comparator ×3 | LMV7219 | fast, with built-in hysteresis; one threshold per tile. A capacitor and a resistor (100 nF, 10 kΩ) pass only the pulses, so steady dark current cannot hold it on |
| Controller | RP2040 | $0.76 against $3.22 for the ESP32-S3; no radio; its PIO finds the coincidences; can act as USB host |
| Baseline and thresholds | LMV321 buffer and three PWM pins | replaces a $1.66 DAC. Range 0 to 27 p.e., ripple below 0.01 p.e. in simulation |
| Phone port | USB-C, SY6280 power switch, USBLC6 protection | data and up to 1.5 A of charging on one cable |
| Bias | MC34063 boost, set by PWM, 53 to 84 V | quiet, and a firmware crash cannot raise the voltage |
| Bias limit | LMV321 comparator and BSS123 | stops the boost at 91 V (89 to 94 V with part tolerances) with no software; also stops it if the 3.3 V reference is lost |
| Tile trim ×3 | MMBT5551 on each tile's 47 kΩ resistor | lowers that tile's bias by 0 to 5.7 V, to match its sensor |
| Self-test | 1 pF charge injection into each input | tests the whole chain with no tile attached |
| Tile temperature | connector for three thermistors | SiPM gain follows tile temperature, not the board's |
| Storage | W25Q128, 16 MB flash | holds the program and about 12 weeks of data, so no microSD card is needed |
| Air pressure | HP203B | JLCPCB's Economic assembly accepts it. Good for hourly changes, but it may drift 1.5 hPa a year ([comparison](#4-weather-sensors)) |
| Humidity, temperature | SHT40, next to the case's air inlet | Economic assembly; shows damp and case temperature |
| Tilt | LIS2DW12TR-MS accelerometer | $0.38; records whether the station is level or was moved. Its pins differ from ST's LIS2DW12 |
| Light | LTR-308 | $0.30; shows an open case or a light leak, either of which can cause false counts |
| Converter fuse | resettable, 0.2 A | $0.04; meant to trip if the boost transistor shorts |
| Debug port | bare Tag-Connect TC2030-NL footprint | no part to buy or fit; a debugger clips on in seconds ([how](#debug-port)) |
| Tile lights ×3 | one green LED per tile | each flashes when its tile takes part in a coincidence |
| Test pads | 2.54 mm grid on the back | a pin jig can power, program and test a board without cables |
| I²C port | JST-SH, STEMMA QT / Qwiic pinout | plug in more sensors with no board change |

</details>

![The four copper layers](hw/docs/tri/layers.png)

- **KiCad checks:** 0 schematic errors, 0 layout errors, 0 unconnected nets, and the layout matches the schematic. The remaining warnings were reviewed:
  they are about library lookups, cosmetics, and two sensor address pins tied straight to a supply.
- **54 different parts,** few enough to keep the loading fee down: JLCPCB charges about $1.55 per different part per order.
- **USB footprint:** pads, pegs and shell slots follow the maker's drawing. JLCPCB's own library has the shell slots 0.4 mm too short, so don't swap it in.

> **High voltage.** The bias reaches 84 V, and up to 94 V in a fault. It sits on the *outside* of the tile connectors. Keep the case closed when the board is powered.

### Bias voltage

SiPMs differ from one another, and their operating voltage rises by about 60 mV per °C. The board corrects both:

1. **One shared supply** follows the tile that needs the most voltage. The firmware adjusts it using the tile thermometers.
2. **Three trims** lower the other tiles by 0 to 5.7 V each. They also even out tiles whose fiber or sensor is less well aligned.

A separate comparator stops the supply at 91 V without any software (89 to 94 V with part tolerances). A resettable fuse is there for a shorted transistor,
but its margin is small: the fault draws 0.5 to 0.7 A in simulation and the fuse trips at 0.5 A. **Test that on a prototype.**

- **Only the shared voltage is measured.** Each trim is calculated from its setting, so check it once per board with a meter.
- **A damaged tile pulls its own bias down** by about 0.5 V per 10 µA of dark current, plus a smaller drop shared by all three.
- **The 60 mV per °C is a datasheet value.** Check it on a real tile.

### Three identical channels

One channel was routed on its own and copied twice. Every track, via and part sits at the same offset from its tile connector, and
[check_cells.py](hw/kicad/check_cells.py) compares the three after each build. Two differences remain: channel 0 is the end of the bias and test-pulse lines, and
each channel sits at a different distance from the bias converter.

The channels are 15.24 mm apart. The group's 2020 [8-channel board](https://github.com/muonTelescope/mppcInterface) packs them at 4.8 mm, but with 12 parts each
instead of 27. Here, each channel has its own comparator, threshold, bias trim and test pulse.

### Debug port

![Tag-Connect cable from above, retaining clip from behind](hw/docs/tri/tagconnect.jpg)

*Plug and clip modelled from Tag-Connect's drawings.*

The port is a bare Tag-Connect footprint, so it adds no part to the board. The plug goes in from the front, and a clip on the back holds it.

- **Buy once:** the [TC2030-CTX-NL cable](https://www.tag-connect.com/?p=85) and the
  [TC2030-CLIP](https://www.tag-connect.com/product/tc2030-clip-retaining-clip-board-for-tc2030-nl-cables), sold in threes.
- **With a Raspberry Pi Debug Probe:** adapt its 3-pin plug to the cable's small 10-pin plug. Connect SWCLK, SWDIO and GND.
- **Power the board through 5V IN.** The port's 3.3 V pin is for sensing only.
- **In the case:** take the lid off for the plug. The case back has a window for the clip.

Loading firmware needs none of this. Use USB, or the test pads on the back in a pin jig.

---

## 3. Firmware, phone and data

![Where the data goes](hw/docs/tri/network.png)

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

- **From a computer:** `hw/firmware/muon3.py download out.csv` reads all stored minutes through the PHONE port, using a USB-A to USB-C cable.
- **Data format:** the CSV starts with the same 19 columns as the group's iOS app, then adds this board's extra readings.
- **A missing tile is fine.** Mark it as absent, and the other two can still be calibrated and used.
- **Tested:** 445 logic checks on a computer, and 121 checks of the whole program in an emulator with imitated hits, sensors and faults. All pass.
- **Not tested:** anything on real hardware, including USB to a real phone.

The [firmware guide](hw/firmware/README.md) covers loading, commands, status lights and messages.

### The phone

| Pixel 4 | iPhone 16 |
|---|---|
| ![Pixel 4 on the stand](hw/docs/tri/phone.jpg) | ![iPhone 16 on the stand](hw/docs/tri/iphone.jpg) |

*The screen shows a design image from the group's existing iOS app.*

The board powers the phone and appears to it as a USB *accessory*, using
[Android Open Accessory](https://source.android.com/docs/core/interaction/accessories/protocol). An ordinary app can then talk to it once the user taps
"allow". The phone needs no rooting and charges over the same cable.

| | Pixel 4 or another Android phone | iPhone 16 |
|---|---|---|
| Fits the holder | yes | yes |
| Charges from the station | yes, up to 1.5 A | yes |
| Data over USB | yes, by design | **no**: Apple requires accessory makers to join its MFi program |
| App | not written yet | [gLowCost-iOs](https://github.com/muonTelescope/gLowCost-iOs) exists, but it uses Bluetooth, which this board does not have |

- **Try this first:** accessory mode and charging together, on a real Pixel 4.
- **Watch old batteries.** They can swell when kept full and warm. The station can switch charging off, so the app should hold the battery at a middle level.

---

## 4. Weather sensors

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

**The board warms the air around it,** so its own temperature and humidity describe the case, not the room. For real weather data, put a second sensor outside, on
the I²C port.

<details>
<summary><b>Which pressure sensor? The one on the board is good for storms, less so for trends over months</b></summary>

| | HP203B, on the board | BMP581, for an external board |
|---|---|---|
| Absolute accuracy | ±1.5 hPa | ±0.3 hPa |
| Relative accuracy | ±0.5 hPa | ±0.06 hPa |
| Drift per year | ±1.5 hPa | ±0.1 hPa |
| False change in muon rate from one year's drift | roughly 0.2 % | roughly 0.01 to 0.02 % |
| JLCPCB assembly | Economic | Standard only |

*Datasheet values: [HP203B](https://www.radiomag.com.de/datasheets/hp203b-datasheet.pdf), [BMP581](https://www.bosch-sensortec.com/products/environmental-sensors/pressure-sensors/Bmp581).*

A storm lasts hours to days, so the HP203B's slow drift matters little there. **Stations used for long-term science should add a BMP581 on the I²C port,** or have
their pressure compared with a weather station regularly. The firmware finds a BMP581 there and uses it automatically.

</details>

<details>
<summary><b>Considered and left off</b></summary>

- **GPS module** (ATGM336H, about $1.70 plus antenna). Useful only for matching single showers between stations. One-second time from the phone is enough here.
- **Magnetometer** (MMC5603, $0.20). The board's own currents would swamp it. It can go on the I²C port, about a metre away.
- **Display.** The phone is the display. A small I²C screen could use the same port, but the firmware doesn't support one.

</details>

---

## 5. Tiles and frame

### Twelve shapes, 512 of each

![The 12 tile shapes with their fiber loops, drawn to scale](hw/docs/tri/tile_shapes.png)

Each tile has one 1 mm fiber laid in a loop, with both ends at the light sensor. The simulated loops are 44 to 64 cm long, and an average point on a tile is 14 to 19 mm
from the fiber. They follow the published sPHENIX design, not GSU's drawings, so the real grooves may differ.

The inner calorimeter has 32 sectors, each with 8 rows of 24 tiles: **6,144 tiles, each with its own light sensor**. The 24 tiles of a row are 12 shapes, each used
once on either side of the middle. A tile from the other side is the same shape turned over.

| Usable tiles | Stations with three equal tiles | If leftovers are mixed |
|---|---|---|
| all 6,144 | **2,040** | 2,048 |
| 90 % | 1,836 | 1,843 |
| 80 % | 1,632 | 1,638 |
| 50 % | 1,020 | 1,024 |

- **Use one shape within a station.** Stations of the same shape can then be compared directly.
- **Little sorting by voltage is needed.** A station's three tiles only have to be within about 5 V of each other; the trims do the rest.
- **The numbers need confirming.** The total comes from the 2017
  [design review](https://indico.bnl.gov/event/3387/contributions/9794/attachments/8780/10760/The_sPHENIX_Inner_HCAL.pdf). A Georgia State poster gives 6,360, which
  may include spares. The 512 per shape is worked out from the geometry, not quoted from sPHENIX.

<details>
<summary><b>Simulated performance of every shape</b></summary>

With 75 mm spacing, the 10 p.e. threshold and no roof. "Either pair" is the main measurement.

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

</details>

### One frame for all of them

![All 12 tile shapes in the same frame](hw/docs/tri/family.jpg)

Every tile has parallel front and rear edges 191 mm apart. Only the slant and width differ. So the frame grips just those two edges: the posts slide along the rails to
the tile's corners, and the clips slide along the posts to any spacing.

| Exploded | Lid off |
|---|---|
| ![Exploded view](hw/docs/tri/exploded.jpg) | ![Lid off, cables plugged in](hw/docs/tri/open.jpg) |

![The station from behind](hw/docs/tri/rear.jpg)

*From behind: the electronics case hangs on a rear post, on the sensor side of the tiles.*

> **The frame does not fit the real tiles yet.** Photos of the two tiles on hand show a shorter cable, a sensor bump nearer the corner and a cable exit where a clip
> sits. The board fits them. See [open question 2](#10-open-questions-and-risks).

| Part | Quantity |
|---|---|
| 2020 extrusion, 200 mm (4 posts, 2 ties) | 6, for every shape |
| 2020 extrusion, rails | 2: 200 mm for tiles 01–05, 300 mm for 06–09, 400 mm for 10–12 |
| 2020 corner brackets | 8 |
| M5 × 8 button-head screws and slot-6 T-nuts | 33 of each |
| Printed: clips with a stop, plain clips, sensor caps, case base, lid, phone foot, phone hook | 6, 6, 3, 1, 1, 1, 1 |
| M3 heat-set inserts and M3 × 16 screws, for the case | 4 of each |
| U.FL extension, plug to jack, about 100–150 mm, insulated at the joint (the tiles' own cables are only about 77 mm) | 3 |

- **Why 2020 extrusion and not 1515:** it is easier to find, its brackets come as cheap kits, and one hex key fits everything.
- **Everything prints on a 220 mm printer.**
- **Checked:** SolidCraft found no colliding parts for any of the 12 shapes with the Pixel 4, and shapes 01 and 07 were rechecked with the final board. The iPhone 16
  was checked on shapes 01, 04, 07 and 12 with the previous case. Stiffness has not been simulated.
- **The phone** sits on the front left post, far from the amplifiers. The holder takes phones up to 76 mm wide and 12 mm deep.

### Close-fitting cover for the board alone

![The board under its cover](hw/docs/tri/cover_closed.jpg)

A smaller alternative to the case: one PETG print that follows every part, holds the tile plugs down and covers the high voltage on the top. The back of the board is flat and stays open.
82 × 51 mm, 6.6 mm high plus 2.4 mm of nuts that act as feet. **Not printed or tested yet,** and it has no mount for the frame.

> **Tape over the back.** Four test pads there (TP9, TP12, TP14, TP16) carry up to 84 V. Cover them with polyimide (Kapton) tape before powering the board without a case,
> and never lay it on metal.

| The shaped inside | The BOOT button |
|---|---|
| ![Inside of the cover next to the board](hw/docs/tri/cover_open.jpg) | ![A tongue cut into the roof](hw/docs/tri/cover_button.jpg) |

| Cut through a tile connector | Taken apart |
|---|---|
| ![The roof holds the plug down](hw/docs/tri/cover_cut.jpg) | ![Screws, cover, board and nuts](hw/docs/tri/cover_exploded.jpg) |

- **Tile plugs:** the roof is 0.1 mm above the tallest allowed plug, so a plug cannot lift off. Each cable snaps into a slot at the edge.
- **High voltage:** at least 1.15 mm of PETG over every live part on the top. Never print it in conductive filament: it would touch the tile connectors, whose shells are live.
- **BOOT button:** a 13 × 6 × 1 mm tongue in the roof that bends down onto the switch. It needs about 0.7 N on top of the switch's own force and bends by about 0.4 %, well within what PETG
  takes.
- **Shielding:** none, and none is needed. PETG roughly doubles the converter's tiny stray coupling into tile 2, from 0.15 to at most 0.32 fF. A grounded conductive layer outside it would
  cut that to 0.01 fF.
- **Openings:** both USB ports, the tile thermistor plug and two 1.4 mm air holes for the pressure and humidity sensors. The I2C port has a thin wall to cut out if you use it. The status
  lights shine through the roof. Take the cover off to use the debug port.

**Print and assemble.** Print it upside down, without supports, with solid infill. Plug in the tile cables pointing straight out over the edge, lower the cover, press each cable into its slot
and fit four M3 × 8 button-head screws with M3 nuts under the board. The slots are for 1.13 mm cable; `python3 hw/case/cover/cover.py CABLE=1.32` makes them for thicker cable.

**Solder-on nuts, for a later revision.** JLCPCB can place 3 mm high M3 nuts (SMTSO3030MTJ, $0.055 each) on the top side. Four add about $0.25 per board at 100, or $0.55 at 5. The board needs
4.2 mm holes with a 6 mm pad instead of today's plain 3.2 mm holes. Some similar nuts force the dearer Standard assembly, so check the part before ordering.

The model is [hw/case/cover/cover.py](hw/case/cover/cover.py), and [check.py](hw/case/cover/check.py) tests the fit and the voltage gaps.

### Frame model

The model is [hw/case/tri/model.py](hw/case/tri/model.py). `TILE=1..12` picks the shape, `PITCH=75` the spacing and `PHONE=pixel4`, `iphone16` or `none` the phone.

---

## 6. Simulations

| Question | Answer | How sure |
|---|---|---|
| How many muons will it count? | 158 to 284 per minute, depending on the tile | ±15 %, from the muon flux model |
| Will sensor noise fake muons? | not with healthy sensors at 10 p.e. Use 12 p.e. for very noisy ones | two models agree for healthy sensors |
| Can the electronics miss or double-count? | no double counts from 1 to 300 p.e.; 99.9 % counted at 3,000 hits per second per tile | circuit and timing models |
| Can the bias voltage run away? | no: held at 91 V, with peaks up to 96 V in the worst fault | the controller chip's model is simplified |
| Does the bias converter need a shield? | no: 0.3 p.e. of pickup against a 10 p.e. threshold | not measured |
| Does the board get too hot? | no: 54 °C at its hottest spot, with 30 °C air around it | not measured |

### Muons (Geant4)

![Muon rates, spacing and false counts](hw/docs/tri/sim_rates.png)

- **One station** has an hourly error of 1.0 to 0.8 %, depending on the tile. A hundred would average to about 0.1 %, if each is stable and well corrected.
- **Comparisons are more reliable than absolute rates.** The ±15 % applies to all tiles and spacings alike.
- **A concrete roof costs little:** 20 cm removes 0 to 3 %.
- **At 10 p.e. the triple keeps 99 % of muons on tile 01** and 96 % on tile 12.
- **Closer tiles count more** but accept a wider range of directions. 75 mm is a compromise.
- **Light per muon** comes from 111 to 175 full optical simulations per tile shape. The rates use a separate, faster simulation of the whole stack.

### Light sensors (SimSiPM and ngspice)

![Sensor noise, efficiency and the effect of dark current](hw/docs/tri/sim_sensor.png)

- **Left: false pairs.** A healthy sensor (1 to 2 MHz of dark counts) is quiet from about 7 p.e. A very noisy one (20 MHz), perhaps after years in the beam, fakes about
  19 pairs a minute at 10 p.e. and almost none at 12. A simpler model gives 7 instead of 19. SimSiPM's crosstalk and afterpulse values are assumptions.
- **Middle: missed muons.** Even a tile with half the expected light would be seen 9 times out of 10 or better.
- **Right: a fault found and fixed.** Steady dark current used to shift the signal past the threshold, so the comparator stayed on and missed every muon. A capacitor and
  a resistor per channel now pass only the pulses. This works up to 30 µA in simulation.

### Pulses and coincidences (ngspice, PIO model)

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
| Crosstalk into the inputs | about 0.01 p.e. from any one line, on all tiles together, through the test-pulse line |

### Bias supply

![Bias faults, transistor voltage and converter pickup](hw/docs/tri/sim_bias.png)

*Left: without the hardware limit, both faults pass 100 V, the rating of the transistor and capacitors.*

| Check | Result |
|---|---|
| Bias range | 53 to 84 V at the supply |
| Bias ripple | 40 to 60 mV at the converter, about 0.001 p.e. after the filters |
| Tile trim | 0 to 5.7 V, about 0.005 p.e. of noise; drifts about 4 mV/°C |
| Bias limit | acts at 91 V; highest peak 95 V with worst tolerances and a stuck driver. Capacitors and transistor are rated 100 V |
| Converter switch, with published transistor and diode models | 85 V peak on transistor and diode in normal use, 96 V in that fault (transistor rated 100 V, diode 250 V); the gate gets 3.5 to 3.7 V, enough even for a 2.6 V threshold |
| Converter pickup | about 0.3 p.e. in tile 2, about 0.1 p.e. or less in tiles 0 and 1. **No shield needed** at a 10 p.e. threshold |
| Converter current through the fuse | 7 mA average, 62 mA peak; the fuse holds 0.2 A |
| Supply drop, from the routed copper | 1 mV to the RP2040; 53 mV from the power input to the phone port at 1.5 A |

### Heat and airflow

| Board temperature, worst case | Air through the case, worst case |
|---|---|
| ![Heat map of the board](hw/docs/tri/sim_heat.jpg) | ![Air flow through the case](hw/docs/tri/sim_air.jpg) |

*Typical use is 0.27 W with the phone charging at 0.5 A. The worst case is 1.21 W with the phone drawing 2.2 A.*

| Board, with 30 °C air inside the case | Typical | Worst case |
|---|---|---|
| Hottest spot on the board | 35 °C | 54 °C |
| Phone power switch chip | 35 °C | 78 °C |
| 3.3 V regulator chip | 41 °C | 73 °C |
| RP2040 chip | 36 °C | 54 °C |

- **Vents help.** In the worst case, the air inside averages 18.5 K above the room with vents and 22.8 K without. Typical use makes about a fifth of that heat.
- **Add the two effects.** In a 20 °C room, the worst case gives about 38 °C air in the case, so the parts run about 8 °C hotter than in the table.
- **The tiles need their own thermometers,** because the board is much warmer than they are.
- **Only the averages of the airflow model are used.** It leaves out radiation and heat spreading in the board, so its local hot spots are too hot.

### What the simulations changed

<details>
<summary><b>Problems found before building anything, and the fix for each</b></summary>

| Finding | Change |
|---|---|
| The first amplifier values counted pulses above about 130 p.e. twice | 33 kΩ ‖ 2.7 pF became 39 kΩ ‖ 4.7 pF |
| KiCad found 3.3 V pins landing on the wrong part of the split power layer | the areas no longer overlap, so the router sees the real copper |
| All phone current ran through a few narrow tracks | wide copper areas and parallel vias at the power input and switch |
| The first compact layout cut the phone's 5 V track, leaving one via to carry up to 2.2 A | that track is now laid first, wide and on one layer |
| Switching lines beside the test-pulse line put up to 2.8 p.e. into all tiles | the test-pulse line now runs straight across the back of the three channels, away from the processor: about 0.01 p.e. per line |
| The emulator showed the bias refusing to start right after its voltage was entered | the firmware now updates its plan at once |
| The emulator showed the pressure sensor never being read, because of a leftover bus error | the firmware clears that error after every failed address |
| A 5 p.e. threshold is unsafe for noisy tiles | default raised to 10 p.e. |
| Dark current above about 1.3 µA held a comparator on, so its muons were missed | comparators see only the pulses; simulated up to 30 µA |
| The sensors got 1.5 V less than their label says | the firmware adds the amplifiers' 1.5 V baseline |
| A small comparator offset upset the automatic calibration by up to 14 % | the firmware measures each offset at power-up, and the fit no longer depends on it |
| Switching off let a trimmed tile jump by up to 4 V | the trims stay until the supply has drained |
| JLCPCB's preview showed six parts turned round: D2, D3 and all four LEDs. Its library calls a diode's pin 1 the anode, KiCad the cathode | the placement file now matches diodes by anode and cathode, and stops if JLCPCB's part doesn't name them |
| The boost diode was rated 75 V but sees about 85 V | LL4148 became BAV21WS, 250 V |
| I²C tracks ran under the humidity sensor, where its maker wants none | a keep-out area under it |
| The controller's ground pad had one via close by | five vias in the pad |
| Earlier designs held the amplifiers at 2.5 V, outside their input range | baseline moved to 1.5 V |

</details>

A second, independent [design review](hw/review/README.md) found several of these. Its report describes the board before the fixes.

---

## 7. Cost

**Quoted by JLCPCB on 22 December 2026**, in US dollars, before shipping, tax and coupons. They were made with the REV 0.1 files. The REV 0.2 files, which differ only in
the printing, came to $165.53 for five green boards on 23 December. The exact files are in the [REV 0.2 DEV release](https://github.com/muonTelescope/muon3/releases/tag/v0.2.0-dev).

| Quote | Assembly | Boards | Parts | Assembly and fees | Total | Each |
|---|---|---|---|---|---|---|
| 5 single boards, **green** | Economic | $13.10 | $66.03 | $86.18 | $165.31 | **$33.06** |
| 10 single boards, **green** | Economic | $19.20 | $119.02 | $99.23 | $237.45 | **$23.75** |
| 5 single boards, **black** | Standard | $21.10 | $67.22 | $132.59 | $220.91 | **$44.18** |
| 100 black boards, as 10 panels of 10 | Standard | $91.20 | $890.56 | $240.29 | $1222.05 | **$12.22** |

All prices include lead-free solder finish. The green quotes are for the final files; for five boards, JLCPCB's $5.10 for lead-free is added to a $160.21 quote with the default leaded finish. The two black ones are from earlier the same day, before six small parts and the new diode were added.

- **The first five boards will be green.** Black needs JLCPCB's dearer Standard assembly, about $56 more for five, and hides the tracks when debugging. At 100 boards the
  color itself adds only $8.
- **Fixed fees dominate small orders:** $62 (Economic) or $84 (Standard) is just for loading the parts.
- **Dearest parts at 100:** 16 MB flash ($1.44), humidity sensor ($1.21), RP2040 ($0.85), three amplifiers ($0.83), pressure sensor ($0.81).
- **Not included:** tiles, coax, thermistors, USB supply, phone and frame. The frame needs roughly $25 of metal at retail prices, a guess from online listings.

<details>
<summary><b>Delivered to Germany: about $50 each for five, $34 for ten, $15 for 100 (estimate)</b></summary>

| | 5 green | 10 green | 5 black | 100 black |
|---|---|---|---|---|
| Boards, from the quotes | $165 | $237 | $221 | $1222 |
| UPS Express Saver (DDP), 0.5, 0.9, 0.6 and 5.1 kg | $29 | $32 | $30 | $64 |
| German VAT, 19 % | $37 | $51 | $48 | $244 |
| Carrier's tax-handling fee, €15.70 minimum | $18 | $18 | $18 | $18 |
| **Total** | **$249, $50 each** | **$338, $34 each** | **$317, $63 each** | **$1548, $15 each** |

**At checkout on 23 December, five green boards came to $239 delivered to Germany:** $165.53 for the boards, $31.86 for UPS (DDP), $40.09 for duties and taxes, and a tax-handling fee of only $1.80,
far below the published minimum used in the table.

| Shipping five boards (0.54 kg) to Germany, JLCPCB's quote page, 23 December | Price | Business days |
|---|---|---|
| DHL Express (DDP) | $25.50 | 2–4 |
| FedEx Express (DDP) | $26.03 | 3–5 |
| UPS Express Saver (DDP) | $30.35 | 2–4 |

JLCPCB's DDP shipping collects the tax with the order. In the first table, shipping is read between JLCPCB's prices for nearby weights. Customs duty is not included, because JLCPCB states no
rate for assembled boards. Its [tax FAQ](https://jlcpcb.com/help/article/eu-customs-reform-faq) and
[customs page](https://jlcpcb.com/help/article/Customs,-Duties-and-Taxes) disagree on who collects VAT above €150, so check that line before paying.

</details>

<details>
<summary><b>The 10-board panel for larger orders</b></summary>

![Panel of ten boards](hw/docs/tri/panel.png)

174 × 238 mm: 2 × 5 boards with 5 mm rails, tooling holes, fiducials and snap-off tabs. The tabs stay at least 2.5 mm from large ceramic capacitors, which can crack when
the panel is broken.

</details>

---

## 8. Build one

**Before ordering,** read the [open questions](#10-open-questions-and-risks), and have someone else look over the [schematic](hw/docs/tri/schematic.pdf).

### Order the board

For single boards, download the Gerber zip, parts list and placement file from the [REV 0.2 DEV release](https://github.com/muonTelescope/muon3/releases/tag/v0.2.0-dev) and upload them to JLCPCB.

The files in `hw/out/tri/`, including the panel of ten, still have the REV 0.1 printing. If that folder is missing, [generate the files](#9-regenerate-everything) first.
**Use only files made on or after 22 December 2026, 21:23.** Earlier placement files had two diodes and all four LEDs turned round.

| Setting | First five | 100 or more |
|---|---|---|
| Files | REV 0.2 DEV release | `hw/out/tri/panel/` (REV 0.1 printing) |
| Board | 4 layers, 1.6 mm, 0.3 mm vias, **LeadFree HASL** (the default finish contains lead), "Remove Mark" | the same |
| Color and assembly | green, Economic, top side | black, Standard, top side |
| Panel | single pieces | "Panel by Customer", 2 × 5, rails "Added by Customer" |
| Parts list | as uploaded | choose "Complete File", or the parts are multiplied by ten again |

Then check two things on JLCPCB's page:

- **Tick the pressure sensor (HP203B) by hand.** JLCPCB leaves it out by default and may add a fee after review.
- **Look at the placement preview.** The "+" of D2 and the four LEDs points left, that of D3 right. The dot beside the pressure sensor's lid hole looks wrong but isn't: the
  hole is at pin 4, not pin 1.

### Wire it

![What plugs in where](hw/docs/tri/wiring.png)

**If a cable goes into the wrong USB port,** nothing should be damaged, as long as the charger works normally. This comes from the circuit and the parts' datasheets, not from a test.

| Mistake | What happens |
|---|---|
| Charger in PHONE, nothing in 5V IN | the station stays off. The phone power switch blocks current from flowing back into the board |
| Charger in PHONE, second supply in 5V IN | the station keeps counting. The phone can't connect |
| Phone in 5V IN | the phone may power the station from its own battery. It isn't charged and gets no data |

A USB-C charger gives more than 5 V only when a device asks for it, and neither port asks. A faulty charger that puts out more could damage the board: neither port has
overvoltage protection.

### Assemble and calibrate

1. **Print the parts** from `hw/out/tri/case/` and press the four inserts into the case base with a soldering iron.
2. **Check the board alone, with no tile attached.** For the first boards, follow the full [bring-up procedure](hw/docs/bringup.md). In short: use a current-limited supply. Load the firmware, look for 3.3 V on both supplies and a 1.5 V baseline, then run
   `muon3.py pulse`: every channel should see the test pulses.
3. **Check the bias.** Enter example voltages, switch the bias on, compare it with a meter and store the reading with `muon3.py set hv_measured`. Switch it off again.
4. **Check each tile, unpowered.** Measure between the center and the outside of its U.FL plug. Near zero means a short.
5. **Build the frame.** Bolt the two ties between the rails, then stand the posts on them with the screws loose. Fit the clips 75 mm apart, those with a stop at the two sharp
   corners. Slide in the tiles, push the posts against them and tighten.
6. **Mount the case and phone.** Hang the case on the rear post nearest the sensors. With the power off, plug in the cables, connect the thermistors and close the lid.
7. **Calibrate.** Enter the voltages from the tiles' labels with `muon3.py setup` (`-` for a missing tile) and switch the bias on. In the dark, run
   `muon3.py scan --save`. The count rate falls in steps one photoelectron apart, which gives the firmware its scale.
8. **Look for light leaks.** Compare the counts with the room lights on and off, and retape if they differ.
9. **Find the plateau.** Vary each tile's voltage a little around its label and pick a point where the coincidence rate barely changes.

**Video:** a two-minute [tour for builders](video/station-guide/muon3_station_guide.mp4) shows the idea and the frame. Its board is an earlier version.

---

## 9. Regenerate everything

The board and the frame are both written by Python scripts, so everything rebuilds from the command line.

```bash
cd hw
bun run tri && bun run tri:drc     # board: schematic, layout, routing, checks; Gerbers, BOM, placement → out/tri/
bun run tri:panel                  # 10-board panel → out/tri/panel/
python3 kicad/diagram.py           # all diagrams, the copper layers and the schematic PDF → docs/tri/
bun run tri:sim                    # electrical and heat simulations and their plots → out/tri/sim/, docs/tri/
bun run tri:sim:extra              # SimSiPM sensor model, converter pickup, and the sensor, bias and storm plots
bun run tri:case                   # SolidCraft frame → out/tri/case/ (STEP, STL)
bun run tri:cover                  # close-fitting cover → out/tri/cover/ (STEP, STL)
bun run tri:cost                   # cost estimate
python3 tools/tile_inventory.py    # tile shapes, rates and station count
```

> `bun run tri` **overwrites** changes made in the KiCad editor. Choose one way of working before editing the board by hand.

You need [Bun](https://bun.sh), KiCad 10, Freerouting 2.6 (see [route.sh](hw/kicad/route.sh)), SolidCraft, ngspice 46, and Python 3 with numpy, scipy and matplotlib (plus
[SimSiPM](https://github.com/EdoPro98/SimSiPM) for `tri:sim:extra`). The heavier simulations need Linux. Each script explains its options at the top.

<details>
<summary><b>Which tool and script made what</b></summary>

| Simulation | Tool | Script |
|---|---|---|
| Muon rates and tracks | Geant4 | `sim/geant4/stack3.cc`, `sim/geant4/scripts/run_stack3.py` |
| Light in one tile | Geant4 | `sim/geant4/hcal_tile.cc` |
| Pulses, thresholds, bias | ngspice 46; version 41 for the bias part, which 46 runs far too slowly (`NGSPICE_BIAS`) | `hw/sim/tri_afe.py` |
| Test pulse on a scope | ngspice | `hw/sim/tri_inject.py` |
| Front-end chip concept | ngspice 46, GF180MCU models | `hw/sim/asic_sampling.py`, `asic_channel.py`, `asic_figure.py` |
| Chip with a built-in light sensor | Python photon model | `hw/sim/sensor_chip.py`, `volume_cost.py` |
| Converter switching edges | ngspice with published part models | `hw/sim/tri_switch.py` |
| Coincidences | clock-by-clock model of the PIO program | `hw/sim/tri_pio.py`, `hw/firmware/coinc.pio` |
| Bias ripple, limit, trims, faults | Python, step by step; ngspice for the trim | `hw/sim/tri_bias.py`, `tri_limit.py`, `tri_trim.py`, `tri_fuse.py`, `tri_bias_compare.py` |
| Converter pickup and shielding | 3-D electrostatic solve and magnetic dipole | `hw/sim/tri_pickup.py` |
| Supply drop, crosstalk | Python, on the routed copper | `hw/sim/tri_traces.py` |
| Dark noise | Monte Carlo in Python; [SimSiPM](https://github.com/EdoPro98/SimSiPM) 2.1 as a cross-check | `hw/sim/tri_dark.py`, `hw/sim/tri_sipm.py` |
| Radio pickup (earlier ESP32 board) | openEMS | `hw/sim/tri_rf.py` |
| Board heat | 2-D solver, KiTherm | `hw/sim/tri_thermal2d.py`, `hw/sim/tri_thermal.py` |
| Airflow | OpenFOAM | `hw/sim/tri_airflow.py` |
| Renders of the station | Blender | `hw/case/tri/render.py`, with the board from `hw/case/tri/relief.sh` |
| Renders of the close-fitting cover | Blender | `hw/case/cover/render.py` |
| Renders of the simulations | Blender | `hw/case/tri/sim_tracks.py`, `hw/case/tri/sim_fields.py`, `hw/case/tri/render_sims.py` |
| Plots and colour bars | matplotlib | `hw/sim/tri_figures.py` |
| Firmware in an emulator | rp2040js | `hw/firmware/test/emulate.sh` |
| Video | Blender, ffmpeg | `video/station-guide/` |

</details>

<details>
<summary><b>Why KiCad, and how tscircuit compared</b></summary>

![KiCad with Freerouting beside tscircuit](hw/docs/tri/kicad_vs_tscircuit.png)

*An earlier revision of the same circuit in both tools. The KiCad placement was planned by hand and not timed, so this is not a pure autorouter race.*

| Option | Verdict |
|---|---|
| **KiCad + [Freerouting](https://github.com/freerouting/freerouting)** | **used.** Free and well known. Routed the current board completely in 38 seconds, 81 with clean-up |
| [tscircuit](https://github.com/tscircuit/tscircuit) | pleasant for writing circuits as code. Given the same circuit and full freedom, it made a board 74 % larger with 382 spacing errors and 2 shorts ([comparison](hw/archive/tscircuit/README.md)) |
| atopile | not tested |

The tscircuit version is kept in [hw/archive/tscircuit](hw/archive/tscircuit/README.md).

**Stock and prices:** JLCPCB has an official [API](https://api.jlcpcb.com/) you can apply for, but its pages list no assembly quotes. tscircuit's free
[parts index](https://jlcsearch.tscircuit.com/) needs no account, but misses most of these sensors.

</details>

---

## 10. Open questions and risks

**Decided so far:** the first stations stand indoors in labs and schools, are built by university students and use one model of used Android phone. Data goes to an open server
and to the GSU network. The aim is several hundred stations within about a year of a working prototype. Prototypes will be checked beside a GSU station, against each other and
against neutron monitors.

### Open questions

1. **How many tiles will really be available, and when?** The count assumes all of them, and other groups may want some.
2. **How must the frame change for the real tiles?** The two on hand are labeled IH-1-28 and IH-2-12. The sizes below come from photos, so measure with calipers first. It is also not
   confirmed that "IH-1" and "IH-2" mean shapes 01 and 02.

   | | Frame model | Tiles on hand |
   |---|---|---|
   | Cable | reaches every tile | about 77 mm long; the lowest tile needs about 130 mm |
   | Sensor bump, from the nearest corner | 42 to 68 mm | about 14 to 53 mm |
   | Cable exit | middle of the sensor cap | about 14 mm from the corner, where a clip sits |

3. **How much did the beam damage the sensors?** Measure the dark current of a sample from several places before sorting all 6,144.
4. **Who runs the open data server, and will GSU accept our records?**
5. **Which shapes go where?** Large tiles count faster. Matching shapes at paired sites make comparisons easier.
6. **Which phone model?** The Pixel 4 stopped at Android 13, so it gets no security updates.

### Known risks

| Risk | What to do |
|---|---|
| USB data and charging together are untried on a real phone | test on a Pixel 4 first |
| The firmware has only run in an emulator | expect fixes on the first board |
| A shorted boost transistor may not trip the fuse | use a current-limited supply at first; test before making 100 |
| A USB-C cable with a marker chip can look like a phone, so the board would switch 5 V onto it | use a plain USB 2 cable on PHONE |
| The phone's own radio is about 0.2 m from the amplifiers | not simulated; compare counts with the radio on and off |
| Salvaged sensors may be noisy | measure dark current; use a 12 p.e. threshold or reject the tile |
| U.FL is rated for 60 V AC, and the design puts up to 84 V DC on it | accepted: the group has used it at 65 to 75 V for over five years, and at 100 V before |
| GSU's fiber layout may differ from the published one | the light yield would change; measure it |
| The board's light sensor sits inside the case | it can't see a leak in a tile's wrapping, so do the lights-on test |
| Stock and prices change | requote before ordering |

### New tiles without fiber

[A study for 100,000 moulded tiles](hw/docs/tile.md) looks at a small tile read directly by its sensor, for new stations and for CubeSats. [Ten million telescopes](hw/docs/ten-million.md) works out the cost if everything were automated.

### A chip of our own?

[Chip concepts](hw/docs/asic.md) compares a small 8-channel readout chip, a chip with the light sensor built in, and a full version that records waveforms, with costs and first simulations, and works out what changes at 100,000 moulded tiles. A chip would improve the data, not the price,
and nothing on the present board depends on it.

---

## 11. Earlier designs and repository map

No earlier Muon3 design was built. They are described in [hw/docs/earlier_designs.md](hw/docs/earlier_designs.md).

| Design | In short |
|---|---|
| Rev D | four tiles, one 337 × 40 mm board behind the stack, about $35.57 landed at 100 |
| Rev E, modular | four small detector boards and an ESP32-S3 + FPGA controller, a snap-fit printed frame, and lamp and planter enclosure ideas |
| Bench board | four channels on 150 × 70 mm with an FPGA and many test points |
| Wright layouts | five architectural three-tile stands |

<details>
<summary><b>Old branches, kept as Git tags</b></summary>

To look at one, run for example `git switch --detach archive/rev-e-modular`.

| Tag | What it holds |
|---|---|
| `archive/rev-e-modular` | Rev E: board code, FPGA design with tests, unfinished firmware, frame and lamp models. Not in `master` |
| `archive/2026-11-27-wip` | a pointer to an archived version of the `docs` repository. Not in `master` |
| `archive/bench-board`, `archive/tscircuit-board-as-code` | older states of work that is also in the history of `master` |

</details>

| Path | What is there |
|---|---|
| `hw/kicad/` | the station board: KiCad project, the scripts that write it, export, 10-board panel and diagrams |
| `hw/archive/tscircuit/` | the same board in tscircuit, as a finished [comparison](hw/archive/tscircuit/README.md). Not for ordering |
| `hw/firmware/` | the RP2040 firmware, its tests, a [guide](hw/firmware/README.md) and `muon3.py` for computers |
| `hw/src/` | circuits of the earlier boards. Their TypeScript router was removed; commit `856340f` can still build them |
| `hw/case/tri/` | the frame and case, and their render scripts |
| `hw/case/cover/` | close-fitting cover for the board alone: part heights, model, checks and renders |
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
