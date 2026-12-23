# all.sh "shots" "shots" ...: render batches side by side on Chimera and fetch the pictures into r3/
cd "$(dirname "$0")"; for f in *.py; do python3 -c "import ast,sys;ast.parse(open(sys.argv[1]).read())" $f || exit 1; done
COPYFILE_DISABLE=1 tar --no-xattrs -czf - *.py | ssh -o BatchMode=yes chimera "tar -xzf - -C C:/Users/sawaiz/muon3/ph/ort"; rm -f r3/log_*; i=0
for b in "$@"; do i=$((i+1)); (ssh -o BatchMode=yes -o ServerAliveInterval=20 chimera "\"C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe\" -b --factory-startup --python C:/Users/sawaiz/muon3/ph/ort/go.py -- C:/Users/sawaiz/muon3/ph/ort/out $b $DRAFT" 2>&1 | tr -d '\r' | grep --line-buffered -E "wrote|Error|line [0-9]|^  File" > r3/log_$i) & done; wait
grep -h Error r3/log_* | grep -v HIPEW | cut -c1-420; f=$(cat r3/log_* | grep -oE 'p[0-9]{3}_[0-9]\.jpg' | sort -u | tr '\n' ' '); echo "$f" | wc -w
[ -n "$f" ] && ssh -o BatchMode=yes chimera "cd /d C:\\Users\\sawaiz\\muon3\\ph\\ort\\out && tar -cf - $f" | tar -xf - -C r3
