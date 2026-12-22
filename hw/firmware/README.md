# Station firmware

Runs on the RP2040 of the [station board](../../README.md#2-the-board). It counts coincidences, controls the bias, reads the sensors, stores one record a
minute and talks over USB. **It has only run in an emulator, never on a real board.**

![Firmware overview](../docs/tri/firmware.png)

## Load it onto a board

1. Build it, or use an existing `muon3.uf2`:

   ```bash
   export PICO_SDK_PATH=/path/to/pico-sdk        # version 2.x, with its tinyusb submodule
   cmake -B build -G Ninja && ninja -C build     # needs arm-none-eabi-gcc
   ```

2. Connect a computer to the port marked **PHONE** with a **USB-A to USB-C** cable. A C-to-C cable does not work here, because the board is the
   power source on that port.
3. Hold BOOT, then power the board from the port marked **5V 3A IN**. A drive called RPI-RP2 appears.
4. Copy `muon3.uf2` onto it. Later updates need no button: send `bootsel` (below).

## Use it from a computer

[muon3.py](muon3.py) needs only Python 3.8 on macOS or Linux.

| Command | What it does |
|---|---|
| `./muon3.py status` | settings and state |
| `./muon3.py pulse` | test pulses through all three channels, no tile needed |
| `./muon3.py setup 68.1 67.9 68.4` | stores each tile's operating voltage at 25 °C, from its label (example values). `-` marks a missing tile |
| `./muon3.py bias on` | ramps the bias, then lets it settle for 30 s |
| `./muon3.py scan --save` | in the dark: finds the size of one photoelectron and stores it |
| `./muon3.py live` | counts every second, a full record every minute |
| `./muon3.py download out.csv` | the stored minutes; run it again to add only new ones |
| `./muon3.py set autostart 1` | bias on by itself after a power cut |

The bias stays off until the operating voltage of every tile is entered. A missing tile is marked with `setup 68.1 - 68.4`: it needs no voltage and is left out of the
bias and of the calibration. **Its connector still carries the bias,** so keep it covered. The voltages are those across the sensor; the firmware adds the 1.5 V at the
sensor's other side. The bias is refused if the tiles differ by more than about 6 V, which is more than the trims can take up. After that it stays off at power-up too, unless `autostart` is set.

## Status light

| Light | Meaning |
|---|---|
| one short flash every 2 s | counting |
| two flashes | running, bias off |
| slow blink, once a second | bias ramping or settling |
| fast blink | bias fault |

**Tile lights.** HIT 0, HIT 1 and HIT 2 each flash for 50 ms when their tile takes part in a coincidence. A flash of two or three lights together is a muon candidate.

## What it does

- **Counting.** The PIO program [coinc.pio](coinc.pio) sorts events into the seven tile patterns and DMA stores them, so a busy processor
  does not lose any. Each tile's own pulses are counted separately.
- **Bias.** The shared supply follows the tile that needs the most voltage, and the trims lower the other two. The target moves by 60 mV per °C with each
  tile's thermometer. If the measured voltage is too high, too low or missing, the bias switches off and is retried 3 times, 5 minutes apart.
- **Switching off.** The trims stay on until the supply has drained, so no tile rises above its voltage.
- **Comparator offsets.** Measured at every start, before the bias, and removed from all thresholds. `status` shows them as `zero_mv`.
- **Stuck inputs.** A comparator that is on more than 20 % of the time loses muons. The station reports it, and keeps that minute out of the physics data.
- **Pulse widths.** For events that hit two or three tiles, the median time over threshold of each tile is stored every minute. A slow fall means that tile gives
  less light, or its threshold has shifted.
- **Light.** The brightest reading of each minute is stored. The light sensor is skipped while a light on the board is on.
- **Pressure.** The HP203B on the board is used, unless a BMP581 is plugged into the I²C port. The last CSV column names the sensor that was used.
- **Storage.** The 16 MB flash chip holds 122,816 one-minute records, about 12 weeks. Then the oldest are overwritten. Every record has a checksum, and a
  power cut can only cost the minute being written.
- **Phone.** When a phone is plugged in, the board supplies 5 V, asks for Android accessory mode and sends the same messages as to a computer. The Android app does not
  exist yet.

## Messages

One JSON object per line, in both directions. An optional `id` in a command comes back in its reply.

| Command | Fields |
|---|---|
| `status`, `log`, `packet`, `pulse`, `stop`, `bootsel` | none |
| `time` | `epoch`: Unix time in seconds |
| `read` | `from`: first record, `n`: how many. Both optional |
| `set` | `key`, `value`, and `tile` (0 to 2) where it applies. Keys: `label`, `vop25`, `mv_pe`, `thr_pe`, `trim_vbe`, `tc`, `autostart`, `hv_measured`, `present` (1 or 0: is there a tile on this input) |

`warn` in `status` and `bias_warn` in the records add up: 1 a temperature is missing, 2 a trim is at its limit, 4 supply at its limit, 8 an input is stuck on, 16 a comparator
offset was not found, 32, 64, 128 tile 0, 1, 2 is marked absent.

| Command | Fields |
|---|---|
| `hv` | `on`: 1 or 0 |
| `scan` | `from`, `to`, `step`, `save`. All optional |

The station sends `live`, `minute`, `event`, `reply`, `packet`, `scan`, `scan_result`, `pulse_result`, and `header`, `row`, `end` for stored records. CSV rows have 54
columns. The first 19 are the columns of the existing [iOS app](https://github.com/muonTelescope/gLowCost-iOs), and `packet` is that app's version 4 data packet.

### Coincidence window

Hits up to 104 ns apart always count as one event, and hits more than about 140 ns apart never do. To change it, edit the wait marked in [coinc.pio](coinc.pio)
and rebuild; each step is 8 ns. A shorter window lets through fewer accidental pairs, but too short a window loses real muons. Tune it with real tiles.

## Tests

```bash
cc -O2 -Wall -Wextra -DSETTLE_MS=30000u -Isrc test/test_core.c src/core.c -lm -o /tmp/t && /tmp/t   # arithmetic, bias control, log, formats
python3 test/test_client.py                                                                         # muon3.py against a pretend station
cmake -B build-test -G Ninja -DTEST_FAST=ON && ninja -C build-test                                  # 3-second minutes
test/emulate.sh /path/to/rp2040js build-test/muon3.uf2 basic                                        # the whole image in an emulator; also: scan, guard
```

The emulator bench imitates the comparators, bias supply, thermometers, sensors and USB, and injects hits at known times. It runs the real program image, but it
cannot show analog noise, real USB behaviour or flash wear.

| File | Contents |
|---|---|
| `src/core.c` | everything that needs no hardware |
| `src/count.c`, `coinc.pio` | coincidences and pulse widths |
| `src/analog.c` | thresholds, bias, trims, voltage and temperature readings |
| `src/sensors.c` | pressure, humidity, tilt, light |
| `src/flashlog.c` | records and settings in flash |
| `src/usb.c` | computer and phone connection |
| `src/main.c` | the main loop, commands and calibration |
