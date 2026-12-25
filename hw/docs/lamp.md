# The see-through tower

The [printed tower](holder.md), reshaped into soft, translucent sections that show the tiles, the board and the cables. The phone hangs on the window beside it. There are empty mounts for lights, which can be added later without reprinting anything. **Nothing has been printed yet.** Shape 1, the smallest tile, comes first.

![On a lab desk, with the phone on the window](holder/lamp_lab.jpg)

## What changed

| | First tower | This one |
|---|---|---|
| Shape | flat walls, tight corners | each section bulges like a pebble and pinches in at the tiles, so the 50 and 100 mm gaps show from outside |
| Plastic | black PETG | translucent: deep blue base, blue, teal, clear top |
| Phone | on its own stand | on the window beside the tower |
| Board | jacks down, USB up | just under the top, jacks up, USB down |
| USB cables | loop over the top | run down inside and leave at the foot |
| Tile cables | loose in the duct | one marked groove each |
| Joints | screws through two thin walls | screws from the back into one stiff panel |

## The phone on the window

![Close view](holder/lamp_lab_close.jpg)

The phone sits in an ordinary suction-cup holder on the glass, screen facing the room. Nothing is printed for it, so any phone works.

- **Cable:** a 1 m USB-C cable leaves the foot of the tower together with the power cable and runs along the desk to the window.
- **Distance:** in this layout the phone is about 37 cm from the amplifiers, instead of 5 cm in the earlier cradle on top. That should help against radio noise.
- **Tower:** nothing rests on it, so nothing extra lies above the tiles.

![The tower alone](holder/lamp_front.jpg)

## The lift-out panel

![The panel from the back and from the front](holder/lamp_panel.jpg)

One flat part carries everything electrical:

- **Tile cables:** three straight grooves on the front, marked 0, 1 and 2. Each starts just above its tile and ends at its own jack. A narrower lip every 30 mm holds the cable in.
- **USB cables:** forks keep them straight. A cable tie at the bottom takes any tug, so it never reaches the board.
- **Lights, later:** an empty seat, 10.4 mm wide, for a standard 10 mm LED strip, with a slot for its three wires just below the board.
- **Back:** the name MUON3 and a flat spot for a station number sticker.

It prints front face down. The slicer warned about the first bridges over the grooves, so test a short piece.

**Cable lengths for shape 1, with about 20 mm to spare:** 220 mm (tile 0, bottom), 180 mm (tile 1), 95 mm (tile 2, top). They are different on purpose, so there are no loops to hide.

## Assembly

![Exploded view](holder/lamp_exploded.jpg)

1. Screw the board and its cover to the panel. Plug in both USB cables and tie them.
2. Thread both USB cables out through the foot and stand the panel in the base.
3. Lay tile 0 on the base, press its cable into groove 0 and plug it in.
4. Slide the short section down over the panel. Add tile 1 and its cable.
5. Slide the tall section down. Add tile 2 and its cable, then the top.
6. Put in the screws: two at the back of each joint, one at the front.
7. Put the phone in its holder on the window and plug it in.

That is 13 screws with one screwdriver: 9 at the joints and 4 for the board. With the top off, the board's connectors can be reached from above. **The bias is up to 84 V: switch it off before lifting the top.**

Vase mode can't print holes, so the sections must be drilled. A small printed guide (`jig.stl`) hooks under the skirt of a section and marks the two rear holes.

## Printing shape 1

Sliced in PrusaSlicer for a 256 mm printer with a 0.4 mm nozzle:

| Part | Mode | Plastic | Time |
|---|---|---|---|
| base | ordinary | 102 g | 3 h 57 min |
| short section | vase, 0.7 mm line | 34 g | 53 min |
| tall section | vase, 0.7 mm line | 62 g | 1 h 36 min |
| top | vase, 0.7 mm line, printed upside down | 62 g | 3 h 32 min |
| panel | ordinary | 61 g | 3 h 38 min |
| **Total** | | **322 g** | **about 13½ hours** |

The short and tall sections have one closed outline at every height checked. The top starts with four flat layers, which form its lid.

For clear plastic, makers and users suggest dry filament, a hot nozzle, slow printing and little or no fan ([Qidi](https://wiki.qidi3d.com/en/filament/transparent-PETG), [Snapmaker](https://www.snapmaker.com/blog/how-to-3d-print-clear-filament/)). Expect frosted, not glassy: the renders are probably clearer than a real print.

## Checks

| Check | Shape 1 |
|---|---|
| Overlaps between parts, tiles, board, cover and plugs | none |
| Sections slide down over everything already in place | yes |
| Steepest overhang in the vase parts | 57°, at the corners |
| Tilt before it tips over | 30° |
| Weight with tiles and board | about 0.8 kg |

**Other shapes:** 2 and 3 pass the same fit checks. From shape 4 up, the sections overlap slightly at the sharp rear corner, and the overhangs get steeper. That corner has to be redrawn before those are printed.

## Adding the lights later

![How it could look with a strip fitted](holder/lamp_glow.jpg)

This picture is an idea, not a tested lamp. The board needs no change: 5 V, ground and a signal are on the test pads TP1, TP2 and TP17. TP17 now drives tile 0's small hit light, which the strip would replace.

- **Signal level:** the board sends 3.3 V. At 5 V, the [WS2812B V5](https://learn.watterott.com/kb/ws281x/WS2812B-v5.pdf) needs about 3.15 V and the [V6](https://www.tinytronics.nl/product_files/000438_WS2812B-V6_datasheet.pdf) about 2.75 V. Use the V6, or add a level shifter.
- **Light leaks:** the LEDs sit right behind the tiles. Compare the count rate with the lamp off, steady and flashing. If it changes at all, the lamp dims or switches off, and each record says whether it was on.
- **Power:** limit the strip to 0.5 A in the firmware.

## What could go wrong

1. **The joints** have about 0.3 mm of clearance. Print the bottom 20 mm of a section and the top of the base first.
2. **The front screw** holds only in thin plastic. The two rear screws go into the panel and carry the load.
3. **The sensor bump** is still taken from photos. Measure it before printing the panel.
4. **A clear wall lets in light.** The tiles depend on their own wrapping, so test each one under a bright lamp after changing its cable.
5. **Longer cables** add a little capacitance at the amplifier input. Compare the pulses of tiles 0 and 2 on the first station.
6. **Sun through the window.** Direct sun warms the sensors, which changes their gain, and tests the wrapping hardest. Keep the tower out of the direct beam, and compare a sunny hour with the same hour under a dark cloth.
7. **The phone in the sun** can overheat and stop charging, and a suction cup can let go. A shaded window, or one facing north, is better.
8. **The phone's radio.** Compare the rates once with the phone in flight mode and once on Wi-Fi.
9. **Heat inside:** air enters through the open base and leaves through slots in the top. This hasn't been simulated.

## Files

`hw/case/holder/`: `lamp.py` (models), `lamp_check.py` (checks), `slice.sh` (slicing), `render.py` (pictures). Print files go to `hw/out/tri/holder/lamp_01/`. Slice the `*_vase` files in spiral mode.
