"""Paints the textures for the second character kit (hero.py): faces, splashed coats, muted city. python3 hero_tex.py"""
import random,math,subprocess,os
from concurrent.futures import ThreadPoolExecutor
TX={}; D='#1d1218'
sv=lambda w,h,s:f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{s}</svg>'
def face(mouth,brow=26,out=0,eye='open'):
    # stubble as one flat patch, almond eyes, heavy brows, mustache. brow above 0 is stern, below 0 worried
    o='<path d="M40,470 L120,600 L236,690 L330,640 L433,628 L536,640 L630,690 L746,600 L826,470 L800,800 L600,1000 L266,1000 L66,800Z" fill="#8a5f4e"/>'
    for s,x in ((-1,253),(1,613)):
        if eye=='shut': o+=f'<path d="M{x-96},300 L{x-40},350 L{x+40},350 L{x+96},300" fill="none" stroke="{D}" stroke-width="30" stroke-linejoin="round"/>'
        else:
            t=-34 if eye=='wide' else 0; w=.62 if eye=='wide' else 1; c=x+out
            o+=f'<path d="M{x-s*92},352 L{x-s*66},{276+t} L{x+s*20},{248+t} L{x+s*104},{290+t} L{x+s*84},356 L{x},{380-t*.4:.0f}Z" fill="#fff" stroke="{D}" stroke-width="16" stroke-linejoin="round"/>'
            o+=f'<path d="M{c-36*w:.0f},{312-52*w:.0f} h{72*w:.0f} l{10*w:.0f},{54*w:.0f} -{22*w:.0f},{54*w:.0f} h-{50*w:.0f} l-{20*w:.0f},-{54*w:.0f}Z" fill="{D}"/><path d="M{c},{312-38*w:.0f} h{26*w:.0f} v{30*w:.0f} h-{26*w:.0f}Z" fill="#fff"/>'
            if eye=='bored': o+=f'<path d="M{x-s*110},318 L{x-s*80},236 L{x+s*20},226 L{x+s*124},270 L{x+s*108},318Z" fill="#c08a68"/><path d="M{x-s*104},318 H{x+s*108}" stroke="{D}" stroke-width="26"/>'
            else: o+=f'<path d="M{x-s*92},{340+t} L{x-s*66},{268+t} L{x+s*20},{240+t} L{x+s*118},{284+t}" fill="none" stroke="{D}" stroke-width="34" stroke-linejoin="round"/>'
        y=-40 if eye=='wide' else 0; o+=f'<path d="M{x-s*112},{196+brow+y} L{x+s*30},{150-brow*.4+y:.0f} L{x+s*140},{190-brow+y} L{x+s*26},{204-brow*.4+y:.0f} L{x-s*108},{250+brow+y}Z" fill="{D}"/>'
    o+=f'<path d="M433,596 L330,612 L226,700 L330,676 L433,668 L536,676 L640,700 L536,612Z" fill="{D}"/><path d="M392,880 h82 l-20,80 h-42Z" fill="{D}"/>'
    K=lambda d,f:f'<path d="{d}" fill="{f}" stroke="{D}" stroke-width="18" stroke-linejoin="round"/>'
    return sv(866,1000,o+{'set':K('M336,772 L470,764 L560,740','none'),'flat':K('M330,760 H536','none'),'smirk':K('M320,770 L450,784 L560,744 L604,694','none'),'sad':K('M320,808 L390,752 L476,752 L546,808','none'),'o':K('M400,716 L466,716 L500,770 L466,836 L400,836 L366,770Z','#6d1230'),'grin':K('M284,716 L433,742 L596,700 L560,812 L433,850 L322,824Z','#fff')+f'<path d="M300,776 L433,798 L578,758" fill="none" stroke="{D}" stroke-width="9"/>','shout':K('M300,712 L433,730 L580,706 L560,850 L433,900 L320,856Z','#6d1230')+'<path d="M322,722 L433,738 L560,716 L548,762 L433,778 L336,766Z" fill="#fff"/>'}[mouth])
