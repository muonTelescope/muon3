"""Every shot of One Real Thing, staged in 3D. A(shot, [frames], move, sound, source)."""
from props import *
PAN={}
def A(n,frames,move='',sound='',src=''): PAN[n]=dict(frames=frames,move=move,sound=sound,src=src)
def sh(f,**k):
    def g():
        with mode(**k): f()
    return g
def lines(x,y,z,n=4,l=5,s=1,c=WHT): [tube([(x,y+i*.22,z+i*.35),(x+s*l*(1-.12*i),y+i*.22,z+i*.35)],[.05,.008],cel(c,flat=True),4,0) for i in range(n)]
# ===== 0: cover and cast
def cover():
    kitchen(streak=True); caption(.1,-1.2,4.05,4.4); host(2.55,-1.5,0,-20,'stand','grin',k=1.28,holdr=stamp('FAKE',1.25),**UP); mk('FAKE',-2.5,-1.3,3.0,1.15,-14); cam((.35,-7.6,1.75),(.35,0,2.3),32,-3)
def cast1(): kitchen(streak=False,catk=False); cat(-1.6,-1.2,0,2.0,18); host(.9,-1.2,0,-12,'stand','set',k=1.2,**GLS); cam((0,-6.6,1.7),(0,0,1.35),34)
def cast2(): stage(rocks=False); onesie(-2.6,.6,1.62,1.0,14,'smug'); static(1.0,1.0,1.45,.95,-8,'grin',3); quad((3.4,-.4,1.35),1.75,2.7,'hess'); muon(-.7,-1.2,.62,1.05,(0,0,8),tl=0,pose=1); cam((0,-7.6,1.9),(0,0,1.75),34)
A(0,[cover,cast1,cast2])
# ===== 1 to 7: the cat video
def s1a(): kitchen(streak=False); phoneframe(); caption(0,-3.05,3.05,1.95); cam((.12,-8.6,2.0),(0,0,1.88),46,-3)
def s1b(): kitchen(); phoneframe(); caption(0,-3.05,3.05,1.95); cam((-.12,-8.6,1.9),(0,0,1.92),46,4)
A(1,[s1a,s1b],'Handheld wobble, one bad zoom. Everything outside the phone is black.','A fridge hum. A cheap sound effect for the streak. Somebody off screen gasps, badly','Everything in the shot is drawn. The caption is the only claim')
def s2a():
    kitchen(); phoneframe(right=False); m=cel('#1a1626','#0b0812'); box((7.35,-2.9,1.9),(12,.02,14),cel('#0b0716',flat=True),0); [box((1.09+d,-3,a),(.12,.14,h),m,1.2,(0,r,0)) for a,h,r,d in ((3.15,1.0,0,0),(.45,.9,0,0),(2.45,.5,38,.35),(1.0,.5,-40,.3))]
    star3((.85,-3.12,1.3),.72,cel(WHT,flat=True),12,.55,.05,.2,5,1.2); q=random.Random(4); [box((.8+q.uniform(-1.3,.5),-3.5+q.uniform(-.4,.2),1.75+q.uniform(-1.3,1.3)),(q.uniform(.08,.26),.05,q.uniform(.08,.3)),m,.9,(q.uniform(0,90),q.uniform(0,180),0)) for _ in range(12)]
    caption(0,-3.05,3.05,1.95); host(1.95,-3.5,.62,-8,'jump','shout',k=1.0,la=((-.5,-.4,-.5),(-.5,-.6,.5)),ra=((.8,.2,.2),(.6,.2,.7)),ll=((-1,-.12,.1),(-1,-.1,.02)),rl=((.35,-.35,-.8),(.3,.4,-.8)),lean=(0,22,8),hd=(0,-14,-24),fl=(0,-70,-20)); cam((.55,-8.7,1.9),(.55,0,1.9),42,-4)
def s2b(): kitchen(); phoneframe(left=True,right=False,void=False,w=5.6,h=4.6,z=2.2); [box((2.9,-3,a),(.14,.14,h),cel('#1a1626'),1.2,(0,r,0)) for a,h,r in ((4.1,.7,0),(.35,.7,0),(3.6,.4,34))]; caption(-.35,-2.4,3.62,2.5); host(1.45,-2.6,0,-14,'stand','set',k=1.12,**GLS); cam((0,-8.6,1.9),(0,0,2.1),38,1)
A(2,[s2a,s2b],'Freeze frame. The camera stays still, and he breaks the frame instead. Then a slow push in.','Fridge hum cuts dead. Glass. Wheels landing on tile')
def s3(k):
    def f():
        kitchen(); caption(-.1,-.7,4.2,2.3) if k==0 else None
        R=lambda x,y,z,r,rot=(0,0,0):(ring((x,y,z),r,.035,cel(YEL,flat=True),22,rot,1.),ring((x+.03,y+.01,z-.02),r*1.07,.02,cel(YEL,flat=True),22,rot,.6))
        if k==0: R(1.95,2.3,3.3,1.15); host(2.9,-.9,0,-6,'spray','flat',k=1.12,holdr=can(YEL)); cam((.4,-7,2.1),(.5,1,2.45),34,2)
        if k==1: ring((.1,-.15,1.13),.95,.035,cel(YEL,flat=True),22,(90,0,0),1.); tag3('NO SHADOW',(1.35,-1.5,.95),.42,YEL); host(-2.55,-1.2,0,28,'crouch','side',k=1.1,ra=((.8,-.4,-.1),(.9,-.3,.1)),holdr=can(YEL)); cam((-.2,-5.2,2.7),(-.3,0,1.15),32,-3)
        if k==2: R(-.0,-.62,2.32,.62); host(1.5,-.55,0,-46,'stand','side',k=1.12,lean=(20,0,0),hd=(-6,0,-14)); cam((.35,-3.0,2.25),(.42,0,2.2),32,2)
    return f
A(3,[s3(0),s3(1),s3(2)],'One continuous glide around a frozen scene: window, table, cat. End nose to nose.','Spray can rattle and hiss, one ring for each mistake. The cat gets silence','How to spot a fake light: it should brighten the wall and throw a shadow')
def s4a(): kitchen(on=False,streak=False); host(3.35,1.05,0,200,'stand','flat',k=1.2,la=((-.2,-.6,.1),(-.1,-.9,.25))); cam((0,-6.6,2.1),(.7,1,1.9),30,1)
def s4b():
    empty()
    with mode(wire=CYA,wt=.02): kitchen(streak=False,catk=False)
    cat(0,-.1,1.1,1.25,look='side'); host(3.2,-.4,0,-24,'shrug','smirk',k=1.15); cam((0,-6.6,2.1),(.4,1,1.85),30,-2)
def s4c():
    empty()
    with mode(wire=CYA,wt=.02): kitchen(streak=False,catk=False)
    with mode(wire=ORG,wt=.012): cat(0,-.1,1.1,1.25)
    cam((-.1,-3.9,2.1),(0,0,1.85),32,-2)
A(4,[s4a,s4b,s4c],'Locked off, so that nothing moves except the world disappearing. Then push in on the cat.','Switch: click. Click. The room powers down like an old television. One small, disappointed meow','Real wireframes of the real models. The fake is honest about how it was made')
def curl(P,r=.022,n=12):   # smooth line through points: his own black outline, with a light edge so that it shows on black
    Q=[P[0]]+P+[P[-1]]; o=[]
    for i in range(1,len(Q)-2):
        for j in range(n): t=j/n; o.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(*Q[i-1:i+3])))
    tube([(a,b+.03,c) for a,b,c in o],r*2.1,cel(WHT,flat=True),5,0); tube(o,r,cel(BLK,flat=True),5,0)
def yarn(x,y,z,r=.42,seed=2): disc((x,y,.01),.95,cel('#8f86c4',flat=True),.8); q=random.Random(seed); [ring((x+q.uniform(-.1,.1),y+q.uniform(-.1,.1),z),r*q.uniform(.5,1),.02,cel(BLK,flat=True),16,(q.uniform(0,180),q.uniform(0,180),0),0) for _ in range(12)]
def s5a(): empty(); host(0,-.4,0,-8,'stand','o',k=1.35,ra=((.75,-.35,.05),(.75,-.35,.35))); curl([(.3,-.9,.95),(.6,-1,.7),(1.0,-1,.85),(1.15,-1,1.5),(.95,-1,2.2),(1.25,-1,2.85),(1.6,-1,2.5),(1.75,-1,1.7),(1.5,-1,1.1),(1.85,-1,.7),(2.3,-1,.9),(2.5,-1,.45),(2.1,-1,.12),(1.7,-1,.1)]); cam((0,-6,1.6),(.2,0,1.5),34,-2)
def s5b():
    empty()
    with mode(noink=True,gray='shade'): host(0,-.4,0,-8,'stand','wide',k=1.35,la=((-.55,-.2,-.6),(-.5,-.6,.3)),ra=((.55,-.2,-.6),(.5,-.6,.3)))
    yarn(1.6,-.9,.3); cam((0,-6,1.6),(.2,0,1.5),34)
