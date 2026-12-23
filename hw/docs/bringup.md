# Bring-up and test: station board REV 0.1 and 0.2 DEV

For the first five boards. **No board has been powered yet, so every expected value here comes from the design, the parts' datasheets or a simulation.** Write down what
you measure: the first board tests the design, the other four test the assembly.

Finish every stage on board 1 before powering board 2. Boards 2 to 5 then need only the steps marked **all**.

| Stage | Question | Power |
|---|---|---|
| [0](#0-look-and-measure-with-the-power-off) | Is it assembled correctly, with no shorts? | off |
| [1](#1-first-power) | Are the supplies right? | 5 V, limited to 0.1 A |
| [2](#2-load-the-firmware) | Do the controller, memory, sensors and USB work? | 5 V, limited to 0.3 A |
| [3](#3-signal-chain-no-tile-no-bias) | Do all three channels see the same test pulse? | 0.3 A |
| [4](#4-high-voltage-no-tile) | Is the bias right, quiet and safe? | 0.3 A |
| [5](#5-first-tile) | Does a real tile work? | 0.3 A |
| [6](#6-two-tiles-first-muons) | Does it count muons? | 0.3 A |
| [7](#7-phone-memory-and-a-long-run) | Does it charge a phone, keep its data and run for days? | 5 V, 3 A |

![Where to probe](tri/probes.png)

**REV 0.2 boards** have the same circuit, and every pad is in the same place, so this map and all the steps apply. Only the printing differs, and neither version prints TP numbers. The names on the back mean:

| Printed | Test pad |
|---|---|
| 5V, GND, 3V3, 3V3A, BOOT | TP1, TP2, TP3, TP4, TP5 |
| SWCLK, SWDIO, RUN | TP6, TP7, TP8 |
| HV | TP9 |
| VREF | TP10 |
| BIAS 0, BIAS 1, BIAS 2 | TP12, TP14, TP16 |
| 0, 1, 2 beside VREF (tile lights) | TP17, TP18, TP19 |

## Safety

- **Up to 84 V** on the red points once the bias is on. The energy stored is small, but it stings and one slip of a probe can kill the controller.
- **The tile connector shells look like ground and are not.** They carry the bias. Never clip a scope ground there.
- **Both PicoScope grounds are joined, and joined to your computer.** Connect them only to board ground: TP2, or the metal shell of a USB connector.
- **Use ×10 probes on every red point.** 84 V becomes 8.4 V. Check your model's input limit first.
- **Never connect the logic analyzer to a red point.** Its inputs are for 3.3 V.
- **Change nothing while the bias is on.** Send `bias off`, wait 10 seconds and check that TP9 is below 6 V. Only then plug or unplug a tile or solder. It never falls to
  zero while the board has power: about 4.5 V always leaks through.
- Put the board on an insulating mat, on four standoffs. Four pads on the back are live.

## What you need

| You have | Used for |
|---|---|
| 2-channel PicoScope, two ×10 probes | pulses, ripple, the converter's switch |
| 16-channel logic analyzer | hit timing between tiles, sensor bus |
| Raspberry Pi Debug Probe | loading and debugging firmware |

| Also needed | Used for |
|---|---|
| Bench supply with a current limit | 5 V. Feed it through a USB-C breakout, or wires on TP1 (+) and TP2 (−) |
| Multimeter, battery powered, 10 MΩ | voltages, dark current |
| **USB-A to USB-C cable** | PHONE port to computer. A C-to-C cable does not work here |
| Magnifier or microscope, thin wire (30 AWG) | inspection; hit lines have no pads, so solder wires to R48, R57 and R66 |
| 10 kΩ resistors, Kapton tape, black cloth | thermistor stand-in, insulation, dark box |
| USB power meter | phone charging |

**Debug Probe wiring.** Solder three wires, or use the Tag-Connect cable with an adapter. Power the board from 5V IN; the probe does not power it.

| Debug Probe, port "D" | Board |
|---|---|
| SC | TP6 SWCLK |
| GND | TP2 GND |
| SD | TP7 SWDIO |

**Firmware files:** `hw/out/firmware/muon3.uf2` and `muon3.elf` (version 0.3.0). They are not on GitHub; the [firmware guide](../firmware/README.md) explains how to build them.
Don't load a build made with `TEST_FAST`: its minutes last 3 seconds.

---

## 0. Look and measure, with the power off

**All boards.** Nothing plugged in.

- [ ] U1, U4 and U10: the pin 1 dot matches the [board map](tri/board_map.png).
- [ ] Diodes, seen from the front with the tile connectors at the top: the stripe of **D2 is on the right**, that of **D3 on the left**. These were reversed in an early placement file.
- [ ] No solder bridges on U1, the USB connectors, or the three amplifiers and comparators.
- [ ] The hole in the pressure sensor's lid is open and clean.

Then measure resistance to TP2 (GND):

| Point | Expect | Stop if |
|---|---|---|
| TP1 5V | climbs as capacitors charge | it stays below about 100 Ω |
| TP3 3V3, TP4 3V3A | same | it stays below about 100 Ω |
| TP9 HV | about 0.5 MΩ, after a few seconds | below 0.4 MΩ |
| TP12, TP14, TP16 | about 47 kΩ more than TP9 | much lower than TP9 |

## 1. First power

**All boards.** Supply at 5.0 V, limit **0.1 A**, nothing else connected.

- [ ] Switch on and watch the current. An unprogrammed board should take very roughly 20 to 60 mA. **If it hits the limit, switch off** and look for a warm part.
- [ ] Measure to TP2:

| Point | Expect |
|---|---|
| TP1 5V | 4.9 to 5.1 V |
| TP3 3V3 | 3.23 to 3.37 V |
| TP4 3V3A | 3.23 to 3.37 V |
| TP10 VREF | 1.47 to 1.53 V |
| TP11, TP13, TP15 | within 10 mV of TP10 |
| TP9 HV | about 4.5 V. **Above 6 V means the converter is running when it should be off: stop** |

- [ ] After five minutes nothing should be more than warm to the touch.

## 2. Load the firmware

**All boards.** Raise the limit to 0.3 A.

- [ ] **By USB.** Connect PHONE to a computer with the USB-A to USB-C cable. An empty board shows up as a drive called RPI-RP2 without pressing anything. That alone proves the
      controller, its crystal and USB. Copy `muon3.uf2` onto it.
- [ ] **Or by Debug Probe** (on a Mac, `brew install open-ocd` first):

  ```bash
  openocd -f interface/cmsis-dap.cfg -f target/rp2040.cfg -c "adapter speed 5000" -c "program hw/out/firmware/muon3.elf verify reset exit"
  ```

- [ ] The status light gives **two short flashes every 2 seconds**: running, bias off. The current should be roughly 60 to 100 mA.
- [ ] Ask for its state:

  ```bash
  python3 hw/firmware/muon3.py status
  ```

| Field | Expect | If not |
|---|---|---|
| `bias`, `fault` | `off`, `none` | |
| `hv` | about 4.5 | compare with TP9 |
| `sensors` | 15 (1 pressure + 2 humidity + 4 tilt + 8 light) | subtract to see which is missing |
| `flash_mb`, `log_ok` | 16, `true` | memory chip U4 |
| `zero_mv` | each within ±25 | that comparator, or its amplifier |
| `warn` | 1: no thermistors yet | 16 is a comparator fault, 8 a stuck input |

- [ ] **Sensors.** Run `muon3.py live`. Tilt the board, breathe near the humidity sensor and shine a light: each value should follow. Compare the pressure with a nearby weather
      station, using its *station* pressure, not the one reduced to sea level.
- [ ] **Thermistor inputs.** On J5 (order: tile 0, 1, 2, GND), join tile 0 to GND with a 10 kΩ resistor: `tile_c` should read about 25. Repeat for tiles 1 and 2.
- [ ] **Board 1, if a sensor is missing:** logic analyzer on J7 (SDA, SCL), decode I²C. Addresses: 0x76 pressure, 0x44 humidity, 0x19 tilt, 0x53 light.

## 3. Signal chain, no tile, no bias

**All boards.** The board makes its own test pulse, so this needs no tile and no high voltage.

```bash
python3 hw/firmware/muon3.py pulse
```

| Result | Expect |
|---|---|
| `height_mv` | about 56 on each channel; the three within about 25 % of each other |
| `triples` | 100, one for each of the 100 `shots` |

The 1 pF test capacitors have a wide tolerance, so a different height is not a fault by itself. One channel far from the other two is. Write the numbers down: they are the
reference for this board.

**Board 1, with the PicoScope.** `pulse` lasts under 3 seconds, so repeat it: `while true; do python3 hw/firmware/muon3.py pulse; done`

- [ ] Channel A on TP11, ×10, AC coupled, 100 ns/div. Channel B on the right end of R40 (test pulse), ×10. Trigger on B, rising.
- [ ] TP11 should **dip** by about 56 mV and be back within roughly half a microsecond. A second pulse, upwards, follows 20 µs later when the test pulse ends. That is normal.
- [ ] No ringing before or after the pulse. Repeat on TP13 and TP15; the shapes should match.
- [ ] The probe divides 56 mV to 5.6 mV, so use averaging and a short ground spring.

Don't probe the center pin of a tile connector. The probe's own capacitance changes the signal.

**Board 1, with the logic analyzer,** at 100 MS/s or faster:

| Channel | Point |
|---|---|
| 0, 1, 2 | hit lines: R48, R57, R66, the end nearest the controller |
| 3 | test pulse, R40 right end |
| 4, 5, 6 | tile lights, TP17, TP18, TP19 |
| GND | TP2 |

- [ ] Each test pulse gives one clean high pulse on all three hit lines, a few hundred nanoseconds long, and never two.
- [ ] The three rise within about 20 ns of each other. The firmware accepts up to 104 ns, so a larger gap eats into the margin.

At 24 MS/s, a common limit of cheap analyzers, one sample is 42 ns. That finds a dead channel but can't check the timing; use the PicoScope on two hit lines instead.

## 4. High voltage, no tile

**Nothing in the tile connectors.** Cover the shells with Kapton tape. Read the [safety notes](#safety) again.

### First ramp: all boards

```bash
python3 hw/firmware/muon3.py setup 55 55 55
python3 hw/firmware/muon3.py bias on
```

Put the meter on TP9 **before** the second command. The supply aims for the entered voltage plus 1.5 V, because the sensor's other side sits at 1.5 V.

- [ ] TP9 climbs to **56.5 V** and stays there. The status light blinks slowly, then changes to one flash every 2 seconds after about half a minute.
- [ ] Current from the 5 V supply rises by only about 5 to 10 mA.
- [ ] **Stop** (`bias off`, then power off) if TP9 passes 60 V or anything gets hot.
- [ ] Correct the board's own meter with yours, using your reading of TP9:

  ```bash
  python3 hw/firmware/muon3.py set hv_measured 56.42
  ```

- [ ] Step up: `setup 65 65 65`, then `setup 78 78 78`. TP9 should read 66.5 and 79.5 V, within 0.5 V.
- [ ] `bias off`: TP9 falls to about 4.5 V within 10 seconds.

### Tile trims: all boards

```bash
python3 hw/firmware/muon3.py setup 70 68 66
```

| Point | Expect |
|---|---|
| TP9 | 71.5 V |
| TP12 (tile 0) | 71.5 V |
| TP14 (tile 1) | 69.5 V |
| TP16 (tile 2) | 67.5 V |

- [ ] A 10 MΩ meter pulls TP12, TP14 and TP16 down by about 0.5 %, or 0.3 V. Multiply those readings by 1.005.
- [ ] Still off by more than 0.1 V? Correct that tile: new `trim_vbe` = 0.62 + 0.47 × (drop asked for − drop measured), for example `set trim_vbe 0.65 1` for tile 1.

### Quiet and safe: board 1

- [ ] **Ripple.** Scope on the right end of C33, ×10, AC coupled: 40 to 60 mV sawtooth. The same on TP9 should be far smaller.
- [ ] **Switch.** Scope on the left end of L1, ×10, DC: bursts that peak near the bias voltage, about 81 V at the 78 V setting. **Above 95 V, stop:** the transistor is rated 100 V.
- [ ] **Does it disturb the amplifiers?** Scope on TP15, the channel nearest the converter, bias on and off. The simulation expects about 1.5 mV, close to what the scope can see.
- [ ] **Broken voltage reading.** Power off. Solder a thin wire across C36, which grounds the voltage reading. Power on, then `bias on`: after about 3 seconds the bias must switch itself
      off with the fault `no reading`. Send `bias off`, or it tries again after 5 minutes. Power off and remove the wire.
- [ ] **Hardware limit, without high voltage.** Bias off. Feed 4.0 V from a second supply through 10 kΩ into the right end of R37. The upper left pin of Q3 must go from 0 to nearly
      5 V. This is the circuit that stops the converter at 91 V if the software fails.

## 5. First tile

### Check the tile alone

- [ ] Meter on diode test, red lead on the U.FL **center**, black on the **sleeve**: it should read like a diode. Leads swapped: open. Near zero both ways is a short; don't connect it.
- [ ] Look for worn tape near the sensor and patch it.
- [ ] Write down the tile's name, and its operating voltage if you know it.

### Connect it and measure its dark current

- [ ] Bias off, TP9 below 6 V. Plug the tile into TILE 0. Insulate the plug and any extension: their outside carries the bias.
- [ ] Mark the empty inputs with `-`. Their connectors still carry the bias, so keep them covered.

  ```bash
  python3 hw/firmware/muon3.py setup 62 - -
  python3 hw/firmware/muon3.py bias on
  ```

- [ ] Tile in the dark. Put the **meter between TP9 and TP12**, on DC millivolts. It measures the drop across the tile's 47 kΩ resistor: **47 mV is 1 µA.** Both leads are live.
- [ ] **If you know the operating voltage,** go there in steps of 1 V.
- [ ] **If you don't,** raise it 0.5 V at a time and plot the current. It stays near zero, then starts to rise: that is the breakdown voltage. Sensors of this type usually run
      about 4 V above it; check the datasheet, and don't go further than that. Breakdown differs by several volts between sensors.

| Dark current at the operating voltage | Meaning | Threshold |
|---|---|---|
| below 0.2 µA (10 mV) | healthy | 10 p.e. |
| 0.2 to 1 µA | noisy | 12 p.e.: `set thr_pe 12 0` |
| 1 to 10 µA | badly damaged | raise it until the false rate is acceptable |
| above 10 µA, or climbing by itself | reject the tile | |

These limits come from simulated noise, not from your tiles.

### Look at real pulses

- [ ] PicoScope on TP11, ×10, falling edge, trigger about 60 mV below the resting level. Muons should dip by roughly **100 to 350 mV**, typically 180 mV, and last about half a microsecond.
- [ ] A large pulse should turn the hit line on once, not twice.
- [ ] Calibrate, in the dark. It takes about 15 seconds:

  ```bash
  python3 hw/firmware/muon3.py scan --save
  ```

- [ ] `mv_pe` should be near 4.9, and between about 4 and 6. A `complete` of `false` means no clear steps were found: check for light first, then the voltage.
- [ ] **Light leak.** Compare the tile's rate in `live` with the room lights on and off. They should agree. If not, retape.
- [ ] Move the tile to TILE 1 and TILE 2 and repeat the scan. The same tile should give the same numbers on every channel.

## 6. Two tiles: first muons

- [ ] Put the tiles in TILE 0 and TILE 1, **75 mm apart**, one above the other, and give each its voltage: `setup 68.1 67.9 -` (example values).
- [ ] Your two tiles seem to be different shapes. That is fine for this test, but the rate won't match the table exactly.
- [ ] Run `scan --save`, then `live` for at least 10 minutes with the bias settled.

| Rate per minute, simulated, ±15 % | Tile 1 | Tile 2 |
|---|---|---|
| Muons through one tile. Natural radiation adds to this | 193 | 200 |
| Muons through two tiles, 75 mm apart | 109 | 115 |
| With 20 cm of concrete above | 106 | 112 |

Three checks show that they are muons and not noise:

- [ ] **Distance.** Move the tiles further apart: the pair rate must fall.
- [ ] **Side by side.** Lay them flat, a meter apart: almost no pairs should remain.
- [ ] **Bias.** Raise and lower both voltages by 0.5 V. The pair rate should barely change. If it changes a lot, the voltage or the threshold is wrong.

Counting scatters: 1,000 pairs are uncertain by about 32. Ten minutes gives a 3 % answer, an hour about 1.2 %.

**Channel 2** has no tile, so check it by swapping one tile into it. A triple coincidence has to wait for a third tile.

## 7. Phone, memory and a long run

- [ ] **Change the supply** to a USB-C charger rated 5 V, 3 A, in **5V IN**.
- [ ] **Memory.** With the bias on for a few minutes, run `muon3.py download test.csv`. Pull the power in the middle of a minute, restart and download again. Only the unfinished
      minute may be missing. Minutes are stored only while the bias is on.
- [ ] **Restart by itself.** `set autostart 1`, then cut the power. The bias must come back without a command.
- [ ] **Phone.** Plug the Pixel 4 into PHONE through the power meter: about 5 V, and up to 1.5 A if the battery is low. Android should ask about a USB accessory. The app does not exist yet,
      so nothing more will happen. The computer can't be connected at the same time.
- [ ] **Does charging add noise?** Compare the downloaded rates before and while the phone charges.
- [ ] **Heat.** After an hour of charging, check U6, U2 and U3. The simulation expects up to 78 °C inside U6 at the highest load.
- [ ] **Long run.** At least 24 hours, better a week. Look for restarts, warnings and jumps in rate, and check that the rate falls slightly when the pressure rises.

---

## If something is wrong

| What you see | Look at |
|---|---|
| Supply hits its limit at once | short on 5 V or 3.3 V, or a part turned round. Feel for heat |
| No RPI-RP2 drive | USB-A to C cable? Power in 5V IN? Hold BOOT while powering up. Then TP3, the crystal Y1, U1's solder joints |
| Drive appears, but nothing runs after loading | memory chip U4; load `muon3.elf` with the Debug Probe and let it verify |
| Fast blinking light | bias fault. `status` names it |
| `too low` | D2 turned round, F1 tripped, a short on the bias, L1 or Q1 |
| `no reading` | R27, R28, R29 |
| `too high` | bias off at once, then R24 to R26 and R30 |
| One channel gives no test pulse | compare TP11, TP13 and TP15 with the scope, then the hit line. That separates amplifier from comparator |
| Warning 8, input stuck | light leak, or a threshold too close to the baseline |
| Many pairs with the tiles far apart | light leak, or threshold too low |

## Record sheet

One column per board. Keep it with the serial number written on the back.

| | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Serial (`device` in `status`) | | | | | |
| Current: empty / running, mA | | | | | |
| 3V3 / 3V3A / VREF, V | | | | | |
| `sensors` | | | | | |
| `zero_mv`: 0 / 1 / 2 | | | | | |
| Test pulse, mV: 0 / 1 / 2 | | | | | |
| `triples` of 100 | | | | | |
| TP9 at 56.5 / 66.5 / 79.5 V | | | | | |
| `hv_cal` | | | | | |
| Trims at 71.5 / 69.5 / 67.5 V | | | | | |
| Passed, date, initials | | | | | |

| Tile | Voltage | Dark current, µA | `mv_pe` | Rate, lights off / on |
|---|---|---|---|---|
| IH-1-28 | | | | |
| IH-2-12 | | | | |
