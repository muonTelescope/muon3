#!/bin/bash
# relief.sh OUTDIR: everything the renders need from the KiCad board: station.glb with every copper, mask and silkscreen shape, and the copper relief under the mask
set -e; cd "$(dirname "$0")/../../kicad/station"; O=$1; mkdir -p "$O"; T=$(mktemp -d)
kicad-cli pcb export glb -f --user-origin 50x50mm --subst-models --include-tracks --include-pads --include-zones --include-inner-copper --include-silkscreen --include-soldermask --cut-vias-in-body -o "$O/station.glb" station.kicad_pcb 2>&1 | grep -E "not found|created" || true
for s in F B; do
  kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet --black-and-white --drill-shape-opt 2 -l $s.Cu -o $T/$s.svg station.kicad_pcb > /dev/null 2>&1
  rsvg-convert -w 6320 -h 3680 -b white $T/$s.svg | magick - -colorspace Gray -negate -blur 0x1.6 "$O/relief_$s.png"
done; rm -r "$T"; ls -la "$O"