def s5c():
    empty()
    with mode(noink=True,gray='flat'): host(0,-.4,0,-8,'stand','flat',k=1.35,opt=dict(eyes='none'),**{**TP,'la':((-.3,0,-1),(-.1,0,-1)),'ra':((.3,0,-1),(.1,0,-1))})
    yarn(1.6,-.9,.3); cat(-1.9,-.3,0,1.3,24); cam((0,-6,1.6),(0,0,1.5),34)
A(5,[s5a,s5b,s5c],'Static, waist to skates. The outline runs off him from the hem of the coat upward.','A sweater unraveling. Each layer that goes takes a layer of the room sound with it','Outline, color, shading: the three steps that draw him, removed in order')
def s6(): empty(); caption(-1.35,.8,2.75,4.7); host(2.7,-.8,0,-34,'stand','smirk',k=1.32,la=((-.75,-.2,.25),(-.8,-.25,.3)),holdl=can(RED),ra=((.45,-.1,-.8),(.2,-.5,-.5)),lean=(0,-5,14)); cam((.1,-6.6,1.7),(.1,0,1.95),33,-2)
A(6,[s6],'Slow orbit: the caption stays put, and he circles it like a man pricing a used car.','Everything snaps back with a pop. The can rattles, and rattles. No hiss','"You can\'t see it, you can\'t feel it": true, and he says it as an insult')
def s7():
    empty()
    with mode(wire='#2f7f9a',wt=.014):
        with at((0,3,0)): kitchen(streak=False,catk=False)
    graf('title',.7,2.85,3.3,.6,0); host(-2.45,-1.6,0,26,'crouch','sideL',k=1.0); cam((0,-7.4,1.7),(0,0,2.15),30,-2)
A(7,[s7],'Pull back as he sprays. The counter blinks on in the bottom corner. He leans down to look at it.','Three long hisses, one per word. Then one tick, like a taxi meter','Counter: about 100 a minute through an open hand, counted from the first second')
# ===== 8 to 13: the balloon
def s8a(): stage(); box((0,.2,.35),(1.5,1.2,.7),cel(WD),1.1); instr(0,.1,.7,1.35,.42,q=1); host(2.45,-.3,0,-30,'stand','side',k=1.12,hd=(4,0,-10),la=((-.6,-.4,-.4),(-.7,-.6,.3))); cam((0,-7.4,2.0),(0,1,2.35),30)
def s8b(): stage(); box((0,.2,.35),(2.4,1.4,.7),cel(WD),1.1); leadbox(0,.1,.72,1.18); instr(0,-.1,.85,1.12,.4,q=1); host(2.7,-.7,0,-36,'think','bored',k=1.1); [tag3('?',(x,-.6,z),h,YEL) for x,z,h in ((-1.55,2.5,.7),(-2.1,1.9,.5))]; cam((.2,-5.4,1.9),(.2,1,1.75),32,-2)
A(8,[s8a,s8b],'Curtain up, flat and frontal, like filmed theater. Push in on the lead box.','An out-of-tune pit piano. The needle ticks','Instruments of the time read a little even when shielded. That puzzle started the search')
def s9a(): stage(gap=2.3); balloon(.1,6.0,6.6,.93); host(-3.4,-.8,0,20,'point','open',k=1.05,ra=((.5,-.1,.8),(.35,-.1,.95)),hd=(-18,0,14)); cam((0,-9.6,1.5),(0,3,3.9),26,-2)
def s9b(): stage(back=False,rocks=False,curt=False); obj([(-9,5,-3),(9,5,-3),(9,5,9),(-9,5,9)],[(0,1,2,3)],cel(tex='bk1912',flat=True),0,False,[[(0,.2),(1,.2),(1,1),(0,1)]],fix=False); gondola(0,0,1.0,1.5,ins=(.45,.4,.42)); [tube([(s*1.5,a,2.4),(s*2.6,a,5.4)],.03,cel('#6a4a2a'),4,.5) for s in(-1,1) for a in(-.9,.9)]; cam((.1,-5.8,2.7),(0,0,2.75),32,3)
A(9,[s9a,s9b],'The painted sky cracks down the middle. Crane up with the balloon, then cut close to the basket.','Ropes creak. The piano finds the right key','Hess\'s flight of 7 August 1912. The paper man is an invented cutout, not a portrait')
def tread(sh_,num,n,sx=-2.35,sz=4.4,k=1):
    stage(back=False,rocks=False,curt=False); u=sh_; obj([(-3.6,3.2,.1),(5.4,3.2,.1),(5.4,3.2,7.2),(-3.6,3.2,7.2)],[(0,1,2,3)],cel(tex='sky_roll',flat=True),0,False,[[(0,u),(1,u),(1,u+.42),(0,u+.42)]],fix=False)
    for z in (.1,7.2): cyl((-4.1,3.1,z),(5.9,3.1,z),.36,cel(WD),12,1.1)
    for x in (-3.9,5.7): box((x,3.3,3.6),(.25,.3,7.6),cel(WD2),1.)
    tube([(-4.1,3.1,.55),(-4.6,3.0,.55),(-4.6,2.4,.9)],.07,cel(CON),6,.8); static(-5.4,1.6,1.25,.72,30,'small',4); gondola(1.2,.4,1.35,1.3,ins=(n,n+.05,n+.02),q=n<.6); [tube([(1.2+s*1.35,a+.4,2.55),(1.2+s*2.3,a+.4,7)],.03,cel('#6a4a2a'),4,.5) for s in(-1,1) for a in(-.9,.9)]
    box((sx,-1.0,sz),(2.7*k,.2,.95*k),cel(BLK),1.2); say(num,(sx,-1.12,sz),.58*k,YEL,'ink')
def s10a(): tread(.05,'1,400 m',.42); lines(-2.6,2.6,1.2,3,.01); cam((-.6,-7.4,2.3),(-.5,1,2.9),30,1)
def s10b(): tread(.5,'5,350 m',.93,-.3,4.0,.72); cam((.55,-4.6,2.9),(.55,1,2.85),32,-4)
A(10,[s10a,s10b],'The basket never moves. The sky does, faster and faster, on a hand-cranked roller.','A crank that needs oil. The needles\' ticking doubles, then doubles again','5,350 m, and 20 to 24 ions more than at the start, against about 16 and 12 on the ground')
def s11():
    stage(rocks=False); star3((.2,3.4,4.6),1.75,cel(ORG,flat=True),14,.68,.12,0,3); cyl((.2,3.2,4.6),(.2,3.05,4.6),1.12,cel(YEL),22,1.4); cyl((1.25,2.7,4.45),(1.25,2.55,4.45),1.16,cel('#8f93a8'),22,1.5); [cyl((1.25+a,2.54,4.45+b),(1.25+a,2.5,4.45+b),r,cel('#74788e'),10,.5) for a,b,r in ((-.4,.35,.22),(.35,-.3,.28),(.3,.5,.14))]
    cyl((1.25,2.75,3.4),(1.25,2.75,1.2),.05,cel(WD),6,.8); person(1.25,2.5,1.05,BLK,'#2a2230',up=2); box((-2.3,.2,.4),(1.6,1.1,.8),cel(WD),1.1); instr(-2.3,.1,.8,1.25,.42); host(3.5,-.7,0,-26,'shrug','bored',k=1.1); say('17 APRIL 1912',(-2.6,1.2,5.6),.62,WHT); cam((0,-7.6,2.0),(0,1,2.75),30,-1)
A(11,[s11],'Same flat stage. The Moon arrives in little steps, because somebody is walking it.','Footsteps. A cardboard wobble. The needle: tick, tick, exactly as before','Hess\'s eclipse flight of 17 April 1912: last reading at about half cover, no drop')
def s12(k):
    def f():
        stage(back=False,rocks=False,curt=False); obj([(-12,5,-3),(12,5,-3),(12,5,9),(-12,5,9)],[(0,1,2,3)],cel(tex='sky_roll',flat=True),0,False,[[(0,.3),(1,.3),(1,.75),(0,.75)]],fix=False)
        gondola(0,0,1.0,1.9,man=False,ins=(.92,.95,.93),knock=k); [tube([(s*2,a,2.8),(s*3,a,7)],.035,cel('#6a4a2a'),4,.5) for s in(-1,1) for a in(-1.2,1.2)]
        if k: tube([(-2.3,.5,5.6),(-1.35,-.1,3.75),(-.35,.35,4.5)],[.3,.27,.22],cel('#4a5568'),8,1.2,smooth=False); tube([(-.35,.35,4.5),(-.22,.39,4.6)],.19,cel(WHT),8,1.); ball((-.05,.42,4.72),.2,cel('#efc9a0'),8,5,1.); [tube([(-2.5+a,-2.0,2.7+b),(-2.75+a*1.5,-2.05,3.0+b)],.03,cel(WHT,flat=True),4,0) for a,b in((0,0),(.3,.15),(-.3,-.1))]
        else: quad((.65,.6,3.75),1.6,2.45,'hess')
        cam((-.6 if k else 0,-5.9,2.6),(-.75 if k else 0,0,2.6),[32,30][k],[0,-7][k])
    return f
