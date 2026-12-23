o=$1; shift; magick montage -font /System/Library/Fonts/Helvetica.ttc ${@/#/pj/} -tile 4x -geometry 460x+4+4 -background white $o
