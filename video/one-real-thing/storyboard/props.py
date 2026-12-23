"""New props, sets and effects for One Real Thing. Everything here is an original design."""
from kit import *
from style2 import G
import hero as H
class mode:
    """with mode(wire='#12C9E8'): everything built inside is drawn that way."""
    def __init__(s,**k): s.k=k
    def __enter__(s): s.o=dict(G); G.update(s.k)
    def __exit__(s,*a): G.update(s.o)
WD,WD2='#a8703f','#7a4a2a'
# ---------------- the cat
def cat(x,y,z,k=1.,yaw=0,look='stare',tilt=0,zip_=0,c='#e79a45'):
    """Sits facing the camera. look: stare, shut, side. zip_: 1 a paw reaches behind the neck to a zipper."""
    m=cel(c,'#b56a3a'); w=cel('#fff3dc','#cdb7b4'); d=cel('#b9652c','#8a4530')
    with at((x,y,z),(0,0,yaw),k):
        loft([rg(a,b,e,f,10) for a,b,e,f in ((.0,.27,.27,.03),(.09,.33,.33,.04),(.3,.3,.29,.03),(.52,.22,.2,.0),(.68,.15,.14,-.02),(.76,.1,.1,-.03))],m,1.1,False)
        ball((0,-.2,.36),.17,w,8,5,.7,(1,.55,1.25),False)
        for s in (-1,1):
            tube([(s*.15,-.2,.4),(s*.14,-.27,.05)],[.075,.062],m,6,1.,smooth=False) if not(zip_ and s>0) else None
            if not(zip_ and s>0): ball((s*.14,-.31,.045),.085,w,7,4,.9,(1,1.25,.62),False)
            ball((s*.3,-.06,.09),.15,m,8,5,1.,(.8,1.4,.8),False)
        tube([(.24,.16,.07),(.5,.12,.06),(.62,-.08,.07),(.5,-.24,.09),(.36,-.27,.12)],[.065,.07,.068,.06,.05],m,6,1.,smooth=False); ball((.35,-.27,.125),.055,d,6,4,.7,smooth=False)
        with at((0,-.06,.95),(0,tilt,0)):
            loft([rg(a,b,e,f,10) for a,b,e,f in ((-.21,.14,.13,-.03),(-.12,.25,.22,-.02),(.02,.29,.24,.0),(.14,.25,.21,.01),(.22,.14,.13,.02))],m,1.15,False)
            for s in (-1,1):
                loft([[(s*.09,-.03,.17),(s*.27,-.03,.09),(s*.27,.05,.09),(s*.09,.05,.17)],[(s*.23,-.0,.4),(s*.25,-.0,.39),(s*.25,.02,.39),(s*.23,.02,.4)]],m,1.); obj([(s*.13,-.045,.17),(s*.245,-.045,.11),(s*.234,-.02,.34)],[(0,1,2)],cel('#f2a7a0',flat=True),0,False,fix=False)
                if look=='shut': tube([(s*.045,-.262,.04),(s*.115,-.275,.0),(s*.185,-.235,.04)],.017,cel(BLK,flat=True),5,0)
                else:
                    ball((s*.115,-.205,.03),.088,cel('#d9f06a',flat=True),10,6,.9,(1,.5,1.02)); a=.0 if look=='stare' else .03; box((s*.115+a,-.253,.03),(.028,.012,.125),cel(BLK,flat=True),0)
                    box((s*.115,-.243,.095),(.2,.06,.062),m,.8,(0,s*4,0))                                    # heavy eyelid
                for j in (-1,0,1): tube([(s*.09,-.27,-.07),(s*.36,-.25,-.06+j*.055)],[.007,.003],cel(WHT,flat=True),4,0)
                ball((s*.05,-.235,-.085),.068,w,7,5,.6,(1.05,.75,.85),False)
            box((0,-.292,-.035),(.05,.03,.032),cel('#e8708a'),.6); [box((i*.055,-.215,.185-abs(i)*.02),(.024,.05,.085),d,0,(-32,0,0)) for i in (-1,0,1)]
        if zip_:
            tube([(.18,-.1,.56),(.42,-.02,.72),(.3,.16,.98)],[.075,.07,.06],m,6,1.,smooth=False); ball((.29,.17,1.0),.08,w,7,4,.9,smooth=False)
        if zip_:
            tube([(.27,.02,1.12),(.285,.0,.86),(.235,-.03,.64),(.3,-.06,.42)],.036,cel('#2a1a24',flat=True),5,.6)
            for i in range(10): t=i/9; box((.305+.015*t,-.02-.08*t,.9-.48*t),(.075,.05,.026),cel('#ffd23a'),.5)
            box((.34,-.06,.93),(.06,.05,.17),cel('#ffd23a'),.8); ring((.35,-.08,.8),.05,.018,cel('#ffd23a'),9,(0,0,0),.6)
