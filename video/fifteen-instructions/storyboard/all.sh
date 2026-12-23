# all.sh "cues" "cues" ...: render batches side by side on Chimera and fetch the pictures
cd "$(dirname "$0")"; for f in *.py; do python3 -c "import ast,sys;ast.parse(open(sys.argv[1]).read())" $f || exit 1; done; COPYFILE_DISABLE=1 tar --no-xattrs -czf - *.py tex/h_*.png | ssh -o BatchMode=yes chimera "tar -xzf - -C C:/Users/sawaiz/muon3/ph/jet"; rm -f r3/log_*; i=0; for b in "$@"; do i=$((i+1)); (bash ch3.sh go.py $b > r3/log_$i 2>&1) & done; wait; grep -h Error r3/log_* | grep -v HIPEW | cut -c1-330; cat r3/log_* | grep -c wrote
f=$(cat r3/log_* | grep -oE 'p[0-9]{3}_[0-9]\.jpg' | sort -u | tr '\n' ' ')
[ -n "$f" ] && ssh -o BatchMode=yes chimera "cd /d C:\\Users\\sawaiz\\muon3\\ph\\jet\\out && tar -cf - $f" | tar -xf - -C r3