A(12,[s12(0),s12(1)],'Push past the hat to three dials. Then slow motion, tipping with the instrument.','Everything drops out but one long glass wobble. Then, off screen, a very small crash','Hess, 1912: three instruments; one lost just before the top through "an unskilful manipulation". The paper does not say whose')
def s13a():
    walls('brick',[]); q=random.Random(2); obj([(-5.6,-2.6,.12),(5.6,-2.9,.12),(5.4,2.9,.5),(-5.5,3.1,.32)],[(0,1,2,3)],cel(tex='bk1912',flat=True),0,False,[[(0,0),(1,0),(1,1),(0,1)]],fix=False); [ball((q.uniform(-6.5,6.5),q.uniform(-3.4,-2.2),q.uniform(.1,.5)),q.uniform(.25,.6),cel('#e5dccb'),8,5,.9,(1.3,1,.7)) for _ in range(22)]; host(0,1.0,.35,0,'stand','flat',k=1.3); graf('f_pion',-5.4,4.4,2.6); cam((0,-6.8,2.7),(0,2,2.0),32)
def s13b(): walls('brick',[]); ruleone(-1.35,3.0,3.95,4.6,False); caption(4.9,2.2,4.6,3.5,(0,6,0)); host(3.1,.1,0,-14,'stand','side',k=1.22,la=((-.35,-.4,-.75),(-.2,-.8,.35)),holdl=can(RED),hd=(14,0,-8)); cam((.55,-7.2,1.9),(.55,2,2.7),30,-2)
A(13,[s13a,s13b],'The whole theater falls toward us, and he is standing where the window was. Then a slow slide along the wall.','BANG. Dust. A single piano string. Three hisses for the three lines','Hess shared the 1936 Nobel Prize. "Two that agree is a Nobel Prize" is a joke, not how it was awarded')
# ===== 14 to 19: it should be dead
def stars(n=90,seed=1,y=30): q=random.Random(seed); [ball((q.uniform(-34,34),y,q.uniform(-14,24)),q.uniform(.04,.13),cel(q.choice([WHT,WHT,YEL,CYA]),flat=True),5,3,0) for _ in range(n)]
def s14a(): world('space'); stars(); [star3((-3.4,8+i*.3,3.6),r,cel(c,flat=True),n,.62,.1,i,i+3,1.2) for i,(r,c,n) in enumerate(((1.6,WHT,11),(2.6,YEL,13),(3.6,ORG,15),(4.7,MAG,17)))]; ball((3.2,1,.6),.3,cel(CYA,'#0a78b8'),10,7,1.2); tube([(3.0,1.05,.68),(-2.4,5,3.0)],[.2,.01],cel(WHT,flat=True),6,.8); say('POP.',(-3.4,6.8,3.6),1.2,INK if 0 else BLK,'ink'); cam((0,-7,1.4),(0,5,2.0),32,-4)
def s14b():
    world('space'); stars(60,3); ball((0,14,-15.5),16,cel('#4f9fd8','#2a5a9a'),36,20,1.4); ball((0,13.8,-15.5),16.5,glass('#9fe0ff',.28),36,20,0); star3((-.2,1.6,2.9),1.6,cel(WHT,flat=True),12,.5,.08,.2,6); C_=[RED,YEL,LIME,ORG,MAG,PUR,'#1f9f8c',CYA,'#e8a2c8',YEL]; q=random.Random(6); k=0
    for r in range(4):
        for i in range(r+1): X,Z=(i-r/2)*.62,2.1-r*.56; dx,dz=X*(1.5+r*.3),-(r*.42); ball((X*1.25+dx*.4,.6,Z+dz*.7),.3,cel(C_[k]),10,7,1.1); k+=1
    ball((-.75,.4,3.6),.33,cel(WHT),10,7,1.2); tube([(-.95,.45,3.85),(-3.6,.8,7.4)],[.2,.02],cel(CYA,flat=True),6,.8); say('TOP OF THE AIR',(3.7,1.2,3.35),.5,WHT); cam((0,-7,1.6),(0,3,1.4),32,3)
def s14c(): world('day'); block(y=30,seed=14,x0=-70,x1=70,hmin=5,hmax=15,z=-2); block(y=46,seed=17,x0=-90,x1=90,hmin=12,hmax=30,z=-2); rain(20,5,(-12,13),(6,20),(3,17),1.25,3.2); cam((0,-12,5.5),(0,12,8.2),30,-3)
A(14,[s14a,s14b,s14c],'Out in space and politely bored, then a fall that never stops: galaxy, air, street.','A distant, apologetic "pop". A pool break. Then hundreds of tiny wheels','Supernovae are the leading explanation, not a settled one. Hence "probably" in the line')
def s15a():
    world('day'); ground('road',160,-26,11,60); block(y=40,z=-26,seed=15,x0=-80,x1=80,hmin=6,hmax=18); tube([(1.7,1.4,11),(1.7,1.4,.75)],.0,cel(YEL),4,0) if 0 else box((1.75,1.4,5.6),(.42,.05,9.7),cel(YEL),1.); [box((1.62+(.0 if i%5 else .04),1.36,.95+i*.24),(.16 if i%5 else .26,.02,.035),cel(BLK,flat=True),0) for i in range(38)]; box((1.75,1.35,.72),(.62,.1,.16),cel(CON),.9); tag3('660 m',(3.35,1.2,.95),.95,YEL)
    muon(-.35,1.2,.0,1.7,(0,-8,10),(.02,0,1),5,1); hourglass(.72,.75,.95,.62,.12); box((-3.3,1.2,-1.25),(2.4,1.3,.16),cel(ORG),1.1); [tube([(-3.3+s*1.1,1.2,-1.2),(-3.3+s*1.1,1.2,12)],.03,cel(CON),5,.5) for s in(-1,1)]; host(-3.3,1.1,-1.17,-20,'stand','grin',k=1.05,ra=((.7,-.3,.2),(.7,-.3,.35))); say('STILL TO GO: 14 km',(2.7,3,-3.2),.62,WHT); cam((0,-7.4,2.6),(0,3,.75),32,2)
def s15b(): world('day'); block(y=40,z=-20,seed=15,x0=-80,x1=80,hmin=10,hmax=24); host(.6,.4,0,0,'cheer','shout',k=1.35,ra=((.75,-.1,.65),(.35,-.2,1)),la=((-.75,-.1,.6),(-.4,-.2,1)),holdr=stamp('FAKE',1.35,(0,10,0))); star3((.6,2.4,2.4),3.4,cel(YEL,flat=True),16,.7,.05,.1,3,1.2); box((.6,.6,-.1),(3.2,1.8,.18),cel(ORG),1.1); cam((.4,-5.4,1.2),(.6,0,2.0),32,-6)
A(15,[s15a,s15b],'The camera falls with her. The tape does not. Then snap up to him in triumph.','Tape measure whirring, then a clunk as it runs out. A tiny fanfare','2.2 microseconds times the speed of light is 660 m. She starts about 15 km up')
def s16():
    world('dawn'); block(y=26,seed=16,x0=-60,x1=60,hmin=8,hmax=22,z=-6); [tube([(-26,14+i*1.1,-3.5+i*.9),(26,14+i*1.1,-3.3+i*.9)],.09,cel(c,flat=True),4,0) for i,c in enumerate((WHT,RED,YEL,WHT,ORG,CYA))]
    muon(-.6,.6,.35,2.1,(0,6,-4),(-.05,0,1),6,1); hourglass(-2.35,.2,2.0,1.0,.9); host(3.0,.6,-.4,-34,'cheer','o',k=1.2,la=((-.7,-.3,.5),(-.75,-.3,.6)),holdl=stamp('FAKE',1.5,(0,34,0)),ra=((.4,-.1,-.8),(.3,-.5,-.3))); say('HER CLOCK: 40× SLOWER',(3.3,2.2,4.35),.5,LIME); cam((.2,-7.2,1.8),(.2,2,2.0),32,2)