# ---------------- the kitchen from the fake video
def kitchen(on=True,catk=None,streak=True,catwire=None,**ck):
    """Walls at y=3, table around the origin. on: the light. catk: False leaves the cat out."""
    n=cel; wl='#4a5580' if on else '#2c3358'
    obj([(-9,3,0),(9,3,0),(9,3,10),(-9,3,10)],[(0,1,2,3)],n(wl,flat=True),0,False,fix=False); [box((-8.4+i*1.2,2.98,3),(.05,.03,14),n('#424c74' if on else '#262c4e',flat=True),0) for i in range(15)]
    obj([(-9,-9,0),(9,-9,0),(9,3,0),(-9,3,0)],[(0,1,2,3)],n('#7a6a78' if on else '#453f5c',flat=True),0,False,fix=False)
    if not G['wire']: [box((-8+i*1.6,-6.8+j*1.6,.004),(1.5,1.5,.006),n('#8d7c86' if on else '#524a68',flat=True),0) for i in range(11) for j in range(6) if (i+j)%2]
    A='#d9c9a8' if on else '#8d86a0'; B='#5f8f96' if on else '#3f5a74'
    box((1.2,2.5,.55),(9.4,1.0,1.1),n(B),.9); box((1.2,2.45,1.15),(9.6,1.15,.12),n(A),.9)
    for i in range(6): box((-2.6+i*1.5,1.98,.55),(1.3,.05,.85),n(B),.7); box((-2.1+i*1.5,1.93,.85),(.07,.05,.2),n('#e8d9a8'),.4)
    for x in (-1.9,5.2): [box((x+i*1.35,2.65,3.7),(1.28,.7,1.5),n(B),.9) for i in (0,1)]
    box((1.9,2.95,2.95),(2.5,.1,2.0),n('#efe6d2'),.9); quad((1.9,2.88,2.95),2.25,1.75,'window'); [box((1.9,2.86,2.95),s,n('#efe6d2'),.4) for s in((.08,.05,1.75),(2.25,.05,.08))]
    tube([(1.9,2.75,1.2),(1.9,2.75,1.75),(1.9,2.35,1.8),(1.9,2.3,1.6)],.05,n(CON),6,.7); box((-4.6,2.2,1.75),(1.7,1.5,3.5),n('#cfd3d6' if on else '#7f86a0'),1.); box((-4.6,1.42,2.5),(1.55,.04,.05),n('#8a90a4'),0); box((-3.95,1.38,2.0),(.07,.08,.7),n('#6a7088'),.5); quad((-4.9,1.42,3.0),.42,.6,'poster')
    for x,c,h in ((-.7,RED,.42),(-.25,YEL,.34),(4.1,CYA,.5)): cyl((x,2.4,1.21),(x,2.4,1.21+h),.15,n(c),8,.8)
    box((3.55,2.92,2.4),(.34,.06,.5),n('#f4ecd8'),.8); box((3.55,2.86,2.4+(.05 if on else -.05)),(.1,.09,.2),n('#cfc6ae'),.6)   # light switch
    cyl((0,0,.0),(0,0,1.0),.11,n(WD2),8,.9); cyl((0,0,0),(0,0,.08),.6,n(WD2),10,.9); cyl((0,0,.98),(0,0,1.1),1.35,n(WD),16,1.1)
    for s in (-1,1): box((s*2.1,.35,.6),(.75,.75,.1),n(WD),.9); [cyl((s*2.1+a*.3,.35+b*.3,0),(s*2.1+a*.3,.35+b*.3,.6),.045,n(WD2),6,.7) for a in(-1,1) for b in(-1,1)]; box((s*2.44,.35,1.15),(.08,.72,1.0),n(WD),.9)
    cyl((-1.7,.8,5.9),(-1.7,.8,4.2),.025,n(BLK),5,0); loft([rg(a,b,b,0,9) for a,b in ((4.2,.14),(3.8,.55))] if 0 else [[(-1.7+b*math.sin(j*.7),.8+b*math.cos(j*.7),a) for j in range(9)] for a,b in ((4.25,.12),(3.8,.55))],n('#d8563c'),1.,False); ball((-1.7,.8,3.8),.2,n('#fff6c0' if on else '#6a6880',flat=True),8,5,.6)
    if streak: strk()
    if catk is not False:
        with mode(**({'wire':catwire} if catwire else {})): cat(0,-.1,1.1,1.25,**ck)
