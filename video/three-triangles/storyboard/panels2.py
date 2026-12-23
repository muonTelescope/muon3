from pc import *
import panels1 as p1
from panels1 import arrow,fold,melt,fall,shower,hosts,boom,glass,pond,city,frame3,tri,bub
PAN={}
def A(n,tags,motion,sound,src,*f): PAN[n]=dict(tags=tags,motion=motion,sound=sound,src=src,frames=list(f))
r3=lambda n,o='':img(f'r3d/tri_{n}.png',0,0,1280,720)+o
CORK='<rect width="1280" height="720" fill="#B98A56"/>'
# ================================================================= Under the hood
def shop(): return bands(['#3B2F5B','#7A4A6B','#D9805A'],0,470,7)+f'<g filter="url(#s2)"><path d="M-10,-10 L1290,-10 L1290,600 L-10,600Z M110,90 L1170,90 L1170,560 L110,560Z" fill="#8A6F58" fill-rule="evenodd"/></g>'+hills('#4A3A4E',470,30,4,d=1)+L(R(-10,556,1300,180,'#6B5646'),2)+''.join(L(R(20+i*4,150+i*70,70,12,'#5a4636'),1)+G(WRENCH,40+i*20,150+i*70,.5) for i in range(4))
A(51,'Paper','Slow pan along three open hoods to the bench. The board is lit like a jewel.','Crickets, a radio, one dropped spanner','New drawing',shop()+pickup(300,600,.68,None,hood=True)+wagon(640,596,.66,None,hood=True)+monster(1000,606,.6,None,hood=True)+L(R(420,560,440,22,'#C99C5E'),2)+L(R(440,580,20,130,'#8a6a42'),1)+L(R(820,580,20,130,'#8a6a42'),1)+tile(560,532,1.1,0,'#CFEAF0')+L(R(690,536,90,20,'#1d1d24'),1)+glow(dot(735,530,8,YEL,.8))+person('R',940,712,1.05,m='grin',la=(-60,-100))+person('S',330,712,1.1,m='flat',b='one',ra=(60,90),hold=P('M-12,0 L12,0 L9,-44 L-9,-44Z','#444b55')+P('M-9,-44 L9,-44 L120,-250 L-60,-260Z','#FFE9A0',1,0,'opacity=".35"'),hr=70)+person('V',1130,712,1.05))
def sensor(z):
    n=[200,40,9,1][z]; o=math_bg(); s=600; x0,y0=340,60
    if n>1:
        c=s/n; o+=''.join(ln(x0+i*c,y0,x0+i*c,y0+s,'#fff',[.5,1.1,2.4][z],op=[.55,.75,.9][z])+ln(x0,y0+i*c,x0+s,y0+i*c,'#fff',[.5,1.1,2.4][z],op=[.55,.75,.9][z]) for i in range(n+1))+f'<rect x="{x0+c*(n//2)}" y="{y0+c*(n//2)}" width="{max(c,5)}" height="{max(c,5)}" fill="{YEL}"/>'+T(1000,620,['200 × 200 traps','closer','closer'][z],40,'#9aa0ad','start')
    else: o+=pl([(340,60),(940,60),(940,660),(340,660),(340,60)],'#fff',5)+pl([(400,240),(600,240),(628,250),(650,290),(700,420),(760,540),(880,600)],'#fff',6)+glow(dot(594,214,24,YEL))+M(1110,300,'one trap',46)+arrow([(660,190),(760,330)])
    return o