A(16,[s16],'Everything about her in extreme slow motion. The city behind streaks past at full speed.','Traffic at normal speed. Her wheels, forty times lower. The stamp hangs in midair, creaking','38 times slower at 4 GeV, ignoring the energy lost on the way down')
def bighand(x,y,z,k): 
    with at((x,y,z)): H.hand2((0,0,0),(1,0,.02),cel('#DDA680','#8a5a6a'),1,k,.02,(0,-1,-.55)); tube([(-.32*k,0,-.01*k),(-.05*k,0,0)],[.16*k,.15*k],cel('#d23c76'),7,1.2,smooth=False); tube([(-1.4*k,0,-.05*k),(-.24*k,0,0)],[.17*k,.14*k],cel(tex='h_coatb',dark='#6f6c96'),7,1.2,smooth=False,uv=1.)
def s17a(): world('day'); block(y=34,seed=17,x0=-60,x1=60,hmin=6,hmax=18,z=-5); bighand(-1.6,.5,1.2,5.4); [muon(x,.45+d,z,.62,(0,t,8),(.12,0,1),4.6,p) for x,z,d,t,p in ((-1.1,2.7,0,12,0),(.15,-1.3,.1,-8,1))]; tube([(.5,.6,1.7),(.16,.6,1.1)],.05,cel(ORG,flat=True),5,0); cam((0,-7,2.6),(-.2,1,1.3),32,-2)
def s17b(): world('day'); block(y=34,seed=17,x0=-60,x1=60,hmin=6,hmax=18,z=-5); ground('pave',60,0,5.,0); host(.75,0,0,-12,'crouch','sideL',k=1.5,la=((-1,-.25,.32),(-1,-.2,.1)),ra=((.5,-.4,-.7),(.1,-.7,.1)),lean=(26,-10,0),hd=(-4,-18,-26)); [muon(x,-.45,z,.55,(0,t,0),(.1,0,1),3.4,p) for x,z,t,p in ((-1.05,2.75,8,0),(-1.0,.25,-12,1))]; cam((-.1,-5.6,1.6),(-.1,0,1.6),33,3)
A(17,[s17a,s17b],'Over his shoulder, then under the hand with him.','Zip. Zip... zip. Never quite in rhythm','About one a minute per square centimeter: more than one a second through a hand')
def s18a():
    world('day'); ground('pave',60,0,5.,0); block(y=24,seed=18,x0=-60,x1=60,hmin=8,hmax=18)
    with mode(chead=True): host(-.6,0,0,0,'stand','flat',k=1.4,opt=dict(eyes='none'),**TP)
    lines(1.9,.2,.5,6,4.6,1); muon(1.0,-.5,3.3,.5,(0,-50,0),(-.4,0,1),0); star3((.0,.7,2.75),.85,cel(YEL,flat=True),10,.5,.05,.2,2); cam((0,-6,1.7),(0,0,1.75),34)
def s18b():
    world('day'); ground('pave',60,0,5.,0); block(y=24,seed=18,x0=-60,x1=60,hmin=8,hmax=18)
    with at((.4,0,4.35),(0,180,0)): host(0,0,0,0,'shrug','flat',k=1.3,sh=False)
    cam((0,-6,1.9),(0,0,2.0),34)
A(18,[s18a,s18b],'The camera acts as if nothing had happened.','The sound sticks on one syllable, like a scratched disc. Then a soft "bop"','What a missing picture looks like in a 3D program. The film crashes, on purpose')
def s19(k):
    def f():
        walls('brick_b',[]); quad((-1.5,3.9,4.75),7.0,2.0,'bits1'); box((-.9,1.6,.55),(1.9,1.3,1.1),cel(WD),1.1); box((-.9,1.6,1.75),(1.5,1.1,1.3),cel('#c9ced8'),1.2); box((-.9,1.6,2.42),(1.6,1.2,.1),cel('#8a90a4'),1.); box((-.9,1.5,2.48),(.8,.1,.03),cel(BLK),0); say('VOTES',(-.9,1.03,2.18),.28,BLK,'ink'); box((-.8,1.5,2.75),(.55,.03,.55),cel(WHT),.9,(0,12,0)); tag3('+4,096',(-3.5,.9,2.1),1.0,YEL)
        with at((3.35,.2,4.35),(0,180,0)): host(0,0,0,0,'stand',['side','flat'][k],k=1.25,sh=False,ra=((.7,-.3,-.1),(.7,-.6,.2)),holdr=stamp(['REAL','UNPROVEN'][k],.95,(0,180,0)))
        k and mk('UNPROVEN',-.85,.9,1.55,.62,-9); cam((0,-7,2.2),(0,2,2.75),31,[0,-2][k])
    return f
A(19,[s19(0),s19(1)],'He stays upside down for the whole scene. Nobody mentions it.','A ballot drops. Then thousands, all at once. THUNK','Schaerbeek, 18 May 2003: 4,096 is exactly one bit. The inquiry blamed a flipped bit; the cosmic ray is presumed')
# ===== 20 to 25: catch one
def turn(a,f):
    with at((0,0,0),(0,a,0)): f()
def s20(): roofs('dawn',20,[('f_decay',-8,4.8,4.2,14,'brick_o',9)]); host(-.7,0,0,-8,'carve' if 0 else 'skate','shout',k=1.3,ra=((.75,-.3,.35),(.6,-.4,.75)),holdr=lambda:turn(76,lambda:netw(.62))); muon(2.42,-.3,1.4,.8,(0,14,0),(.12,0,1),5,1); tube([(2.35,-.3,1.3),(2.05,-.3,.0)],.045,cel(ORG,flat=True),5,0); star3((2.05,-.3,.03),.45,cel(YEL,flat=True),9,.5,.04,.2,4,.8,(90,0,0)); cam((.3,-6.2,1.5),(.3,1,2.0),32,-5)
A(20,[s20],'Whip pan with the swing. The muon does not slow down.','Swish. A small, clean hole in everything')
def s21a():
    walls('brick_t',[])
    with at((.2,-.3,1.75),(66,0,-6),1.15):
        tile1(0,0,0); q=random.Random(5); [obj([(-1.7+i*.36,-1.25,.2),(-1.34+i*.36,-1.25,.2),(-1.34+i*.36+q.uniform(-.1,.1),-.72+q.uniform(-.1,.42),.3),(-1.7+i*.36,-.8+q.uniform(-.1,.4),.27)],[(0,1,2,3)],cel(['#e8ecf2','#aeb8c8'][i%2]),.9,False) for i in range(10)]; box((0,-1.35,.05),(3.75,.55,.34),cel(BLK),1.1)
    host(-3.2,.4,0,24,'stand','grin',k=1.2,ra=((.75,-.4,-.05),(.85,-.35,-.05))); tag3('MUON-FLAVORED',(.9,-1.7,.35),.4,YEL); cam((0,-6.2,2.0),(0,0,1.95),33,-2)
def s21b():
    world('dark')
    with at((0,.8,1.5),(52,0,-6)): 
        tile1(0,0,0,1.5,1,fib='#d9ff8a',flash='#4d8dff'); q=random.Random(8); [ball((q.uniform(-2.2,2.4),q.uniform(-1.3,1.3),.3+q.uniform(0,.5)),.055,cel(q.choice(['#bfe0ff',WHT,'#8fc4ff']),flat=True),6,4,0) for _ in range(90)]
    muon(-.4,-.3,.1,.8,(0,16,0),(.14,.1,1),5.5); say('13,000 SPECKS OF LIGHT',(-1.35,-.6,3.05),.3,'#bfe0ff'); tag3('ABOUT 36 ARRIVE',(1.95,-1.0,.5),.38,LIME); cam((0,-6,2.4),(0,0,1.55),32,3)
