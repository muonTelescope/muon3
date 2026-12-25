# A holder for three wrapped sPHENIX tiles

**Newer version:** [the see-through tower](lamp.md) has softer shapes, translucent plastic, tidy cables and mounts for lights. This page explains the reasoning both share.

*24 December 2026. A design study. Nothing here has been printed or built. The electronics (REV 0.2 board, U.FL connectors) stay as they are.*

**Result: the tower.** Three tiles sit inside a tile-shaped tower of thin printed tubes. Each tube is one continuous line of plastic ("vase mode"). The wall sets the spacing, carries the tiles, holds the board and keeps fingers away from the 84 V bias. It needs **5 printed parts and 10 screws**, where today's frame has about 110 pieces.

| Front | Rear |
|---|---|
| ![Tower, front](holder/tower_front.jpg) | ![Tower, rear, with the USB cable leaving at the top](holder/tower_rear.jpg) |

![Cutaway: three tiles on their ledges, board and cables in the duct](holder/tower_cut.jpg)

## 1. Which requirements were real?

| Requirement | Who needs it | Verdict |
|---|---|---|
| Tiles aligned to a fraction of a millimetre | nobody | **Deleted.** 3 mm sideways changes the count by less than 0.2 %, 2° of tilt by 0.05 % or less |
| Exact, steady gap | the count rate | **Kept.** It is the only dimension that matters: 1 mm changes the rate by 0.6–0.8 % |
| Equal gaps | habit | **Changed** to 50 and 100 mm. The three pairs of tiles then see 50, 100 and 150 mm: three viewing cones from three tiles |
| Adjustable frame | nobody, once the gaps are chosen | **Deleted**, with the extrusions, brackets and T-nuts |
| Phone fixed to the station | nobody | **Deleted.** Any stand will do |
| Board within reach of a 77 mm cable | the old cables | **Deleted.** New cables are fitted at the sensor, in any length |
| Foam between the tiles | an earlier version of this design | **Deleted.** The printed wall does the same job, and foam burns |
| Same part for all 12 tile shapes | the parts list | **Dropped.** One script makes all 12, and a printer doesn't care |

## 2. Three cones

Simple simulation: straight muons, every tile fully efficient. Angles are the average from straight up.

| Tiles used | Gap | Shape 1 (smallest) | Shape 6 | Shape 12 (largest) |
|---|---|---|---|---|
| lower and middle | 50 mm | 149 a minute, 29.3° | 170, 29.5° | 277, 30.1° |
| middle and upper | 100 mm | 100 a minute, 24.7° | 116, 25.2° | 200, 26.5° |
| lower and upper | 150 mm | 68 a minute, 20.8° | 81, 21.5° | 147, 23.4° |

- The firmware already counts all three pairs, so nothing changes there.
- The cones overlap heavily. They show a *trend* with angle, not separate directions.
- A muon that crosses the outer two tiles must cross the middle one. Each miss there measures that tile's efficiency for free.

## 3. How the tower works

![Exploded view](holder/tower_exploded.jpg)

1. **The wall is the spacer.** Each tube slides 6 mm over the one below and stops on a 45° shoulder. Tile thickness doesn't affect the spacing.
2. **The wall is the shelf.** The top of each tube leans inwards and ends in a ledge under the tile's edge.
3. **The wall is the clamp.** A waist in the next tube sits 1 mm above the tile, over a strip of soft foam tape. It centres the tile and stops it lifting.
4. **The wall is the cable duct.** A pocket behind the sensor corner runs the full height.
5. **The wall is the board mount.** The board drops into the duct from the top, U.FL jacks down and USB up. A narrower section stops it at the right height, and the cap holds it in.
6. **The duct is a chimney.** The bottom is open, so cool air enters below and warm air leaves through slots in the cap.

**Parts:** base, short tube, tall tube, cap, board back plate; 6 self-tapping screws through the overlaps, 4 M3 screws for the board; 4 rubber feet, foam tape, three identical cables. The board keeps its existing printed cover.