def strk(x=0,z0=-.1,z1=9.5):
    for r,c,e in ((.17,ORG,0),(.115,YEL,-.1),(.055,WHT,-.2)): tube([(x-.12,-.02+e*.6,z0),(x+.8,-.02+e*.6,z1)],r,cel(c,flat=True),6,1. if e==0 else 0,smooth=False)
    star3((x+.1,-.42,2.66),.3,cel(YEL,flat=True),9,.5,.05,.4,2,.9); star3((x-.12,-.5,.1),.62,cel(YEL,flat=True),9,.5,.05,.2,4,.9,(70,0,0))
def phoneframe(y=-3,w=2.05,h=3.55,z=1.9,left=True,right=True,void=True,c='#1a1626'):
    """Two metres of phone standing in front of the set; everything outside it is empty."""
    b=.12; m=cel(c,'#0b0812')
    for s,k in ((-1,left),(1,right)):
        if k: box((s*(w/2+b/2),y,z),(b,.14,h+2*b),m,1.2)
        if k and void: box((s*(w/2+b+6),y+.1,z),(12,.02,14),cel('#0b0716',flat=True),0)
    for s in (-1,1):
        box((0,y,z+s*(h/2+b/2)),(w,.14,b),m,1.2)
        if void: box((0,y+.1,z+s*(h/2+b+5)),(w+2*b,.02,10),cel('#0b0716',flat=True),0)
def caption(x,y,z,w,rot=(0,0,0),tex='cap'): return quad((x,y,z),w,w*500/1400,tex,rot)
def empty(c=CYA,g=1.,y0=-8,y1=30,glow='#0e0920'):
    """The empty space behind the pictures: a dark void with a wire floor."""
    world('dark'); m=cel('#2c2458',flat=True)
    for i in range(-24,25): box((i*g*1.4,(y0+y1)/2,-.01),(.022,y1-y0,.004),m,0)
    for j in range(int((y1-y0)/(1.4*g))): box((0,y0+j*1.4*g,-.01),(68,.022,.004),m,0)
# ---------------- rubber stamps
COL={'FAKE':RED,'REAL':'#1f9f2c','UNPROVEN':'#f08a00','EXAMPLE':'#1f7fd0','FIXED':'#1f9f2c'}
def stamp(w='FAKE',k=1.,rot=(0,0,0),lift=0):
    """A big rubber stamp, handle up, word on the side that faces us."""
    def f():
        with at((0,0,-lift),rot,k):
            L=.2+.13*len(w); cyl((0,0,-.02),(0,0,.24),.05,cel(WD),8,.8); ball((0,0,.27),.085,cel(WD),8,5,.9,smooth=False); box((0,0,-.12),(L,.24,.2),cel(COL[w]),1.); box((0,0,-.24),(L*.96,.22,.05),cel('#2a2230'),.6); quad((0,-.125,-.12),L*.9,L*.9*200/(len(w)*96+90),'sf_'+w.lower())
    return f
