from pc import *
PAN={}
def A(n,tags,motion,sound,src,*f): PAN[n]=dict(tags=tags,motion=motion,sound=sound,src=src,frames=list(f))
def arrow(pts,c='#FF4B2B',w=7):   # storyboard movement arrow
    (x0,y0),(x1,y1)=pts[-2],pts[-1]; a=math.atan2(y1-y0,x1-x0); h=22; o=''
    for cc,ww in (('#fff',w+5),(c,w)): o+=pl(pts,cc,ww,dash='22 14')+pl([(x1-h*math.cos(a-.5),y1-h*math.sin(a-.5)),(x1,y1),(x1-h*math.cos(a+.5),y1-h*math.sin(a+.5))],cc,ww)
    return o
def fold(inner,k=.5,seed=1):       # the world folds flat like paper: left part still the scene, facets, then black
    x=1280*(1-k); o=math_bg()+f'<defs><clipPath id="fc"><polygon points="0,0 {x+150},0 {x-60},300 {x+90},720 0,720"/></clipPath></defs><g clip-path="url(#fc)">{inner}</g>'
    F=[([(x+150,0),(x+330,40),(x+120,250),(x-60,300)],'#D9CDB4'),([(x-60,300),(x+120,250),(x+240,470)],'#B9AA8C'),([(x-60,300),(x+240,470),(x+250,690),(x+90,720)],'#E9DFC8'),([(x+330,40),(x+420,190),(x+120,250)],'#A99A7D'),([(x+120,250),(x+420,190),(x+350,360),(x+240,470)],'#CBBD9F')]
    o+=''.join(L(poly(p,c),2) for p,c in F); o+=ln(x+470,560,1240,560,'#fff',3)+ln(1240,560,1240,250,'#fff',3)+ln(x+470,560,1240,250,'#fff',3) if k>=.45 else ''
    return o
def melt(name,capt,last='',crop=None,rot=-3):   # a real photograph turns into a drawing: 4 frames
    f=f'ph/{name}.jpg'; d=f'ph/dr_{name}.png'
    cork=f'<rect width="1280" height="720" fill="#B98A56"/>'+''.join(dot(random.Random(i).uniform(0,1280),random.Random(i+999).uniform(0,720),random.Random(i+5).uniform(2,5),random.Random(i).choice(['#A5763F','#C99C68','#9A6B38'])) for i in range(420))
    a=cork+polaroid('ph/three.jpg' if name!='three' else 'ph/stack.jpg',150,190,250,180,-9)+polaroid('ph/chip.jpg',1130,560,250,170,8)+polaroid(f,640,330,640,440,rot,capt,3,34)+pin(640,86)
    b=img(f,0,0,1280,720)
    edge=[(760,-10),(690,90),(740,170),(640,260),(690,360),(590,450),(640,540),(540,640),(570,730)]
    c=img(f,0,0,1280,720)+f'<defs><clipPath id="mc"><polygon points="{" ".join(f"{x},{y}" for x,y in edge)} -10,730 -10,-10"/></clipPath></defs><g filter="url(#s3)"><g clip-path="url(#mc)">{img(d,0,0,1280,720)}</g></g>'+pl(edge,'#FBF4E2',9)+arrow([(800,360),(1000,360)])
    return a,b,c,img(d,0,0,1280,720)+last
def frame3(x,y,k=1,c='#fff',tilt=0): return ''.join(poly([(x-90*k,y+i*70*k),(x+40*k,y-28*k+i*70*k),(x+110*k,y+8*k+i*70*k),(x-20*k,y+38*k+i*70*k)],'#101218',w=3,extra=f'style="stroke:{c}"') for i in range(3))
# ================================================================= Cold open
nz=lambda s:f'<rect width="1280" height="720" fill="#0d1030"/>'+L(P('M-10,520 C200,380 420,560 700,430 C950,320 1100,430 1300,300 L1300,730 L-10,730Z','#1b1f4d'),2)+L(P('M-10,640 C260,520 560,660 820,560 C1040,480 1160,560 1300,470 L1300,730 L-10,730Z','#3a2a63'),2)+stars(120,s,520)
def proton(x,y,k=1,rot=0): return G(''.join(ln(-90-i*50,-26+i*13,-250-i*30,-26+i*13,['#FFC928','#F08A24','#fff'][i%3],7,op=.8) for i in range(5))+C(0,0,62,'#8f959d',seed=4)+C(-20,-20,13,'#7b8189')+C(28,18,10,'#7b8189')+C(18,-32,7,'#7b8189')+C(0,2,30,'#fff',edge=.9)+T(0,17,'7',44,'#C8362E',w=800),x,y,k,rot,False,3)
A(1,'Paper','Proton holds centre while star layers slide past at three speeds. The sign whips by.','Silence, then a passing race car, far too slowly fading','New drawing',nz(1)+C(1010,170,70,'#E0705A',seed=3)+G(R(-8,-20,16,190,'#8a8f98')+R(-190,-130,380,120,'#1F6B4A',edge=1.3)+T(0,-84,'LAST SERVICES',42,'#fff')+T(0,-34,'4 LIGHT-YEARS',42,'#FFE08A'),970,540,1,3,False,3)+proton(480,340,1.25,-4)+arrow([(620,250),(790,235)]))
def shower(x,y,n=60,h=460,seed=2,sp=.42):
    r=random.Random(seed); o=''
    for i in range(n): a=r.gauss(0,sp*.6); l=h*r.uniform(.45,1); c=r.choice([YEL,'#FF7A45','#7FD4FF','#fff']); x1=x+l*math.sin(a)*.55; y1=y+l*.5; o+=pl([(x,y),(x1,y1),(x1+l*.5*math.sin(a+r.uniform(-.2,.2)),y1+l*.5)],c,r.uniform(1.6,4),op=.85)
    return glow(o)+glow(dot(x,y,24,'#fff'))
