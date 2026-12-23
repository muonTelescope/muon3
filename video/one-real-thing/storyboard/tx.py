"""Paints the new textures for One Real Thing. python3 tx.py [name prefixes]; python3 tx.py labels makes the lettering that scenes.py uses."""
import math,random,json,os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
from jet import *
TX={}
def sv(w,h,s): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{s}</svg>'
def splat(x,y,r,c,seed):
    q=random.Random(seed); n=22; return f'<polygon fill="{c}" points="'+' '.join(f'{x+r*(1.25 if i%2 else .8)*q.uniform(.7,1.15)*math.cos(i*2*math.pi/n):.0f},{y+r*(1.1 if i%2 else .72)*q.uniform(.7,1.15)*math.sin(i*2*math.pi/n):.0f}' for i in range(n))+'"/>'
cap=lambda f=WHT:''.join(T(700,y,s,z,c,w=30,sk=0) for y,s,z,c in ((150,'COSMIC RAY GOES',150,f),(310,'THROUGH MY CAT!!',150,'#FFE100' if f==WHT else f),(440,'(REAL) (NOT CLICKBAIT)',92,f)))
TX['cap']=sv(1400,500,cap())
TX['title']=sv(2100,1000,splat(520,430,330,MAG,3)+splat(1560,560,330,PUR,8)+tag(1050,440,'ONE REAL',420,LIME,-5,'#2f9a2a',seed=2)+tag(1090,850,'THING',430,YEL,-5,ORG,seed=4))
rule=lambda a,b,s:sv(1900,1120,s+tag(950,330,'RULE ONE:',290,a,-4,None,seed=1)+tag(950,640,'BRING THREE',310,b,-4,None,seed=2)+tag(950,960,'WITNESSES',310,b,-4,None,seed=3))
TX['rule']=rule(CYA,WHT,''); TX['rule_lit']=rule(YEL,LIME,splat(500,560,480,ORG,12)+splat(1400,560,480,MAG,13))
for n,a,b in (('sp_re','RE','#2f9a2a'),('sp_real','REAL','#2f9a2a')): TX[n]=sv(1300,700,tag(650,500,a+('\u2003' if a=='RE' else ''),470,LIME,-6,b,seed=5))
# rubber-stamp marks: worn ink, transparent
def mark(s,c,z=190):
    q=random.Random(len(s)*7); w=len(s)*z*.56+130; h=z*1.5; i=uid(); hole=''.join(f'<ellipse cx="{q.uniform(0,w+80):.0f}" cy="{q.uniform(0,h+80):.0f}" rx="{q.uniform(2,11):.0f}" ry="{q.uniform(2,7):.0f}" fill="#000"/>' for _ in range(int(w/9)))
    return sv(int(w+80),int(h+80),f'<mask id="{i}"><rect width="{w+80}" height="{h+80}" fill="#fff"/>{hole}</mask><g mask="url(#{i})">'+R(40,40,w,h,'none',22,c,r=22)+R(64,64,w-48,h-48,'none',7,c,r=12)+T(40+w/2,40+h*.5+z*.35,s,z,c,w=0,sk=0,ink=c)+'</g>')
SC_={'FAKE':'#E8262F','REAL':'#1f9f2c','UNPROVEN':'#f08a00','EXAMPLE':'#1f7fd0','FIXED':'#1f9f2c'}
for s,c in SC_.items(): TX['mk_'+s.lower()]=mark(s,c)
face_=lambda s,c:sv(int(len(s)*96+90),200,R(0,0,len(s)*96+90,200,c,0)+T((len(s)*96+90)/2,152,s,150,WHT,w=0,sk=0))
for s,c in SC_.items(): TX['sf_'+s.lower()]=face_(s,c)
# 1912 theater flats
def flat(w,h,seed,sun=False):
    q=random.Random(seed); o=R(0,0,w,h,'#a9c4bd',0); 
    for i in range(int(h/70)): y=i*70+q.uniform(-10,10); o+=f'<path d="M0,{y:.0f} q{w/4:.0f},{q.uniform(-26,26):.0f} {w/2:.0f},0 t{w/2:.0f},0" fill="none" stroke="{q.choice(["#b9d1c8","#9ab8b2"])}" stroke-width="26"/>'
    for _ in range(int(w*h/260000)+2):
        x,y=q.uniform(.08,.92)*w,q.uniform(.06,.66)*h; k=q.uniform(.7,1.3); o+=G(''.join(C(a,b,r,'#f3ead0',7,'#6d5a48') for a,b,r in((-90,0,52),(80,6,56),(-20,-34,70),(30,-20,62)))+R(-140,4,280,60,'#f3ead0',0),x,y,k)
    return o
