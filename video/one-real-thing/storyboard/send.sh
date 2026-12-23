# send.sh: copy everything Blender needs to its own folder on Chimera
cd "$(dirname "$0")"; ssh -o BatchMode=yes chimera 'mkdir C:\Users\sawaiz\muon3\ph\ort\out 2>nul'; COPYFILE_DISABLE=1 tar --no-xattrs -cf - *.py tex data | ssh -o BatchMode=yes chimera "tar -xf - -C C:/Users/sawaiz/muon3/ph/ort"