A(2,'Paper','Fast push-in on Earth. On impact, one white frame, then the tracks fan out.','Impact, then a bright metallic shimmer','New drawing; coastlines from Natural Earth',nz(5)+G(globe(640,1010,620,-24,-84),0,0,1,0,False,3)+f'<circle cx="640" cy="1010" r="652" fill="none" stroke="#9fd3f2" stroke-width="22" opacity=".45"/>'+proton(640,150,.55,90)+shower(640,300,64,330))
def fall(bg,x=640,y0=-10,y1=730): return bg+glow(ln(x,y0,x,y1,YEL,9))+muon(x,y1-120 if y1>700 else y1,1.7)
pg=G(P('M-60,0 C-40,-30 20,-34 44,-20 C50,-40 70,-44 78,-32 L92,-26 L78,-20 C76,0 40,26 0,22 C-20,22 -40,14 -60,0Z','#8d97a8')+dot(68,-32,3,'#111')+P('M-20,-14 C-30,-60 -4,-80 10,-90 C22,-50 26,-24 16,-10Z','#73808f')+T(96,-44,'?!',44,'#C8362E'),0,0)
F1=bands(['#7FB8DB','#9CCBE6','#BCDDEF'],0,720,8)+cloud(640,250,2.6,seed=2)+G(pg,640,560,1.6,0,False,2)
F2=bands(['#9CCBE6','#BCDDEF'],0,720,8)+L(poly([(120,730),(120,430),(640,170),(1160,430),(1160,730)],'#B5532F'),3)+''.join(ln(140+i*0,460+i*54,1140,460+i*54,'#8e3f22',4) for i in range(5))+R(900,190,90,170,'#8a6a55')
F3=f'<rect width="1280" height="720" fill="#E8D9BC"/>'+person('V',930,760,1.5,m='o',e='wide',b='up',legs=False)+L(P('M430,330 L850,330 L800,650 L480,650Z','#F7F3EA',.9),3)+C(640,330,210,'#5A3520',30)+f'<path d="M850,390 C980,390 960,560 815,560" fill="none" stroke="#F7F3EA" stroke-width="34"/>'+T(640,520,'PROF.',64,'#C8362E')+''.join(L(C(640+a,250+b,c,'#5A3520'),1) for a,b,c in ((-60,-20,14),(50,-60,10),(90,0,16),(-110,20,9)))
F4=f'<rect width="1280" height="720" fill="#3B4660"/>'+''.join(tile(640,150+i*140,2.6,0,'#23262e',True,'#7CFFA8') for i in range(3))+L(R(-10,590,1300,60,'#7a5a3a'),2)
A(3,'Paper','One continuous drop, straight down through every layer. Nothing slows the muon, everything reacts a beat late.','Wind, coo, roof tile, cup clink, three soft pings','New drawing',fall(F1),fall(F2),fall(F3),fall(F4))
desert=bands(['#F3C77C','#F0B563','#E39A4B'],0,520,8)+hills('#C97B3B',560,60,3)+L(R(-10,600,1300,130,'#B2632E',2),2)
tw=C(0,0,120,'#8A6434',seed=9,amp=.08,extra='opacity=".35"')+''.join(M(110*math.cos(i*.9)*(.35+.6*((i*7)%5)/5),110*math.sin(i*.9)*(.35+.6*((i*3)%5)/5)+12,s,38,'#3A2614',rot=i*37) for i,s in enumerate(['√2','E = mc²','∑','γ','∂t','π²','∫','λ','Δx','e⁻ᵗ','x²','μ','θ','c²t²','±']))+''.join(f'<ellipse cx="0" cy="0" rx="{118-i*9}" ry="{62+i*12}" fill="none" stroke="#6b4a24" stroke-width="3" transform="rotate({i*31})"/>' for i in range(6))
A(4,'Paper','Everything stops dead. The tumbleweed bounces through, left to right.','Record scratch, wind, one lonely bounce','New drawing',desert+G(tw,700,470,1.15,20,False,2)+arrow([(860,420),(1000,380),(1130,430)])+person('S',150,690,.95,m='flat',b='one')+person('V',290,690,.95,e='bored')+person('R',420,690,.95,m='o'))
tri=lambda x,y,s,c,w=16:pl([(x,y),(x+s,y),(x+s,y-s*.8),(x,y)],c,w)
A(5,'Paper + math','Three trails race round the frame, collide, and leave the title standing. The three triangles stay lit last.','Title music: brass, drums, one theremin','New drawing',f'<rect width="1280" height="720" fill="#14151d"/>'+L(P('M-10,560 C260,380 420,700 700,520 C900,400 1080,560 1300,420 L1300,730 L-10,730Z','#50535f'),3)+L(P('M-10,640 C240,520 520,740 800,620 C1000,540 1160,660 1300,560 L1300,730 L-10,730Z','#7d808c'),3)+shower(1230,-60,40,420,8,.9)+glow(tri(250,300,190,YEL)+tri(540,300,190,'#fff')+tri(830,300,190,BLUE))+L(T(640,470,'THREE TRIANGLES',150,'#FFF4DA',w=900)+'',3)+G(monster(0,0,.62,puff=True),1010,690)+pickup(250,700,.6)+wagon(560,704,.6))
# ================================================================= Hangar
hosts=lambda:barrel(330,650)+barrel(640,650,1,'#B5432F')+barrel(950,650,1,'#4E8F6A')+person('V',330,664,1,m='flat')+person('S',640,664,1.02,m='grin',b='up',la=(-60,-130),ra=(60,130))+person('R',950,664,1)
A(6,'Paper','Slow crane down past the windows to the three hosts. Showers flash by outside like trains.','Applause made of paper rustling','New drawing',hangar(aud=True)+shower(300,60,22,380,4,.3)+shower(1070,60,22,380,9,.3)+hosts()+audience(790)+cap('15 KILOMETERS UP'))
A(7,'Paper','Sawaiz creeps in from the left. The slide rule comes down in two frames.','Smack','New drawing',hangar()+sheet(700,660,330,330)+person('S',400,670,1.12,m='open',e='wide',b='up',ra=(70,95),specs='round')+person('V',1000,670,1.12,m='flat',b='angry',flip=True,ra=(60,95),hold=RULE,hr=70)+G(''.join(ln(0,0,60*math.cos(t),60*math.sin(t),'#FFC928',8) for t in (i*.785+.3 for i in range(8))),590,380)+T(700,300,'3',170,'#C9BFA8',w=800))
glass=lambda x,y,k=1:G(P('M-34,-90 L34,-90 L24,0 L-24,0Z','#DDEFF5',.85,extra='opacity=".85"')+P('M-30,-56 L30,-56 L24,-4 L-24,-4Z','#F08A24')+ln(10,-120,-6,-10,'#C8362E',5),x,y,k)
A(8,'Paper','The envelope drops in a dead straight line, like a muon. Hold on the ruined drink.','Ceiling crunch, plop, thud','New drawing',hangar()+person('S',470,672,1.15,m='o',e='wide',b='up',ra=(62,92))+glass(610,430,1.1)+''.join(L(C(610+a,330+b,c,'#F08A24'),1) for a,b,c in ((-50,-30,11),(46,-50,14),(70,10,9),(-70,20,8)))+envelope(610,610,1.05,-14)+arrow([(610,40),(610,250)])+person('V',860,672,1.1,b='one')+person('R',1060,672,1.1,m='open'))
# ================================================================= Race day
city=lambda y,c='#7f8c9c',s=4,n=22:''.join(L(R(-10+i*60,y-random.Random(s+i).uniform(40,170),52,400,sh(c,random.Random(i).uniform(.85,1.15)),1),1) for i in range(n))
skyd=lambda:bands(['#1E3F72','#2F6AA8','#5CA0CF','#9CCBE6','#CFE6F0'],0,720,8)
run=L(poly([(560,-20),(1010,-20),(890,640),(700,640)],'#4b4d57'),3)+''.join(R(781-i*.0,20+i*110,14-i,60-i*5,'#F3E9C8',.5) for i in range(6))+T(655,72,'1',70,'#F3E9C8',w=800)+T(905,72,'2',70,'#F3E9C8',w=800)
A(9,'Paper','Camera tips over ninety degrees with the runway, so "forward" becomes "down".','Engine revs; the muon makes one tiny peep','New drawing',skyd()+city(770)+run+supercar(690,240,.8,82)+muon(890,170,1.9)+cap('START LINE: 15 km')+cap('FINISH: ATLANTA',1250,686,'end' if 0 else 'middle') if 0 else skyd()+city(770)+run+supercar(690,240,.8,82)+muon(890,170,1.9)+cap('START LINE: 15 km',40,60)+cap('FINISH: ATLANTA',40,690)+arrow([(1070,200),(1070,420)]))
lights=lambda n:L(R(520,60,240,96,'#22242a'),2)+''.join(C(570+i*70,108,26,['#C8362E','#E9B83B','#3DBB63'][i] if i<n else '#3c3f47') for i in range(3))
A(10,'Paper','Lights: one, two, three. The dot is simply gone. The car leans, thinks about it, and falls.','Beep, beep, BEEP. Zip. Then a long whistle down','New drawing',
 skyd()+run+supercar(690,330,.8,82)+muon(890,300,1.9)+lights(2),
 skyd()+run+supercar(690,330,.8,82)+lights(3)+glow(ln(890,300,870,730,YEL,8))+T(960,330,'zip!',60,'#fff',it=True),
 skyd()+cloud(1040,560,1.3)+supercar(560,340,1.2,58)+goose(930,250,1.5,True)+T(1010,120,'!',90,'#C8362E')+arrow([(360,480),(420,640)]),
 skyd()+cloud(250,520,1.3)+cloud(1050,300,1)+supercar(640,480,1.25,6,1))