TX['bk1912']=sv(1600,900,flat(1600,900,5)+P('M0,900 V640 L260,470 L430,600 L700,380 L960,610 L1180,480 L1600,690 V900Z','#8a9a78',8,'#5a4a3c')+P('M0,900 V760 Q420,660 800,770 T1600,740 V900Z','#a8925a',8,'#5a4a3c')+R(6,6,1588,888,'none',12,'#6d4a30'))
TX['sky_roll']=sv(900,1800,flat(900,1800,9))
TX['planks']=sv(512,512,''.join(R(0,i*64,512,64,c,0)+ln(0,i*64,512,i*64,'#5a3a26',5)+C(30+i*37%400,i*64+32,4,'#5a3a26',0) for i,c in enumerate(['#a8703f','#b57a46','#a06838','#ad7442']*2)))
TX['wicker']=sv(256,256,R(0,0,256,256,'#b5813f',0)+''.join(R((i*32+(j%2)*16)%272-16,j*21.4,28,17,'#d6a45c',0) for i in range(9) for j in range(12)))
# a paper man in a very good hat: an invented cutout, not a portrait
def hess():
    K='#3a2f2a'; o=P('M150,900 L170,470 Q180,400 300,390 Q420,400 430,470 L450,900Z','#4a5568',12,K)+P('M255,395 L300,560 L345,395Z','#f4ecd8',9,K)+P('M282,410 L318,410 L330,540 L300,580 L270,540Z','#a8324a',8,K)+P('M170,480 L90,640 L130,700 L215,600Z','#4a5568',11,K)+P('M430,480 L510,640 L470,700 L385,600Z','#4a5568',11,K)+C(118,705,30,'#efc9a0',9,K)+C(482,705,30,'#efc9a0',9,K)
    o+=P('M205,250 Q205,400 300,410 Q395,400 395,250Z','#efc9a0',11,K)+C(262,300,9,K,0)+C(338,300,9,K,0)+P('M300,300 l-14,44 h26',"none",8,K)+P('M300,352 q-46,-10 -76,22 q46,14 76,-4 q30,18 76,4 q-30,-32 -76,-22Z','#6b4a30',7,K)+P('M150,232 Q300,286 450,232 Q440,206 392,212 L384,96 Q300,58 216,96 L208,212 Q160,206 150,232Z','#2e2a35',11,K)+P('M209,196 Q300,232 391,196 L389,164 Q300,198 211,164Z','#c8324a',7,K)
    return sv(600,920,f'<g filter="none">'+G(o,-8,-8).replace(K,'#fffaf0').replace('stroke-width="12"','stroke-width="46"').replace('stroke-width="11"','stroke-width="46"').replace('stroke-width="9"','stroke-width="46"')+o+'</g>')
TX['hess']=hess()
def dial():
    o=C(200,200,190,'#f6f0dc',14)+pl([(200+140*math.cos(math.radians(a)),215-140*math.sin(math.radians(a))) for a in range(20,161,5)],INK,8)
    for a in range(20,161,20): o+=ln(200+122*math.cos(math.radians(a)),215-122*math.sin(math.radians(a)),200+156*math.cos(math.radians(a)),215-156*math.sin(math.radians(a)),RED if a<70 else INK,10)
    return sv(400,400,o+T(200,330,'RAYS',52,INK,w=0,sk=0))