A(21,[s21a,s21b],'Close on the wrapper. Then the light goes out so that the flash can be seen.','Foil. A pause. A glassy "ting" that runs round the fiber and ends in a click','Geant4 light model of the sPHENIX tiles: about 13,000 photons made, 32 to 38 detected. Fiber drawn as a simple loop')
def spot(x,y,r,z=9): obj([(x+.25*math.cos(i*.524),y+.25*math.sin(i*.524),z) for i in range(12)]+[(x+r*math.cos(i*.524),y+r*.5*math.sin(i*.524),.02) for i in range(12)],[(i,(i+1)%12,12+(i+1)%12,12+i) for i in range(12)],glass('#fff3b0',.13),0,False,fix=False); disc((x,y,.03),r,cel('#ffeeb0',flat=True),r*.5)
def s22a(): stage(back=False,rocks=False); spot(0,1.0,1.7); sensor(0,1.0,1.15,.95); [tube([(s*(1.0+i*.05),.7,1.7+i*.35),(s*(1.7+i*.1),.7,1.85+i*.5)],.04,cel(RED,flat=True),4,0) for s in(-1,1) for i in range(3)]; say('AAAAH!',(0,.4,3.2),.95,RED,'tag'); say('3 mm wide',(2.7,.2,.55),.4,WHT); cam((0,-8,2.3),(0,2,2.5),29,-2)
def s22b(): stage(back=False,rocks=False); spot(-1.9,.8,1.3); spot(2.2,.8,2.0); sensor(-2.2,.8,1.0,.8,'ok',(.06,0),a=((-.9,-.2,-.3),(.6,-.4,.7))); onesie(2.2,.8,1.95,1.12,-12); cam((.2,-7.2,2.1),(.2,1,2.15),31,2)
A(22,[s22a,s22b],'Huge stage, tiny performer. Then a slow pan to the curtain as something large tries to be elegant.','A shriek at nothing. Cough from the audience. Ta-da','About a million false flashes a second is typical for this type of sensor. Your tiles have not been measured. Nearly all are tiny')
def s23a(): walls('brick',[('e_accid',2.3,5.75,1.1)]); tile1(-1.1,1.6,2.1,1.12,1,(24,0,0)); onesie(-1.4,1.2,4.35,.52,8,'grin'); host(2.7,-.2,0,-32,'stand','shout',k=1.25,la=((-.8,-.3,.3),(-.85,-.4,-.1)),holdl=stamp('REAL',1.35,(0,-14,0))); mk('REAL',-.7,-.5,1.35,.95,-10); cam((.4,-6.8,2.2),(.4,1,2.35),31,-4)
def s23b(): walls('brick',[('e_accid',2.3,5.75,1.1)]); tile1(1.6,2.2,1.4,1.05,0,(24,0,0)); onesie(-1.7,.6,1.7,1.1,16,'grin',roll=14); star3((-1.5,-.9,1.35),.3,cel(WHT,flat=True),4,.25,.04,0,1); host(2.9,-.5,0,-26,'stand','bored',k=1.25,la=((-.55,-.6,-.1),(-.35,-.8,.2))); mk('REAL',1.45,-1.2,1.78,.55,24,20); cam((.4,-6.8,1.9),(.4,1,1.95),31,2)
A(23,[s23a,s23b],'Fast: flash, stamp, bow. Then very slow: the zipper, the glint, the peeling.','Ding! THUNK. Applause. The applause runs out. A long strip of tape being peeled','One tile cannot tell a muon from noise')
def s24a(): world('night'); ground(); block(y=24,seed=24,x0=-60,x1=60,hmin=9,hmax=22); stack(.2,3,5.1,1.12,(1,1,1),0,1.65); tube([(1.15,2.0,10),(.1,2.0,-.0)],.1,cel(YEL,flat=True),6,1.); muon(.35,1.8,1.2,1.0,(0,14,0),(.17,0,1),0); [say(f'FLASH {i+1}',(-4.5,2.6,5.1-i*1.85),.75,YEL) for i in range(3)]; cam((-.6,-7.6,4.2),(-.4,3,3.15),31,-3)
def s24b():
    world('night'); ground(); block(y=24,seed=24,x0=-60,x1=60,hmin=9,hmax=22); stack(.2,3,5.1,1.12,(1,0,0),0,1.65)
    onesie(.1,.9,3.05,.82,0,'sad',arms=False); m=cel('#FFE43A','#c98a00'); tube([(-.6,.8,3.5),(-1.5,.9,4.3),(-1.2,1.6,5.2)],[.13,.14,.12],m,6,1.2); tube([(.6,.8,2.8),(1.7,.6,2.0),(1.5,1.2,1.55)],[.13,.14,.12],m,6,1.2); host(4.4,.2,0,-24,'think','smirk',k=1.25); say('TOO LATE',(-4.2,2.4,2.0),.9,RED,'tag'); cam((-.2,-7.6,3.6),(.1,3,3.0),31,3)
A(24,[s24a,s24b],'Straight down with the muon, three beats. Then the same drop again, with Static puffing after it.','DING-DING-DING. Then: ding... running feet... a rip','Any neighboring pair within 120 ns counts, in hw/firmware/coinc.pio')
def s25(): walls('brick',[]); ruleone(-1.6,3.9,4.7,2.3,True); gondola(-3.0,1.2,.25,1.35,man=False,ins=(.9,.92,.91)); stack(2.9,1.4,3.15,.82,(1,1,1),0,1.05); host(0,-.5,0,0,'stand','set',k=1.1,la=((-.8,-.4,-.1),(-.85,-.3,0)),ra=((.8,-.4,-.1),(.85,-.3,0))); [tag3(t,(x,.0,.3),.5,YEL) for t,x in (('1912',-3.0),('2026',3.0))]; cam((0,-7.6,2.3),(0,1.5,2.75),29)
A(25,[s25],'The basket slides left as the tiles slide right, until three things line up with three things.','The pit piano comes back, in tune, and joined by a drum','Three witnesses: the idea of the whole film in one picture')
# ===== 26 to 29: build one
def tring(inside,n=64,r0=13,r1=21,m=4,z=0,y0=0,l=6,c=None):
    v=[];f=[];w=[];g=[]
    for i in range(n):
        a=2*math.pi*i/n
        for j in range(m):
            t=a+.5; er=V((math.cos(a),0,math.sin(a))); dr=V((math.cos(t),0,math.sin(t))); nn=V((-dr.z,0,dr.x)); c0=V((0,y0+j*l,z)); V_,F_=(v,f) if (i+j)%2 else (w,g); b=len(V_); V_+=[tuple(c0+er*r0+nn*s+V((0,d,0))) for s in(-.16,.16) for d in(0,l*.93)]+[tuple(c0+er*r0+dr*(r1-r0)+nn*s+V((0,d,0))) for s in(-.16,.16) for d in(0,l*.93)]; F_+=[(b+p[0],b+p[1],b+p[2],b+p[3]) for p in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5))]
    obj(v,f,cel('#4a3f86','#2c2458'),1.1,False); obj(w,g,cel('#5a4f9a','#352c68'),1.1,False)
def cart(x,y,z,k=1.,yaw=0,n=5):
    with at((x,y,z),(0,0,yaw),k):
        with mode(wire='#cfd2dc',wt=.035): box((0,0,.95),(1.5,.9,.7),cel(CON),0,taper=1.12)
        [tube([(-.7,s*.4,.6),(.7,s*.4,.55)],.035,cel(CON),5,.6) for s in(-1,1)]; tube([(-.8,-.45,1.35),(-1.15,-.45,1.5),(-1.15,.45,1.5),(-.8,.45,1.35)],.045,cel(RED),6,.8); [cyl((a,s*.38-.04,.12),(a,s*.38+.04,.12),.12,cel(BLK),9,.7) for a in(-.6,.6) for s in(-1,1)]; [box((0,-.36+i*.18,1.05+.05*i),(1.3,.09,1.0),cel('#4a3f86'),.9,(0,4*i-8,0)) for i in range(n)]
