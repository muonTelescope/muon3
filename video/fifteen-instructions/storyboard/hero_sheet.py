"""Lays the rendered character options out on one sheet: ../characters/options.jpg"""
import subprocess
N={'A':('Wool coat','Closest to your photos'),'B':('Splash coat','The outfit you described'),'C':('Courier','Cropped blazer, widest shapes'),'D':('High collar','Sharpest silhouette')}
F='/System/Library/Fonts/Avenir Next.ttc'; rows=[]
for k,(a,b) in N.items():
    o=f'r3/hrow_{k}.png'; rows.append(o)
    subprocess.run(['magick','(',f'r3/hero_act{k}.jpg','-resize','1120x630!',')','(',f'r3/hero_turn{k}.jpg','-gravity','center','-crop','1600x860+0+0','+repage','-resize','1172x630!',')','(',f'r3/hero_face{k}.jpg','-resize','630x630!',')','+append','-gravity','NorthWest','-font',F,'-fill','#1a0f14','-draw','polygon 0,0 470,0 440,104 0,104','-fill','#F3DD84','-pointsize','44','-annotate','+24+8',f'{k}  {a}','-fill','white','-pointsize','25','-annotate','+26+62',b,o],check=True)
subprocess.run(['magick',*rows,'-background','#1a0f14','-splice','0x8','-append','-quality','90','../characters/options.jpg'],check=True)
subprocess.run(['magick','r3/hero_line.jpg','-quality','92','../characters/lineup.jpg'],check=True)