def mk(w,x,y,z,h,roll=-8,yaw=0,flatz=False): a,b=(DIM.get('mk_'+w.lower()) or (2,1)); return quad((x,y,z),h*a/b,h,'mk_'+w.lower(),((-90,0,roll) if flatz else (0,roll,yaw)))
# ---------------- 1912, in cardboard
def stage(gap=0,back=True,rocks=True,w=11,curt=True,flatdown=False):
    world('dark'); obj([(-14,-7,0),(14,-7,0),(14,7,0),(-14,7,0)],[(0,1,2,3)],cel(tex='planks',flat=True),0,False,[[(0,0),(7,0),(7,4),(0,4)]],fix=False)
    if not flatdown: obj([(-30,7.5,-3),(30,7.5,-3),(30,7.5,20),(-30,7.5,20)],[(0,1,2,3)],cel('#1c1430',flat=True),0,False,fix=False)
    if back and not flatdown:
        for s in (-1,1):
            with at((s*gap,4.4+.0*s,3.05),(0,s*gap*2.2,0)):
                u0,u1=(0,.5) if s<0 else (.5,1); x0,x1=(-w/2,0) if s<0 else (0,w/2); obj([(x0,0,-3.05),(x1,0,-3.05),(x1,0,3.1),(x0,0,3.1)],[(0,1,2,3)],cel(tex='bk1912',flat=True),0,False,[[(u0,0),(u1,0),(u1,1),(u0,1)]],fix=False); box((s*w/4,.12,0),(w/2,.14,6.15),cel('#8a6238'),1.2)
    if curt:
        for s in (-1,1): [cyl((s*(6.1+i*.42),2.6+.16*(i%2),0),(s*(6.1+i*.42),2.6+.16*(i%2),8.6),.27,cel('#a8243c','#6a1238'),8,.9) for i in range(6)]
        [ball((-7.2+i*1.2,2.2,7.35),.72,cel('#a8243c','#6a1238'),8,5,1.,(1,.35,.9)) for i in range(13)]
    for i in range(9): box((-4.8+i*1.2,-2.7,.1),(.5,.24,.2),cel('#5a4630'),.8); ball((-4.8+i*1.2,-2.6,.22),.12,cel('#fff0a0',flat=True),7,4,.6)
    if rocks: [rock(*q) for q in ((-4.1,1.6,1.5,3),(-2.9,1.0,.85,5),(4.3,1.7,1.7,8),(3.2,.9,.8,11))]
def rock(x,y,r,seed=1,c='#8f8a86'):   # painted cardboard with a prop behind it
    q=random.Random(seed); P=[(r*1.15*q.uniform(.86,1.1)*math.cos(math.pi*i/7),r*q.uniform(.8,1.12)*math.sin(math.pi*i/7)) for i in range(8)]
    P[0]=(P[0][0],0); P[-1]=(P[-1][0],0); loft([[(x+a,y-.04,b) for a,b in P],[(x+a,y+.06,b) for a,b in P]],cel(c,'#6a6468'),1.4,False); [box((x+q.uniform(-.5,.5)*r,y-.05,r*q.uniform(.2,.6)),(r*.4,.012,.035),cel('#5f5a62'),0,(0,q.uniform(-40,40),0)) for _ in range(5)]; box((x+r*.7,y+.4,r*.3),(.08,.8,.08),cel(WD),.7,(-30,0,0))
