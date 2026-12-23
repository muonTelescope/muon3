from pc import *
o=bands(['#E9D8B4','#E3CFA6','#DCC597'],0,720,6)
o+=person('S',150,440,1.1,m='smile',ra=(60,140),b='one')+person('S',330,440,1.1,specs='aviator',m='grin',la=(-50,-130),b='up')+person('S',540,440,1.1,specs='aviator',hat=True,m='flat')
o+=person('V',760,440,1.1,ra=(40,150),hold=RULE)+person('R',980,440,1.1,ra=(40,150),hold=WRENCH)+person('V',1160,440,1.0,m='smile',e='shut',b='up')
o+=pickup(210,700,.95)+wagon(620,700,.95)+monster(1050,712,.78,puff=True)
open('char.svg','w').write(svg(o))
import subprocess,os; os.makedirs('pj',exist_ok=True); subprocess.run('rsvg-convert char.svg -o char.png && magick char.png -quality 90 pj/char.jpg && rm char.png char.svg',shell=True,check=True)