TX['dial']=dial()
TX['check']=sv(256,256,R(0,0,256,256,'#111',0)+''.join(R(i*32,j*32,32,32,'#ff2bd6',0) for i in range(8) for j in range(8) if (i+j)%2))
TX['h_dummy']=sv(866,1000,'<path d="M433,596 L330,612 L226,700 L330,676 L433,668 L536,676 L640,700 L536,612Z" fill="#2a2630"/>')
bits=lambda f:sv(1500,430,R(8,8,1484,414,'#150d28',16,YEL,r=30)+''.join(R(60+i*107,80,92,150,'#2c1f52' if not(f and i==0) else MAG,6,WHT,r=10)+T(106+i*107,200,'1' if f and i==0 else '0',120,WHT,w=0,sk=0) for i in range(13))+T(750,370,'ONE BIT FLIPPED = +4,096 VOTES' if f else 'THE COUNTER, IN BINARY',84,YEL if f else CON,w=0))
TX['bits1']=bits(1)
def phone(on=True):
    o=R(0,0,520,1000,'#0f2a4a',0)+C(260,420,190,'#1c4a80',0)+C(180,390,46,WHT,10)+C(340,390,46,WHT,10)+C(188,384,20,INK,0)+C(348,384,20,INK,0)+P('M150,490 Q260,650 370,490 Q260,540 150,490Z','#7a1230',12,WHT)+T(260,790,'HELLO!',120,LIME,w=0)+T(260,880,'100 % ready',62,WHT,w=0)+T(260,90,'9:41',60,WHT,w=0,sk=0)
    q=random.Random(3); c=(400,190)
    for i in range(11):
        a=i*2*math.pi/11+q.uniform(-.2,.2); p=[c]; r=0
        for _ in range(q.randint(3,6)): r+=q.uniform(50,130); p.append((c[0]+r*math.cos(a+q.uniform(-.15,.15)),c[1]+r*math.sin(a+q.uniform(-.15,.15))))
        o+=pl(p,WHT,5,.9)
    return sv(520,1000,o+''.join(pl([(c[0]+k*math.cos(i*.7),c[1]+k*math.sin(i*.7)) for i in range(10)],WHT,4,.8) for k in (40,85)))
TX['phone']=phone()
TX['lineup']=sv(1600,900,R(0,0,1600,900,'#d8d3bd',0)+''.join(ln(0,900-h*4.4,1600,900-h*4.4,'#7d7966',9 if h%50==0 else 4)+(T(70,900-h*4.4-12,h,56,'#4a4738',w=0,sk=0) if h%50==0 else '') for h in range(25,201,25)))
def pyr(v):   # vertical cut through the Great Pyramid, a sketch: 1600 wide, 1010 high
    q=random.Random(4); o='';H_=1000; i=uid(); o+=f'<clipPath id="{i}"><path d="M800,0 L1600,1010 H0Z"/></clipPath><g clip-path="url(#{i})">'+R(0,0,1600,1010,'#d3a95c',0)
    for j in range(21):
        y=j*48; o+=ln(0,y,1600,y,'#a77c3a',6); x=-40-(j%2)*55
        while x<1600: x+=q.choice([92,110,128]); o+=ln(x,y,x,y+48,'#a77c3a',5)
    D='#4a3318'; o+=pl([(520,820),(690,900),(800,1000)],D,14)+pl([(560,850),(770,760)],D,14)+P('M770,775 L1000,560 L1000,500 L770,735Z',D,0)+R(1000,520,90,42,D,0)+R(1030,430,60,70,D,0)+R(770,742,110,36,D,0)
    if v: o+=f'<path d="M760,560 L1000,400 L1030,440 L790,606Z" fill="#fff06a" opacity=".55" stroke="#fff06a" stroke-width="44" stroke-linejoin="round"/>'+P('M760,560 L1000,400 L1030,440 L790,606Z','#1a0f26',8,'#ff6b14')
    return sv(1600,1010,o+'</g><path d="M800,6 L1592,1004 H8Z" fill="none" stroke="#130b20" stroke-width="16" stroke-linejoin="round"/>')
TX['pyr0']=pyr(0); TX['pyr1']=pyr(1)
def storm(n,seed):   # invented 1.5 % storm; the scatter is real counting statistics for 158 counts a minute
    q=random.Random(seed); N=158*60*n; o=R(0,0,1280,720,'#150d28',0)+pl([(120,40),(120,650),(1240,650)],WHT,8); Y=lambda v:290-v*115; X=lambda h:120+h/240*1110; dip=lambda h:0 if h<72 else -.015*math.exp(-(h-72)/60)*min(1,(h-72)/8)
    p=[(X(h),Y(100*(q.gauss(N*(1+dip(h)),math.sqrt(N*(1+dip(h))))/N-1))) for h in range(240)]; p=[(a,max(48,min(642,b))) for a,b in p]
    for i in range(2,-4,-1): o+=ln(120,Y(i),1240,Y(i),'#4a3f86',3)+T(108,Y(i)+12,f'{i}%'.replace('-','−'),36,WHT,'end',w=0)
    return sv(1280,720,o+pl(p,INK,14)+pl(p,LIME,7)+T(1220,110,f'{n} STATION'+('S' if n>1 else ''),88,YEL,'end')+T(1230,700,'ten days, invented 1.5% storm: an example, not data',38,WHT,'end',w=0))
