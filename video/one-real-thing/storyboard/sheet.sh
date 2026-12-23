# sheet.sh out.jpg cols pNNN_i ...: contact sheet of rendered frames
o=$1; c=$2; shift 2; cd "$(dirname "$0")/r3"; magick montage $(for f in "$@"; do echo $f.jpg; done) -font /System/Library/Fonts/Helvetica.ttc -pointsize 14 -label '%t' -tile ${c}x -geometry 620x+4+4 -background '#222' -fill white "$o"