def s26a(): world('dawn'); ground('road',160,0,11,60); block(y=52,seed=26,x0=-90,x1=90,hmin=5,hmax=15); tring(0,72,12,19,3,17.5,26,5); quad((0,24.5,17.5),21,4.4,'closing'); [tube([(s*10.5,24.6,17.5),(s*12.5,25,18.5)],.12,cel(CON),5,.6) for s in(-1,1)]; host(-3.0,.0,0,158,'stand','flat',k=1.15); cam((0,-7.6,2.0),(0,20,9.4),29,-2)
def s26b(): world('dark'); tring(1,64,9,15,7,9,-6,5); obj([(-2.6,-9,-.0),(2.6,-9,-.0),(2.6,32,0),(-2.6,32,0)],[(0,1,2,3)],cel('#6f6a78',flat=True),0,False,fix=False); obj([(-9,31,0),(9,31,0),(9,31,18),(-9,31,18)],[(0,1,2,3)],cel('#ffe9a8',flat=True),0,False,fix=False); cart(1.0,-.6,0,1.05,28); host(-1.0,-.2,0,-28,'skate','grin',k=1.15); cam((0,-6.4,1.7),(0,6,3.4),24,6)
A(26,[s26a,s26b],'Tiny figure, colossal ring. Then inside it, rolling, as shelves of tiles go by overhead.','A stadium echo. One squeaky cart wheel','sPHENIX inner calorimeter: 6,144 tiles; last collisions 6 February 2026 (Brookhaven). The ring here has fewer, bigger tiles')
def s27a(): world('day'); block(y=30,seed=27,x0=-60,x1=60,hmin=6,hmax=18,z=-5); bighand(-1.7,.6,.7,5.2); board4(.55,.35,1.72,.043,(24,0,-8)); say('79 × 46 mm',(2.0,-.3,.5),.4,WHT); cam((.2,-5.6,3.2),(.1,1,1.35),32,-2)
def s27b():
    world('dark'); obj([(-14,-8,0),(14,-8,0),(14,9,0),(-14,9,0)],[(0,1,2,3)],cel('#14683c',flat=True),0,False,fix=False); obj([(-14,5,0),(14,5,0),(14,5,10),(-14,5,10)],[(0,1,2,3)],cel('#0f4a2c',flat=True),0,False,fix=False)
    for i,c in enumerate((CYA,MAG,LIME)): x=-3.6+i*3.6; box((x,4.7,2.0),(2.2,.4,4.0),cel(CON),1.2); box((x,4.45,1.85),(1.7,.2,3.5),cel(c),1.1); ball((x+.6,4.3,1.8),.1,cel(YEL),7,5,.7); say(str(i+1),(x,4.3,2.7),.95,WHT); cyl((x,4.3,4.45),(x,4.1,4.45),.24,cel(YEL if i<2 else '#4a4458',flat=i<2),10,1.); tube([(x,4.4,.03),(x*.45,.8,.03)],.07,cel('#d8b23a',flat=True),4,0)
    chipguy(0,1.0,1.75,1.05,'BOUNCER',mood='meh',a=((.75,-.9,.1),(-.75,-.9,.15)),h=.24); [box((s*.26,.62,2.0),(.42,.1,.24),cel(BLK),.8) for s in(-1,1)]; box((0,.62,2.05),(.2,.06,.05),cel(BLK),.5); cam((0,-6.4,2.2),(0,2,2.35),30,2)
A(27,[s27a,s27b],'He draws a box in the air and says "enhance". The picture obeys, twice.','A computer noise that no computer has ever made. Muffled club music behind three doors','The real board layout, part by part. RP2040: $0.76 to $0.85. The bouncer is one of its programmable I/O blocks')
def s28():
    world('dark'); box((0,.4,-.1),(6.4,3.8,.12),cel(WD2),1.1); [box((s*3.2,.4,.45),(.16,3.8,1.1),cel(WD),1.1) for s in(-1,1)]; box((0,2.3,.45),(6.5,.16,1.1),cel(WD),1.1); box((0,-1.55,.4),(6.9,.2,1.25),cel(WD),1.2); cyl((0,-1.65,.45),(0,-1.95,.45),.2,cel('#ffc21a'),10,.9); phone3(.1,.35,.38,1.12,(-64,0,8)); star3((.1,.7,.0),1.75,cel('#5a4aa0',flat=True),16,.8,.02,.1,3,0,(90,0,0))
    for i,(x,y,r) in enumerate(((-2.4,1.3,30),(-1.95,.5,70),(-2.5,-.3,10),(2.5,-.6,55))):
        with at((x,y,.12),(0,0,r)): cyl((-.36,0,0),(.24,0,0),.12,cel(['#d8a02a','#c8324a','#3f8f7a','#d8a02a'][i]),9,.8); cyl((.24,0,0),(.38,0,0),.12,cel(CON),9,.6); cyl((.38,0,0),(.43,0,0),.05,cel(CON),6,.4)
    ring((2.35,1.35,.06),.24,.055,cel('#ffc21a'),12,(90,0,0),.9); tube([(2.35,1.1,.06),(2.35,.3,.06)],.05,cel('#ffc21a'),5,.8); [box((2.47,.35+i*.16,.06),(.16,.08,.07),cel('#ffc21a'),.6) for i in range(2)]; [ring((-1.2,1.5,.05),.3,.02,cel(MAG),14,(90,0,0),.5),ring((1.5,-.75,.05),.24,.02,cel(LIME),14,(90,0,0),.5)]; cam((0,-4.6,4.6),(0,.3,.1),33,-3)
A(28,[s28],'From inside the dark: the drawer slides open and light falls in.','Drawer rumble. Batteries rolling. An eager startup chime','An Android phone powers nothing here: it is the screen, the clock and the connection')
def s29():
    walls('brick_y',[]); board4(0,.6,3.0,.052,(74,0,0))
    for t,s,x,z,r,c in (('$12','EACH, FOR 100',-2.95,2.2,8,LIME),('$33','EACH, FOR 5',2.95,2.2,-8,YEL)): 
        with at((x,-.2,z),(0,r,0)): loft([[(a,-.06+d,b) for a,b in ((-1.5,-.85),(1.5,-.85),(1.5,.5),(.7,1.05),(-.7,1.05),(-1.5,.5))] for d in(0,.1)],cel(c),1.4,False); ring((0,-.02,.78),.11,.035,cel(CON),10,(0,0,0),.7); say(t,(0,-.1,.12),.95,BLK,'ink'); say(s,(0,-.1,-.58),.3,BLK,'ink'); tube([(0,0,.8),(.1*r/8,.2,5)],.025,cel(BLK),4,0)
    quad((0,-.4,.75),3.1,.31,'fine'); cam((0,-7.2,2.4),(0,1,2.6),30,1)
A(29,[s29],'Tags swing in on strings and settle. The camera leans in for the small print.','Two price-gun clicks. An honest little cough at the small print','JLCPCB, 22 December 2026: $12.22 and $33.06 a board. The 100 price is for black boards, just before the last small part changes')
# ===== 30 to 34: debunk yourself
def s30a(): walls('brick_r',[]); host(0,.2,0,0,'stand','side',k=1.9,ra=((.35,-.55,-.45),(-.35,-.55,.62)),holdr=can(YEL,(70,0,0)),la=((-.4,-.1,-.9),(-.2,-.3,-.9)),hd=(6,0,10)); cam((.1,-4.2,2.9),(.1,0,2.95),32,-3)
def s30b():
    world('dark'); obj([(-7.4,2,0),(7.4,2,0),(7.4,2,4.05),(-7.4,2,4.05)],[(0,1,2,3)],cel(tex='lineup',flat=True),0,False,[[(0,0),(2,0),(2,1),(0,1)]],fix=False); box((0,2.1,7),(15,.1,5.9),cel('#b9b49c',flat=True),0); obj([(-14,-9,0),(14,-9,0),(14,2,0),(-14,2,0)],[(0,1,2,3)],cel('#6a6478',flat=True),0,False,fix=False)
    board4(-3.5,.9,1.65,.029,(80,0,0)); limbs(-3.5,.95,1.6,1.05,((-.2,-.5,-.8),(.2,-.5,-.8)),w=1.15,h=.62); eyes(-3.5,.72,1.85,.75,(.03,0),'none'); phone3(-1.15,.9,1.35,.95,legs=True,a=((-.1,-.5,-.8),(.1,-.5,-.8))); cat(1.1,.7,0,1.55); host(3.3,.7,0,0,'stand','flat',k=1.3,ra=((.3,-.2,-.9),(-.4,-.7,-.1)),la=((-.3,-.2,-.9),(.4,-.7,-.1)))
    [(box((x,-.25 if x<3 else .0,z),(1.1,.05,.42),cel(WHT),1.),say(t,(x,-.3 if x<3 else -.04,z),.24,BLK,'ink')) for x,z,t in ((-3.5,.62,'BOARD'),(-1.15,.5,'PHONE'),(1.1,.28,'CAT'),(3.3,1.32,'ME'))]; cam((0,-7.6,1.9),(0,1,1.85),31)