A(11,'Paper','He sinks through the window frame at a constant, humiliating speed. Nobody looks up.','Slow ticking clock','New drawing',hangar()+f'<g transform="translate(120 0)">'+supercar(520,400,.7,3,.8,False)+G(face('S',specs='round',e='bored',m='flat'),524,340,1.2)+R(545,345,46,34,'#fff')+T(568,369,'CAR',17,'#C8362E')+'</g>'+arrow([(840,230),(840,380)])+person('V',250,672,1.1,e='bored')+person('R',1050,672,1.1,m='smile'))
pond=lambda extra='',y=0:bands(['#8CC4E4','#B7DBEA'],0,400,6)+city(470,'#9db0bf',7)+hills('#6FA058',470,30,5)+L(C(640,590,560,'#3E86B5',110,seed=5),2)+''.join(ln(300+i*170,590+(i%2)*40,390+i*170,590+(i%2)*40,'#9fd0ea',5) for i in range(5))+pine(120,470,1)+pine(1180,480,1.2)+extra
A(12,'Paper','Splash up, ducks out, parachute settles over everything.','Enormous splash. One quack.','New drawing',pond(supercar(640,590,1.2,-14,0)+L(C(640,628,270,'#5aa2cc',34),1)+L(P('M840,560 C900,420 1120,440 1130,600 C1060,640 900,640 840,560Z',PINK),2)+duck(300,600,1.1)+duck(210,650,.9,True)+duck(1010,680,1,True)+''.join(L(P(f'M{x},{y} q12,-30 0,-46 q-14,16 0,46Z','#CDE8F5'),1) for x,y in ((470,430),(540,380),(760,390),(830,450),(640,330)))))
A(13,'Paper → math','The whole scene creases along a diagonal and folds flat. This is the only way in or out of the math.','Paper crease, then one soft held note','New drawing. Reused at every change of world',fold(pond(supercar(400,590,1.1,-14,0)+duck(250,640,1)),.55))
# ================================================================= Triangle one
def clock(x,y0,y1,t,trail=False): # t: 0..n bounces
    f=t%2; y=y1+(y0-y1)*(f if f<=1 else 2-f); return ln(x-80,y0,x+80,y0,'#fff',6)+ln(x-80,y1,x+80,y1,'#fff',6)+glow(dot(x,y,14,YEL))