def instr(x,y,z,k=1.,n=0,c='#d8a63a',rot=(0,0,0),q=0):
    """Radiation meter. n runs from 0, low, to 1, high. q: extra ghost needles for a quiver."""
    with at((x,y,z),rot,k):
        cyl((0,0,.12),(0,0,.98),.36,cel('#d8a63a','#9a6420'),12,1.1); cyl((0,0,.02),(0,0,.14),.42,cel(c),12,.9); cyl((0,0,.96),(0,0,1.06),.4,cel(c),12,.9); cyl((0,0,1.05),(0,0,1.3),.06,cel(WHT),7,.8); ball((0,0,1.34),.09,cel(c),7,5,.8)
        cyl((0,-.3,.55),(0,-.42,.55),.37,cel('#8a5a20'),16,1.); quad((0,-.43,.55),.72,.72,'dial'); A=[n]+[n+d for d in ((-.09,.09) if q else ())]
        for i,a in enumerate(A): t=math.radians(155-a*130); tube([(0,-.45-.004*i,.5),(.26*math.cos(t),-.45-.004*i,.5+.26*math.sin(t))],[.022,.01],cel(RED if i==0 else '#f0a090',flat=True),5,0)
        ball((0,-.455,.5),.035,cel(BLK),6,4,0)
def leadbox(x,y,z,k=1.):
    with at((x,y,z),(0,0,0),k):
        m=cel('#7c8494','#4d5468'); box((0,.62,.8),(1.7,.16,1.6),m); [box((s*.8,0,.8),(.16,1.3,1.6),m) for s in(-1,1)]; box((0,0,1.66),(1.8,1.4,.16),m); box((0,0,-.0),(1.8,1.4,.12),m); say('LEAD',(0,-.72,1.67),.22,WHT); [ball((s*.8,-.68,a),.045,cel(CON),6,4,.5) for s in(-1,1) for a in (.25,.8,1.35)]
def balloon(x,y,z,k=1.,basket=True,man=True,ins=(1,1,1),bz=0):
    with at((x,y,z),(0,0,0),k):
        n=16; prof=[(0,-1.32),(.22,-1.28),(.55,-.92),(.86,-.45),(1.0,.05),(.95,.45),(.74,.8),(.4,1.02),(.02,1.1)]
        for i in range(n):
            a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; v=[(3*r*math.sin(t),3*r*math.cos(t),3*h) for r,h in prof for t in(a,b)]; obj(v,[(j*2,j*2+1,j*2+3,j*2+2) for j in range(len(prof)-1)],cel('#e9d9ac' if i%2 else '#c8632e'),.9,False)
            if i%2==0: tube([(3.02*r*math.sin(a),3.02*r*math.cos(a),3*h) for r,h in prof[2:]],.018,cel('#6a4a2a'),4,0)
        ring((0,0,-1.9),2.62,.05,cel('#6a4a2a'),20,(90,0,0),.6); [tube([(2.6*math.sin(t),2.6*math.cos(t),-1.9),(.62*math.sin(t),.5*math.cos(t),-5.4)],.022,cel('#6a4a2a'),4,.4) for t in [math.pi/4*i+.3 for i in range(8)]]
        if basket: gondola(0,0,-6.3,1.,man,ins)
def gondola(x,y,z,k=1.,man=True,ins=(1,1,1),knock=0,q=0):
    with at((x,y,z),(0,0,0),k):
        w,d=1.05,.72; [obj(v,[(0,1,2,3)],cel(tex='wicker'),1.1,False,[[(0,0),(2.4,0),(2.4,1),(0,1)]],fix=False) for v in ([(-w,-d,0),(w,-d,0),(w,-d,.9),(-w,-d,.9)],[(w,-d,0),(w,d,0),(w,d,.9),(w,-d,.9)],[(-w,d,0),(-w,-d,0),(-w,-d,.9),(-w,d,.9)],[(w,d,0),(-w,d,0),(-w,d,.9),(w,d,.9)])]; [tube([(-w,s*d,.92),(w,s*d,.92)],.07,cel(WD2),6,.9) for s in(-1,1)]; [tube([(s*w,-d,.92),(s*w,d,.92)],.07,cel(WD2),6,.9) for s in(-1,1)]
        if man: quad((.0,.25,1.78),.98,1.5,'hess')
        for i,(n,c) in enumerate(zip(ins,(CYA,MAG,LIME))):
            if n is None: continue
            if knock and i==0: instr(-1.28,-.95,.62,.62,.2,c,(18,-58,0))
            else: instr((-.68,0,.68)[i],-.84,.62,.62,n,c,q=q)