A(30,[s30a,s30b],'Straight down the nozzle. Then flat and frontal, a slow pan along the line.','A nervous rattle. Camera flash. Camera flash. The cat does not blink','Four suspects. Reported heights are for comedy only')
def s31(): walls('brick',[]); big('s_twice1',2.6,4.1,5.6,3.6,0,ORG); tile1(-2.6,1.2,1.1,1.1,1,(14,0,0)); muon(-2.5,.4,1.9,2.4,(0,8,6),(.06,0,1),6); host(4.15,-.7,0,-38,'stand','side',k=1.12,hd=(-14,0,-26)); [tag3(t,(x,-.5,z),h,c) for t,x,z,h,c in (('1',-4.15,3.9,.8,LIME),('2',-4.05,2.7,1.05,RED))]; cam((.2,-7.8,2.3),(.2,2,2.9),30,-3)
A(31,[s31],'One hit, two rings. The camera and Sawaiz both turn to look at the second one.','Ding. ...Ding?','ngspice simulation: before the fix, a big pulse crossed the line twice. The curve is a sketch of it')
def s32(): walls('brick_t',[('f_ion',-7.2,3.6,3.6)]); big('s_dash0',.7,3.0,6.6,2.6,0,LIME); static(.9,2.5,5.55,.62,0,'smug',4,arms=False); m=cel(tex='snow',near=True,window=3.2); tube([(-.0,2.3,5.6),(-1.2,2.0,5.9),(-2.0,2.1,5.3)],[.09,.1,.08],m,6,1.); tube([(1.5,2.4,5.6),(3.3,1.8,5.6),(4.45,1.4,4.4),(4.35,1.1,3.4)],[.09,.1,.09,.08],m,6,1.); box((4.6,1.3,2.9),(.8,.5,.9),cel(CON),1.1); cyl((4.6,1.0,2.95),(4.6,.85,2.95),.25,cel(RED),12,1.); ball((4.4,.85,3.1),.13,cel(BLK),6,4,.7); host(-3.7,-.3,0,24,'shrug','bored',k=1.2); cam((.2,-7.6,2.2),(.2,2,3.1),30,2)
A(32,[s32],'A slow, admiring push in on a wall of green lights. Then down to the zero.','Elevator music. The hum of a machine that is very pleased with itself','A worn sensor held the switch on, so no new hits were seen. Reproduced in ngspice, then fixed')
def s33(k):
    def f():
        walls('brick_d',[]); cyl((0,.6,0),(0,.6,.9),1.0,cel('#5a5470'),16,1.1); cyl((0,.6,.9),(0,.6,1.05),2.5,cel(CON),28,1.2); board4(0,.6,1.35 if not k else 2.0,.058 if not k else .062,(0,0,24) if not k else (56,0,-6),red=bool(k)); host([3.3,3.7][k],-.2,0,[-30,-34][k],'think' if not k else 'stand',['bored','wide'][k],k=1.2,**({} if not k else dict(la=((-.85,-.3,.2),(-.9,-.3,.25))))); k and tag3('BACKWARDS × 6',(-1.55,-1.2,4.0),.46,YEL); cam((.3,-6.4,[2.9,2.8][k]),(.3,1,[1.6,2.1][k]),32,[0,-3][k])
    return f
