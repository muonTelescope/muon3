# ch3.sh script.py [args]: send the kit to Chimera, run a Blender script there, bring the pictures back to r3/
P=C:/Users/sawaiz/muon3/ph/jet; cd "$(dirname "$0")"; mkdir -p r3
ssh -o BatchMode=yes -o ServerAliveInterval=20 chimera "\"C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe\" -b --factory-startup --python $P/$1 -- $P/out ${@:2}" 2>&1 | tr -d '\r' | grep -E "wrote|Error|line [0-9]|^  File|OPTIX"
