#!/bin/zsh
# Place, route with Freerouting on another machine (or locally: set FR to a command that reads a .dsn on stdin and writes the .ses to stdout), import, check.
# KiCad 10 + Freerouting 2.6 (https://github.com/freerouting/freerouting). Takes about 2 minutes.
set -e; cd ${0:a:h}; export PYTHONWARNINGS=ignore
PY=${KICAD_PYTHON:-/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3}; export KICAD_CLI=${KICAD_CLI:-$(command -v kicad-cli)}
T=$(mktemp -d); quiet() { grep -v stdpbase || true }
FR=${FR:-"ssh -o BatchMode=yes chimera wsl -- bash ~/muon3/opt/fr/route.sh"}
python3 make_sch.py; echo; $PY make_pcb.py place 2>&1 | quiet; python3 make_sch.py > /dev/null; $PY make_pcb.py dsn $T/s.dsn 2>&1 | quiet
${=FR} < $T/s.dsn > $T/s.ses; $PY make_pcb.py ses $T/s.ses 2>&1 | quiet; python3 make_sch.py > /dev/null
$PY make_pcb.py neck 2>&1 | quiet; python3 make_sch.py > /dev/null
cd station; kicad-cli sch erc --severity-error --exit-code-violations -o $T/erc.txt station.kicad_sch 2>/dev/null | tail -2
kicad-cli pcb drc --refill-zones --save-board --schematic-parity --severity-error --exit-code-violations -o $T/drc.txt station.kicad_pcb | tail -5