A(33,[s33(0),s33(1)],'The turntable goes round once, twice. He stops it with one finger. It rolls backward.','A record slowing, and scratching back. Six buzzers','Real parts at their real places: D2, D3 and the four lights. Found by looking at the factory\'s preview, 2026')
def s34(): walls('brick',[]); q=random.Random(9); P=[(-6.2+(i%6)*2.45+(.6 if (i//6)%2 else 0),6.1-(i//6)*1.75) for i in range(17)]; [mk('FIXED',x+q.uniform(-.2,.2),3.9-i*.002,z+q.uniform(-.15,.15),1.25,q.uniform(-20,20)) for i,(x,z) in enumerate(P)]; cyl((-1.5,.4,0),(-1.5,.4,1.0),.09,cel(CON),8,.9); cyl((-1.5,.4,1.0),(-1.5,.4,1.12),.55,cel(RED),14,1.); cat(-1.5,.35,1.12,1.45,-34,'side'); host(1.3,.1,0,34,'stand','sideL',k=1.25); cam((0,-7,2.1),(0,2,2.9),30)
A(34,[s34],'Two heads turn, slowly, to each other. Nobody turns to the wall.','Seventeen stamps in under two seconds. Then one more, late','Seventeen problems in the project\'s published table, found before anything was built')
# ===== 35 to 38: why bother
def dets(x=0,y=-1,z=0):   # three different kinds of detector
    box((x-3.2,y,z+.3),(1.5,.9,.6),cel(CYA),1.1); [box((x-3.2,y-.47,z+.12+i*.12),(1.4,.02,.04),cel(BLK),0) for i in range(4)]; [box((x,y,z+.1+i*.22),(1.7,.9,.12),cel(YEL),1.) for i in range(3)]; box((x+3.2,y,z+.35),(1.5,.9,.7),cel(MAG),1.1); [cyl((x+2.7+i*.33,y-.4,z+.72),(x+2.7+i*.33,y+.4,z+.72),.1,cel(CON),8,.8) for i in range(4)]
def s35(v):
    def f():
        world('dawn'); obj([(-90,-20,0),(90,-20,0),(90,140,0),(-90,140,0)],[(0,1,2,3)],cel('#c9a25a',flat=True),0,False,fix=False); pyramid(0,4,0,8.6,v); q=random.Random(3)
        [tube([(x,3,13),(x-.6,3,.6 if abs(x-1.0)<1.3 and v else q.uniform(2,6.5)*max(.2,1-abs(x)/7))],[.05,.03],cel(YEL,flat=True),4,0) for x in [q.uniform(-7.4,7.4) for _ in range(34)]+([.2,.7,1.2,1.7,2.1] if v else [])]; dets()
        if v: say('AT LEAST 30 m LONG',(6.4,2.6,6.3),.8,YEL); host(-6.0,-1.4,0,24,'point','o',k=1.25)
        cam((0,-12,2.4),(0,4,4.2),29,[0,-2][v])
    return f
A(35,[s35(0),s35(1)],'The slice comes off like cake. Then hold still while the picture builds, one dot at a time.','A cello. Sand. A small, astonished silence','ScanPyramids, Nature 2017: at least 30 m, seen by three detection methods. The cutaway is a sketch')
def s36(k):
    def f():
        world('space'); stars(70,5); sun3(-7.0,6,3.4,2.3,True); X=[-3.6,.6][k]
        for i,c in enumerate((MAG,CYA,LIME,ORG)): R=3.0+i*.75+k*3.6; tube([(-7+(R+.28*math.sin(a*14+i))*math.cos(a),4.6,3.4+(R+.28*math.sin(a*14+i))*math.sin(a)) for a in [-.95+.05*j for j in range(39)]],.09,cel(c,flat=True),5,1.)
        lens_globe(5.2,4,1.6,2.5,-60,16); q=random.Random(4)
        for i in range(26):
            a=q.uniform(-10,75); x=5.2+3.4*math.sin(math.radians(a-20)); z=1.6+3.4*math.cos(math.radians(a-20)); 
            if k and i%3==0: tube([(x+.8,3,z+3.0),(x+.3,3,z+1.7),(x-.3,3,z+1.2),(x-1.1,3,z+1.25),(x-2.1,3,z+1.8)],[.015,.04,.05,.05,.02],cel(YEL,flat=True),4,0)
            else: tube([(x+1.0,3,z+3.2),(x,3,z)],[.015,.06],cel(YEL,flat=True),4,0)
        cam((0,-9,2.2),(0,4,2.9),30,[0,-3][k])
    return f
A(36,[s36(0),s36(1)],'The Sun fills one side of the screen, sulking. The scribble rolls out of it and across to us.','Timpani, an offended trumpet. The rain of wheels drops by almost nothing','Forbush decreases: storms cut the count by a few percent. The Sun\'s face is not to scale')
def s37a(): roofs('day',37,[('f_g2',-9,5.2,4.2,14,'brick_t',8)]); big('c_1',1.4,4.1,6.6,4.2,0,ORG); stack(-3.9,2.2,2.6,.62,(0,1,0),0,1.0); host(-1.9,-.8,0,24,'think','bored',k=1.15); static(4.8,.3,1.35,.8,-24,'small',4); say('♪',(5.6,-.4,2.9),.6,YEL); cam((.3,-7.8,2.1),(.3,2,2.75),30,-2)
def s37b(): roofs('day',37,[('f_g2',-9,5.2,4.2,14,'brick_t',8)]); screen((.6,.2,2.5),4.4,2.48,'c_1',(0,180,0),ORG); host(-2.2,-.3,0,28,'stand','sideL',k=1.2,ra=((.75,-.3,.25),(.8,-.3,.2)),hd=(0,28,16)); static(4.1,.6,1.5,.9,-20,'small',4); cam((.5,-6.6,1.9),(.5,1,2.1),32,6)
A(37,[s37a,s37b],'He tilts his head. The camera tilts with him. It does not help.','A violin played by a beginner. Static whistling innocently','The scatter is real counting statistics for 158 hits a minute. The storm is invented, and says so')
STN=[(v[1],v[2]) for v in json.load(open(HERE+'/data/stations.json')).values()] if 0 else []
def s38(n,i):
    def f():
        world('space'); stars(50,8); q=random.Random(12); D=[(-84,33.7,YEL)]
        if n>1: D+=[(-118,34,LIME),(-106,33,LIME),(-72,42,LIME),(-89,33.5,LIME),(-74,11,LIME),(-68,-16.5,LIME),(-70,-33,LIME)]
        if n>24: D+=[(q.uniform(-122,-72),q.uniform(28,50),q.choice([LIME,CYA,MAG,ORG])) for _ in range(26)]+[(q.uniform(-70,-46),q.uniform(-28,2),q.choice([LIME,CYA,MAG,ORG])) for _ in range(14)]
        lens_globe(-3.5,4,2.6,2.75,-80,12,D); screen((3.2,4,3.4),6.4,3.6,f'c_{n}',(0,0,0),[MAG,ORG,LIME][i]); static(3.0-.0*i,1.4,[-.1,.0,.15][i]-.2,[.95,.52,.24][i],-6,['grin','sad','small'][i],4); host(-.55,-.6,-1.35,-4,'stand' if i<2 else 'cheer',['bored','side','grin'][i],k=1.15,sh=False); box((0,.6,-1.45),(16,4,.18),cel(ORG),1.1); cam((0,-8.6,2.0),(0,3,2.0),30,[0,2,-2][i])
    return f
A(38,[s38(1,0),s38(24,1),s38(100,2)],'Three cuts on the beat: 1, 24, 100. The line tightens each time, and Static loses size.','One scratchy violin; two dozen; an orchestra in tune. A squeak from Static','Same invented 1.5% storm in all three charts, with real counting statistics. GSU: 24 stations in 11 countries. The extra 76 dots are invented')
# ===== 39 to 44: the verdict
def sets(ch=True):
    with at((-10.2,4.2,0),(0,0,0),.7): obj([(-4,3,0),(4,3,0),(4,3,5),(-4,3,5)],[(0,1,2,3)],cel('#4a5580',flat=True),0,False,fix=False); box((0,3.1,2.5),(8.2,.14,5.1),cel('#8a6238'),1.1); quad((1.6,2.9,3.1),2.0,1.6,'window'); cyl((0,1,0),(0,1,1),.12,cel(WD2),8,.9); cyl((0,1,.98),(0,1,1.1),1.35,cel(WD),14,1.1); cat(0,.9,1.1,1.3)
    balloon(-5.4,6.6,5.35,.76,ins=(.9,.9,.9)); pyramid(0,5.4,0,4.2,1); [box((4.9,5.0,.9),(.12,.12,1.8),cel(WD),.9)]; sun3(4.9,4.6,3.1,1.1)
    if ch: screen((9.7,5.0,2.6),4.9,2.75,'c_100',(0,0,0),ORG); [cyl((9.7+s*2,5.2,1.2),(9.7+s*2,5.2,0),.08,cel(CON),6,.8) for s in(-1,1)]
def s39a(): warehouse(9); sets(); [mk('FAKE',x,2.9,z,1.35,r) for x,z,r in ((-10.2,2.6,-10),(-5.4,5.0,9),(0,2.0,-7))]; host(2.6,-.4,0,-14,'skate','flat',k=1.35,holdr=stamp('FAKE',1.3)); cam((-.7,-9.6,3.0),(-.4,4,3.3),25,-2)
def s39b(): warehouse(9); screen((-.6,2.2,2.75),6.4,3.6,'c_100',(0,0,0),ORG); [cyl((-.6+s*2.6,2.4,1.0),(-.6+s*2.6,2.4,0),.09,cel(CON),6,.8) for s in(-1,1)]; mk('EXAMPLE',-.7,1.9,2.6,1.75,-9); host(3.4,.2,0,-30,'stand','grin',k=1.25,la=((-.7,-.3,.35),(-.8,-.35,.3)),holdl=stamp('EXAMPLE',1.15,(0,-10,0))); cam((.3,-6.8,2.1),(.3,2,2.55),31,2)
A(39,[s39a,s39b],'One long tracking shot past everything we have seen, all of it plywood from behind.','THUNK. Wheels. THUNK. Wheels. THUNK','The film marks its own homework')
def s40(): warehouse(9); plinth(0,2.4,0,4.6,2.6,.75); stack(-.35,2.4,3.75,.86,(0,0,0),6,1.0); board4(-.2,.95,1.12,.022,(40,0,0)); phone3(2.1,1.5,1.55,.55,(-12,0,-14)); quad((0,1.0,.42),2.9,.64,'plaque'); box((0,1.04,.42),(3.0,.05,.72),cel('#6b4a16'),.9); host(3.55,-.5,0,-26,'stand','sad',k=1.22,la=((-.55,-.5,-.1),(-.5,-.6,.55)),ra=((.5,-.5,-.25),(.35,-.7,.45)),holdl=can(RED),holdr=can(LIME)); cam((.5,-7.2,2.0),(.5,1,2.1),32,-1)
A(40,[s40],'Stop. The first still shot in the film. Nothing moves except the two cans.','The warehouse hum. Both cans lift. Both cans go down again','The board has not been built, so nothing here is a measurement. The blank stays blank until it is one')
def s41a(): warehouse(9); caption(-.7,2.2,3.0,6.6); host(3.5,-.2,0,-32,'sad','bored',k=1.25,ra=((.25,-.1,-1),(.05,-.3,-1)),holdr=can(LIME)); cam((.3,-7.2,1.9),(.3,2,2.4),31)
def s41b(): warehouse(9); caption(-.7,2.2,3.7,6.0); graf('sp_real',-.7,2.0,2.7,1.6); host(3.5,.1,0,-30,'stand','bored',k=1.25,la=((-.7,-.1,.1),(-.75,-.2,.35)),holdl=can(LIME),hd=(12,0,8)); cam((.3,-7.2,1.9),(.3,2,2.4),31,-2)
A(41,[s41a,s41b],'He reads it once more, all the way through. Then four slow letters.','A sigh longer than the line. Hiss. Hiss. Hiss. Hiss','The only REAL he never takes back. The caption is ridiculous, and right')
def s42a(): warehouse(9); caption(-2.6,5,4.6,4.0); graf('sp_real',-2.6,3.0,1.7,4.8); host(.8,-.4,0,-10,'stand','set',k=1.35,lean=(0,14,-14),ra=((.85,-.3,-.1),(.95,-.2,.0)),la=((-.1,-.7,-.2),(.7,-.6,.05)),rl=((.5,-.1,-.9),(.35,.1,-1))); tube([(1.45,-1.0,2.05),(2.4,-.95,1.95),(3.6,-.7,1.8),(5.0,-.3,1.9),(7.5,.5,2.2)],.12,cel(ORG),7,1.2); box((4.1,-.6,1.8),(.6,.5,.5),cel(BLK),1.1); [box((3.7,-.75+i*.25,1.8),(.35,.06,.12),cel(CON),.7) for i in range(2)]; cam((.8,-6.4,1.8),(.8,1,2.1),32,-3)
def s42b():
    empty(); 
    with mode(wire='#5a5470',wt=.02): box((0,8,4),(30,.2,8),cel(CON)); [box((-12+i*4,6,2),(2.4,2.4,4),cel(CON)) for i in range(7)]
    with mode(noink=True): host(.8,-.4,0,-10,'stand','set',k=1.35)
    cam((.8,-6.4,1.8),(.8,1,1.8),32)
def s42c(): world('dark'); w=bpy_black(); specs(.72,-.55,2.05,1.35); cam((.8,-6.4,1.8),(.8,1,1.8),32)
def bpy_black():
    try:
        import bpy; t=bpy.context.scene.world.node_tree; [setattr(n.inputs[0],'default_value',(0,0,0,1)) or [t.links.remove(l) for l in list(n.inputs[0].links)] for n in t.nodes if n.type=='BACKGROUND']
    except ImportError: pass
A(42,[s42a,s42b,s42c],'Same framing for all three. Layer by layer, whatever is behind him is gone, and then he is.','One enormous plug. The hum stops, then the music, then the room','The film\'s last effect is switching itself off')
def s43(): world('dark'); bpy_black(); cam((0,-6,1),(0,0,1),32)
A(43,[s43],'Nothing. Do not fade: cut.','Real room tone from the recording, not digital silence. Leave the gaps long','The picture stays completely black, with no stamp and no counter')
A(44,[s43],'Still nothing. Only the counter, in its usual corner.','One tick, as the number arrives. Then room tone to the end','About 100 a minute through an open hand, times ten minutes. An average, not a measurement of your hand')
def s45(k):
    def f(): kitchen(streak=False,catk=False); cat(0,-.1,1.1,1.25,[0,0,-32][k],['stare','shut','side'][k],zip_=k==2); cam(*[((0,-6.4,2.1),(0,0,2.0),34),((0,-3.2,2.2),(0,0,2.05),34),((.05,-2.9,2.35),(.02,0,2.12),34)][k],[0,0,3][k])
    return f
A(45,[s45(0),s45(1),s45(2)],'The opening shot again, but steady. Far too long. Push in.','Fridge hum. Nothing. Nothing. Zzzzzip','So who has been in the cat all this time?')
