# hero.sh "jobs" "jobs" ...: send only the character kit, render the jobs side by side on Chimera, fetch just those pictures
P=C:/Users/sawaiz/muon3/ph/jet; cd "$(dirname "$0")"; mkdir -p r3
COPYFILE_DISABLE=1 tar --no-xattrs -czf - hero.py jet3d.py tex/h_*.png | ssh -o BatchMode=yes chimera "tar -xzf - -C $P"
i=0; for b in "$@"; do i=$((i+1)); (bash ch3.sh hero.py $b > r3/hlog_$i 2>&1; cat r3/hlog_$i | grep -v HIPEW | grep -E "Error|line " | cut -c1-300; f=$(grep -oE 'hero_[a-zA-Z]+\.jpg' r3/hlog_$i | sort -u); [ -n "$f" ] && scp -q -o BatchMode=yes $(for x in $f; do echo "chimera:$P/out/$x"; done) r3/) & done; wait