def cnt(n,x=1080,y=130): return M(x,y,f'{n}',90,'#fff',it=False)+T(x,y+40,'ticks',30,'#9aa0ad')
A(14,'Math','One bounce, one tick. Perfectly even.','A soft tick on every bounce','New animation',*[math_bg()+clock(640,190,530,t)+(ln(640,530,640,190+340*(0),YEL,3,'4 12',.5))+cnt(n) for t,n in ((0,0),(.55,0),(1,1),(1.6,1))])
A(15,'Math','The clock moves, and the camera moves with it, so nothing seems to change.','Ticks continue','New animation',math_bg()+''.join(ln(x,620,x+60,620,'#555b68',4) for x in range(40,1280,130))+clock(640,190,530,.6)+M(640,120,'riding along',44,'#9aa0ad')+arrow([(780,360),(980,360)]))
zz=lambda n,x0=230,dx=205:[(x0+i*dx,530 if i%2==0 else 190) for i in range(n+1)]
A(16,'Math','Camera locks. The same dot now has to travel on a slant, and its path stays drawn.','Ticks slow down','New animation',*[math_bg()+pl([(x,y) for x,y in zz(4)][:k+1] if k else zz(0),YEL,5)+(ln(zz(4)[k][0]-80,190,zz(4)[k][0]+80,190,'#fff',6)+ln(zz(4)[k][0]-80,530,zz(4)[k][0]+80,530,'#fff',6)+glow(dot(*zz(4)[k],14,YEL)))+cnt(k) for k in (0,1,2,4)])
TX=dict(a=(330,560),b=(900,560),c=(900,170))
def t1(lab=0,c=('#fff',YEL,'#fff'),w=7): a,b,d=TX['a'],TX['b'],TX['c']; return ln(*a,*b,c[0],w)+ln(*a,*d,c[1],w)+ln(*b,*d,c[2],w)+pl([(870,560),(870,530),(900,530)],'#9aa0ad',3)
A(17,'Math','Everything else dims. The three lines brighten together.','The held note becomes a chord','New animation',math_bg()+pl(zz(4),YEL,3,.22)+glow(t1()))
A(18,'Math','Each label writes itself as Vera says it. The equation arrives last.','Pencil on paper','Exact: time dilation from a light clock',math_bg()+t1()+M(930,380,'c × muon’s time',40,a='start')+M(615,610,'v × our time',40)+M(560,330,'c × our time',40,YEL,rot=-34)+M(640,685,'(c·t)² = (v·t)² + (c·t₀)²',52))
def flat(h): return math_bg()+ln(110,560,1130,560,'#fff',6)+ln(110,560,1130,560-h,YEL,6)+ln(1130,560,1130,560-h,'#fff',6)
A(19,'Math','The base stretches toward the slant while the upright shrinks to a sliver.','Rising string note, stops on "38"','Exact: γ = 38 is a 4 GeV muon',flat(390),flat(200),flat(80),flat(27)+M(640,330,'38',170,YEL,it=False)+M(640,400,'slant ÷ upright',40,'#9aa0ad')) 
def surv(f):
    X=lambda h:180+(15-h)/15*940; Y=lambda p:570-p*430; o=math_bg()+ln(180,570,1140,570,'#8b909c',3)+ln(180,570,180,120,'#8b909c',3)+T(180,610,'15 km up',30,'#c9ccd4')+T(1120,610,'ground',30,'#c9ccd4')+T(196,110,'muons still alive',30,'#c9ccd4','start')
    n=60; hs=[15-15*f*i/n for i in range(n+1)]; a=[(X(h),Y(math.exp(-(15-h)/.6586))) for h in hs]; b=[(X(h),Y(math.exp(-(15-h)/(.6586*38)))) for h in hs]; o+=pl(a,'#fff',5)+pl(b,YEL,6)
    if f==1: o+=T(1150,Y(.549)+10,'55%',44,'#fff','start')+T(1150,556,'1 in 8 billion',24,'#c9ccd4','middle')+T(560,Y(.80)-60,'with slow clocks',32,'#fff')+T(330,430,'without',32,'#fff')+T(640,672,'Simplified: ignores the energy muons lose in the air',26,'#9aa0ad')
    return o