A(52,'Math','A single unbroken fall into the grid, a thousand times closer each breath.','Air rushing, then stillness','Exact: 40,000 cells, S12572-015 sensor',*[sensor(i) for i in range(4)])
def av(k):
    o=math_bg()+ln(640,40,640,690,'#2a2e3a',2); r=random.Random(2)
    if k<3:
        for g in range([1,3,6][k]):
            n=2**g; y=120+g*95; w=min(900,120*g)
            for i in range(n): x=640+(0 if n==1 else -w/2+w*i/(n-1)); o+=glow(dot(x,y,[14,11,9,7,6,5][g],YEL)) if n<9 else dot(x,y,5,YEL); o+=(ln(x,y-10,640+(0 if n<=2 else -min(900,120*(g-1))/2+min(900,120*(g-1))*(i//2)/(n/2-1)),y-85,YEL,1.5,op=.5) if g else '')
        o+=M(1130,130,['1','1 → 2 → 4','… → 32 → …'][k],44)
    else: o+=G(R(-130,-90,260,180,'#E0A526',1)+T(0,38,'1',130,'#3A2614',w=800),640,370,1,0,False,3)+M(640,560,'a quarter of a million electrons, always the same brick',38)+T(640,620,'about 230,000',28,'#9aa0ad')
    return o
A(53,'Math → paper','Doubling, faster than you can count, until it drops out as one solid paper brick.','One pluck, two, four, a chord, THUNK','Gain 2.3 × 10⁵, from the sensor data used in the simulation',av(0),av(1),av(2),av(3))
def mach(phase,lvl,v): 
    o='<rect width="1280" height="720" fill="#E9DDC2"/>'+L(R(-10,600,1300,130,'#B99B6B'),1)+L(R(60,300,120,90,'#4A6FA5'),2)+T(120,358,'5 V',44,'#fff')+pl([(180,345),(300,345)],'#5b5e66',14)
    o+=G(C(0,0,120,'#8d939b',seed=3)+C(0,0,92,'#E9DDC2')+''.join(ln(0,0,100*math.cos(t+phase),100*math.sin(t+phase),'#8d939b',12) for t in (0,1.05,2.09,3.14,4.19,5.24))+C(0,0,22,'#5b5e66'),410,345,1,0,False,2)+T(410,520,'coil = heavy wheel',30,'#3A2614')
    o+=pl([(530,345),(920,345)],'#5b5e66',14)+(L(R(612,345,26,190,'#C8362E'),2) if phase<1 else L(R(530,360,190,26,'#C8362E'),2))+T(630,575,'transistor = door',30,'#3A2614')+L(poly([(770,300),(770,390),(850,345)],'#3DBB63'),2)+T(810,280,'diode = flap',30,'#3A2614')
    o+=L(P('M930,250 L1170,250 L1140,580 L960,580Z','#CDE8EE',.85,extra='opacity=".9"'),2)+P(f'M{960-28*lvl+2},{575-300*lvl} L{1140+28*lvl-2},{575-300*lvl} L1138,576 L962,576Z','#E0A526')+T(1050,225,'capacitor = bucket',30,'#3A2614')+T(1050,530,v,70,'#3A2614',w=800); return o
A(54,'Paper','The wheel spins up, the door slams, the flap flicks open once, the bucket takes a gulp.','Whirr, SLAM, flap, glug','New drawing of the real boost converter',mach(0,.12,'5 V'),mach(1.4,.12,'5 V'),mach(.4,.34,'20 V'),mach(1.8,.6,'45 V'))
mt=melt('meter','15 August 2019')
A(55,'Paper + photo → drawing','Three slams, three steps. Then the two real photographs prove it, and the meter becomes a drawing.','Slam, slam, slam. Shutter click','IMG_20160830_151751.jpg, 30 Aug 2016; IMG_20190815_172803.jpg, 15 Aug 2019',mach(.9,.94,'70 V'),CORK+polaroid('ph/bias.jpg',640,330,640,440,-3,'30 August 2016: “52.5V–57.5V”',3,34)+pin(640,86),mt[0],mt[2])
sc=lambda f,o='':f'<rect width="1280" height="720" fill="#0a0b0f"/><defs><clipPath id="sw"><rect x="0" y="0" width="{1280*f}" height="720"/></clipPath></defs><g clip-path="url(#sw)">{img("ph/schemw.png",96,70,1088,580,"xMidYMid meet")}</g>'+o
A(56,'Photo → drawing','The schematic draws itself from left to right, then two parts light as they are named.','Pencil, then two soft tones','Picture2.png, 19 Sep 2019, inverted',CORK+polaroid('ph/schem.png',640,330,800,430,-2,'19 September 2019',3,34)+pin(640,86),sc(.42),sc(1,glow(f'<rect x="574" y="245" width="66" height="120" rx="12" fill="none" stroke="{YEL}" stroke-width="6"/>')+M(455,478,'squeeze',44,YEL)),sc(1,glow(pl([(712,190),(712,350),(848,270),(712,190)],YEL,7))+M(800,160,'× 393',48,YEL)))
SCP=json.load(open('data/scope.json'))
def scope(f=1,th=None,bells=True,col='#fff'):
    X=lambda t:640+t*236; Y=lambda v:470-v*105; q=[p for p in SCP if p[0]<=-2.5+5*f]; o=math_bg()+ln(40,Y(0),1240,Y(0),'#2f3442',2)+pl([(X(a),Y(b)) for a,b in q],col,4)
    if th is not None:
        o+=ln(40,Y(th),1240,Y(th),YEL,4,'16 10'); up=[a for (a,b),(c,d) in zip(SCP,SCP[1:]) if b<th<=d]; k=[]; [k.append(a) for a in up if not k or a-k[-1]>.12]
        o+=''.join(G(p1.bell(1,0,0),X(a),110,.38) for a in k)+M(1230,Y(th)-18,f'{len(k)} ring{"s" if len(k)!=1 else ""}',42,YEL,a='end')
    return o
A(57,'Photo → drawing, measured data','The real screen, then the same trace lifted off it and redrawn in white, left to right.','A low mains hum, then one clean ping','waveformWIthNoise.png, 19 Sep 2019. The white curve is traced from the picture',CORK+polaroid('ph/scope.png',640,330,820,440,-2,'19 September 2019',3,34)+pin(640,86),scope(.3),scope(.52),scope(1)+T(60,680,'±2.5 millionths of a second. One spike, 3 volts, above the hum',28,'#9aa0ad','start'))
A(58,'Math, measured data','The line slides. Every crossing rings a bell, counted live.','Clatter of bells, silence, one bell','Crossings counted on the real 2019 trace',scope(1,.2),scope(1,3.5),scope(1,1.5),scope(1,1.5)+cap('just right',60,670))
# ================================================================= Storm
mtn=bands(['#6FA9CF','#A5CCE0','#E9DCC0'],0,440,8)+hills('#8093A8',470,150,2)+hills('#5E7A5C',560,120,5)
rd=lambda:L(P('M-10,700 C300,640 200,560 520,560 C860,560 760,470 1010,450 L1030,466 C800,500 900,600 560,606 C260,610 360,690 80,740 L-10,740Z','#55575f'),2)
A(59,'Paper','High aerial shot down on the road. The pickup flows round the bends; the truck cuts them.','Wind in pines, tyres, a long complaint from the truck','New drawing. Domes are generic',mtn+rd()+dome(1010,430,1)+dome(1130,440,.8)+dome(880,452,.6)+''.join(pine(x,y,k) for x,y,k in ((90,560,1.1),(210,540,.9),(1200,600,1.4),(1080,640,1.2),(690,690,1.3),(330,520,.8)))+pickup(640,574,.44)+wagon(420,604,.46)+monster(150,690,.5)+cap('1,700 meters',960,690))
def sun(x,y,r,b=0): q=random.Random(4); return ''.join(L(poly([(x+(rr+q.uniform(-12,12))*math.cos(t*math.pi/24),y+(rr+q.uniform(-12,12))*math.sin(t*math.pi/24)) for t in range(48)],c),2) for rr,c in ((r,'#E8622C'),(r*.86,'#F28A2E'),(r*.68,'#FFB52E'),(r*.45,'#FFD95A')))
cme=lambda x,y,k:G(''.join(C(a,b,r,c,r*.9,seed=i,amp=.06,extra='opacity=".9"') for i,(a,b,r,c) in enumerate(((0,0,90,'#E8622C'),(-30,-40,60,'#F28A2E'),(40,30,66,'#F28A2E'),(20,-20,44,'#FFD95A'))))+''.join(f'<ellipse cx="0" cy="0" rx="{70+i*26}" ry="{40+i*20}" fill="none" stroke="#fff" stroke-width="3" opacity=".6" transform="rotate({-20+i*8})"/>' for i in range(3)),x,y,k,0,False,2)
sp='<rect width="1280" height="720" fill="#0f1230"/>'+stars(110,9)
A(60,'Paper','The Sun boils over. The bubble crosses the whole solar system in one shot and swallows the camera.','Bubbling, a tear, then a low rumble that grows','New drawing. Sizes and distances not to scale',sp+sun(260,400,300),sp+sun(180,400,300)+cme(560,300,1)+arrow([(700,270),(860,240)]),sp+sun(-60,420,260)+''.join(f'<ellipse cx="-60" cy="420" rx="{r}" ry="{r*.5}" fill="none" stroke="#fff" stroke-width="2" opacity=".35"/>' for r in (420,640,900,1240))+C(330,520,14,'#b9a58c')+C(560,390,20,'#E3C27A')+cme(700,370,1.2)+G(globe(1010,330,48,20,-60),0,0),sp+cme(330,380,2.6)+G(globe(1000,370,170,25,-90),0,0,1,0,False,2)+L(R(60,50,330,84,'#F3E9C8'),2)+T(225,112,'JULY 2022',60,'#8f2f22',w=800))
conf=lambda n,y=1:''.join(R(random.Random(i).uniform(560,900),random.Random(i+70).uniform(120,430),14,8,random.Random(i).choice([PINK,'#FFC928','#4FB3FF','#3DBB63']),1,extra=f'transform="rotate({i*40} {700} {300})"') for i in range(n))
A(61,'Paper','Confetti freezes in mid-air, then drops straight to the ground.','Party horn that runs out of breath','New drawing',mtn+L(R(-10,600,1300,130,'#7A8A5C'),2)+dome(1050,600,1.4)+conf(22)+G(P('M-26,0 L26,0 L40,-120 L-40,-120Z',PINK)+R(-44,-126,88,14,'#FFC928'),600,560,1,28,False,2)+person('S',430,690,1.15,m='frown',b='up',ra=(60,80))+person('V',860,690,1.12,la=(-20,-160))+person('R',1010,690,1.08,m='o'))
def storm(f):
    import datetime as D
    R_=list(csv.DictReader(open('data/Muon000_Muon002.csv'))); k0=list(R_[0].keys())[0]; o=math_bg(); base=None
    a,b=D.datetime(2022,7,17),D.datetime(2022,7,29); X=lambda t:200+(t-a).total_seconds()/(b-a).total_seconds()*980
    for j,(col,nm) in enumerate((('TPC12_Muon000','Atlanta'),('TPC12_Muon002','Mount Wilson'))):
        B={}
        for r in R_:
            t=D.datetime.fromisoformat(r[k0][:19])
            if a<=t<b and r[col]: B.setdefault(t.replace(hour=t.hour//6*6),[]).append(float(r[col]))
        Q=[(t+D.timedelta(hours=3),sum(v)/len(v)) for t,v in sorted(B.items()) if len(v)>=3]; m=sum(v for t,v in Q if t<D.datetime(2022,7,21))/len([1 for t,v in Q if t<D.datetime(2022,7,21)]); y0=240+j*250; Y=lambda v:y0-(v/m-1)*100*32
        o+=ln(200,y0,1180,y0,'#3a4050',2)+ln(200,Y(m*.96),1180,Y(m*.96),'#252a36',2)+T(185,y0+9,'0%',24,'#9aa0ad','end')+T(185,Y(m*.96)+9,'−4%',24,'#9aa0ad','end')+T(200,y0-88,nm,40,'#fff','start')
        q=[(X(t),Y(v)) for t,v in Q if X(t)<=200+980*f]; o+=pl(q,YEL,4)+(glow(dot(*q[-1],8,YEL)) if q else '')
    for d in range(17,29,2): t=D.datetime(2022,7,d); o+=T(X(t),662,f'{d} July',26,'#c9ccd4')+ln(X(t),600,X(t),610,'#9aa0ad',2)
    x=X(D.datetime(2022,7,23)); o+=(ln(x,60,x,600,BLUE,3,'10 10')+T(x+12,84,'23 July',30,BLUE,'start') if f>.5 else '')+(T(690,704,'Real data, July 2022. Pressure and temperature corrected, six-hour averages',26,'#9aa0ad') if f==1 else ''); return o
A(62,'Math, real data','Both lines draw together at the same speed. Neither knows about the other.','Two instruments, falling together','Zenodo 8193451, CC BY 4.0: hourly counts, corrected, six-hour means, relative to 17–20 July',storm(.3),storm(.52),storm(.7),storm(1))
# ================================================================= Triangle two
A(63,'Paper → math','Everything sinks away. One dot stays.','Wind fades to one held note','New drawing',fold(mtn+dome(900,470,1)+pickup(300,640,.7),.62)+dot(1130,170,9,'#fff'))
def rain(): 
    r=random.Random(12); o=math_bg()+''.join(ln(x,y,x-6,y+34,BLUE,3,op=.8) for x,y in ((r.uniform(120,560),r.uniform(20,430)) for _ in range(42)))+poly([(90,480),(540,440),(600,560),(140,610)],'#151924',w=3,extra='style="stroke:#fff"')+''.join(f'<ellipse cx="{r.uniform(170,540)}" cy="{r.uniform(480,570)}" rx="16" ry="6" fill="none" stroke="{BLUE}" stroke-width="2.4"/>' for _ in range(10))
    for i in range(10): h=300+r.gauss(0,16); o+=f'<rect x="{700+i*50}" y="{600-h}" width="38" height="{h}" fill="#fff" opacity=".88"/>'
    return o+ln(690,300,1210,300,YEL,3,'10 8')+T(950,650,'drops each hour',30,'#9aa0ad')
A(64,'Math, random numbers','Rain and bars run together; each hour adds one bar, never quite level.','Rain on stone','New animation: illustration, not data',rain())
A(65,'Math','A step along. A step up, square to it. A line closes the shape.','Three notes: root, fifth, octave','Exact: two equal random steps combine to √2',math_bg()+ln(400,560,840,560,'#fff',7)+ln(840,560,840,120,'#fff',7)+glow(ln(400,560,840,120,YEL,8))+pl([(806,560),(806,526),(840,526)],'#9aa0ad',3)+M(620,620,'1',52)+M(885,360,'1',52)+M(570,320,'√2',64,YEL)+arrow([(440,650),(560,650)]))
def spiral(n,k=78,cx=700,cy=380):
    o=math_bg(); a=0; P_=[(cx+k,cy)]
    for i in range(1,n+1): r=math.sqrt(i); a+=math.atan(1/r); P_.append((cx+k*math.sqrt(i+1)*math.cos(a),cy-k*math.sqrt(i+1)*math.sin(a)))
    for i in range(n): op=1 if i>n-3 else .75; o+=poly([(cx,cy),P_[i],P_[i+1]],sh(YEL,.1+.32*i/16),w=2.4,extra=f'style="stroke:#fff" opacity="{op}"')
    for i in range(1,min(n,16)+1): x,y=P_[i]; d=math.hypot(x-cx,y-cy); o+=M(x+(x-cx)/d*30,y+(y-cy)/d*30+10,f'√{i+1}',30,YEL if i==n else '#fff')
    return o
A(66,'Math','Each new triangle stands on the last slant. The camera eases back as the shell grows.','A rising scale, one note per triangle','Exact: the spiral of Theodorus',spiral(2,180,560,520),spiral(4,150,640,440),spiral(8,110,640,400),spiral(16))
def grow(f):
    o=math_bg()+ln(160,600,1160,600,'#8b909c',3)+ln(160,600,160,80,'#8b909c',3); n=50; a=[(160+1000*f*i/n,600-480*f*i/n) for i in range(n+1)]; b=[(160+1000*f*i/n,600-150*math.sqrt(f*i/n)) for i in range(n+1)]
    return o+pl(a,'#fff',6)+pl(b,YEL,6)+(M(950,170,'the count, N',42)+M(980,410,'the wobble, √N',42,YEL)+T(1150,650,'time',30,'#9aa0ad') if f==1 else '')
A(67,'Math','They leave the corner together. One climbs, one bends away.','Two voices drifting apart','Exact shapes; the wobble is drawn enlarged so it can be seen',grow(1))
def avg(n):
    r=random.Random(21); N=120; dip=lambda i:-2.2*math.exp(-((i-66)/9)**2 if i<66 else -((i-66)/18)**2); S_=[[dip(i)+r.gauss(0,1.7) for i in range(N)] for _ in range(n)]; m=[sum(s[i] for s in S_)/n for i in range(N)]; X=lambda i:120+i*8.8; Y=lambda v:330-v*46; o=math_bg()
    for s in S_[:14]: o+=pl([(X(i),Y(v)) for i,v in enumerate(s)],'#5a6070',1.2,.4 if n>1 else 0)
    return o+pl([(X(i),Y(v)) for i,v in enumerate(m)],YEL if n>1 else '#fff',4 if n>1 else 3)+T(1200,90,f'{n} detector{"s" if n>1 else ""}',54,'#fff','end')+T(640,690,'Illustration, not data',28,'#9aa0ad')
A(68,'Math, random numbers','More ragged lines pile in behind. The average tightens like a string.','One wavering violin becomes a hundred, in tune','Illustration: random noise with one dip, averaged. Labeled on screen',avg(1),avg(4),avg(24),avg(100))
# ================================================================= News
desk=lambda ex=None:sp+G(globe(640,250,180,15,20),0,0,1,0,False,2)+person('V',330,640,1.15,m='flat',**(ex or {}))+person('S',640,640,1.2,m='grin' if not ex else 'flat',b='up',**(ex or {}))+person('R',940,640,1.15,m='grin' if not ex else 'flat',**(ex or {}))+L(P('M110,500 L1170,500 L1110,730 L170,730Z','#8f2f22'),3)+L(R(90,484,1100,26,'#C8553A'),2)
A(69,'Paper','Desk drifts gently in space. The ticker is a grey smear of paper.','News jingle on theremin, wrong notes','New drawing',desk()+T(640,610,'THE NEWS',92,'#FFF4DA',w=900)+L(R(-10,660,1300,50,'#F3E9C8'),2)+''.join(T(40+i*210,696,s,34,'#333','start') for i,s in enumerate(['ABUJA ///','EL ALTO ///','CHACALTAYA','LUND ///','11 COUNTRIES','24 STATIONS']))+shower(1130,20,14,260,3,.4))
A(70,'Paper','All three look up and count on their fingers. The camera holds too long.','Nothing. One cough','New drawing',desk(dict(look=0,e='bored',ra=(40,170)))+M(640,630,'195 − 11 = ?',90,'#FFF4DA'))
# ================================================================= Two ends of the magnet
det=lambda x,y,k=1:G(rig(k=1,h=150,w=90,board='#2F8F4E'),x,y,k,0,False,2)
kid=lambda x,y,c,h:G(P('M-22,0 L-26,-60 C-20,-76 20,-76 26,-60 L22,0Z',c)+C(0,-88,20,'#F0C3A0')+P('M-34,-96 C-30,-140 30,-140 34,-96Z',h)+C(0,-134,12,'#fff')+dot(-7,-86,2.6,'#222')+dot(7,-86,2.6,'#222'),x,y,1.2,0,False,1)
def split(): 
    a=bands(['#B9CEDD','#D9E4EA'],0,430,5)+''.join(L(R(30+i*110,300-i%2*40,100,300,c),1)+L(poly([(24+i*110,300-i%2*40),(80+i*110,230-i%2*40),(136+i*110,300-i%2*40)],'#7a3b2e'),1) for i,c in enumerate(['#C8553A','#E0B45C','#B5432F','#D98C5F','#C8553A']))+L(R(-10,560,700,180,'#F4F7F9'),2)+kid(120,650,'#C8362E','#4A6FA5')+kid(230,670,'#3DBB63','#E9B83B')+det(420,660,1.2)+''.join(dot(random.Random(i).uniform(0,640),random.Random(i+40).uniform(0,700),random.Random(i).uniform(3,7),'#fff',.95) for i in range(70))
    palm=lambda x,y,k:G(P('M-8,0 C-14,-90 4,-150 14,-190 L26,-188 C16,-140 6,-80 10,0Z','#8a6a42')+''.join(P('M20,-188 C60,-230 110,-220 130,-170 C100,-190 60,-196 20,-188Z','#2F8F5A',extra=f'transform="rotate({t} 20 -188)"') for t in (0,50,130,180,230,300)),x,y,k,0,False,2)
    b=bands(['#4A5B70','#6F7F8C','#D9A46A'],0,470,6)+cloud(960,120,1.6,'#5a6472',4)+cloud(1160,170,1.2,'#4a5462',7)+pl([(980,200),(950,290),(990,290),(950,390)],'#FFE08A',9)+L(R(630,540,700,200,'#C99C5E'),2)+palm(1160,600,1.3)+palm(740,570,1)+det(930,670,1.2)+''.join(ln(x,y,x-10,y+40,'#BFE0F0',3,op=.7) for x,y in ((random.Random(i).uniform(660,1280),random.Random(i+9).uniform(200,680)) for i in range(50)))
    return f'<defs><clipPath id="la"><rect x="0" y="0" width="632" height="720"/></clipPath><clipPath id="lb"><rect x="648" y="0" width="632" height="720"/></clipPath></defs><rect width="1280" height="720" fill="#FBF8F0"/><g clip-path="url(#la)">{a}</g><g clip-path="url(#lb)">{b}</g>'+cap('LUND, 56° north',30,60)+cap('COLOMBO, 7° north',676,60)
A(71,'Paper','Split screen. Snow falls left, rain falls right, both detectors tick.','Bicycle bells left, thunder right','New drawing',split())
def field():
    cx,cy,R0=640,360,130; o=math_bg()
    for Lm in (1.6,2.3,3.2,4.4):
        for s in (-1,1):
            q=[(cx+s*R0*Lm*math.sin(t)**3,cy-R0*Lm*math.sin(t)**2*math.cos(t)) for t in [i*math.pi/60 for i in range(61)] if Lm*math.sin(t)**2>=1]; o+=pl(q,'#8b93a6',2.4)
    o+=G(globe(cx,cy,R0,0,30,sea='#1c3d5e',ld='#5f8f5a'),0,0)
    for sx in (1,-1):
        for sy in (1,-1):
            f=lambda x,y:f"{640+sx*(x-640):.0f},{360+sy*(y-360):.0f}"; o+=f'<path d="M{f(1250,320)} C{f(1080,322)} {f(930,300)} {f(935,200)} C{f(938,130)} {f(1010,80)} {f(1120,40)}" fill="none" stroke="{YEL}" stroke-width="4" stroke-linecap="round"/>'+dot(640+sx*480,360+sy*-320,8,YEL)
    for s in (-1,1):
        for d in (-1,1): o+=glow(pl([(cx+d*250,cy+s*340),(cx+d*130,cy+s*240),(cx+d*50,cy+s*130)],YEL,5))+dot(cx+d*50,cy+s*130,9,YEL)
    return o+glow(ln(1230,360,772,360,'#fff',4))+T(1010,346,'only the energetic get in here',26,'#fff')+T(640,46,'an easier way in',30,YEL)
A(72,'Math + paper Earth','Slow particles curl away at the equator, others slide in near the poles. Particles repeat in a loop.','Low hum; pings at the poles','Dipole field lines, r = L sin²θ. Particle paths are a sketch',field())
A(73,'Paper','A tiny cloud slides into frame, looks for the right person, and settles.','Small thunder, private rain','New drawing',bands(['#8CC4E4','#B7DBEA','#E9DCC0'],0,560,6)+L(R(-10,570,1300,160,'#8FA66B'),2)+cloud(640,150,1.7,'#5a6472',4)+''.join(ln(x,y,x-5,y+34,'#3E86B5',4) for x,y in ((random.Random(i).uniform(520,770),random.Random(i+9).uniform(230,640)) for i in range(34)))+person('S',640,690,1.2,m='flat',e='bored',b='sad')+person('V',260,690,1.1,m='smile')+person('R',1010,690,1.1))
# ================================================================= Triangle three
sh_=lambda :'<rect width="1280" height="720" fill="#28384D"/>'+hills('#1f2d40',480,80,3)+L(R(-10,600,1300,130,'#3b4552'),2)+L(poly([(330,190),(980,150),(1010,200),(300,240)],'#6b4a2f'),3)+R(360,230,18,390,'#5a3e28')+R(930,195,18,420,'#5a3e28')+L(R(440,540,430,24,'#7a5a3a'),2)
rn=lambda f:''.join(ln(x,y,x-14,y+60,BLUE if i%9>f else '#fff',2.6,op=.75) for i,(x,y) in enumerate((random.Random(i).uniform(0,1290),random.Random(i+99).uniform(-30,700)) for i in range(120)))
A(74,'Paper → math','The rain lines slow, straighten and turn white. The colors drain out behind them.','Rain on a tin roof, thinning to one note','New drawing',sh_()+person('S',640,668,1.12,m='flat',e='bored',b='sad',hold=R(-40,-20,80,54,'#FBF4E2')+ln(-20,0,20,0,'#333',2),ra=(10,-60))+rn(4))
def wig():
    r=random.Random(5); w=[0]; [w.append(w[-1]*.93+r.gauss(0,1)) for _ in range(160)]; o=math_bg(); X=lambda i:100+i*6.75
    return o+pl([(X(i),240-22*v+r.gauss(0,7)) for i,v in enumerate(w)],YEL,4)+pl([(X(i),490-22*v) for i,v in enumerate(w)],BLUE,4)+T(100,120,'muon count',34,'#fff','start')+T(100,390,'air pressure, upside down',34,'#fff','start')+T(640,680,'Illustration, not data',28,'#9aa0ad')
A(75,'Math','Both draw together. They dance almost, but not quite, in step.','Two instruments in near unison','Illustration; labeled on screen',wig())
O_=(330,560)
def ax(): return ''.join(ln(130,560-i*90,1180,560-i*90,'#1c202b',2)+ln(330+i*90,60,330+i*90,680,'#1c202b',2) for i in range(-1,10))+ln(130,560,1180,560,'#4a5060',2)+ln(330,60,330,680,'#4a5060',2)
def vec(x,y,c,w=8): a=math.atan2(y-O_[1],x-O_[0]); return ln(*O_,x-10*math.cos(a),y-10*math.sin(a),c,w)+poly([(x,y),(x-30*math.cos(a-.4),y-30*math.sin(a-.4)),(x-30*math.cos(a+.4),y-30*math.sin(a+.4))],c,w=0)
m_=(780,160); p_=(1010,424)
A(76,'Math','Two bars tip over and become one arrow. The same thing happens in blue.','Two taps, one slide','Two hours of data as two coordinates',math_bg()+''.join(f'<rect x="{x}" y="{600-h}" width="110" height="{h}" fill="{YEL}"/>' for x,h in ((450,300),(700,220)))+T(505,650,'hour 1',34,'#fff')+T(755,650,'hour 2',34,'#fff'),math_bg()+ax()+ln(330,560,780,560,YEL,5,'12 10')+ln(780,560,780,160,YEL,5,'12 10')+M(560,610,'hour 1',36)+M(860,370,'hour 2',36),math_bg()+ax()+vec(*m_,YEL)+M(690,130,'muons',44,YEL),math_bg()+ax()+vec(*m_,YEL)+vec(*p_,BLUE)+M(690,130,'muons',44,YEL)+M(1080,410,'pressure',44,BLUE))
def shad(k):    # rotated so that the pressure arrow is the floor
    a,b=(260,560),(1090,560); t=(830,170); o=math_bg()+glow(ln(*a,*b,BLUE,7))+M(1010,620,'pressure = the floor',38,BLUE)
    if k>=1: o+=''.join(ln(x,40,x,540,'#FFE9A0',2,'4 14',.5) for x in range(280,1090,54))
    o+=ln(*a,*t,YEL,8)+M(470,330,'muons',44,YEL)
    if k>=2: o+=ln(a[0],572,t[0],572,'#fff',10,op=.8)+M(540,620,'its shadow',38)
    if k>=3: o+=ln(*t,t[0],560,'#fff',5,'10 10')+pl([(t[0]-34,560),(t[0]-34,526),(t[0],526)],'#fff',4)
    return o
A(77,'Math','The blue arrow swings down to become the floor. Light falls straight on to it.','A held chord that slowly resolves','Exact: least squares as a projection',shad(0),shad(1),shad(2),shad(3))
A(78,'Paper + math','He stares at the notebook. Every raindrop hangs in the air.','Total silence','New drawing',sh_()+person('S',640,668,1.35,m='o',e='wide',b='up',hold=R(-46,-30,92,70,'#FBF4E2')+pl([(-26,26),(26,26),(26,-14),(-26,26)],'#C8362E',4),ra=(24,150))+rn(9))
def t3(): return math_bg()+ln(260,570,900,570,BLUE,9)+ln(260,570,900,150,YEL,9)+ln(900,570,900,150,'#fff',9)+pl([(862,570),(862,532),(900,532)],'#9aa0ad',4)
A(79,'Math','Slant, base, upright: each lights as he names it.','Three notes, then all three','Exact: count² = weather² + the rest², about the means',t3()+M(520,310,'what we counted',46,YEL,rot=-33)+M(580,630,'the weather’s share',46,BLUE)+M(930,380,'everything else',46,a='start'))
A(80,'Math','They drift, turn, resize and lock on top of each other. One shape is left.','Three themes from the score, now one chord','Exact: any right triangle can be drawn this way',math_bg()+tri(120,430,260,YEL,8)+tri(510,430,260,'#fff',8)+tri(900,430,260,BLUE,8)+M(260,500,'time',46,YEL)+M(650,500,'noise',46)+M(1040,500,'weather',46,BLUE),math_bg()+G(tri(-130,100,260,YEL,8),420,400,1.1,-18)+G(tri(-130,100,260,'#fff',8),640,380,1.1,9)+G(tri(-130,100,260,BLUE,8),860,400,1.1,24),math_bg()+tri(440,500,390,YEL,9)+tri(452,500,390,'#fff',9)+tri(464,500,390,BLUE,9),math_bg()+glow(tri(440,520,430,'#fff',12)))
# ================================================================= Top
andes=lambda:bands(['#2F5F94','#5A8FBF','#A9CBDD'],0,360,6)+hills('#CFC6BE',330,190,2)+hills('#A98766',430,170,6)+hills('#8A6748',560,130,3)
A(81,'Paper','Endless zig-zag climb. The altimeter rolls. The exhaust pipe drops off and rolls back down.','Thin wind, labouring engine, clang','New drawing; heights from the network’s site page',andes()+L(P('M-10,700 L1100,640 L1100,610 L240,560 L240,535 L1000,480 L1000,462 L420,410 L420,398 L820,360 L822,372 L450,404 L1040,462 L1040,492 L290,546 L1140,604 L1140,658 L-10,735Z','#5b5049'),1)+monster(620,652,.42,m='frown',straps=3,pipes=7)+wagon(700,498,.3)+pickup(560,398,.2)+G(R(-5,-40,10,70,'#c4c9ce'),420,690,1,70,False,2)+L(R(940,40,310,110,'#1c1d24'),2)+T(1095,120,'5,000 m',62,'#FFC928',f='Menlo',w=700))
stone=lambda x,y,k=1:G(''.join(R(-150+(i%6)*50-(12 if (i//6)%2 else 0),-130+(i//6)*33,46,30,random.Random(i).choice(['#9A8C80','#8b7d72','#A99A8C']),2,seed=i) for i in range(24))+poly([(-176,-128),(0,-196),(170,-128)],'#6b4a3a')+R(-30,-86,56,88,'#4a3226'),x,y,k,0,False,2)
A(82,'Paper','First still shot of the film. Coats and hair move in the wind; nothing else does.','Wind only. No music','New drawing. The real building may look different; ask GSU for a photograph',andes()+L(P('M-10,560 C300,500 700,520 1300,470 L1300,730 L-10,730Z','#7A5B44'),2)+stone(880,560,1.25)+L(R(760,590,260,56,'#D9C79A'),2)+T(890,632,'CHACALTAYA',44,'#3A2614')+person('S',300,700,1.1,m='flat',hat=True,specs='aviator')+person('V',450,700,1.08)+person('R',590,700,1.06,m='flat')+cap('5,240 meters',40,60))
def plate(k):
    r=random.Random(8); o='<rect width="1280" height="720" fill="#23201c"/>'+f'<circle cx="640" cy="360" r="345" fill="#D8CFB8"/>'+''.join(dot(640+ra*math.cos(t),360+ra*math.sin(t),r.uniform(1,2.6),'#6b6152',.7) for ra,t in ((330*math.sqrt(r.random()),r.uniform(0,6.28)) for _ in range(260)))
    def tr(p,q,n,s,j): 
        z=random.Random(s); return ''.join(dot(p[0]+(q[0]-p[0])*i/n+z.gauss(0,j),p[1]+(q[1]-p[1])*i/n+z.gauss(0,j),z.uniform(2.4,4.6),'#17130f') for i in range(n+1))
    o+=tr((380,480),(380+260*min(1,k/1.0),480-150*min(1,k/1.0)),int(70*min(1,k)),1,2.4)
    if k>1: o+=tr((640,330),(640+120*(k-1),330-240*(k-1)),int(60*(k-1)),3,1.8)
    if k==2: o+=T(440,540,'pion',44,'#8f2f22',it=True)+T(850,190,'muon',44,'#8f2f22',it=True)+cap('drawing, after the 1947 plates')
    return o
A(83,'Paper','A long, slow push into the plate. One track stops. Another begins exactly there.','Wind far away, grains ticking on glass','New drawing, not the original photograph',plate(.35),plate(1),plate(1.45),plate(2))
A(84,'Paper','Pan along the wall, one detector per beat, ending on the three bells.','Three different ticks, slightly out of step','New drawing',andes()+L(R(-10,470,1300,270,'#8b7d72',3),2)+''.join(R(20+(i%13)*100-(40 if (i//13)%2 else 0),484+(i//13)*60,90,50,random.Random(i).choice(['#9A8C80','#93857a','#A99A8C']),2,seed=i) for i in range(39))+det(240,476,1.25).replace('#2F8F4E','#2F8F4E')+G(rig(cab=True,h=150,w=90),240,476,1.25,-3,False,2)+G(rig(h=150,w=90,board='#2F8F4E'),560,476,1.25,0,False,2)+G(rig(h=150,w=90,straps=1),870,476,1.25,5,False,2)+L(R(1010,430,230,22,'#6b4a2f'),2)+''.join(G(P('M-22,0 C-22,-40 22,-40 22,0Z',GOLD)+dot(0,-34,5,'#8a6a20'),1060+i*66,430,1,0,False,1) for i in range(3))+person('V',1120,712,1,m='flat',la=(-30,-150)))
A(85,'Paper','Close on Sawaiz. Mouth opens. Mouth shuts. Hat brim flaps.','Wind','New drawing',andes()+G(person('S',0,0,3,m='flat',hat=True,specs='aviator',b='sad',legs=False),640,1240)+''.join(pl([(80+i*260,120+i*70),(200+i*260,110+i*70),(260+i*260,130+i*70)],'#fff',5,.7) for i in range(4)))
# ================================================================= Dream machine
A(86,'Paper','He edges in front of the small sheet, dragging a much bigger one.','Sheet dragging, a quiet drum roll','New drawing',hangar()+sheet(1040,640,220,230)+sheet(620,670,500,560,4,'#E3DCCB')+person('S',330,690,1.15,m='grin',b='up',ra=(70,100))+person('V',1150,690,1.05,e='bored'))
fridge=lambda x,y,k=1,rot=0:G(R(-50,-190,100,190,'#E8EDF0')+ln(-50,-120,50,-120,'#aab4ba',4)+ln(34,-170,34,-136,'#8d969c',6)+ln(34,-104,34,-50,'#8d969c',6)+R(-34,-180,24,18,'#FFC928'),x,y,k,rot,False,2)
def tower(fr=True,n=1):
    o=''
    B=[(-190,-120,380,120,'#4A6FA5','BATTERY'),(-160,-230,320,108,'#8A4F9E','ETHERNET'),(-150,-340,170,108,'#3C8F6A','Wi-Fi'),(24,-340,130,108,'#C8553A','LoRa'),(-120,-440,240,98,'#3b3f4d','FPGA'),(-90,-520,150,78,'#B5862F','CELL')]
    for i,(x,y,w,h,c,t) in enumerate(B): o+=L(R(x,y,w,h,c,2,seed=i),2)+T(x+w/2,y+h/2+16,t,42,'#fff')
    o+=pl([(-60,-520),(-90,-640)],'#c4c9ce',6)+pl([(0,-520),(0,-660)],'#c4c9ce',6)+pl([(40,-520),(80,-630)],'#c4c9ce',6)+C(-90,-640,9,'#C8362E')+C(0,-660,9,'#C8362E')+C(80,-630,9,'#C8362E')
    o+=pl([(-200,-60),(-100,-150),(0,-110),(110,-260),(20,-300),(-110,-400),(60,-470)],'#2a2a2a',2.4)+''.join(glow(dot(x,y,7,c)) for x,y,c in ((-150,-105,'#FFC928'),(-50,-130,PINK),(56,-186,'#3DBB63'),(70,-280,'#FFC928'),(-45,-350,'#4FB3FF'),(-60,-424,PINK)))
    return o+(fridge(250,0,1.5) if fr else '')
A(87,'Paper','The sheet flies off. Lights chase round the tower. Each named part pops forward.','Fanfare from a small speaker, eleven fans','New drawing. Parts from the real plan of 29 Sep 2026; the refrigerator is a joke',hangar()+G(tower(),640,690,.98)+person('S',250,690,1.15,m='grin',b='up',ra=(70,140),la=(-60,-140))+person('V',1100,690,1.05,m='frown',b='one')+person('R',1210,700,1,m='grin'))
def book(k): 
    o='<rect width="1280" height="720" fill="#6b4f38"/>'+L(R(150,70,490,580,'#FBF4E2'),3)+L(R(640,70,490,580,'#F6EDD6'),3)+''.join(ln(180,200+i*44,610,200+i*44,'#d9cdb0',2)+ln(670,200+i*44,1100,200+i*44,'#d9cdb0',2) for i in range(10))+T(395,150,'2026-09-29',50,'#333',f='Bradley Hand',w=700)+T(395,240,'the big design',38,'#333',f='Bradley Hand',w=700)
    return o+(L(P('M640,70 C760,20 900,10 980,60 L960,620 C860,580 740,600 640,650Z','#FFFBF0',.85),3) if k==0 else T(885,150,'2026-09-29',50,'#333',f='Bradley Hand',w=700)+T(885,240,'supersedes 2026-09-29',38,'#C8362E',f='Bradley Hand',w=700)+f'<ellipse cx="885" cy="135" rx="180" ry="44" fill="none" stroke="#C8362E" stroke-width="5"/>')
A(88,'Paper','The page turns. Same date. A second heading.','Page turn. Vera breathes in','Paraphrase of the project decision log, 29 Sep 2026',book(1))
A(89,'Paper','It leans. It leans more. It goes.','Creak, whistle, enormous crash off screen','New drawing',hangar()+G(tower(False),560,690,.98)+fridge(960,520,1.45,38)+arrow([(1080,300),(1150,520)])+person('S',230,690,1.15,m='o',e='wide',b='sad',specs='round')+person('R',1190,700,1,m='o'))
def strip(k):
    I=[('battery','#4A6FA5'),('long-range radio','#C8553A'),('cell modem','#B5862F'),('refrigerator','#E8EDF0'),('Ethernet','#8A4F9E')]; o=hangar()+L(R(430,600,420,30,'#5b5e66'),2)+L(C(640,650,70,'#F3E9C8'),2)+pl([(640,650),(640+54*math.cos(-.4-.7*k),650+54*math.sin(-.4-.7*k))],'#C8362E',6)
    for i,(t,c) in enumerate(I):
        if i<=k: x,y=[(180,250),(1080,220),(200,470),(1090,470),(640,150)][i]; o+=G(R(-90,-45,180,90,c)+T(0,14,t,28,'#fff' if i!=3 else '#333')+R(60,30,96,40,'#FFF8E6')+T(108,60,'− $',30,'#C8362E'),x,y,1.05,(-9,8,12,-7,3)[i],False,2)+arrow([(640+(x-640)*.32,400+(y-400)*.32),(640+(x-640)*.62,400+(y-400)*.62)])
    n=4-k; return o+''.join(L(R(520+(i%2)*120,490-(i//2)*110+0,116,106,['#3C8F6A','#3b3f4d','#8A4F9E','#4A6FA5','#B5862F'][i]),2) for i in range(n+1))
A(90,'Paper','Quick cuts, one part per beat, each with a price tag. The needle drops a little every time.','Workout music, whoosh, ping','New drawing. No prices shown: the tags carry only a minus sign',strip(0),strip(1),strip(3),strip(4))
phone=lambda x,y,k=1,rot=0:G(R(-70,-150,140,300,'#22242a',.6)+R(-60,-128,120,250,'#3a4a5e',.4)+T(0,10,'12:04',38,'#DDEFF5')+pl([(-60,-90),(-10,-40),(20,-60),(60,-10)],'#cfd6dc',2)+pl([(-10,-40),(-30,20)],'#cfd6dc',2)+dot(0,-138,4,'#555'),x,y,k,rot,False,2)
A(91,'Paper','Spotlight snaps on. Dust drifts. The phone simply lies there.','Choir, one note. A notification buzz','New drawing. Generic phone',''.join(['<rect width="1280" height="720" fill="#14151d"/>',P('M560,-10 L720,-10 L960,640 L320,640Z','#FFE9A0',1,0,'opacity=".28"'),L(C(640,630,330,'#6b5a46',60),2),phone(640,470,1.05,6)]))
# ================================================================= Number three
A(92,'3D render, the real design','One slow orbit, twenty seconds, no cuts. Light slides along the aluminum.','The theme, quietly, on one piano','render_story.py, reveal1–4, from the project CAD',*[r3(f'reveal{i}') for i in (1,2,3,4)])
lg=lambda f:'<rect width="1280" height="720" fill="#0a0b0f"/>'+f'<defs><clipPath id="lc"><rect x="350" y="70" width="580" height="{580*f}"/></clipPath></defs><g clip-path="url(#lc)">{img("ph/logow.png",350,70,580,580,"xMidYMid meet")}</g>'+(ln(350,70+580*f,930,70+580*f,YEL,4) if f<1 else '')
A(93,'Photo → drawing → 3D','The 2016 logo draws itself, shrinks, and becomes the print on the back of the real board.','Pencil, then a rubber stamp','muon-cubed-01.jpg, 15 Oct 2016; board_back.jpg',lg(.35),lg(.7),lg(1),img('ph/board_back.jpg',0,0,1280,720))
def shapes():
    o=math_bg()
    for t in range(1,13):
        h=json.load(open(f'data/tile{t:02}.json')); x0=min(a for a,b in h); y0=min(b for a,b in h); i=t-1; X=50+(i%6)*198; Y=70+(i//6)*320; o+=pl([(X+(a-x0)*.5,Y+(191-(b-y0))*.81+50) for a,b in h+h[:1]],YEL if t==1 else '#fff',4)+T(X+60,Y+252,f'{t}',28,'#9aa0ad')
    return o
A(94,'3D render, real shapes','The ring from the diner fills the sky and turns. We fall towards one tile. Then all twelve outlines, all leaning.','Choir, much closer now','render_story.py, ring1–3; outlines from the project tile models. The ring is simplified: tiles only, no steel',r3('ring1'),r3('ring2'),r3('ring3'),shapes())
A(95,'3D render, the real design','The tile drifts down out of the dark and clicks home. No music until the click.','Air, air, air, CLICK','render_story.py, dock1–3',r3('dock1'),r3('dock2'),r3('dock3'),img('r3d/tri_dock3.png',-520,-330,2100,1181)+T(910,150,'click',84,'#FFF4DA',it=True))
A(96,'Photo → drawing','The two tiles on today’s desk. One slides over beside the 2017 photograph. The labels match.','A camera shutter from ten years ago','Your December 2026 photos; IMG_20170117_162827.jpg, 17 Jan 2017',CORK+polaroid('ph/user1.jpg',640,330,470,560,-2,'December 2026',3,34),CORK+polaroid('ph/user3.jpg',330,340,400,480,-4,'December 2026',3,34)+polaroid('ph/ih212.jpg',900,340,600,440,3,'17 January 2017',3,34)+glow(pl([(178,148),(278,148),(278,216),(178,216),(178,148)],YEL,6)+pl([(600,228),(796,228),(796,410),(600,410),(600,228)],YEL,6)),img('ph/ih212.jpg',0,-120,1280,960),img('ph/dr_ih212.png',0,-120,1280,960)+cap('the same label, ten years apart'))
def card(k):
    o='<rect width="1280" height="720" fill="#7A2E3A"/>'+G(R(-330,-320,660,640,'#FFF8E6',2)+R(-306,-296,612,330,'#1c1d24')+img('ph/board.jpg',-300,-290,600,318)+T(-300,90,'MUON3  REV 0.1 DEV',46,'#8f2f22','start',w=800),640,360,1,-2,False,3)
    for i,(a,b) in enumerate((('SIZE','79 × 46 mm'),('PARTS','190'),('TOP SPEED','0'),('PRICE','$33 for 5,  $12 for 100'))):
        if i<=k: o+=T(345,505+i*44,a,34,'#7a6a55','start',rot=-2)+T(955,484+i*44,b,36,'#222','end',w=800,rot=-2)
    return o
A(97,'Paper + 3D render','Card flips up. One line at a time slaps on.','Card riffle, four slaps','board.jpg; numbers from the README. Boards only, before shipping and tax',card(0),card(1),card(2),card(3)+person('S',1170,740,1.1,m='open',e='wide',b='up',legs=False))
# ================================================================= Lap
ck=lambda s,x=1090,y=640:L(R(x-150,y-74,300,100,'#101218'),2)+T(x,y+6,s,72,YEL,f='Menlo',w=700)
crowd=lambda:''.join(L(R(20+i*66,694-(i%3)*7,54,44,['#C99C5E','#E8E2D0','#6b5a46'][i%3]),1)+dot(47+i*66,676-(i%3)*7,11,['#F0C3A0','#7A4A32','#C68A5E'][i%3]) for i in range(20))
A(98,'3D render + paper crowd','Helicopter shot of the floodlit board, then down to the start line. Paper crowd in front.','Stadium roar, engines, "Lights..."','render_story.py, lap5 and lap0. The gold line is channel 0’s real copper',r3('lap5',crowd()+ck('0 ns',1110,110)),r3('lap5',G('',0,0)+img('r3d/tri_lap5.png',-500,-150,2100,1181)+crowd()),r3('lap0',ck('0 ns')),img('r3d/tri_lap0.png',-150,-520,2600,1462)+ck('0 ns'))
A(99,'3D render','White flash in the tile, then straight through the ring of the connector and on to the board.','WHOOMP, tyres, crowd','light3, lap1',r3('light3'),'<rect width="1280" height="720" fill="#fff"/>'+img('r3d/tri_light3.png',0,0,1280,720).replace('/>',' opacity=".25"/>'),r3('lap1',ck('1 ns')+arrow([(655,60),(655,250)])),r3('lap2',ck('4 ns')))
WV=json.load(open('data/waves.json'))
def pulse(k,n=36,f=1.,x0=640,w=560,col=YEL,dots=False,key='p36',scale=1.0): v=[(a,(1.4987-b)*1000) for a,b in WV[key] if -20<a<600]; v=v[:max(2,int(len(v)*f))]; q=[(x0+(a+20)/620*w,600-y*2.4*scale) for a,y in v]; return ''.join(dot(x,y,4,col) for x,y in q[::6]) if dots else pl(q,col,5)
def buck(n,k):
    lv={0:0,1:.06,2:.12,36:1}[n]; o=math_bg()+pl([(110,200),(150,600),(430,600),(470,200)],'#fff',6)+f'<polygon points="{150-37*lv:.0f},{600-370*lv:.0f} {430+37*lv:.0f},{600-370*lv:.0f} 430,600 150,600" fill="{YEL}" opacity=".85"/>'+pl([(430,585),(510,585),(510,640)],'#fff',6)+''.join(ln(540,600-176*2.4*i/36,556,600-176*2.4*i/36,'#6b7180',2) for i in range(0,37,4))
    o+=''.join(L(R(230+i*70,60+i*10,56,40,'#E0A526'),1) for i in range(min(n,2)))+(''.join(L(R(128+(i%9)*37,16+(i//9)*34,31,26,'#E0A526'),1) for i in range(36)) if n==36 else '')+T(290,680,f'{n} brick{"s" if n!=1 else ""}',44,'#fff')
    if k: o+=ln(600,600,1200,600,'#8b909c',3)+pulse(1,f=k,x0=620)+T(1190,650,'600 ns',28,'#9aa0ad','end')+T(640,150,'176 mV',34,YEL,'start')
    return o
A(100,'Math, simulated data','Bricks fall in, the level rises one notch each, and drains. The level draws the pulse.','Plink. Plink plink. A pour, then a drain','ngspice, 36 photoelectrons: 176 mV peak',buck(1,0),buck(2,0),buck(36,.16),buck(36,1))
A(101,'3D render','Freeze as the car crosses. The clock stops with it.','Tyre screech, a single bell','lap3. 34 ns from ngspice at the 10-photon threshold',r3('lap3',ck('34 ns')+glow(ln(500,250,800,330,YEL,6))))
def walk(f):
    X=lambda a:180+(a+20)/300*960; Y=lambda b:600-(1.4987-b)*1000*2.55; o=math_bg()+ln(180,600,1140,600,'#8b909c',3)+ln(180,Y(1.451),1140,Y(1.451),'#fff',3,'14 10')+T(1150,Y(1.451)+10,'the line',30,'#fff','start')
    for k,c,t in (('p36',YEL,34),('p10',"#7FD4FF",126)):
        v=[(X(a),Y(b)) for a,b in WV[k] if -20<=a<=-20+300*f]; o+=pl(v,c,5)
        if f>=(t+20)/300: o+=glow(dot(X(t),Y(1.451),10,c))+ln(X(t),Y(1.451),X(t),612,c,2,'5 7')+T(X(t),645,f'{t} ns',34,c)
    if f==1: o+=T(X(75),Y(1.3225)+18,'36 photons',34,YEL,'start',rot=0)+T(X(150),Y(1.451)-24,'10 photons',34,'#7FD4FF','start')+pl([(X(34),672),(X(126),672)],'#fff',4)+M(X(80),708,'about 100 billionths of a second',32)
    return o
A(102,'Math, simulated data','Same start. The tall pulse is through at once. The small one barely makes it, late.','Two notes: one sharp, one slow','ngspice, 36 and 10 photoelectrons, threshold 10',walk(.12),walk(.25),walk(.55),walk(1))
def venn(on): 
    c=[(540,290),(740,290),(640,460)]; o=math_bg()+'<defs>'+''.join(f'<clipPath id="v{i}"><circle cx="{x}" cy="{y}" r="170"/></clipPath>' for i,(x,y) in enumerate(c))+'</defs>'
    d=lambda i,q=.95:f'<circle cx="{c[i][0]}" cy="{c[i][1]}" r="170" fill="{YEL}" opacity="{q}"/>'
    if len(on)==1: o+=d(on[0])+''.join(f'<circle cx="{c[i][0]}" cy="{c[i][1]}" r="170" fill="#0a0b0f"/>' for i in range(3) if i not in on)
    if len(on)==2: j=3-sum(on); o+=f'<g clip-path="url(#v{on[0]})">{d(on[1])}</g><circle cx="{c[j][0]}" cy="{c[j][1]}" r="170" fill="#0a0b0f"/>'
    if len(on)==3: o+=glow(f'<g clip-path="url(#v0)"><g clip-path="url(#v1)">{d(2)}</g></g>')
    return o+''.join(f'<circle cx="{x}" cy="{y}" r="170" fill="none" stroke="#fff" stroke-width="5"/>' for x,y in c)+T(370,130,'top',36,'#fff')+T(910,130,'middle',36,'#fff')+T(640,680,'bottom',36,'#fff')+T(1130,400,['one','two','all three'][len(on)-1],50,YEL)
A(103,'Math','Seven regions light in turn. The middle one lasts longest.','Seven notes, the last a chord','Exact: the seven patterns the counter records',venn((0,)),venn((0,1)),venn((1,2)),venn((0,1,2)))
A(104,'3D render + paper','The car slides to a stop at the chip. A tiny paper driver climbs out, bows, and pops.','Crowd, then: pop','lap4. About 150 ns: 34 to the line plus the 120 ns window',r3('lap4',ck('150 ns',1100,110)+G(P('M-14,0 L-12,-34 L12,-34 L14,0Z','#fff')+C(0,-48,16,'#FFD95A')+P('M-18,-50 C-18,-74 18,-74 18,-50Z',PINK),560,372,1.5,0,False,2)+f'<circle cx="560" cy="320" r="70" fill="none" stroke="#fff" stroke-width="4" stroke-dasharray="10 12"/>'))
# ================================================================= Pretend universe
def die(x,y,n,k=1,rot=0): p={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(1,1),(-1,1),(1,-1),(-1,0),(1,0)]}[n]; return G(R(-34,-34,68,68,'#F7F3EA',.8,edge=.85)+''.join(dot(a*18,b*18,6.5,'#222') for a,b in p),x,y,k,rot,False,3)
A(105,'3D render + paper dice','Three outlines hang in nothing. Two paper dice roll in from the dark.','Dice in a cup','void1: outlines of tile 1 at the real 75 mm spacing',r3('void1',die(230,520,3,1.3,-14)+die(350,590,5,1.3,20)))
A(106,'3D render, simulated data','Short straight steps, a die at each joint. Inside the tile the light bursts; the fiber lights last.','Roll. Tick. Roll. Tick. Then a rush','void2, light2, light4: Geant4 tracks in the real tile',r3('void2',die(840,170,2,.8,10)+die(790,290,6,.8,-20)+die(740,420,4,.8,30)),r3('void3',die(230,560,1,1.2,12)),r3('light2',die(1130,130,3,1,14)),r3('light4',cap('about 13,000 photons made, about 36 seen',40,680)))
def darts(n,lab): 
    r=random.Random(SEED); x0,y0,s=110,60,600; o=math_bg()+f'<rect x="{x0}" y="{y0}" width="{s}" height="{s}" fill="none" stroke="#fff" stroke-width="4"/><circle cx="{x0+300}" cy="{y0+300}" r="300" fill="none" stroke="#fff" stroke-width="4"/>'; k=0; q=''
    for i in range(n):
        a,b=r.random(),r.random(); h=a*a+b*b<1; k+=h
        if i<6000: z=random.Random(i); sx,sy=z.choice((-1,1)),z.choice((-1,1)); q+=dot(x0+300+sx*a*300,y0+300+sy*b*300,7 if n<20 else 3 if n<2000 else 1.6,YEL if h else '#7b8394')
    return o+q+T(1000,250,f'{n:,} darts',54,'#fff')+M(1000,400,f'π ≈ {4*k/n:.{lab}f}',96,YEL)+T(1000,480,'example run',30,'#9aa0ad')
SEED=int(open('data/seed.txt').read())
A(107,'Math, random numbers','Darts rain in, faster and faster. The number jitters, then settles.','Thud. Thud. Thudthudthud, then rain','A real run of random numbers, fixed so the film can repeat it',darts(10,1),darts(100,2),darts(1000,2),darts(100000,2))
pipe=lambda pts,c='#8b93a6',w=26:pl(pts,sh(c,.6),w+6)+pl(pts,c,w)+pl(pts,sh(c,1.4),w*.25,.6)
valve=lambda x,y:G(R(-26,-14,52,28,'#C8362E')+ln(0,-14,0,-44,'#5b5e66',8)+ln(-26,-44,26,-44,'#C8362E',12),x,y,1,0,False,1)
A(108,'Math → paper','The last die stops on its corner and unfolds into a pipe joint. The tiles follow.','A die stops. Water starts','New drawing',math_bg()+pipe([(120,560),(420,560),(420,300),(700,300)])+pipe([(700,300),(700,520),(1160,520)])+pipe([(700,300),(1000,300),(1000,140),(1180,140)])+valve(420,430)+valve(860,300)+valve(920,520)+G(die(0,0,5),250,200,1.5,40)+arrow([(330,270),(400,360)]))
def pipes(f): 
    o=math_bg()+G(pipe([(60,260),(260,260),(260,120),(440,120)])+pipe([(260,260),(260,440),(480,440)])+pipe([(260,260),(480,260)])+dot(260,260,26,'#fff'),20,60)+''.join(arrow([a,b],c,6) for a,b,c in (((110,284),(210,284),'#3DBB63'),((336,284),(440,284),PINK),((280,390),(280,470),PINK),((280,232),(280,170),PINK)))+M(300,640,'in − out = 0',48)
    n=max(2,int(len(WV['p36'])*f)); return o+ln(620,600,1200,600,'#8b909c',3)+pulse(1,f=f,x0=620,dots=True)+T(910,660,f'step {int(f*600)}',36,'#9aa0ad')
A(109,'Math, simulated data','Tick: solve every joint. Tick: one more dot. The dots become the pulse from turn one.','A clock, one drop of water per tick','ngspice, 36 photoelectrons. Kirchhoff’s current law at each joint',pipes(.03),pipes(.1),pipes(.4),pipes(1))
def wall(hi=None): 
    o='<rect width="1280" height="720" fill="#8A6F58"/>'+''.join(ln(0,i*60,1280,i*60,'#7d644f',3) for i in range(13)); F=[(210,200,'the sensor nobody read','1'),(640,200,'the gate that stuck','2'),(1070,200,'six parts backwards','3')]
    for i,(x,y,t,n) in enumerate(F):
        a=[G(P('M-20,-30 C-20,-60 20,-60 20,-30 L20,30 C40,60 -40,60 -20,30Z','#CDE8EE')+ln(0,30,0,-20,'#C8362E',8)+ln(-50,-60,50,60,'#C8362E',9)+ln(50,-60,-50,60,'#C8362E',9),0,0),pl([(-120,30),(-60,30),(-50,-40),(120,-40)],'#C8362E',7)+ln(-120,0,120,0,'#333',4,'10 8'),G(poly([(-50,-44),(-50,44),(30,0)],'#333')+ln(36,-44,36,44,'#333',9)+ln(-110,0,-50,0,'#333',7)+ln(36,0,110,0,'#333',7),0,0,1,180)][i]
        o+=G(R(-160,-110,320,220,'#D9A441',1)+R(-140,-92,280,184,'#FBF4E2',1)+a+R(-120,120,240,40,'#F3E9C8')+T(0,148,t,24,'#333'),x,y,1,(-3,2,-2)[i],False,2)
        if hi is None and i<2: pass
    o+=''.join(G(R(-70,-50,140,100,'#6b4a2f',1)+R(-58,-40,116,80,'#E9DDC2',1)+T(0,14,'?',50,'#b9a98a'),x,560,1,r,False,1) for x,r in ((110,4),(270,-5),(1010,3),(1170,-4)))
    return o+''.join(P(f'M{x-30},-10 L{x+30},-10 L{x+190},380 L{x-190},380Z','#FFE9A0',1,0,'opacity=".20"') for x in (640,1070))
A(110,'Paper','Camera walks along the wall. A spotlight clunks on for each exhibit.','Footsteps, clunk, clunk','New drawing. The three real faults found by the checks',wall()+person('V',425,712,1.02,ra=(-10,-10))+person('R',855,712,1.02))
fr=lambda x,t,k,c='#D9A441':G(R(-150,-120,300,240,c,1)+R(-130,-102,260,204,'#FBF4E2',1)+T(0,14,t,34,'#333')+(glow(dot(0,60,16,YEL)) if k else C(0,60,14,'#c9bfa8')),x,330,1,0,False,3)
A(111,'Paper','Three frames slide in from three sides and touch at the same moment.','DING, the bell from the tunnel','New drawing; echoes panel 40',*['<rect width="1280" height="720" fill="#8A6F58"/>'+''.join(fr(x,t,k) for x,t in zip(X,('simulation','the checks','a pair of eyes')))+(glow(T(640,620,'ding',90,YEL,it=True)) if k else '') for X,k in (((120,640,1160),0),((220,640,1060),0),((300,640,980),0),((335,640,945),1))])
# ================================================================= One hour later
def board3(tr=0): return hangar(True)+L(R(250,110,780,440,'#2b3a34'),3)+R(236,96,808,18,'#6b4a2f')+R(236,546,808,18,'#6b4a2f')+T(640,176,'COUNTS PER MINUTE',44,'#F3E9C8')+''.join(T(290,260+i*100,a,34,'#fff','start',f='Chalkboard')+T(990,260+i*100,b,46,c,'end',f='Chalkboard') for i,(a,b,c) in enumerate((('Generation Two, 2019, measured','120',YEL),('Muon3 smallest tile, simulated','158','#7FD4FF'),('Muon3, measured',''if tr else '',YEL))))+f'<rect x="840" y="414" width="160" height="70" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="10 8"/>'+(tri(880,474,72,YEL,7) if tr else '')
A(112,'Paper, real numbers','Slow push in on the empty box.','Evening birds, chalk settling','120: ICRC 2019, measured. 158: Geant4, ±15%. The third row stays empty',board3()+person('S',130,700,1.08,m='flat')+person('V',1130,700,1.08,ra=(-10,-10))+person('R',1220,712,1,m='o'))
A(113,'Paper','He lifts the marker, stops, smiles, and draws three short lines.','Three strokes of chalk','New drawing',board3(1)+person('S',1140,712,1.2,m='smile',flip=True,ra=(66,100),hold=R(-5,-40,10,40,'#fff'))+person('V',170,700,1.05,m='smile'))
def night(la,lo,r,cx=640,cy=400,more=0,pulse_=None,n=1.): 
    q=random.Random(3); o='<rect width="1280" height="720" fill="#05070f"/>'+stars(130,5)+f'<circle cx="{cx}" cy="{cy}" r="{r+10}" fill="#1d4b78" opacity=".5"/>'+globe(cx,cy,r,la,lo,'#0b1a30','#1c3346',False)
    k=0
    while k<more:
        b=q.uniform(-180,180); a=math.degrees(math.asin(q.uniform(math.sin(math.radians(-50)),math.sin(math.radians(66))))); k+=1
        if not any(inside(b,a,p) for p in LAND): continue
        x,y,z=ortho(a,b,cx,cy,r,la,lo)
        if z>.1: o+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="none" stroke="#7CFFA8" stroke-width="1.6" stroke-dasharray="3 3" opacity=".75"/>'
    for nme,(pl_,a,b,k) in ST.items():
        x,y,z=ortho(a,b,cx,cy,r,la,lo)
        if z>0: o+=glow(dot(x,y,5 if nme!=pulse_ else 13,'#5CFF8F'))+(''.join(f'<circle cx="{x}" cy="{y}" r="{rr}" fill="none" stroke="#5CFF8F" stroke-width="3" opacity="{op}"/>' for rr,op in ((34,.8),(58,.45),(84,.2))) if nme==pulse_ else '')
    return o
def inside(x,y,p):
    c=False
    for (a,b),(d,e) in zip(p,p[1:]+p[:1]):
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a: c=not c
    return c
LAND=[p for p in land() if len(p)>14]; ST=stations()
A(114,'Paper → night globe, real map','Out through the hangar roof, further, further. Green lights first, then hundreds of dotted ones.','The theme, full orchestra, held back until the dotted lights','Station positions from cosmic.gsu.edu. The dotted lights are an imagined future',hangar(True)+hosts(),night(20,-80,900,640,1060),night(20,-60,300,640,370),night(25,20,300,640,370,900))
A(115,'Night globe','Everything holds still except one light.','Tick','Sky View Middle School, Massachusetts; real position',night(35,-75,560,640,520,0,'Sky View Middle School'))
A(116,'Paper','The envelope slides in from the left and bumps her shoe.','Paper on wood. A real laugh','New drawing',hangar(True)+envelope(420,660,1,-6,True)+person('V',640,690,1.25,m='grin',e='shut',b='up',hold=R(-35,-120,150,100,'#FFF8E6')+T(40,-78,'the one in the',21,'#333')+T(40,-50,'middle school',21,'#333'),ra=(30,150))+person('S',930,690,1.12,m='open',b='one')+person('R',1080,690,1.08,m='grin'))
cr=lambda la,lo,t:night(la,lo,300,360,370)+''.join(T(960,150+i*62,s,34 if i else 44,'#fff' if i else YEL) for i,s in enumerate(t))
A(117,'Night globe + paper','The Earth turns under the credits. Real lab photographs pass in date order. Last: the duck.','Theme, then one quack','Real station positions. Names need each person’s permission',cr(20,-80,['With thanks to','the Georgia State network','every station, every school','and everyone on the roof']),cr(10,40,['Papers and data','ICRC 2019','Zenodo 8193451','sPHENIX tile design'])+polaroid('ph/frame1.jpg',1010,560,240,170,5,'2016',2,24),cr(10,100,['Stations']+[k for k in list(ST)[9:15]]),pond(supercar(640,600,1.5,-3,0,False)+duck(655,520,1.25,False,True))+T(640,110,'THE END',110,'#FFF4DA',w=900))
