# ch3.sh script.py [args]: send the kit to Chimera, run a Blender script there, bring the pictures back to r3/
P=C:/Users/sawaiz/muon3/ph/jet; cd "$(dirname "$0")"; mkdir -p r3
ssh -o BatchMode=yes chimera 'mkdir C:\Users\sawaiz\muon3\ph\jet\out 2>nul' ; COPYFILE_DISABLE=1 tar --no-xattrs -cf - *.py tex data | ssh -o BatchMode=yes chimera "tar -xf - -C $P"