A(20,'Math, calculated','Both curves draw left to right at the same speed. One dies at once.','Two instruments; one drops out','Calculated: e^(−h/γcτ), 15 km, cτ = 658.6 m, γ = 38',surv(.08),surv(.35),surv(.7),surv(1))
A(21,'Math → paper','White lines crease and unfold into the pond. Hold on the duck.','Quack','New drawing',pond(supercar(640,610,1.35,-8,0)+duck(650,508,1.25)+person('S',1040,700,1,m='frown',b='sad',la=(-20,-10),ra=(30,140))))
# ================================================================= Pick your weapon
def dock(y=560): return f'<rect width="1280" height="720" fill="#A9C9DA"/>'+cloud(200,90,.9)+cloud(1050,70,.7)+L(R(-10,130,1300,460,'#B7674A',1.5),2)+''.join(ln(0,150+i*24,1280,150+i*24,'#a2573c',1.6) for i in range(18))+L(R(-10,570,1300,160,'#8b8e96'),2)
def door(x,n,open_=0,c='#D8D3C4',w=330,h=330): return L(R(x-w/2-12,560-h-12,w+24,h+14,'#5b5e66'),1)+R(x-w/2,560-h,w,h,'#1b1d24')+(L(R(x-w/2,560-h,w,h*(1-open_),c),1)+''.join(ln(x-w/2,560-h+i*38,x+w/2,560-h+i*38,sh(c,.85),3) for i in range(1,int(h*(1-open_)/38)+1)) if open_<1 else '')+(T(x,560-h/2+34,n,130,'#8f2f22',w=800) if open_<.3 else L(C(x,560-h-46,30,'#F3E9C8'),1)+T(x,560-h-32,n,42,'#8f2f22',w=800))
A(22,'Paper','Push in from a wide shot to the loading dock. Doors rattle, waiting.','City hum, a truck reversing','New drawing',dock()+L(R(330,40,620,70,'#1D4F8C',edge=1.4),2)+T(640,90,'GEORGIA STATE UNIVERSITY',46,'#fff')+door(230,1)+door(640,2)+door(1050,3)+person('S',430,694,.95,m='open',ra=(60,120))+person('V',560,694,.95)+person('R',850,694,.95))
A(23,'Photo → drawing','A second of the real photograph, then it tears across into a paper version whose streaks keep moving.','Shutter click, tear, soft hiss','20141112-DSC_0044.NEF, 12 Nov 2014',*melt('cloud1','12 November 2014',glow(''.join(pl([(560+20*i,330+22*i),(420+random.Random(i).uniform(-90,60),300+40*i+random.Random(i).uniform(-60,60)),(250+random.Random(i+7).uniform(-120,120),260+60*i)],'#D8FFF4',4,.9) for i in range(6)))+cap('drawing: the streaks move')))
scr=lambda hi:f'<rect width="1280" height="720" fill="#d7dade"/>'+G(img('ph/screen.jpg',-420,-260-hi,2100,3003,'xMidYMid meet'),0,0)
def lines(k): 
    N=['42','30','54','22062']; o=f'<rect width="1280" height="720" fill="#F2F4F6"/>'+L(R(120,60,1040,600,'#fff'),2)+R(120,60,1040,54,'#c9ced6')+C(160,87,11,'#e26a5c')+C(195,87,11,'#e9b83b')+C(230,87,11,'#7fbf6a')
    for i in range(k): big=i==3; o+=T(190,220+i*110,f'Verified {N[i]} Counts Per Min',42 if big else 40,'#C8362E' if big else '#333','start','Menlo',700 if big else 400)
    return o
A(24,'Photo → drawing','The real screen first, then drawn. Lines arrive one at a time. The last one knocks the others aside.','Beep. Beep. Beep. Alarm.','20140410-ArduinoRX.jpg, 10 Apr 2014',f'<rect width="1280" height="720" fill="#B98A56"/>'+polaroid('ph/screen.jpg',640,330,430,560,-4,'10 April 2014',3,32)+pin(640,40),lines(1),lines(3),lines(4)+person('S',1130,760,1.1,m='o',e='wide',b='up',legs=False))
A(25,'Paper','The door rolls up on a bad motor. The pickup rolls out and stops with a clunk. Cables keep swinging.','Rattle, squeal, clunk','New drawing; frame after the September 2016 one',dock()+door(230,1,1,w=420,h=380)+door(760,2)+door(1140,3)+pickup(300,640,1.35)+person('R',760,690,1.15,la=(-70,-110),ra=(50,140))+person('S',1000,690,1.05,m='flat',b='one'))
A(26,'Photo → drawing','Kick. The three frames in the photograph settle, one upright, one slanted, one lying down.','Kick, creak, three thuds','20161207-DSC_0005.NEF, 7 Dec 2016',*melt('tipped','7 December 2016',cap('drawing: the frames settle one by one')))
A(27,'Paper','Door two glides. The wagon rolls out exactly on its marks. Nothing swings.','A single polite chime','New drawing',dock()+door(140,1,.0,w=250)+door(560,2,1,w=470,h=400)+door(1120,3)+wagon(560,640,1.4)+person('V',930,690,1.12,m='smile',la=(-60,-100))+person('R',1090,690,1.05,m='o'))
boom=lambda x,y,r,c,n=14,s=1:L(poly([(x+(r if i%2 else r*.62)*math.cos(i*math.pi/n)*random.Random(s+i).uniform(.9,1.1),y+(r if i%2 else r*.62)*math.sin(i*math.pi/n)*random.Random(s+i).uniform(.9,1.1)) for i in range(2*n)],c),3)
A(28,'Paper','The door blows straight at camera. The truck lands on its front wheels, then its back ones.','Explosion, guitar chord, eight small backfires','New drawing',dock()+door(140,1,0,w=230)+boom(760,360,520,'#F08A24')+boom(760,370,370,'#FFC928',12,4)+boom(760,380,220,'#FFF4DA',10,7)+G(R(-150,-20,300,40,'#D8D3C4'),1130,140,1,38,False,3)+G(R(-90,-20,180,40,'#D8D3C4'),420,130,1,-30,False,3)+monster(740,680,1.45,puff=True,m='grin')+person('V',230,690,.95,m='flat',e='bored'))
def route():
    q,f=eqmap(60,60,1160,600,'#B89A66'); P_=[('Atlanta',33.75,-84.39,20,-14,'start'),('Mount Wilson',34.23,-118.06,-10,-24,'middle'),('Abuja',9.06,7.49,18,30,'start'),('Lund',55.7,13.19,18,-10,'start'),('Colombo',6.92,79.86,18,8,'start'),('Chacaltaya',-16.35,-68.13,18,30,'start')]
    o=L(R(30,40,1220,640,'#EBDDB8',3),3)+q+''.join(ln(30+305*i,44,30+305*i,676,'#cdb98a',2) for i in range(1,4)); pts=[f(b,c) for _,b,c,*_ in P_]; o+=pl(pts,'#C8362E',7,dash='4 16')
    for (n,b,c,dx,dy,an),(x,y),i in zip(P_,pts,range(9)): o+=dot(x,y,11,'#C8362E')+dot(x,y,5,'#fff')+T(x+dx,y+dy,f'{i+1} {n}',34,'#3A2614',an,w=700)
    return f'<rect width="1280" height="720" fill="#7A5B3A"/>'+o