for n in (1,24,100): TX[f'c_{n}']=storm(n,3+n)
LAND=json.load(open('data/land.json'))
def globe():
    X=lambda a:(a+180)/360*2048; Y=lambda b:(90-b)/180*1024
    return sv(2048,1024,R(0,0,2048,1024,'#2f86c8',0)+''.join(ln(0,i*128,2048,i*128,'#4f9fd8',4) for i in range(1,8))+''.join('<polygon points="'+' '.join(f'{X(a):.0f},{Y(b):.0f}' for a,b in p)+'" fill="#7fae4e" stroke="#2f4a2a" stroke-width="7" stroke-linejoin="round"/>' for p in LAND))
TX['globe']=globe()
TX['closing']=sv(2000,420,R(8,8,1984,404,RED,14,WHT)+T(1000,220,'CLOSING DOWN',230,WHT,w=0)+T(1000,360,'EVERYTHING MUST GO. ESPECIALLY THE PLASTIC.',84,YEL,w=0))
TX['plaque']=sv(1500,330,R(8,8,1484,314,'#c99a3c',16,'#6b4a16',r=18)+T(90,215,'MUONS CAUGHT:',150,INK,'start',w=0,sk=0)+ln(1060,232,1400,232,INK,12))
TX['fine']=sv(1500,150,R(0,0,1500,150,WHT,0,r=20)+T(750,98,'factory quote, before shipping and tax',74,INK,w=0,sk=0))
TX['window']=sv(700,600,R(0,0,700,600,'#131c3e',0)+C(520,150,62,'#f2ecc8',0)+''.join(C(a,b,5,WHT,0) for a,b in((90,90),(210,190),(330,70),(120,300),(420,260),(610,300),(300,350)))+P('M0,600 V470 L120,470 V400 L230,400 V500 L380,500 V360 L500,360 V460 L700,460 V600Z','#0b1026',0))
TX['poster']=sv(400,560,R(6,6,388,548,'#f4ecd8',10)+T(200,120,'LOST',110,RED,w=0)+R(90,160,220,220,'#cfc6ae',5)+T(200,320,'1',170,INK,w=0)+T(200,455,'proton',70,INK,w=0)+T(200,520,'last seen: space',44,INK,w=0))
def label(t,c,st):
    n=max(1,len(t)); w=int(n*110+500); h=360
    if st=='price': s=price(w/2,h/2,t,2.2,0,c)
    elif st=='tag': s=tag(w/2,h/2+70,t,200,c,-4)
    elif st=='card': s=R(20,60,w-40,240,WHT,12)+T(w/2,235,t,150,INK,w=0,sk=0)
    elif st=='ink': s=T(w/2,h/2+60,t,170,c,w=0,sk=0)
    else: s=T(w/2,h/2+60,t,170,c,w=26,drop=8)
    return sv(w,h,s)
def png(k,s): open(f'tex/{k}.svg','w').write(s); r=subprocess.run(f'rsvg-convert tex/{k}.svg -o tex/{k}.png; rm tex/{k}.svg',shell=True,capture_output=True,text=True); r.stderr and print(k,r.stderr[:200])
def dims():
    o=subprocess.run('magick identify -format "%f %w %h\\n" tex/*.png',shell=True,capture_output=True,text=True).stdout; json.dump({a[:-4]:[int(b),int(c)] for a,b,c in (l.split() for l in o.strip().split('\n'))},open('data/dims.json','w'))
def labels():
    import stub; K=stub.says()
    def go(k):
        if os.path.exists(f'tex/{k}.png'): return
        png(k,label(*K[k])); subprocess.run(f'magick tex/{k}.png -trim +repage tex/{k}.png',shell=True)
    list(ThreadPoolExecutor(4).map(go,K)); dims(); print(len(K),'labels')
if __name__=='__main__':
    a=sys.argv[1:]
    if a==['labels']: labels()
    else: K=[k for k in TX if not a or any(k.startswith(x) for x in a)]; list(ThreadPoolExecutor(4).map(lambda k:png(k,TX[k]),K)); print(len(K),'textures')