def hourglass(x,y,z,k=1.,f=.5,run=True):   # f: how much sand is still on top
    with at((x,y,z),(0,0,0),k):
        for s in (-1,1): cyl((0,0,s*.5),(0,0,s*.58),.34,cel(WD),10,.9); [cyl((s*.28,a*.12,-.5),(s*.28,a*.12,.5),.028,cel(WD2),6,.5) for a in(-1,1)]
        gl=cel('#d9f3f5','#a9cfdc'); [loft([[(r*math.sin(t*.7),r*math.cos(t*.7),h) for t in range(9)] for h,r in P],gl,.8,False) for P in (((.04,.03),(.18,.17),(.5,.24)),((-.5,.24),(-.18,.17),(-.04,.03)))]
        obj([(-.13*f-.05,-.262,.12+.3*f),(.13*f+.05,-.262,.12+.3*f),(0,-.262,.03)],[(0,1,2)],cel(ORG,flat=True),0,False,fix=False); g=1-f; obj([(-.21,-.262,-.46),(.21,-.262,-.46),(0,-.262,-.46+.34*g)],[(0,1,2)],cel(ORG,flat=True),0,False,fix=False); run and box((0,-.262,-.2),(.016,.004,.42),cel(ORG,flat=True),0)
# ---------------- Static, in a onesie with a zipper
def onesie(x,y,z,k=1.,yaw=0,mood='smug',arms=True,roll=0):
    with at((x,y,z),(0,roll,yaw),k):
        with mode(costume='#FFE43A'): static(0,0,0,1,0,mood,2,arms=arms)
        zipper()
        loft([arcring(a,b,e,0,-180,180,.05,12) for a,b,e in ((.62,.95,.8),(.98,.72,.62),(1.22,.34,.3))],cel(MAG),1.1,False); quad((0,-.93,.93),.42,.42,'mu',(-28,0,0))
        for s in (-1,1): H.skate2((s*.55,-.25,-1.25),s*-18,k=.8,c='#1fb4cc',c2='#efeadb',w='#ff6b14')
def zipper(x=.0,y=-1.04,z=-.42,n=8):
    for i in range(n):
        a=z-i*.085; f=max(0,i-1)*.018; [box((x+s*(.03+f*0),y+i*.03,a),(.05,.05,.05),cel('#cfd2d8'),.4) for s in(-1,1)]
    box((x,y-.05,z+.03),(.11,.05,.13),cel('#ffb02a'),.8); ring((x,y-.08,z-.09),.055,.018,cel('#ffb02a'),9,(0,0,0),.5)
def sensor(x,y,z,k=1.,mood='yell',look=(0,0),legs=True,a=((-.9,-.2,.8),(.9,-.2,.8))):
    with at((x,y,z),(0,0,0),k): box((0,0,0),(1.3,.34,1.3),cel('#2c2440'),1.3); box((0,-.19,.0),(.98,.05,.98),cel('#3f6f8f','#28486a'),.8); [box((i*.12,-.22,0),(.012,.01,.96),cel('#2f5672'),0) for i in range(-3,4)]; [box((0,-.22,i*.12),(.96,.01,.012),cel('#2f5672'),0) for i in range(-3,4)]; eyes(0,-.25,.14,.85,look,mood); limbs(0,0,-.05,1,a,w=.68,h=.62,legs=legs)
# ---------------- tiles, board, phone
def tile1(x,y,z,k=1.,on=0,rot=(0,0,0),fib=None,star=True,w=3.2,flash=YEL):
    """One tile with its looping fiber and the sensor in the corner."""
    with at((x,y,z),rot,k):
        if on and star: star3((0,1.15,.05),2.5,cel('#3f7bff',flat=True),13,.66,.08,.1,4); star3((0,1.4,.05),2.95,cel(WHT,flat=True),13,.7,.08,.1,4)
        loft([[(-w/2,-1,zz),(w/2,-1,zz),(w/2+.5,1,zz),(-w/2+.5,1,zz)] for zz in(-.1,.1)],cel(flash if on else '#3a2f6a','#d88a00' if on and flash==YEL else None),1.2,False)
        P=[(w/2-.1,-.62),(-w/2+.5,-.72),(-w/2+.22,-.45),(-w/2+.72,.62),(-w/2+1.0,.76),(w/2+.02,.76),(w/2+.12,.5),(w/2-.12,-.42),(w/2-.35,-.52),(-w/2+.75,-.5),(-w/2+.62,-.3),(-w/2+.98,.48),(w/2-.25,.52),(w/2-.38,-.25),(w/2-.02,-.3)]; tube([(a,b,.125) for a,b in P],.042 if on else .03,cel(fib or LIME,flat=True),5,.5 if on else 0,smooth=False)
        box((w/2+.12,-.42,.05),(.42,.5,.34),cel(BLK),.9,(0,0,14))