A(29,'Paper, real map','The map unrolls. The line draws itself and crosses its own path.','Paper unrolling, marker squeak','Real station positions from cosmic.gsu.edu; coastlines from Natural Earth',route())
# ================================================================= How to catch a flash
A(30,'Paper','Side-on tracking shot. Every few seconds a yellow streak passes through a hood and nobody notices.','Engines in harmony, then: tick','New drawing',bands(['#5B3B6E','#A34E6C','#E07A55','#F3AE5C'],0,520,8)+L(C(980,430,90,'#FFE08A'),1)+hills('#7A4560',500,70,2)+hills('#59344F',560,40,6)+road(570,'#3f3b48','#59344F')+pickup(960,650,.82)+wagon(600,652,.82)+monster(230,660,.72,puff=True)+glow(ln(1090,-10,1050,730,YEL,7)))
def diner(): return f'<rect width="1280" height="720" fill="#E7D3B0"/>'+L(R(120,70,1040,300,'#2b2f4a'),1)+stars(40,4,360)+''.join(R(x,70,14,300,'#C8362E') for x in (120,460,806,1146))+L(R(-10,370,1300,60,'#C8362E'),1)+T(640,56,'DINER',58,'#C8362E',w=800)
table=lambda y=540:L(R(140,y,1000,34,'#D6453A'),2)+L(R(590,y+30,100,200,'#9aa0a8'),1)
def tree(x,y,k=1): return G(tile(0,0,1.6,0,'#CFEAF0',False)+pl([(100,0),(20,6),(-60,-16)],'#39B868',4)+pl([(40,4),(0,-20),(-50,-24)],'#39B868',4)+pl([(40,4),(-10,26),(-66,30)],'#39B868',4),x,y,k)
A(31,'Paper','One sweep of her arm clears the table. The clear tile lands dead centre.','Crockery everywhere, then silence','New drawing',diner()+person('S',300,690,1.1,m='o',legs=True)+person('V',980,690,1.1)+person('R',640,680,1.12,la=(-80,-95),ra=(80,95),m='grin')+table()+tile(640,508,1.5,0,'#CFEAF0',False,d=2)+G(C(0,0,34,'#fff',12),1080,470,1,30)+G(C(0,0,34,'#fff',12),1180,400,1,-40)+G(glass(0,0,.7),160,470,1,-50)+arrow([(800,470),(980,420)]))
A(32,'3D render, simulated data','Slow motion. The camera drifts a few degrees while the light spreads.','Deep whoosh, then hundreds of tiny taps','render_story.py, light1–3: Geant4 photon tracks in the real tile 1',*[img(f'r3d/tri_{n}.png',0,0,1280,720) for n in ('light1','light1b','light2','light3')])
mm=melt('loop','26 August 2015')
A(33,'Photo → drawing → 3D','Tree photo, loop photo, drawing, then the real simulation: the fiber lights from end to end.','Two shutter clicks, a string note along the fiber','20150826-DSC_0050 and DSC_0055, 26 Aug 2015; light4 from Geant4',f'<rect width="1280" height="720" fill="#B98A56"/>'+polaroid('ph/tree.jpg',370,340,460,330,-5,'the tree?',3,34)+polaroid('ph/loop.jpg',910,350,460,330,4,'the loop!',3,34)+pin(370,150)+pin(910,160),mm[1],mm[2],img('r3d/tri_light4.png',0,0,1280,720))
def traps(n,seed=3):
    r=random.Random(seed); S_=set(r.sample(range(60),n)); o=f'<rect width="1280" height="720" fill="#6E8F5B"/>'
    for i in range(60):
        x=90+(i%10)*122; y=100+(i//10)*108; o+=L(R(x-40,y-24,80,48,'#C99C5E'),1)+(pl([(x-26,y-14),(x-26,y+14)],'#8b8f96',5) if i not in S_ else pl([(x+26,y-14),(x+26,y+14)],'#8b8f96',5)+glow(dot(x,y-20,9,YEL))+T(x+4,y-34,'snap',22,'#fff',it=True))
    return o
A(34,'Paper','One photon: one trap. Thirty photons: a wave of them.','Snap. Then applause made of snaps','New drawing',traps(0),traps(1),traps(8),traps(30))
A(35,'3D render + paper','The ring rises behind the hills like a planet. One tile glints, then it sinks again.','Choir, very far away','render_story.py, ring2: the 6,144 real tile outlines',img('r3d/tri_ring2.png',0,-60,1280,720)+hills('#1c2234',590,60,4,d=3)+hills('#10141f',660,30,8,d=3)+pickup(300,690,.42,rg=True)+wagon(470,692,.42)+monster(650,694,.36))
# ================================================================= Tunnel vision
def tunnel(r=0,extra=''): return f'<rect width="1280" height="720" fill="#1a1c26"/>'+''.join(L(P(f'M{640-w},730 L{640-w},{360-h*.2} C{640-w},{360-h} {640+w},{360-h} {640+w},{360-h*.2} L{640+w},730Z',c),1) for w,h,c in ((620,470,'#2b2e3c'),(470,350,'#363a4b'),(330,240,'#444a5e'),(210,150,'#0c0e16')))+''.join(L(R(640+s*w-6,y,12,34,'#FFD98A'),1)+f'<circle cx="{640+s*w}" cy="{y+16}" r="44" fill="#FFC928" opacity=".16"/>' for s in (-1,1) for w,y in ((545,190),(400,240),(270,280)))+L(poly([(430,730),(600,430),(680,430),(850,730)],'#2a2c35'),1)+extra
A(36,'Paper','Everything shakes one paper layer at a time as the echo passes.','Eight exhausts, then the echo, then the echo\'s echo','New drawing',tunnel(0,wagon(1000,560,.62)+pickup(300,560,.62)+monster(640,690,1.1,puff=True,m='grin')+''.join(f'<circle cx="640" cy="420" r="{r}" fill="none" stroke="#fff" stroke-width="4" opacity="{.5-r/1300}"/>' for r in (260,350,440,530))))
def dash(n,red=26): r=random.Random(6); return f'<rect width="1280" height="720" fill="#1b1d28"/>'+L(P('M-10,730 L-10,330 C300,250 980,250 1290,330 L1290,730Z','#6b4f38'),2)+L(R(360,340,560,230,'#22252e'),2)+T(640,490,n,130,'#FF5A45',f='Menlo',w=700)+T(640,545,'counts per minute',30,'#d9d2c4')+''.join(glow(dot(r.uniform(20,1260),r.uniform(20,300),6,'#FF4B3A')) for _ in range(red))+L(f'<circle cx="190" cy="600" r="150" fill="none" stroke="#2a2220" stroke-width="30"/>',2)
A(37,'Paper','Whip pan from the truck to Vera\'s dashboard. The digits blur.','Counter whirr, rising','New drawing. The number is a gag, not data',dash('88888'))
A(38,'Paper','Headlights off, one by one. Tiny red snaps light the dark.','Engines die. Crackle, crackle, crackle','New drawing',tunnel(0,''.join(glow(dot(random.Random(i).uniform(120,1160),random.Random(i+50).uniform(90,520),5,'#FF4B3A')) for i in range(46))+person('S',420,700,1.05,m='o',e='wide')+person('V',640,700,1.05,m='flat',ra=(30,170))+person('R',860,700,1.05,m='o')))
A(39,'Paper → math','The tunnel mouth closes in, or we move out. Hard to tell. Then black.','The crackle becomes a single tone','New drawing',*[tunnel(0,dot(640,360,r,'#0a0b0f')) for r in (130,280,520)],math_bg()+dot(640,360,5,'#fff'))
def tube(x,on): return pl([(x-60,480),(x-60,240),(x-40,170),(x,150),(x+40,170),(x+60,240),(x+60,480),(x-60,480)],'#fff',5)+ln(x-30,480,x-30,540,'#fff',5)+ln(x,480,x,540,'#fff',5)+ln(x+30,480,x+30,540,'#fff',5)+ln(x-34,400,x+34,400,'#fff',4)+pl([(x-34,340),(x-17,320),(x,340),(x+17,320),(x+34,340)],'#fff',4)+(glow(dot(x,300,46,YEL,.85)) if on else '')
bell=lambda on,x=1080,y=330:P(f'M{x-70},{y+60} C{x-50},{y+30} {x-60},{y-80} {x},{y-80} C{x+60},{y-80} {x+50},{y+30} {x+70},{y+60}Z','#0a0b0f',w=5,extra='style="stroke:#fff"')+dot(x,y+76,14,'#fff')+(glow(''.join(ln(x+100*math.cos(t),y+100*math.sin(t)-10,x+140*math.cos(t),y+140*math.sin(t)-10,YEL,6) for t in (-2.6,-2.1,-1.57,-1,-.5))) if on else '')
A(40,'Math, chalk','One tube glows: nothing. Two: nothing. All three: the bell.','Hum, hum, hum, DING','After Bruno Rossi\'s 1930 circuit, simplified',*[math_bg()+tube(230,a)+tube(480,b)+tube(730,c)+ln(800,320,960,320,'#fff',4)+bell(a and b and c) for a,b,c in ((1,0,0),(1,1,0),(0,1,1),(1,1,1))])
SQ=(400,90,520)
def sq(pts=0,diag=0,ticks=0,lab=1,seed=5,rd=4):
    x,y,s=SQ; r=random.Random(seed); o=math_bg()+pl([(x,y),(x+s,y),(x+s,y+s),(x,y+s),(x,y)],'#fff',4)
    if ticks: o+=''.join(ln(x+s*r.random(),y+s,x+s*0,y+s,'#fff',0) for _ in range(0))+''.join((lambda u:ln(x+u,y+s,x+u,y+s-14,'#fff',2))(s*r.random())+(lambda u:ln(x,y+u,x+14,y+u,'#fff',2))(s*r.random()) for _ in range(ticks))
    q=random.Random(seed+1); o+=''.join(dot(x+s*q.random(),y+s*q.random(),rd,'#fff',.8) for _ in range(pts))
    if diag: o+=f'<defs><clipPath id="sc"><rect x="{x}" y="{y}" width="{s}" height="{s}"/></clipPath></defs><g clip-path="url(#sc)">'+ln(x,y+s,x+s,y,YEL,diag,op=.95)+'</g>'
    if lab: o+=T(x+s/2,y+s+50,'top tile, 1 second',34,'#fff')+T(x-30,y+s/2,'middle tile, the same second',34,'#fff',rot=-90)
    return o
A(41,'Math','The square draws itself, one edge per sentence.','Four pencil strokes','New animation',sq())
A(42,'Math, random numbers','Ticks land on both edges first. Each pair of ticks makes one dot.','Rain starting','New animation: uniform random points',sq(0,0,40),sq(60,0,100),sq(600,0,100,rd=3),sq(4000,0,100,rd=2))
A(43,'Math','The stripe is "at the same moment". Tighter timing makes it thinner.','A drawn bow, thinner and thinner','Drawn width exaggerated until the last frame',sq(1500,1.2,rd=2),sq(1500,60,rd=2),sq(1500,14,rd=2),sq(1500,1.2,rd=2)+M(1110,350,'120 ns wide',40,YEL)) 
def zoom(w,n,l,seed): r=random.Random(seed); return math_bg()+f'<g transform="rotate(-45 640 360)">'+f'<rect x="-400" y="{360-w/2}" width="2100" height="{w}" fill="{YEL}" opacity=".9"/>'+'</g>'+''.join(dot(r.uniform(0,1280),r.uniform(0,720),5+w/60,'#fff',.85) for _ in range(n))+T(60,80,l,44,'#fff','start')
A(44,'Math','Three hard zooms. The dots spread out and the hair becomes an empty road.','Three whooshes, then wind','Exact: 10,000 dots × 1/4,000,000 = 0.0025 a second',zoom(2,900,'×1',1),zoom(8,160,'×100',2),zoom(60,18,'×10,000',3),zoom(420,2,'×1,000,000',4)+L(R(700,560,540,110,'#0a0b0f'),1)+M(970,628,'10,000 × 1/4,000,000',50,YEL,it=False)) 
def cube(n=900,ding=0,rot=.5,rd=2.2):
    def p(a,b,c): a,b,c=a-.5,b-.5,c-.5; x=a*math.cos(rot)-b*math.sin(rot); y=a*math.sin(rot)+b*math.cos(rot); return 640+x*470,370-c*430+y*150
    r=random.Random(3); o=math_bg(); V=[(a,b,c) for a in (0,1) for b in (0,1) for c in (0,1)]
    o+=''.join(ln(*p(*u),*p(*v),'#fff',3) for u in V for v in V if u<v and sum(abs(i-j) for i,j in zip(u,v))==1)+''.join(dot(*p(r.random(),r.random(),r.random()),rd,'#fff',r.uniform(.25,.8)) for _ in range(n))+glow(ln(*p(0,0,0),*p(1,1,1),YEL,3))
    if ding: o+=glow(dot(*p(.62,.62,.62),16,YEL))+T(p(.62,.62,.62)[0]+50,p(.62,.62,.62)[1]-30,'ding',54,YEL,'start',it=True)
    return o
A(45,'Math','The flat square gains a third direction. A stripe becomes a thread.','The tone opens into space','New animation; dots thinned for clarity',cube(1500))
A(46,'Math','The cube turns once, slowly, in silence. Then a single touch.','Silence. Ding.','New animation',cube(1200,1,.95))
A(47,'Math → paper','Unfold back into the tunnel. He turns the key like it might bite.','Click. Pause. BANG','New drawing',tunnel(0,wagon(1010,560,.62)+pickup(290,560,.62)+monster(640,690,1.1,m='frown',b='sad')+boom(500,170,130,'#FFC928',10)+T(500,190,'BANG',64,'#8f2f22',w=900)))
# ================================================================= First real test
def street(): return bands(['#8CC4E4','#B7DBEA','#DCEDF2'],0,560,6)+city(560,'#8ea3b3',11)+L(R(440,120,420,460,'#C9A47C',1.4),2)+''.join(L(R(470+j*76,146+i*86,50,54,'#5f7f93' if i!=3 else '#FFE08A',.8),1) for i in range(5) for j in range(5))+road(580)
A(48,'Paper','Tracking shot stops on a very ordinary building. The arrow drops in from above.','Morning traffic. A disappointed trombone','New drawing. The building is generic, not a portrait',street()+pickup(180,665,.7)+wagon(470,668,.7)+monster(790,672,.62)+arrow([(1010,250),(880,430)])+bub(1070,220,'2nd floor. That one.',size=38))
def accept(n):
    r=random.Random(8); o=math_bg(); hit=0; zt,zb=230,520; g='';h=''
    for i in range(n):
        while 1:
            t=r.uniform(-1.3,1.3)
            if r.random()<math.cos(t)**3: break
        x=r.uniform(430,850); xb=x+(zb-zt)*math.tan(t); q=430<xb<850; hit+=q; a=(x-(zt-20)*math.tan(t),20); b=(x+(700-zt)*math.tan(t),700); s=ln(*a,*b,YEL if q else '#767c88',2.2 if q else 1.3,op=.85 if q else .55); g+='' if q else s; h+=s if q else ''
    return o+g+h+ln(430,zt,850,zt,'#fff',10)+ln(430,zb,850,zb,'#fff',10)+T(1240,60,f'{hit} of {n}',50,YEL,'end')
A(49,'Math, random numbers','Lines pour in. Any that also cross the lower tile turn gold.','Harp strings, one per line','Side view, simplified: muon angles follow cos²θ',accept(4),accept(25),accept(90),accept(300))
def flip(s,sub,c='#FFF4DA'): return f'<rect width="1280" height="720" fill="#2a2d38"/>'+L(R(130,170,1020,330,'#14161d'),3)+''.join(L(R(170+i*78,230,70,130,'#24272f'),1)+T(205+i*78,330,ch,96,c,w=700)+ln(170+i*78,295,240+i*78,295,'#0c0d12',4) for i,ch in enumerate(s))+T(640,450,sub,36,'#d9d2c4')
A(50,'Paper, measured data','Letters flip through the alphabet before they land.','Split-flap clatter, one last clack','Measured: 120 a minute, ICRC 2019',flip('120 PER MIN ','Measured, 2019. Published at ICRC.')+person('R',1150,730,.9,m='grin'))