**Cables:** the longest run needs about 150 mm, so order three identical 180 mm cables and leave the slack in the duct.

**Assembly, one screwdriver:** screw the board into its cover and back plate → tile on the base → short tube → tile → tall tube → tile → plug in the three cables and drop the board in → cap → six screws.

## 4. Checks

| Check, all 12 shapes | Result |
|---|---|
| Vase mode: one closed line in every layer, no holes | yes, all 36 tubes |
| Steepest overhang | 48° (shape 1) to 55° (shape 12), only at the corners; the walls are at 45° |
| Overlaps between parts, tiles, board and cover | none, except that the sharp corner of tile 12 touches the clamping waist (0.6 mm³); a taped corner is rounder |
| Tubes slide down over the tiles, board drops in from the top | yes |
| Tilt before it tips over | 27–31° |
| Weight of the printed parts | 205–313 g; a whole station weighs about 0.8–1.3 kg |
| Vase-mode printing time at 12 mm³/s (0.8 mm nozzle; my assumption) | 2.4–3.6 hours for the three tubes; cap and back plate extra |

- **Warming by 10 °C** moves the 100 mm gap by 0.04–0.08 mm, or 0.03–0.06 % in count rate. PETG data sheets give [4.3](https://xometry.asia/wp-content/uploads/2021/03/1773385866-PETG-FDM-Datasheet.pdf) to [8](https://evolt.pt/wp-content/uploads/2024/09/Filamento-Impressao-3D_PETG_REV01_22-1.pdf) × 10⁻⁵ per °C.
- **Printer size:** shapes 1–8 fit a 256 mm bed (shape 8 needs 248 mm). Shapes 9–11 need a 300 mm bed, shape 12 a 350 mm one.
- **Plastic:** black PETG. A flame-retardant grade, [Prusament PETG V0](https://www.prusa3d.com/en/product/prusament-petg-v0-jet-black-1kg), costs $55 a kilogram, or about $11–17 a tower. Ordinary PETG should cost less than half that.

![The tower for all 12 tile shapes](holder/family.jpg)

## 5. The other designs

![Layer cake, mast and toast rack](holder/compare.jpg)

| Design | Good | Bad |
|---|---|---|
| **A. Layer cake:** foam slabs and two straps | no printer needed; protects well; the tile is its own cutting template | foam thickness varies and foam burns; led to the tower |
| **B. Mast:** one post, three jaws | same parts for all 12 shapes; tiles easy to see | exposed to knocks; the largest tile sags 1.0 mm (0.12 mm for the smallest) |
| **C. Toast rack:** one bent aluminium sheet | steadiest gap; one part and a latch | a different factory-cut sheet for each shape; bias connectors exposed |

## 6. What could go wrong

1. **The fit between tubes** is 0.2 mm on paper. Print the base and the bottom 20 mm of the short tube first.
2. **The taped sensor bump** is modelled as 39 × 20 × 10 mm, read from photos of shapes 1 and 2, with its thickness guessed. Measure it on every shape after fitting the new cables.
3. **New cables mean opening the wrap.** Test each tile for light leaks afterwards, first in the dark and then under a lamp. The tower dims the light but isn't light-tight.
4. **Flat thin walls can bow.** Three grooves stiffen them. If they still bow, use a 1.0 mm line.
5. **Heat near the top sensor.** The board uses about 0.3 W and sits near the top tile's sensor. Compare the three tile temperatures on the first station.
6. **Mark the real gaps.** Measure both once with calipers and enter them in the station's record.

## 7. Files

`hw/case/holder/`: `tower.py` (models), `tower_check.py` (checks), `model.py` and `check.py` (designs A–C), `cones.py`, `sag.py`, `render.py`. The scripts write STEP and STL files to `hw/out/tri/holder/`. For vase mode, slice the solid `*_vase` files with no bottom layers.