def netw(k=1.):
    with at((0,0,0),(0,0,0),k):
        cyl((0,0,-.6),(0,0,1.6),.035,cel(WD),7,.8); ring((.0,0,2.15),.55,.04,cel(CON),16,(0,0,0),.8)
        with mode(wire=WHT,wt=.018): loft([[(r*math.cos(j*.5236),d,2.15+r*math.sin(j*.5236)) for j in range(12)] for r,d in ((.55,0),(.5,.3),(.36,.65),(.12,.95))],cel(WHT),0,False)
RED6=('D2','D3','D1','D7','D8','D9')
def board4(x,y,z,k=.05,rot=(0,0,0),red=False,c='#1f7a45'):
    """The real REV 0.1 board: every part at its true place and size. One millimetre is k units."""
    with at((x,y,z),rot,k):
        box((0,0,-.8),(79,46,1.6),cel(c),1.2)
        for p in BRD['parts']:
            if p.get('lcsc')=='TP': continue
            X,Y=QB((p['x'],p['y'])); X+=0; Y-=23; w,h=p['x1']-p['x0'],p['y1']-p['y0']; r=p['ref'][0]; six=p['ref'] in RED6; t={'U':1.2,'J':3.2,'L':2.4}.get(r,.8); 
            if six and red: box((X,Y,1.2),(max(w,3.4),max(h,3.4),2.6),cel(RED,flat=True),1.); star3((X,Y,1.),4.2,cel('#ff8a80',flat=True),9,.6,.3,0,3,.6,(90,0,0))
            else: box((X,Y,t/2),(w*.86,h*.8,t),cel({'U':'#2a2438','J':CON,'R':'#2a2438','C':'#c99a66','L':'#4a4458','D':'#e8e2d0' if six else '#2a2438'}.get(r,'#8d8a9a')),.7 if w*h>6 else 0)
def phone3(x,y,z,k=1.,rot=(0,0,0),legs=False,a=((-.7,0,.6),(.7,0,.6))):
    with at((x,y,z),rot,k):
        box((0,.06,0),(1.06,.12,2.06),cel('#2a2636'),1.2); quad((0,-.006,0),.95,1.88,'phone')
        if legs: limbs(0,.05,-.1,1.,a,w=.55,h=.93)
def stack(x,y,z,k=1.,on=(0,0,0),yaw=8,gap=1.5,post=True):
    if post: 
        with at((x,y,z),(0,0,yaw),k): [cyl((a,b,-2*gap-.7),(a,b,.7),.055,cel(CON),6,.7) for a,b in((-1.35,.86),(1.95,.86),(-1.75,-.86),(1.5,-.86))]; box((.1,0,-2*gap-.75),(4.1,2.2,.14),cel(CON),1.)
    tiles(x,y,z,k,on,yaw,gap,0)