for n,a in dict(set=('set',),grin=('grin',10),shout=('shout',44),flat=('flat',14),open=('shout',0),o=('o',-24,0,'wide'),sad=('sad',-34),smirk=('smirk',24),mad=('shout',46),shut=('smirk',0,0,'shut'),bored=('flat',0,0,'bored'),wide=('shout',-30,0,'wide'),side=('flat',12,28),sideL=('smirk',14,-28)).items(): TX['h_'+n]=face(*a)
def splash(b,p,seed,n=15,big=150):
    q=random.Random(seed); o=f'<rect width="1024" height="1024" fill="{b}"/>'
    for _ in range(n):
        x,y,r=q.uniform(0,1024),q.uniform(0,1024),q.uniform(40,big); m=q.randint(8,12); a0=q.uniform(-.5,.5)
        o+=f'<polygon fill="{p}" points="'+' '.join(f'{x+r*(1.35 if i%2 else .5)*q.uniform(.7,1.2)*math.cos(i*2*math.pi/m):.0f},{y+r*(1.7 if i%2 else .55)*q.uniform(.7,1.2)*math.sin(i*2*math.pi/m):.0f}' for i in range(m))+'"/>'
        for _ in range(3): a=q.uniform(0,6.3); d=r*q.uniform(1.6,2.4); s=q.uniform(7,20); o+=f'<rect x="{x+d*math.cos(a):.0f}" y="{y+d*math.sin(a):.0f}" width="{s:.0f}" height="{s*1.8:.0f}" fill="{p}" transform="rotate({q.uniform(-30,30):.0f} {x:.0f} {y:.0f})"/>'
    return sv(1024,1024,o)
TX['h_coatb']=splash('#211c2a','#e2437f',5,22,130); TX['h_coatd']=splash('#e9dfc4','#2b3f86',11,13); TX['h_cuff']=splash('#a8324a','#f0d9a8',2,12,110)
q=random.Random(4)
def pave():
    o='<rect width="1024" height="1024" fill="#8f8a5c"/>'
    for j in range(8):
        x=-128*(j%2)*.5
        while x<1024: w=q.choice([96,128,160]); o+=f'<rect x="{x+3:.0f}" y="{j*128+3}" width="{w-6}" height="122" fill="{q.choice(["#c9c48c","#bdb981","#d2cd98","#b5b07a"])}"/><path d="M{x+10:.0f},{j*128+112} L{x+w-12:.0f},{j*128+q.choice([104,112])}" stroke="#a7a26e" stroke-width="5"/>'; x+=w
    return sv(1024,1024,o)
TX['h_pave']=pave()
def fac(w,win,seed,t):
    q=random.Random(seed); o=f'<rect width="1024" height="1024" fill="{w}"/>'
    for j in range(8):
        y=j*128
        if t==0: o+=f'<rect y="{y+34}" width="1024" height="62" fill="{win}"/>'+''.join(f'<rect x="{i*85+4}" y="{y+38}" width="{70}" height="54" fill="{q.choice([win,win,"#8fa7a0","#5a6a7c","#d8d3a2"])}"/>' for i in range(12))+f'<rect y="{y+96}" width="1024" height="9" fill="#000" opacity=".22"/>'
        elif t==1: o+=''.join(f'<rect x="{i*128+22}" y="{y+26}" width="84" height="80" fill="{q.choice([win,win,"#7f8f94","#cfc78f"])}"/><rect x="{i*128+14}" y="{y+106}" width="100" height="10" fill="#000" opacity=".25"/>' for i in range(8))
        else: o+=''.join(f'<rect x="{i*64+6}" y="{y+8}" width="34" height="112" fill="{q.choice([win,win,win,"#6e7f86"])}"/>' for i in range(16))
    return sv(1024,1024,o)
for i,(w,g,t) in enumerate((('#cdc79a','#3f4a63',0),('#b9a878','#3a405c',1),('#a9b0a0','#3c4766',2),('#c98f5e','#43405c',1),('#8fa39a','#37425e',0))): TX[f'h_fac{i}']=fac(w,g,i+3,t)
TX['h_conc']=sv(512,512,'<rect width="512" height="512" fill="#b8b48e"/><path d="M0,3 H512 M3,0 V512" stroke="#8d8a68" stroke-width="7"/>'+''.join(f'<path d="M{q.uniform(0,480):.0f},{q.uniform(20,300):.0f} v{q.uniform(40,190):.0f}" stroke="#a5a17c" stroke-width="{q.uniform(6,18):.0f}"/>' for _ in range(9)))
def do(k):
    open(f'tex/{k}.svg','w').write(TX[k]); subprocess.run(['rsvg-convert',f'tex/{k}.svg','-o',f'tex/{k}.png'],check=True); os.remove(f'tex/{k}.svg')
if __name__=='__main__': list(ThreadPoolExecutor(4).map(do,TX)); print(len(TX),'textures')