# ---------------- signs, places
def ruleone(x,y,z,h,lit=True,yaw=0): return graf('rule_lit' if lit else 'rule',x,z,h,y,0,yaw)
def lens_globe(x,y,z,r,lon=-40,lat=14,dots=()):
    """Earth with coastlines. lon is the meridian that faces us; dots are (lon, lat, color)."""
    n,m=36,18; P=lambda lo,la,R=1.:V((R*r*math.cos(math.radians(la))*math.sin(math.radians(lo-lon)),-R*r*math.cos(math.radians(la))*math.cos(math.radians(lo-lon)),R*r*math.sin(math.radians(la))))
    with at((x,y,z),(lat,0,0)):
        v=[tuple(P(-180+360*i/n,-90+180*j/m)) for j in range(m+1) for i in range(n+1)]; f=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)]
        obj(v,f,cel(tex='globe'),1.4,True,[[(a%(n+1)/n,a//(n+1)/m) for a in q] for q in f],fix=False)
        for lo,la,c in dots:
            p=P(lo,la,1.02)
            if p.y<-.1*r: ball(tuple(p),r*.045,cel(c,flat=True),7,5,.9)
def plinth(x,y,z,w=2.6,d=2.0,h=1.0,c='#d8d3c4'): box((x,y,z+h/2),(w,d,h),cel(c),1.1); box((x,y,z+h+.06),(w+.25,d+.25,.12),cel(c),1.); box((x,y,z+.08),(w+.25,d+.25,.16),cel(c),1.)
def warehouse(y=9,w=60):
    world('dark'); obj([(-w,-20,0),(w,-20,0),(w,y,0),(-w,y,0)],[(0,1,2,3)],cel('#6f6a78',flat=True),0,False,fix=False); obj([(-w,y,0),(w,y,0),(w,y,14),(-w,y,14)],[(0,1,2,3)],cel('#4a4660',flat=True),0,False,fix=False)
    [box((-w+i*4,y-.1,7),(.35,.2,14),cel('#3c3852'),0) for i in range(int(w/2))]; [box((0,y-1-j*5,9.4),(2*w,.35,.5),cel('#7d5a3a'),.8) for j in range(3)]; [(cyl((-20+i*8,y-5,9.2),(-20+i*8,y-5,8),.03,cel(BLK),5,0),loft([[(-20+i*8+b*math.sin(t*.7),y-5+b*math.cos(t*.7),a) for t in range(9)] for a,b in((8.1,.15),(7.6,.75))],cel('#3f8f7a'),1.,False),ball((-20+i*8,y-5,7.6),.3,cel('#fff6c0',flat=True),8,5,.6)) for i in range(6)]
def pyramid(x,y,z,h,v=0): w=h*1600/1010; box((x,y+.5,z+h/2),(.01,.01,.01),cel(BLK),0); loft([[(x-w/2,y+.02,z),(x+w/2,y+.02,z),(x+w*.32,y+w*.42,z),(x-w*.18,y+w*.42,z)],[(x-.01,y+.02,z+h),(x+.01,y+.02,z+h),(x+.01,y+.05,z+h),(x-.01,y+.05,z+h)]],cel('#c89a4c','#8a6038'),1.5,False); quad((x,y-.02,z+h/2),w,h,f'pyr{v}')
def specs(x,y,z,k=1.):   # only the gold glasses
    with at((x,y,z),(8,-6,0),k):
        for s in (-1,1): ring((s*.071,-.186,.035),.062,.011,cel('#E8B33C','#8f5a1c'),8,(0,0,s*14),.7,4); tube([(s*.13,-.17,.04),(s*.17,.02,.02)],.007,cel('#E8B33C','#8f5a1c'),4,.5)
        box((0,-.194,.045),(.034,.014,.014),cel('#E8B33C','#8f5a1c'),.6)
def skyrain(n,seed,**k): rain(n,seed,**k)
GLS=dict(ra=((.42,-.55,-.62),(-.55,-.62,.62)),la=((-.3,.05,-1),(-.1,-.3,-1)))   # one hand to the glasses
UP=dict(ra=((.55,-.15,.8),(.1,-.35,1)),la=((-.45,-.1,-.8),(-.5,-.5,-.2)))         # right arm raised
TP=dict(la=((-1,0,0),(-1,0,0)),ra=((1,0,0),(1,0,0)),ll=((0,0,-1),(0,0,-1)),rl=((0,0,-1),(0,0,-1)),lean=(0,0,0),hd=(0,0,0),wind=(0,0),fl=(0,0,0),fr=(0,0,0),curl=0)
