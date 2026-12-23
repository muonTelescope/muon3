"""Every panel of Fifteen Instructions, staged in 3D. F('...') registers frames for a cue."""
from jet3d import *
PAN={}
def A(n,frames,tag='3D city',move='',sound='',src=''): PAN[n]=dict(frames=frames,tag=tag,move=move,sound=sound,src=src)
def cam(p,t,l=36,r=0): camera(p,t,l*.8,r)
# ---------- sets
def mural(n,x,z,h,y=13,c='brick',w=None,top=None,maxw=99):   # a building whose blank side carries a diagram
    W_=w or 9; H_=top or z+h*.75; obj([(x-W_/2,y,-14),(x+W_/2,y,-14),(x+W_/2,y,H_),(x-W_/2,y,H_)],[(0,1,2,3)],cel(tex=c,flat=True),0,False,[[(0,0),(W_/6,0),(W_/6,(H_+14)/6),(0,(H_+14)/6)]],fix=False); box((x,y+3.1,(H_-14)/2),(W_,6,H_+14),cel('#6a5a9c'),1.3); box((x,y+2.9,H_+.2),(W_+.4,6.6,.4),cel(CON),1.2); graf(n,x,z,h,y-.03,maxw=W_*.94)
def roofs(p='day',seed=1,mur=(),w=18,d=9,far=True):
    world(p); roofset(w,d); block(y=27,dep=9,z=-14,hmin=10,hmax=30,seed=seed,x0=-50,x1=50); far and block(y=50,dep=9,z=-14,hmin=26,hmax=58,seed=seed+7,x0=-90,x1=90,wmin=8,wmax=14)
    for m in mur: mural(*m)
def street(p='night',seed=1,mur=()):
    world(p); ground(); block(y=24,seed=seed,x0=-60,x1=60,hmin=9,hmax=26)
    for m in mur: mural(*m)
def walls(tex='brick',arts=(),p='day'):
    world(p); wallset(tex)
    for a in arts: graf(*a)
def big(tex,x=0,z=3.1,w=7.6,y=6,yaw=0,fr=ORG,asp=9/16,legs=0): screen((x,y,z),w,w*asp,tex,(0,0,yaw),fr,legs)
def grid(seed=1,nx=9,ny=8,sp=11,hmin=5,hmax=22,z=0,y0=0,lit=()):
    q=random.Random(seed); ground('road',160,z,11,y0+40); H={}
    for j in range(ny):
        for i in range(nx): h=q.uniform(hmin,hmax); X,Y=(i-(nx-1)/2)*sp,y0+j*sp; building(X,Y,sp*.68,sp*.62,h,q.randrange(8),0,z,top='rand' if (i,j) not in lit else .99,seed=q.randrange(999)); H[i,j]=(X,Y,z+h+.4)
    return H
# ---------- props
def tag3(t,loc,h,c=YEL,rot=(0,0,0)): say(t,loc,h,c,'price',rot)
def board3(x,y,z,k=1.,rot=(0,0,0),c='#1f8f4d',long=False):
    with at((x,y,z),rot,k):
        if long:
            box((0,0,0),(8.4,1.0,.09),cel(c),1.1); [chip3(-3.3+i*1.5,0,.14,(.6,.6,.18),legs=5,k=1) for i in range(5)]; [box((-3.3+i*1.5+.62+j*.16,s*.25,.09),(.1,.2,.1),cel([CON,YEL,'#d8a06c'][j%3]),.6) for i in range(5) for j in range(3) for s in(-1,1)]; box((3.85,0,.16),(.6,.8,.2),cel(CON),1); box((3.85,0,.27),(.4,.5,.02),cel(BLK),0)
        else:
            box((0,0,0),(1.58,.92,.05),cel(c),1.1); chip3(0,.12,.075,(.3,.3,.09),legs=6); [cyl((x_,-.36,.02),(x_,-.36,.1),.055,cel('#FFC21A'),8,.7) for x_ in (-.45,-.15,.15)]; [box((x_,.4,.06),(.2,.16,.09),cel(CON),.7) for x_ in (-.4,.35)]; [box((-.6+i*.12,.0-(i%2)*.14,.045),(.07,.05,.05),cel([CON,'#d8a06c'][i%2]),.4) for i in range(11) if abs(-.6+i*.12)>.2]
            [cyl((a*.72,b*.39,-.03),(a*.72,b*.39,.035),.035,cel(CON),7,.4) for a in(-1,1) for b in(-1,1)]
def eyes(x,y,z,k=1,look=(0,0),mood='ok',c=WHT):
    for s in (-1,1): ball((x+s*.24*k,y,z),.18*k,cel(c),9,6,.9,(1,.5,1)); ball((x+s*.24*k+look[0]*k,y-.08*k,z+look[1]*k),.075*k,cel(BLK,flat=True),7,5,0,(1,.6,1))
    M={'ok':((-.2,-.32),(0,-.42),(.2,-.32)),'meh':((-.16,-.38),(.16,-.38)),'sad':((-.2,-.44),(0,-.34),(.2,-.44))}
    if mood in M: tube([(x+a*k,y-.04*k,z+b*k) for a,b in M[mood]],.03*k,cel(WHT if c==WHT else BLK,flat=True),5,.5)
    if mood=='yell': ball((x,y,z-.42*k),.2*k,cel('#7a1230',flat=True),9,6,.8,(1.1,.3,1))
def limbs(x,y,z,k=1,a=((-.9,0,.4),(.9,0,.4)),c=BLK,w=.55,h=.6,legs=True):
    for s,d in zip((-1,1),a): S=V((x+s*w*k,y,z)); E=S+V((s*.28*k,-.05*k,-.12*k)); H=E+nz(d)*.4*k; tube([S,E,H],.05*k,cel(c),6); ball(H,.11*k,cel(WHT),8,5)
    if legs: [(tube([(x+s*.25*k,y,z-h*k),(x+s*.28*k,y,z-h*k-.42*k)],.05*k,cel(c),6),box((x+s*.28*k,y-.1*k,z-h*k-.47*k),(.22*k,.4*k,.13*k),cel(RED))) for s in(-1,1)]
def chipguy(x,y,z,k,txt,c='#3a3050',mood='ok',a=((-.9,-.2,.5),(.9,-.2,.5)),h=.16,look=(0,0),yaw=0,legs=True):
    with at((x,y,z),(0,0,yaw),k): chip3(0,0,0,(1.3,1.3,.34),(90,0,0),c,7); say(txt,(0,-.2,-.42),h,WHT); eyes(0,-.2,.2,.9,look,mood); limbs(0,0,-.05,1,a,w=.68,h=.62,legs=legs)
def watch(x,y,z,k,hand,c):
    with at((x,y,z),(0,0,0),k):
        cyl((0,.12,0),(0,-.06,0),1.15,cel(c),20,1.4); cyl((0,-.06,0),(0,-.1,0),.95,cel(WHT),20,.8); [box((.8*math.sin(i*math.pi/6),-.12,.8*math.cos(i*math.pi/6)),(.05,.03,.16),cel(BLK),0,(0,i*30,0)) for i in range(12)]; tube([(0,-.16,0),(.68*math.sin(hand),-.16,.68*math.cos(hand))],.045,cel(RED),5,.7); cyl((0,.03,1.12),(0,.03,1.4),.16,cel(c),10); ball((0,-.17,0),.08,cel(BLK),8,5,0)
def sun3(x,y,z,k,mad=True):
    with at((x,y,z),(0,0,0),k):
        star3((0,.7,0),1.75,cel(ORG,flat=True),14,.68,.1,0,3); ball((0,0,0),1.1,cel(YEL,'#ff9a14'),14,9,1.4)
        for s in (-1,1): ball((s*.36,-.98,.22),.13,cel(BLK,flat=True),8,5,0); mad and box((s*.38,-1.06,.5),(.52,.08,.12),cel(BLK),0,(0,s*-24,0))
        tube([(a,-1.02,b) for a,b in (((-.42,-.5),(-.2,-.3),(.2,-.3),(.42,-.5)) if mad else ((-.42,-.2),(-.2,-.42),(.2,-.42),(.42,-.2)))],.07,cel(BLK),6,0)
def flag3(x,y,up,c,h=3.0):
    cyl((x,y,0),(x,y,h+.15),.05,cel(CON),7); ball((x,y,h+.2),.1,cel(YEL),7,5,.8); z=h-.55 if up else .55; P=[(0,0),(.35,.09),(.7,-.05),(1.1,.06)]
    loft([[(x+a,y-.02+b,z+(.0 if up else -.45*a)) for a,b in P]+[(x+a,y+.02+b,z+(.0 if up else -.45*a)) for a,b in P[::-1]],[(x+a,y-.02+b,z+(.6 if up else .4-.45*a)) for a,b in P]+[(x+a,y+.02+b,z+(.6 if up else .4-.45*a)) for a,b in P[::-1]]],cel(c),1.1,False)
def truck(x,y,z,yaw=0,k=1,c=RED,t='DATA'):
    with at((x,y,z),(0,0,yaw),k): box((.5,0,1.0),(2.6,1.3,1.5),cel(c),1.2); box((-1.35,0,.8),(.9,1.25,1.1),cel(YEL)); box((-1.62,0,1.0),(.42,1.1,.45),cel(CYA),.7); [cyl((a,s*.68,.32),(a,s*.5,.32),.32,cel(BLK),10) for a in(-1.3,.2,1.3) for s in(-1,1)]; say(t,(.5,-.67,1.05),.55,WHT)
def person(x,y,k=1,c=CYA,h='#3a2352',sk=SKIN,yaw=0,up=0,z=0):
    with at((x,y,z),(0,0,yaw),k):
        shadow(0,0,.4,.28); [tube([(s*.1,0,.75),(s*.13,0,.1)],[.11,.13],cel('#3a4a8c' if c!=CYA else '#6a4a8c'),6) for s in(-1,1)]; [box((s*.13,-.06,.07),(.17,.36,.14),cel(WHT)) for s in(-1,1)]; loft([rg(zz,a,b,0,8) for zz,a,b in ((.7,.2,.15),(1.05,.24,.17),(1.32,.12,.1))],cel(c)); ball((0,-.02,1.56),.2,cel(sk),9,6); ball((0,.03,1.63),.215,cel(h),9,6,.9,(1.02,1,.86)); [ball((s*.075,-.2,1.55),.028,cel(BLK),5,4,0) for s in(-1,1)]
        for s in (-1,1): S=V((s*.23,0,1.22)); d=[(s*.35,-.15,-1),(-s*.35,-.9,.35),(s*.3,-.1,1)][up]; E=S+nz((s*.5,-.3,-.7 if up<2 else .6))*.24; H=E+nz(d)*.26; tube([S,E,H],[.075,.07,.065],cel(c),6); ball(H,.075,cel(sk),7,5)
def crowd(n,x0,x1,y0,y1,seed=1,up=(0,0,0,1)):
    q=random.Random(seed); [person(q.uniform(x0,x1),q.uniform(y0,y1),q.uniform(.92,1.1),q.choice([CYA,MAG,LIME,ORG,YEL,PUR,WHT,RED]),q.choice(['#3a2352','#8a4a2a','#221a33','#d8a83a','#c8375a']),q.choice(['#D8A06C','#8a5a3a','#f0c8a0','#5a3a2a','#c98a58']),q.uniform(-30,30),q.choice(up)) for _ in range(n)]
def level(n,t,p,c,c2,pose='cheer',fx='grin',ex=None):
    world(p,.5); [box((-9+i*3.1,7,3),(1.1,.2,26),cel(c2,flat=True),0,(0,-24,0)) for i in range(8)]; box((.6,3.2,2.0),(20,.9,2.5),cel(c),1.8,(0,-9,0)); say(t,(1.4,2.7,2.05),1.45*min(1,17/len(t)),WHT,'plain',(0,-9,0)); say(str(n),(-4.7,2.2,3.7),3.6,WHT,'plain',(0,-9,0)); host(4.6,1.9,(3.93)+(.55 if pose=='jump' else -.02),-16,pose,fx,k=0.903,sh=False); ex and ex(); cam((0,-9,2.2),(0,2.5,2.9),34,-3)
def hatch(x,y,z,k=1,a=1):
    with at((x,y,z),(0,0,0),k): ring((0,0,0),1.15,.16,cel(YEL),16,(90,0,0),1.4); disc((0,0,.02),1.05,cel('#fff6c8',flat=True)); 
    with at((x+1.2*k,y,z),(0,55*a,0),k): cyl((1.1,0,-.05),(1.1,0,.08),1.12,cel(ORG),16,1.4); cyl((1.1,0,-.05),(1.1,0,-.12),.2,cel(CON),8)
def rain(n,seed,x=(-11,11),y=(5,16),z=(1,12),k=.7,tl=2.2,tr=(-.12,0,1)): q=random.Random(seed); [muon(q.uniform(*x),q.uniform(*y),q.uniform(*z),k*q.uniform(.75,1.2),(0,q.uniform(-18,18),q.uniform(-40,40)),tr,tl,q.randrange(2)) for _ in range(n)]
def wave3(x,y,z0,z1,c,w=.16,a=.45,ph=0): tube([(x+a*math.sin(z*1.1+ph),y,z) for z in [z0+(z1-z0)*i/22 for i in range(23)]],w,cel(c),6)
def station(x,y,z,k=1,on=(1,1,1),glow=False): tiles(x,y,z,k,on if glow else (0,0,0),14,.75,12,2.4); [cyl((x+a*k,y+b*k,z-2.2*k),(x+a*k,y+b*k,z+.4*k),.05*k,cel(CON),6) for a,b in((-1.25,.5),(1.35,.5))]
def tower(n,h=24,x=0,y=9,w=9):
    box((x,y+4,h/2-14),(w,8,h+28),cel('#2a1a5a'),1.6); [box((x+s*(w/2+.45),y+2,-12+i*1.7),(.9,.6,.5),cel(CON),.9) for s in(-1,1) for i in range(int((h+12)/1.7))]
# ---------- the circuit city: 1 mm of board is 1 unit
BRD=json.load(open(HERE+'/data/board.json')); QB=lambda p:(p[0]-39.5,46-p[1])
def circuit(hot=True,moved=True,road=True):
    world('dawn'); obj([(-42,-3,0),(42,-3,0),(42,49,0),(-42,49,0)],[(0,1,2,3)],cel('#14683c',flat=True),0,False,fix=False); box((0,23,-1),(84.5,52.5,1.9),cel('#0f4a2c'),1.4); v=[];f=[]
    def strip(t,z,w,V_,F_): a,b=QB(t['a']),QB(t['b']); d=math.dist(a,b); 
    G_={'o':([],[]),'h':([],[])}
    for t in BRD['tracks']:
        if t['layer']!=0 and t['net']!='INJ': continue
        a,b=QB(t['a']),QB(t['b']); d=math.dist(a,b)
        if d<.05: continue
        w=max(t['w'],.32)*(3.4 if t['net']=='INJ' else 1)/2; ux,uy=(b[0]-a[0])/d,(b[1]-a[1])/d; g=G_['h' if t['net']=='INJ' and hot and moved else 'o']; z=.12 if t['net']=='INJ' else .05; k=len(g[0]); g[0].extend([(a[0]-uy*w-ux*w*.5,a[1]+ux*w-uy*w*.5,z),(a[0]+uy*w-ux*w*.5,a[1]-ux*w-uy*w*.5,z),(b[0]+uy*w+ux*w*.5,b[1]-ux*w+uy*w*.5,z),(b[0]-uy*w+ux*w*.5,b[1]+ux*w+uy*w*.5,z)]); g[1].append((k,k+1,k+2,k+3))
    if road: obj(*G_['o'],cel('#d8b23a',flat=True),0,False,fix=False)
    if G_['h'][1]: obj(*G_['h'],cel(LIME,flat=True),0,False,fix=False)
    q=random.Random(3)
    for p in BRD['parts']:
        if p.get('lcsc')=='TP': continue
        w,h=p['x1']-p['x0'],p['y1']-p['y0']; c=QB((p['x'],p['y'])); r_=p['ref'][0]; H_=(min(4.5,.8+.42*math.sqrt(w*h)*q.uniform(.7,1.2)) if r_=='U' else 1.6 if r_=='J' else .45+.3*math.sqrt(w*h)); big_=w*h>9; r=r_
        if big_: box((c[0],c[1],H_/2),(w*.9,h*.9,H_),cel(tex=f'facade_{q.randrange(8)}') if r=='U' else cel(CON if r=='J' else '#3a3050'),1.0,uv=3.)
        else: box((c[0],c[1],H_/2),(w*.8,h*.72,H_),cel({'R':'#3a3050','C':'#d8a06c','L':'#7a6a9c','D':MAG}.get(r,CYA)),.6)
# ===== 1 to 12
def f1a(): world('dark'); can()() ; say('chk chk chk',(.05,.1,.42),.13,'#8a7ac8'); cam((0,-2.2,.3),(0,0,.1),40)
def f1b(): world('space'); hatch(0,3,4.4,1.5); muon(.1,2.6,1.1,1.25,(0,14,0),(-.05,0,1),2.6); say('15 KM UP',(-3.9,3,3.6),.8,CYA,'plain',(0,-8,0)); cam((0,-8,1.2),(0,3,2.2),34,2)
def f1c(): world('night'); grid(4,9,7,11,6,26,-60,6); muon(1.6,6,-4,3.2,(-50,20,20),(-.1,-.75,1),30); cam((0,-10,14),(0,24,-40),26,14)
def f1d(): world('mag',.6); muon(0,2,.2,2.1,(6,-16,10),(.3,.1,1),7,1); [tube([(x*3,9,-9),(x*3+3,9,11)],[.02,q],cel(YEL if i%2 else WHT,flat=True),4,0) for i,(x,q) in enumerate(((-3.2,.4),(-2.2,.2),(-1.2,.3),(1.3,.25),(2.2,.4),(3.1,.2)))]; say('0.0000022 s',(-2.6,1,-1.0),.7,LIME); cam((0,-6.6,.4),(0,2,.75),34,-6)
A(1,[f1a,f1b,f1c,f1d])
def f2(j):
    def f():
        street('night',3,[('f_ion',-7.5,5.4,5,14,'brick_b',9.4),('f_brem',8.6,6,4.6,14,'brick_p',8.6)]); tiles(0,3,4.9,1.15,tuple(int(i<=j) for i in range(3)),0,1.6,16,3.6); z=[4.9,3.15,1.4,-.1][j]; tube([(2.4,2.6,11),(.35-.0*j,2.4,z)],[.13,.13],cel(YEL,flat=True),6,1.2)
        if j<3: muon(.35,2.3,z+.1,.8,(0,16,0),(.2,0,1),1.2)
        else: say('?',(5.0,1.4,3.2),3.4,WHT,'tag',(0,8,0))
        cam((.4,-7.5,4.6),(.2,3,3.1),33,[-3,3,-4,0][j])
    return f
A(2,[f2(i) for i in range(4)])
def fp(k):
    def f():
        world('dawn'); ground(); block(y=26,seed=12,x0=-60,x1=60,hmin=6,hmax=16); box((0,12,9),(11,8,18),cel('#3a3050'),1.8); [box((s*5.95,9.4,1+i*1.6),(1.1,.7,.5),cel(CON),1) for s in(-1,1) for i in range(11)]; say('FPGA',(0,7.95,12),4,WHT); ball((-4.3,8.0,16.6),.4,cel(BLK),9,6,0)
        if k: tag3('$13.59',(.4,5.2,5.4),3.2,YEL,(0,-8,0))
        if k>1: say('SOLD OUT',(2.0,4.6,3.6),1.9,RED,'tag',(0,-10,0)); host(-4.2,2.6,0,14,'sad','sad',k=1.3)
        cam((0,-9,2.0),(0,8,7.2),28,5)
    return f
A(3,[fp(0),fp(1),fp(2)])
def f4(n):
    def f():
        world('night'); ground(); block(y=30,seed=22,x0=-70,x1=70,hmin=8,hmax=20); tower(0,30,-1.4,10,10.6); quad((-1.4,9.96,9.4),8.8,11,f's_tower{n}'); mural('e_accid',9.6,8.0,2.4,13,'brick_p',8.4,10.4); mural('f_ann',-12,6,4.4,14,'brick_t',8,11)
        host(4.4,2.2,0,-16,'cheer' if n==15 else 'spray','open' if n==15 else 'grin',k=1.55,holdr=None if n==15 else can())
        if n==15: graf('g_15',5.1,10.6,4.2,6,-4)
        cam((-.6,-9.5,1.6),(0.4,9,6.1),30,-5)
    return f
A(4,[f4(5),f4(10),f4(15)])
def f5a(): walls('brick_p',[('f_pair',-6.6,3.2,3.6),('g_fifteen',.2,3.5,4.2,3.9),('e_life',5.9,5.7,1.5)]); host(3.6,.6,0,-14,'skate','grin',holdr=can(),k=1.15); cam((0,-7,1.6),(0,3.5,2.7),32,-4)
def f5b(): walls('brick_b',[('f_brem',-6.4,3.6,3.4),('g_instruc',.4,3.5,4.4,3.9),('e_gamma',5.6,5.9,1.1)]); host(-3.4,.6,0,-14,'skate','open',k=1.15); cam((0,-7,1.6),(0,3.5,2.7),32,-4)
def f5c(): walls('brick_p',[('g_fifteen',-.8,4.6,3.7),('g_instructions',.5,2.1,3.1,3.88),('f_pion',-6.6,2.6,3.0),('f_decay',6.7,4.9,3.0)]); muon(4.5,1.4,4.6,.8,(0,30,0),(.5,0,1),4); host(-3.9,.2,0,10,'crouch','smirk'); cam((0,-8,2.0),(0,3.5,3.1),32,-3)
A(5,[f5a,f5b,f5c])
def f6a(): roofs('day',31,[('f_decay',-7,4.6,5,14,'brick_o',9.5),('e_gamma',5.5,3.0,2.4,15,'brick_b',10,6)]); [tube([(x,-1+i*.5,.03),(x+5,-1+i*.7,.03)],[.06,.01],cel(WHT,flat=True),4,0) for i,x in enumerate((-6.5,-7,-6.2))]; host(0,-.6,0,18,'skate','open',lean=(-8,-14,20),k=1.2); cam((1.2,-5.4,.6),(0,1,1.5),30,-7)
def f6b():
    world('day'); block(y=34,seed=31,x0=-70,x1=70,hmin=5,hmax=13,z=-2); building(2,12,9,8,8,6,0,-2,top=.99,seed=3); host(1.2,9,6.36,10,'talk','open',k=.75); rain(13,4,(-13,14),(14,26),(6,21),1.1,3)
    box((-13.5,16,10),(.3,.3,24),cel(WHT),1); [box((-12.9,16,-1+i*1.5),(1.3 if i%5==0 else .7,.3,.14),cel(WHT),.6) for i in range(16)]; [say(f'{i} km',(-10.4,16,-1+i*1.5),1.5,WHT) for i in (5,10,15)]; cam((0,-14,7),(0,14,10.5),30)
A(6,[f6a,f6b])
def f7(): world('dark'); box((-7,8,3),(15.4,.4,22),cel(PUR,flat=True),1.6,(0,-14,0)); box((8,8.4,3),(15,.4,22),cel(ORG,flat=True),1.6,(0,-14,0)); graf('e_life',-7.4,7.0,1.9,7.6); graf('e_gamma',8.2,7.6,1.3,7.6); watch(-4,4,3.7,1.5,.35,MAG); watch(4,4,3.7,1.5,-1.7,CYA); [ring((4,4.4,3.7),r,.05,cel(WHT),16) for r in(2.0,2.3)]; muon(-.6,2.6,.3,1.0,(0,24,0),(-.6,0,1),5); say('MUON',(-4,3.4,1.15),.85,WHT); say('CITY',(4,3.4,1.15),.85,WHT); say('660 m?  No.  15 km.',(1.6,1.6,.25),.85,WHT); cam((0,-8,3),(0,4,3),34)
A(7,[f7])
def f8(k):
    def f():
        world('day'); ground('road',90,-3); block(y=24,z=-3,seed=41,x0=-60,x1=60,hmin=6,hmax=14); q=random.Random(5); n=[14,14,9][k]; rain(n,5,(-9 if k<2 else -3,12),(8,18),(3,13),1.0,2.6,(-.12 if k<2 else -.6,0,1)); sun3(-7.6,14,11.4,2.3 if k else 1.8,k>0)
        if k: [wave3([0,-1.2,6.8][k]+i*1.0,8,-1,16,[MAG,CYA,LIME,YEL][i],.17,.45,i) for i in range(4)]
        if k==2: say('− a few %',(1.2,5,3.2),2.2,WHT,'tag',(0,-5,0))
        cam((0,-11,4.5),(0,12,6.6),30,[0,-3,3][k])
    return f
A(8,[f8(0),f8(1),f8(2)])
def f9(): walls('brick',[('s_map',0,4.3,8.4),('f_ann',-10.4,3.8,3.2),('e_cos',10.5,4,2)]); say('24 STATIONS',(5.2,3.8,1.0),1.0,LIME,'tag'); host(-3.6,0,0,-20,'skate','flat',holdr=can(LIME)); cam((0,-9.4,2.4),(0,4,3.7),31,-2)
A(9,[f9])
def f10a(): walls('brick',[('f_g2',-7.2,3.6,4.2),('e_dirac',7.4,4.4,1.9)]); screen((0,3.4,3.9),6.6,3.8,'snow',(0,0,0),ORG); cam((0,-8,1.6),(0,3.5,3.4),34)
def f10b(): walls('brick',[('f_g2',-7.2,3.6,4.2),('e_dirac',7.4,4.4,1.9)]); screen((0,3.4,3.9),6.6,3.8,'snow',(0,0,0),ORG); static(0,2.4,3.5,1.7,0,'grin'); cam((0,-8,1.6),(0,3.5,3.4),34,-4)
def f10c(): walls('brick',[('s_map',0,4.3,8.4)]); static(2.7,1.4,2.2,1.75,-10,'grin',2); host(-3.6,-.4,0,26,'shrug','o',lean=(-12,0,0)); cam((0,-8.4,1.7),(0,2,2.6),33,4)
A(10,[f10a,f10b,f10c])
def f11(): roofs('day',51,[('e_bethe',-1,6.4,1.7,16,'brick_t',19,8.2)],22); board3(1.6,1.6,1.65,1.12,(24,-7,6),long=True); host(-3.7,-.6,0,-20,'pointl','sad',k=1.15,lean=(-16,-10,0),ra=((.6,-.1,.3),(.9,.3,.2)),la=((.2,-.6,.2),(.9,.1,.3))); tag3('$24.08',(3.4,-.6,.95),1.5,YEL,(0,-9,0)); cam((0,-8.6,1.9),(.4,1,1.9),32,-4)
A(11,[f11])
def f12(): roofs('night',61,[('f_pair',-9.5,5.6,4.2,15,'brick_p',8)]); big('s_score0',.9,4.2,7.2,5,0,ORG,440/1280); [tube([(a,5.1,5.6),(a,5.1,16)],.07,cel(CON),5) for a in(-2.2,4)]; host(-3.5,.2,0,14,'talk','smirk'); static(4.6,1.2,1.1,.75,-22,'smug',4); cam((0,-8.6,1.9),(0,3,3.0),34,2)
A(12,[f12])
# ===== level 1
def f13a(): level(1,'FIRE THE CHIP','day',ORG,'#0f6fc0')
def f13(o,l,c,x):
    def f(): street('night',3,[('e_accid',-9.6,5.6,2.4,14,'brick_p',10,8),('f_ion',9,5.6,4.6,14,'brick_b',9)]); tiles(-1,3,4.9,1.15,o,0,1.6,16,3.6); x and tube([(1.6,2.4,11),(-1.8,2.2,-1)],.13,cel(YEL,flat=True),6,1.2); say(l,(4.6,1.5,2.9),1.5,c,'tag',(0,-5,0)); cam((.4,-7.5,4.6),(.6,3,3.1),33,-2)
    return f
A(13,[f13a,f13((0,1,0),'NOISE?',CON,0),f13((1,1,1),'MUON!',YEL,1)])
def f14(): walls('brick_o',[('f_brem',-8,3.6,3.6),('e_mass',8.4,3.4,1.7)]); box((0,3.7,2.5),(7.6,.5,3.7),cel(CYA,'#0a78b8'),1.6); box((-1.4,3.42,2.5),(.9,.03,3.6),cel('#9ff0fa',flat=True),0,(0,18,0)); box((-.2,3.42,2.5),(.35,.03,3.6),cel('#9ff0fa',flat=True),0,(0,18,0)); [box((-3.6+i*1.03,3.1,4.75),(1.03,1.3,.28),cel([RED,WHT][i%2]),1,(-24,0,0)) for i in range(8)]; box((0,3.5,5.75),(6.4,.4,1.2),cel(YEL),1.4); say('FPGA CITY',(0,3.25,5.75),.95,WHT); say('IN STOCK: 0',(.7,2.9,2.4),.9,WHT,'plate',(0,-7,0)); host(-3.4,.3,0,24,'sad','sad',k=1.12); vending(5.4,3,-8,MAG); cam((-.2,-7.6,1.8),(0,3,2.7),33,-3)
A(14,[f14])
def f15():
    roofs('acid',71,[('f_ann',-9.6,5.4,4.4,15,'brick_t',8.4)],22); chipguy(-1.9,1.4,2.55,1.75,'RP2040',mood='meh',look=(.06,.09),a=((-.5,-.2,.9),(.5,-.2,.9))); watch(-3.9,1.2,5.1,.4,1,CYA); watch(.2,1.2,5.0,.42,3,MAG); 
    with at((-1.9,1.1,5.7),(0,24,0)): box((0,0,0),(.5,.1,.95),cel(BLK)); box((0,-.06,.02),(.4,.02,.75),cel(CYA),.5)
    for i in range(8):
        x,z=2.6+(i%4)*1.25,2.9-(i//4)*1.35; on=i==5; box((x,1.8,z),(1.0,.7,.95),cel(ORG if on else '#7a7290')); [box((x-.36+.24*j,1.8,z+.56),(.12,.5,.2),cel('#3a3050'),.6) for j in range(4)]; on and eyes(x,1.38,z+.12,.55); on or [tube([(x+s*.13-.08,1.42,z+.1),(x+s*.13+.08,1.42,z+.1)],.022,cel(BLK),4,0) for s in(-1,1)]
    say('8 ns A TICK',(4.5,1.2,4.3),.75,YEL); tag3('$0.85',(-4.6,-.2,1.0),1.15,YEL,(0,-8,0)); host(1.3,-1.0,0,6,'point','grin'); cam((.2,-9,2.2),(.3,1.4,2.75),34,2)
A(15,[f15])
def f16(h,g,fx): 
    def f(): roofs('night',14,[],24); big(f's_code{h}',-3.7,3.35,6.6,3.6,10,CYA); big(f's_gate{g}',3.7,3.35,6.6,3.6,-10,LIME); host(0,-.9,0,-6 if g%2 else 8,'point' if g%2 else 'pointl',fx,k=.92); cam((0,-8.2,2.0),(0,3,2.75),32)
    return f
A(16,[f16(0,0,'flat'),f16(1,1,'open'),f16(3,3,'grin'),f16(4,4,'smirk')],'3D city, real code')
def f17(ups,hot,fx,note=None,boxes=None,hd=0):
    def f():
        roofs('dawn',18,[],24); big(f's_code{hot}',-3.9,3.5,6.4,4.4,9,CYA); [flag3(1.0+i*1.75,1.6,ups[i],[LIME,ORG,MAG][i]) for i in range(3)]; host(-.5,-.6,0,-24,'think',fx,hd=(0,0,hd))
        if boxes is not None: [box((-.1+i*.62,.4,4.25),(.52,.4,.52),cel(YEL if i<boxes else '#3a3050')) for i in range(9)]; say('DO NOTHING',(2.4,.3,4.95),.5,WHT)
        note and say(note,(2.6,.2,4.4),1.1,YEL,'tag'); cam((.3,-8.2,1.9),(.3,2,2.6),33)
    return f
A(17,[f17((0,0,0),6,'side',hd=-10),f17((0,0,0),8,'bored','NOPE',hd=-26)],'3D city, real code')
A(18,[f17((0,1,0),9,'o',None,1),f17((1,1,0),9,'flat',None,5),f17((1,1,1),9,'grin',None,9),f17((1,1,1),12,'open','1 1 1')],'3D city, real code')
def f19(i): 
    def f(): walls('brick_d',[('e_poisson',-8,4.4,1.7),('f_g2',8.2,3.8,3.8)]); quad((0,3.9,3.5),8.0,4.5,f's_venn{i}'); host(-3.9+.4*i,.4,0,18,'spray','grin',holdr=can([MAG,LIME,YEL][i])); cam((0,-7.4,2.2),(0,3.8,3.2),33,-2)
    return f
A(19,[f19(0),f19(1),f19(2)],'3D city + diagram')
def f20(i):
    def f(): roofs('night',24,[],24); big(f's_race{i}',0,4.1,8.4,4.2,0,MAG); X=[(-3.4,-3.6),(.2,-2.4),(4.4,-1.2)][i]; muon(X[0],.6,.75,.95,(0,34,60),(-1,0,.25),2.4,1); muon(X[1],-.9,.7,.8,(0,10,50),(-1,0,.2),1.0,0); say('BRIGHT',(X[0],.4,2.0),.5,YEL); say('DIM',(X[1],-1.1,1.75),.42,CYA); cam((0,-8.6,2.1),(0,3,3.0),33)
    return f
A(20,[f20(0),f20(1),f20(2)],'3D city, simulated data')
def f21a(): walls('brick',[('f_pion',-8.2,3.4,3.6),('e_pidec',8.4,3.8,1.8)]); big('s_score1',.8,3.9,6.6,3.3,0,ORG,300/1280); host(-2.9,.1,0,14,'cheer','open'); cam((0,-7.4,1.8),(0,3,2.8),33,3)
def f21b(): walls('brick',[('f_pion',-8.2,3.4,3.6),('e_pidec',8.6,4.6,1.6)]); star3((-.4,3.8,3.6),4.6,cel(LIME,flat=True),18,.72,.05,0,8); star3((-.4,3.7,3.6),3.6,cel(CYA,flat=True),16,.72,.05,.2,4); graf('g_999',-.4,3.6,4.4,3.5); static(4.4,.6,1.15,.85,-24,'sad',5); say('(in simulation)',(2.7,3.2,6.1),.6,WHT); cam((0,-7.4,1.8),(0,3.4,3.1),33,-2)
A(21,[f21a,f21b])
# ===== level 2
def f22a(): level(2,'EVERYTHING MUST GO','dawn',MAG,'#ff9550','jump','open')
def f22b():
    world('day'); ground('pave',60,0,4); q=random.Random(2)
    for s in (-1,1):
        for i in range(5):
            y=-2+i*4.2; box((s*4.6,y,2.2),(1.7,4.1,4.4),cel(MAG if s<0 else CYA)); [box((s*3.72,y,.75+j*1.3),(.12,3.8,.12),cel(WHT),.7) for j in range(3)]; [box((s*3.62,y-1.4+k*.7,1.15+j*1.3),(.3,.42,.55),cel(q.choice([YEL,LIME,ORG,PUR,'#3a3050',WHT])),.8) for j in range(3) for k in range(5)]
    say('PARTS',(0,9,5.6),1.6,YEL); box((0,9.2,5.6),(6,.2,2),cel(PUR))
    with at((.3,1.6,0),(0,0,16)): loft([[(-.7,-.55,.75),(.7,-.55,.75),(.7,.55,.75),(-.7,.55,.75)],[(-.9,-.75,1.6),(.9,-.75,1.6),(.9,.75,1.6),(-.9,.75,1.6)]],cel(CON),1.2,False); [cyl((a*.6,b*.5,.14),(a*.6+.08,b*.5,.14),.14,cel(LIME),9) for a in(-1,1) for b in(-1,1)]; [cyl((a*.6,b*.5,.2),(a*.6,b*.5,.8),.03,cel(CON),5) for a in(-1,1) for b in(-1,1)]; chip3(-.3,0,1.75,(.6,.6,.2),(20,10,20)); chip3(.4,.1,1.8,(.5,.5,.2),(-20,14,50),MAG); host(0,.9,.55,0,'skate','open',lean=(24,0,0),k=1)
    chip3(-1.9,0,3.0,(.7,.7,.22),(50,30,20)); chip3(1.9,.6,3.4,(.6,.6,.22),(20,-40,60),RED); chip3(-2.9,3,4.7,(.6,.6,.22),(70,10,60),LIME); cam((0,-5.4,1.5),(0,4,2.1),27,-7)
A(22,[f22a,f22b])
def radio3(x,y,z,k=1,rot=(0,0,0)):
    with at((x,y,z),rot,k): box((0,0,0),(1.5,.4,1.9),cel(CON),1.3); box((0,-.21,.5),(1.2,.04,.6),cel('#241b33'),.7); tube([(-.5,-.26,.35),(-.5,-.26,.65),(-.25,-.26,.65),(-.25,-.26,.35),(0,-.26,.35),(0,-.26,.65),(.25,-.26,.65),(.25,-.26,.35),(.5,-.26,.35)],.03,cel(YEL,flat=True),4,0); eyes(0,-.22,-.1,1,(0,.03),'yell'); limbs(0,0,-.1,1.05,((-.7,-.2,.9),(.7,-.2,.9)),w=.75,h=.85)
def phone3(x,y,z,k=1,rot=(0,0,0)):
    with at((x,y,z),rot,k): box((0,0,0),(1.15,.16,2.3),cel(BLK),1.3); box((0,-.09,0),(1.0,.02,1.95),cel(CYA,'#12a0c0'),.6); eyes(0,-.12,.1,1,(.04,0),'ok'); [box((a,-.11,.95-.02*0),(.02,.01,.3),cel(WHT,flat=True),0,(0,b,0)) for a,b in((-.2,40),(-.05,-30),(.1,50))]; limbs(0,0,.05,1,((-.5,-.2,1),(.7,-.3,-.7)),w=.58,h=1.05); ball((-1.0,-.12,.75),.1,cel(WHT),8,5)
def f23a(): walls('brick_y',[('f_ion',-7.6,3.7,4),('e_energy',7.6,4.6,1.7)]); radio3(1.4,.9,1.75,1.15,(0,9,-8)); [ring((1.4,1.4,2),r,.06,cel(RED),18) for r in(1.7,2.15,2.6)]; say('AAAAAAA',(2.3,1,4.75),.8,RED,'plain',(0,-10,0)); host(-2.5,.1,0,12,'ears','shut'); cam((.2,-7.4,1.7),(.2,2,2.3),34,4)
def f23b(): walls('brick_y',[('f_ion',-7.6,3.7,4),('e_energy',7.6,4.6,1.7)]); radio3(-3.7,.2,.35,.8,(0,82,0)); phone3(1.5,.9,1.95,1.12,(0,-7,-10)); star3((2.9,.7,3.7),.42,cel(LIME),5,.4,.1,.3,3); tag3('− $4.10',(3.75,.2,1.5),1.0,LIME,(0,-7,0)); host(-1.2,-.2,0,-18,'point','grin'); cam((.2,-7.4,1.7),(.2,2,2.2),34,-2)
A(23,[f23a,f23b])
def f24a(): walls('brick_t',[('e_surv',-7.8,4.2,2),('f_pair',7.9,3.7,3.8)]); [(cyl((x,1.6,0),(x,1.6,1.0),.9,cel(MAG),14),chipguy(x,1.4,2.35,1.35,'$1.53',mood='meh')) for x in(-1.9,1.9)]; cam((0,-7,1.9),(0,2,2.3),34)
def f24(i):
    def f(): walls('brick_t',[('e_surv',-8.6,4.2,2),('f_pair',8.7,3.7,3.8)]); big(f's_pwm{i}',0,3.3,[5.4,6.6,8.2][i],3.3,0,YEL); host([-3.6,-3.8,-4.3][i],.2,0,18,'think' if i<2 else 'shrug',['bored','flat','grin'][i]); i==2 and say('FLAT ENOUGH',(0,2.2,1.0),.9,LIME,'tag'); cam((0,-6.4-i*.8,1.9),(0,3,2.7),33)
    return f
A(24,[f24a,f24(0),f24(1),f24(2)],'3D city + diagram')
def f25a(): walls('brick_p',[('f_brem',-7.6,3.8,3.8),('e_schw',7.4,4.4,2.2)]); cyl((0,1.4,0),(0,1.4,1.1),1.25,cel(WHT),16,1.3); tube([(-1.1,1.4,1.35),(1.1,1.4,1.35)],[.5,.5],cel(RED),9,1.3,.6); chipguy(0,1.2,2.55,1.25,'$6.09','#c9921a','ok',legs=False); [star3((x,.8,z),.3,cel(WHT),4,.3,.05,0,1) for x,z in((-1.5,3.4),(1.6,3.6),(1.9,2.3))]; cam((0,-6.6,1.9),(0,2,2.4),34)
def f25b(): walls('brick_p',[('f_brem',-8.6,4.6,3.2),('e_schw',8.4,4.8,1.9)]); chipguy(-3.9,1.2,1.75,1.3,'$0.15','#6a6480','sad',yaw=16); tube([(-2.6+i*.12,1.0,2.2+.42*math.sin(i*1.1)) for i in range(22)],.09,cel(YEL),6); box((1.0,1.0,2.2),(1.9,1.2,1.9),cel(ORG),1.5); say('FILTER',(1.0,.36,2.2),.6,WHT); tube([(2.0,1,2.2),(5.8,1,2.2)],.09,cel(LIME),6); say('60 mV',(-1.3,.9,3.3),.75,YEL); say('0.001 PHOTON',(4.1,.9,3.0),.62,LIME); host(4.0,-.6,0,-14,'shrug','flat',k=.9); cam((.2,-7.6,2.1),(.2,2,2.3),33)
A(25,[f25a,f25b])
def f26a(): walls('brick_r',[('f_pair',6.4,4.6,3.0)]); box((0,1.4,.55),(9.6,2.6,1.1),cel('#c99056'),1.4); board3(0,1.2,1.2,1.05,(12,0,0),long=True); 
def f26a_(): f26a(); box((1.9,.8,3.0),(2.3,.12,1.7),cel(CON),1.6,(0,-10,0)); cyl((3.0,.8,3.3),(4.6,.8,3.55),.16,cel('#3a2352'),8,1.2); say('THWACK',(-2.2,.4,3.5),1.5,YEL,'tag',(0,-9,0)); cam((0,-7,2.6),(0,1.4,1.9),33,-5)
def f26b(): walls('brick_r',[('e_energy',-6.4,4.6,1.7),('f_pion',8.4,3.6,3.4)]); board3(-.1,-1.15,1.6,.86,(58,0,0)); host(0,0,0,0,'talk','open',la=((-.5,-.5,-.75),(.35,-1,.25)),ra=((.5,-.5,-.75),(-.35,-1,.25)),k=1.15); say('36 cm²',(2.5,.6,3.0),1.0,YEL,'tag',(0,-6,0)); say('was 135',(2.5,.6,2.0),.55,WHT); cam((0,-5.2,2.1),(.2,0,1.9),36,2)
A(26,[f26a_,f26b])
def f27(n):
    def f():
        street('night',27,[('f_ann',-9.6,7.2,4.4,16,'brick_b',9),('e_sqrt',9.6,7.2,2.8,16,'brick_p',9,9.4)])
        for i,(t,a,b) in enumerate((('PARTS',16.58,8.91),('BOARD',6.19,.91),('ASSEMBLY',1.32,2.40))):
            x=-6.6+i*4.4; k=.36; box((x,3,a*k/2),(1.5,1.5,a*k),cel(CON),1.4); say(f'${a:.2f}',(x,2.2,a*k+.45),.62,WHT); say(t,(x+.8,1.4,-.0+.32),.55,WHT)
            if n>i: box((x+1.7,3,b*k/2),(1.5,1.5,b*k),cel(LIME if b<a else RED),1.4); say(f'${b:.2f}',(x+1.7,2.2,b*k+.45),.62,LIME if b<a else RED)
        host(6.4,2.4,0,-20,['think','cheer','shrug'][min(n,2) if n<3 else 2],['flat','grin','o'][min(n,2)],k=.95); cam((.2,-9.4,2.9),(.3,3,2.9),33)
    return f
A(27,[f27(0),f27(2),f27(3)],'3D city, real quote')
def f28(): walls('brick_o',[('g_1222',.6,3.2,4.4),('e_accid',-8.4,3.6,2.2)]); say('$24.08',(-3.2,3.8,5.7),1.5,CON); box((-3.2,3.7,5.7),(4.6,.05,.22),cel(RED,flat=True),0,(0,-7,0)); star3((4.6,1.0,1.75),.85,cel(WHT),6,.45,.3,.26,2,1.3); eyes(4.6,.72,1.8,.7); limbs(4.6,1,1.5,.8,((-.6,-.2,.7),(.7,-.2,.9)),w=.4,h=.35); say('per tile: $6.02 → $4.07',(2.5,.0,.6),.6,WHT,'plate',(0,-4,0)); host(-3.4,.2,0,16,'point','grin'); cam((0,-7.6,1.9),(0,3,3.0),33,-2)
A(28,[f28])
def f29(): roofs('dawn',81,[],24); [board3(-4.3,1,.12+i*.2,1.15,(0,0,8)) for i in range(5)]; tag3('$33',(-4.2,.4,2.2),1.4,YEL,(0,-7,0)); [board3(2.0+(i%4)*1.75,1.6+((i//4)%2)*1.1,.12+(i//8)*.27,1.05,(0,0,(i*37)%9-4)) for i in range(100)]; tag3('$12',(4.6,.2,4.7),1.7,LIME,(0,-7,0)); host(-1.3,-.4,0,-22,'shrug','o',hd=(-14,0,0)); cam((.2,-9,2.3),(.3,1.4,2.3),33,-2)
A(29,[f29])

# ===== level 3
def f30a(): level(3,'THE MUON I INVENTED','night',PUR,'#7a2a9e','shrug','smirk')
def f30(k):
    def f():
        world('dark'); [box((0,9,-8+i*2.6),(40,.2,1.3),cel('#1a1a5a',flat=True),0) for i in range(9)]; box((0,3,-.3),(13,6,.5),cel('#3a4ad8','#1f2a8a'),1.5); box((0,6.2,2.4),(13,.4,5.4),cel('#2a38b0'),1.2)
        P=[(-5.2,.6,.35),(3.8,.6,.35),(4.6,1.4,.35),(4.6,4.4,.35),(3.8,5,.35),(-4.4,5,.35),(-5.2,4.2,.35),(-5.2,2.2,.35),(-4.4,1.7,.35),(5.6,1.7,.35)]; tube(P,.17,cel(LIME,flat=True),7,1.2); muon(-1.6,2.8,2.1,1.0,(0,24,0),(-.35,0,1),6)
        if k==0: star3((-1.2,3.2,1.6),2.3,cel('#2f7bff',flat=True),16,.6,.1,0,3); star3((-1.2,3.1,1.6),1.4,cel('#8fd0ff',flat=True),12,.6,.1,.2,4); say('13,000 PHOTONS',(2.6,1.6,4.0),.95,CYA)
        else: box((5.9,1.6,.75),(1.0,1.6,1.4),cel(CON),1.3); q=random.Random(2); [ball((5.3-i*.42,1.7-.05*i,.75+.35*abs(math.sin(i*1.7))),.13,cel(LIME,flat=True),8,5,.9) for i in range(9)]; [star3((5.6+q.uniform(-.5,.4),.5,1.9+j*.55),.28,cel(YEL,flat=True),7,.5,.05,j,j) for j in range(3)]; say('36 ARRIVE',(3.4,.4,3.3),1.0,LIME)
        cam((0,-8.2,4.0),(.4,3,1.5),33,-3)
    return f
A(30,[f30a,f30(0),f30(1)],'3D city, inside a tile','Level card. Then we are inside a tile: a blue burst, a green ring that glows, and one small black sensor at the end of it.','Arcade start sound. A soft whoomp, then snap, snap, snap','13,000 photons made and about 36 detected: Geant4 and light-transport simulation')
def f31():
    walls('brick_b',[('f_pair',-8.4,3.9,3.6),('e_poisson',8.2,5.0,1.6)]); loft([[(-4.6,.4,2.6),(-3.0,.4,2.6),(-3.0,1.8,2.6),(-4.6,1.8,2.6)],[(-5.2,-.1,3.9),(-2.4,-.1,3.9),(-2.4,2.3,3.9),(-5.2,2.3,3.9)]],cel(ORG),1.4,False); box((-3.8,1.1,1.3),(2.4,1.6,2.6),cel('#3a3050'),1.4); say('AMP',(-3.8,.25,1.4),.8,WHT); q=random.Random(5)
    for i in range(36): box((-3.8+(i%6-2.5)*.36+q.uniform(-.05,.05),1.0,4.0+(i//6)*.42),(.33,.33,.3),cel([YEL,LIME][i%2]),.7,(q.uniform(-14,14),q.uniform(-14,14),0))
    W_=[(a,1.4987-b) for a,b in json.load(open(HERE+'/data/waves.json'))['p36'] if -20<a<560][::14]; tube([(-2.4+(a+20)/560*7.4,.9,.75+b*17) for a,b in W_],.13,cel(YEL),7,1.2); box((1.3,1.1,.66),(7.6,.12,.1),cel(WHT),.6); say('36 × 5 mV = 180 mV',(1.5,.6,4.6),.72,YEL); host(3.8,-.5,0,-18,'pointl','grin',k=.95); cam((.2,-8,2.4),(0,2,2.75),33,2)
A(31,[f31],'3D city, simulated data','Thirty-six identical bricks pour into a hopper. A real curve rises out of the other side.','Brick clatter, then one clean rising note','4.9 mV per photon; pulse shape from ngspice, 36 photons')
def f32(k):
    def f(): roofs('dawn',32,[],24); big(f's_twice{k}',1.9,3.7,7.4,4.4,-6,RED if k else LIME); host(-3.6,-.2,0,16,'think' if k else 'cheer','o' if k else 'open'); k and muon(-1.5,1.2,3.2,1.5,(0,20,10),(-.3,0,1),5); cam((0,-8.4,2.1),(.2,3,3.0),33,[2,-3][k])
    return f
A(32,[f32(1)],'3D city + diagram','A monster muon slams through the shot. On the screen its pulse crosses the line, comes down, and trips over the line again.','Boom. DING. Pause. Ding','Double counting above about 130 photons, found in the ngspice simulation; the curve is a sketch of it')
def f33(k):
    def f(): roofs('acid',33,[('f_g2',-8.6,5.6,4.6,15,'brick_t',8)],22); big('s_ohm2' if k else 's_ohm1',1.0,3.4,6.8,3.4,0,CYA); host(-3.3,-.2,0,16,'spray' if k else 'think','grin' if k else 'flat',holdr=can(LIME) if k else None); k and say('CLEAN: 1 TO 300',(1.6,1.5,.95),.8,LIME,'tag'); cam((0,-8,2),(0,2.6,2.7),33,-2)
    return f
A(33,[f33(0),f33(1)],'3D city','Two labels peel off the billboard and two new ones slap on.','Tape rip. Slap. Slap','Feedback parts per channel: 33 kΩ and 2.7 pF, now 39 kΩ and 4.7 pF; clean to 300 photons in simulation')
def f34(g):
    def f(): roofs('night',34,[('f_ann',-9.4,5.4,4.4,15,'brick_p',8.4)],22); static(1.4,1.6,2.2,1.75 if g else 1.5,-6,'big' if not g else 'smug',6,g); host(-3.5,-.2,0,-150 if not g else -140,'stand','flat'); cam((0,-7.6,1.1),(0,1.5,2.5),32,[4,-5][g])
    return f
A(34,[f34(0),f34(1)],'3D city','Static on the roof edge, laughing, one size bigger. For a second it is wearing his glasses.','Laughter made of radio noise, then a beat of silence','Original character')
# ===== level 4
def f35a(): level(4,'BAD ROADS','acid','#1f8f4d','#12806a','skate','grin')
def f35b(): circuit(True,True); cam((-3,-20,40),(-1,19.5,0),36,-5)
A(35,[f35a,f35b],'3D city, real board','The camera flies up until the city turns into the real circuit board: tracks as streets, chips as blocks. One road glows: the test line.','Arcade start sound, wind, distant traffic','Part positions and tracks exported from the KiCad board; 1 mm drawn as one block. The glowing road is net INJ')
def f36(k):
    def f():
        street('dawn',36,[('f_brem',-11.4,6.4,4.6,16,'brick_o',9)]); obj([(-30,.6,.03),(30,.6,.03),(30,3.2,.03),(-30,3.2,.03)],[(0,1,2,3)],cel('#d8b23a',flat=True),0,False,fix=False); w=.28 if k else 0; tube([(-24+i*1.0,4.4+w*math.sin(i*2.1),.18+w*.5*abs(math.sin(i*1.7))) for i in range(49)],.2,cel(LIME),6,1.2)
        truck(-3.6,1.8,0,0,1.15,RED,'DATA'); truck(3.4,1.7,0,0,1.05,PUR,'CLOCK'); say('TEST LINE',(-5.4,3.9,.95),.62,LIME)
        for i,x in enumerate((-4.2,.2,4.6)):
            k and star3((x,7.4,3.6),2.0,cel(ORG,flat=True),12,.66,.1,i,i+2); loft([[(x-1.5,6,3.4),(x+1.5,6,3.4),(x+1.8,7.2,3.9),(x-1.2,7.2,3.9)],[(x-1.5,6,3.62),(x+1.5,6,3.62),(x+1.8,7.2,4.12),(x-1.2,7.2,4.12)]],cel(YEL if k else '#3a2f6a'),1.3,False); cyl((x,6.6,0),(x,6.6,3.5),.09,cel(CON),7); tube([(x,6.4,.2),(x,4.5,.2)],.12,cel(LIME),6)
        k and say('ALL THREE?!',(.4,4.8,5.9),1.4,YEL,'tag',(0,-4,0)); host(6.4,-.6,0,-24,'think' if not k else 'ears','side' if not k else 'wide',k=.9); cam((0,-8.6,2.5),(.2,4,2.6),33,[0,-6][k])
    return f
A(36,[f36(0),f36(1)],'3D city','Trucks thunder past. The test road beside them ripples, and all three tiles light at the same instant.','Diesel rumble building, then a full chord, wrong key','Simulated pickup on the earlier routing: 2.8 photons on all three channels together')
def f37a(): street('day',37,[('e_sqrt',-10,6.4,2.8,16,'brick_b',9,9),('f_ion',10,6.2,4.4,16,'brick_p',9)]); obj([(-30,.6,.03),(30,.6,.03),(30,3.0,.03),(-30,3.0,.03)],[(0,1,2,3)],cel('#d8b23a',flat=True),0,False,fix=False); tube([(-9,4,.3),(-5,3,.5),(-2.4,1,1.2),(-.8,-.2,2.2),(0,-.5,2.75),(.8,-.2,2.2),(2.4,1,1.2),(5,3,.5),(9,4,.3)],.2,cel(LIME),7,1.3); host(0,-.4,0,0,'cheer','open'); truck(4.5,2.6,0,0,.9,RED,'DATA'); cam((0,-7.4,1.6),(0,2,2.3),33,3)
def f37b(): circuit(True,True); say('2.8 → 0.01 PHOTONS',(0,-1,9),4.6,LIME,'tag',(-40,0,0)); cam((2,-20,40),(0,19,0),36,4)
A(37,[f37a,f37b],'3D city, real board','He picks the road up like a ribbon and lays it across the far side of town. Dust settles.','Rubber stretch, a slap, then birdsong','Simulated pickup on the present board: 0.01 photon')
def f38(k):
    def f(): 
        walls('brick_t',[('e_energy',0,6.7,1.3)]); 
        for i in range(k): screen((-3.5+i*3.5,3.7,3.6),3.2,3.2*1.0,'s_chan',(0,0,0),YEL); say(str(i+1),(-3.5+i*3.5,3.2,1.65),.75,WHT)
        host([-1.1,2.4,5.5][k-1],1.6,0,14 if k<3 else -20,'spray' if k<3 else 'cheer','grin',holdr=can(YEL) if k<3 else None); cam((0,-7.6,2.2),(0,3.6,3.2),33,-2)
    return f
A(38,[f38(1),f38(2),f38(3)],'3D city, real board','One channel, perfect, as a stencil. Spray. Spray. Spray. Three identical blocks.','Three sprays, three stamps, same pitch','One real channel of the board (stretched to fit), repeated; check_cells.py compares all three on every build')
# ===== level 5
def f39a(): level(5,'WHERE TO DRAW THE LINE','mag',CYA,'#ff86b4','spray','smirk')
def f39b(): street('night',39,[('f_ann',-10.6,7.2,4.6,18,'brick_p',9),('e_poisson',10.2,7.4,2.0,18,'brick_b',10,9.6)]); crowd(34,-9,9,1.5,10,4,(0,)); person(-1.6,.4,1.1,YEL,'#3a2352',yaw=6,up=1); star3((-1.6,-.1,1.75),.36,cel(WHT,flat=True),8,.5,.05,0,1); say('clap.',(-1.5,-.4,2.75),.6,WHT); host(4.0,-.8,0,24,'shrug','sideL'); cam((0,-8.4,3.0),(0,3,1.9),33,2)
A(39,[f39a,f39b],'3D city','A crowd in the street. Someone claps for no reason. Then someone else.','Arcade start sound. Clap. Silence. Clap','About a million single-photon noise pulses a second for a healthy sensor')
def f40(n):
    def f(): walls('brick_d',[('e_accid',-9.4,4.8,1.9),('f_brem',9.3,4.2,3.6)]); big(f's_noise{n}',.7,3.7,7.8,3.6,0,CYA); host(-4.5,.1,0,16,['point','point','cheer'][n-1],['flat','open','grin'][n-1]); cam((0,-7.8,2.2),(0,3,3.0),33,-1)
    return f
A(40,[f40(1),f40(2),f40(3)],'3D city, simulated data','The curves draw themselves, falling like a cliff as the line moves up. The line locks in at 10.','Three descending slides, then a clunk','SimSiPM, single-tile rates at 1, 5 and 20 million dark counts a second. Points at zero are not shown')
def robot(x,y,z,k,c,yaw,plate,pc):
    with at((x,y,z),(0,0,yaw),k): box((0,0,2.05),(.95,.7,.75),cel(c),1.3); eyes(0,-.36,2.12,.8,(0,0),'meh'); cyl((0,0,2.42),(0,0,2.75),.04,cel(CON),5); ball((0,0,2.8),.09,cel(RED),7,5); loft([rg(zz,a,b,0,10) for zz,a,b in((.55,.6,.42),(1.1,.48,.34),(1.62,.44,.32))],cel(WHT)); box((0,-.36,1.2),(.1,.1,.9),cel(c),.5); limbs(0,0,1.45,.95,((-.4,-.3,.9),(.4,-.3,.9)),w=.5,h=.85,legs=False); [cyl((s*.22,0,.55),(s*.22,0,.12),.1,cel(c),7) for s in(-1,1)]; [box((s*.22,-.1,.08),(.3,.5,.16),cel(BLK)) for s in(-1,1)]; say(plate,(0,-.3,3.3),1.1,pc,'plate')
def f41(): walls('brick_y',[('f_g2',-8.4,3.8,4),('e_accid',9.8,4.9,1.9)]); robot(-2.6,1.6,0,1.1,CYA,10,'7',WHT); robot(2.6,1.6,0,1.1,ORG,-10,'19',YEL); host(0,-.2,0,-8,'point','sad'); say('fake pairs a minute',(0,3.4,5.5),.7,WHT); say('12',(5.6,1.8,2.3),1.9,LIME,'tag',(0,-5,0)); cam((0,-7.8,2.0),(0,2,2.5),33,3)
A(41,[f41],'3D city','Two robots in lab coats argue. One holds up a 7, the other a 19. He points at the 19, miserable.','Two modems bickering','Two noise models for a sensor with 20 million dark counts a second, line at 10; almost none at 12')
# ===== boss
def oldtile(x,y,z,k=1,drip=0): 
    with at((x,y,z),(42,0,10),k): loft([[(-2.2,-1.4,zz),(2.2,-1.4,zz),(2.7,1.4,zz),(-2.7,1.4,zz)] for zz in(-.12,.12)],cel('#c9b23a'),1.5,False); [disc((a,b,.13),r_,cel('#8a6a2a',flat=True),r_*.6) for a,b,r_ in((-1,.3,.5),(.9,-.5,.34),(1.6,.6,.28),(-1.8,-.7,.22))]; [tube([(a,b,.14),(a+.8,b+.25,.14)],.025,cel(BLK),4,0) for a,b in((-.4,-.9),(.2,.7),(-2,.9))]; tube([(-1.8,-1,.14),(1.8,-1,.14),(2.1,1,.14),(-2.1,1,.14),(-1.8,-1,.14)],.05,cel(LIME,flat=True),4,0); box((2.3,-1.3,.05),(.6,.7,.45),cel(BLK))
    [ball((x+2.35*k,y-1.0*k,z-1.75-i*.6),.11+.03*i,cel(CYA,'#0a78b8'),8,5,1,(1,1,1.5)) for i in range(drip)]
def f42(): world('dark'); obj([(-60,-9,-2.6),(60,-9,-2.6),(60,40,-2.6),(-60,40,-2.6)],[(0,1,2,3)],cel('#1a1140',flat=True),0,False,fix=False); disc((0,2,-2.55),4.0,cel('#6a5ab0',flat=True),1.8); loft([[(-.9,2.6,11),(.9,2.6,11),(.9,2.7,11),(-.9,2.7,11)],[(-4.2,2.6,-2.5),(4.2,2.6,-2.5),(4.2,2.7,-2.5),(-4.2,2.7,-2.5)]],cel('#2a1f5c',flat=True),0,False); oldtile(0,1.2,2.0,1.15,4); [tube([(a,2,3.0),(a*.8,2,12)],.04,cel(CON),5) for a in(-2.2,2.4)]; host(-4.4,.2,-2.55,24,'stand','flat',hd=(-14,0,20)); cam((0,-7.6,.6),(0,2,1.2),32)
A(42,[f42],'3D city, dark','The music stops. A single tile hangs in the middle, stained and scratched. Something drips from the sensor.','All music cut. A 50 Hz hum and a drip','Tiles built for sPHENIX, which took its last collisions in February 2026')
def f43(k):
    def f():
        world(['night','dawn','mag'][k]); ground('road',60,-1); block(y=26,z=-1,seed=43,x0=-60,x1=60,hmin=5,hmax=12); z=[.8,2.0,4.05][k]; ze=[.9,2.6,4.35][k]; tube([(-9,3,z-.1),(-3,3,z),(3,3,(z+ze)/2),(9,3,ze)],.17,cel([CYA,YEL,RED][k]),7,1.4); [cyl((x,3,-1),(x,3,z-.05),.1,cel(CON),7) for x in(-6,-2,2,6)]; box((0,3.4,3.6),(22,.2,.2),cel(LIME,flat=True),1.2); say('THE LINE',(5.6,2.9,3.1 if k==2 else 4.1),.75,LIME); muon(-1.4+k*1.1,2.8,z+.95,1.05,(0,8,20),(-1,0,.1),2.4,1); say(['0.1 µA','1 µA','1.3 µA: STUCK'][k],([-4.7,-4.7,-3.0][k],2.4,5.6),[1.1,1.1,.95][k],[WHT,YEL,RED][k]); k==2 and static(5.2,4.4,.6,.95,-16,'grin',3); cam((0,-7.6,2.8),(0,3,2.9),33,[0,-3,-6][k])
    return f
A(43,[f43(0),f43(1),f43(2)],'3D city, simulated data','The signal is a skater on a rail. The rail tilts up, slowly, until it sits above the line. It stays there.','A rising tone that never resolves','ngspice: the resting level crosses the 10-photon line at about 1.3 µA of steady current')
def f44(): roofs('acid',44,[],24); big('s_code0',-3.8,3.5,6.6,4.4,8,CYA); flag3(2.4,1.0,1,RED,3.4); host(.7,-.4,0,-20,'think','bored',hat=None); [tube([(1.0+.12*i,-.6,2.35+.1*math.sin(i)),(2.4,1.0,2.9-.12*i)],.012,cel(WHT,flat=True),4,0) for i in range(5)]; [ball((.7+a,-.75,z),.05,cel('#d8cfe6',flat=True),6,4,0) for a,z in((-.2,2.35),(.22,2.28),(.05,2.42),(-.3,1.7),(.34,1.68))]; say('ALREADY UP',(4.0,.8,3.9),.9,RED,'tag',(0,-5,0)); cam((.2,-8,2),(.2,2,2.6),33,-2)
A(44,[f44],'3D city, real code','He waits for the flag to go up. It is already up. It has always been up. Dust gathers on him.','Clock tick, cricket, a cough','coinc.pio, first line of "gate": wait 1 pin 0')
def f45(): walls('brick_t',[('f_decay',-9,3.8,4),('e_mass',9,3.6,1.5)]); big('s_dash0',0,2.9,7.6,3.6,0,LIME); static(1.0,3.0,5.95,.8,-8,'smug',7); tube([(1.9,2.6,5.6),(4.2,2.4,4.9),(3.75,2.5,2.3)],[.13,.13,.08],cel(tex='snow',near=True,window=3.2),6,1.2); host(-4.6,1.4,0,18,'shrug','flat'); cam((0,-7.8,2.2),(0,3,3.4),33,2)
A(45,[f45],'3D city','A perfect dashboard. Every light is green. Muons: 0. Static reclines on top, one finger on a button.','Cheerful lobby music','New drawing; the readings are examples')
def f46(k):
    def f(): world('dawn'); ground('road',60,-1); block(y=26,z=-1,seed=46,x0=-60,x1=60,hmin=5,hmax=13); tube([(-9,3,.7),(9,3,.7)],.17,cel(YEL),7,1.4); [cyl((x,3,-1),(x,3,.6),.1,cel(CON),7) for x in(-6,-2,2,6)]; [box((s*.3,3,1.9),(.22,2.2,2.6),cel(CYA),1.4) for s in(-1,1)]; say('C',(0,1.7,3.75),1.0,CYA); tube([(2.2,3,.7),(2.2,3,-.0)]+[(2.2+.25*(-1)**i,3,-.05-i*.14) for i in range(6)],.07,cel(ORG),5); static(-3.2,3,1.95,.95,18,'sad' if k else 'smug',4); [box((-1.3,2.4,1.2+i*.6),(1.0,.12,.16),cel(WHT),.6,(0,0,0)) for i in range(3)]; muon([-1.6,2.8][k],1.6,[4.9,3.4][k],1.1,(0,40,20),(-1,0,[-.1,.55][k]),3.5,1); k and say('STILL COUNTING AT 30 µA',(1.4,1.2,5.15),.72,LIME); cam((0,-7.6,2.8),(0,3,2.7),33,[3,-3][k])
    return f
A(46,[f46(0),f46(1)],'3D city','A gate drops onto the rail. The slow push stops dead at it. A pulse leaps straight over.','Gate slam. A grunt. A whoosh','One capacitor and one resistor per channel; ngspice still counts at 30 µA')
def f47(): roofs('dawn',47,[('e_accid',-5.6,3.6,2.4,14,'brick_p',10,6.5),('f_pion',6.6,3.6,4.4,14,'brick_o',9.5,6.8)]); host(0,-1.4,0,4,'talk','side',hat='note',la=((-.5,-.4,.3),(.3,-.4,1))); cam((0,-5.0,2.0),(0,0,1.95),36,-3)
A(47,[f47],'3D city','He writes a sticky note and slaps it on his own forehead: CHECK IF STUCK.','Pen scribble, slap','Firmware warns when a comparator output stays high')
# ===== bonus
def f48a(): level('+','BONUS: EVERYTHING ELSE','day',LIME,'#4cc0ee','jump','open')
def f48b(): walls('brick_b',[('e_surv',-9,4.4,1.9),('f_ion',9.2,3.8,3.8)]); big('s_unread',.8,3.5,7.0,3.6,0,RED); host(-4.0,.1,0,14,'ears','wide'); say('3 / 17',(4.6,1.8,.9),.95,YEL,'plate',(0,-5,0)); cam((0,-7.6,2.1),(0,3,2.9),33,3)
A(48,[f48a,f48b],'3D city','Speed run. A counter spins up. Wall after wall, each with a mistake painted on it.','Double-time drums, a counter ratcheting','121 emulator checks; the pressure sensor was never read because of one leftover error')
def f49():
    street('day',49,[('f_brem',-10.4,6.6,4.6,16,'brick_t',9)]); 
    for i in range(6): 
        x=-5.2+i*1.9; c=[ORG,ORG,LIME,LIME,LIME,LIME][i]
        with at((x,1.5+.25*(i%2),1.35+.15*(i%2)),(0,8*(-1)**i,74),.95): box((0,0,0),(1.5,.8,.7),cel(c),1.3); box((.5,0,.0),(.16,.84,.74),cel(WHT),.6); 
        with at((x,.95+.25*(i%2),1.35+.15*(i%2)),(0,0,0),.8): eyes(0,0,.1,.62,(-.05,0),'ok'); limbs(0,.4,0,.9,((-.9,-.3,.2),(-.6,-.4,.7)),w=.42,h=.5)
    star3((-6.6,2.2,3.5),.1,cel(YEL),5); tube([(6.6,1.6,3.5),(3.6,1.6,3.5)],.14,cel(RED),7,1.3); tube([(3.6,1.6,3.5),(2.7,1.6,3.5)],[.38,.02],cel(RED),7,1.3,1,.98,False); say('WRONG WAY',(5.0,1.3,4.2),.8,RED,'tag'); host(-6.6,-.3,0,24,'ears','o',k=.95); cam((0,-8,2.0),(0,2,2.3),33,-3)
A(49,[f49],'3D city','A conga line of six little parts, all marching the wrong way.','Conga, slightly out of tune','Two diodes and four LEDs had reversed pin numbering in the placement file; since corrected')
def f50(k):
    def f(): roofs('night' if not k else 'day',50,[('e_schw',-8,5.0,2.6,14,'brick_p',9,7.6),('f_pair',8.4,5.2,4.2,14,'brick_o',9,8)],22); board3(.4,1.2,2.5,2.7,(70,0,8),'#1f1a2c' if not k else '#1f9f4d'); host(-3.5,-.3,0,16,'think' if not k else 'shrug','grin' if not k else 'sad'); (tag3('+ $56',(3.6,-.2,1.1),1.4,YEL,(0,-9,0)) if not k else say('FIRST FIVE: GREEN',(3.2,-.2,1.0),.75,LIME,'tag',(0,-4,0))); cam((0,-7.8,2.1),(0,1.4,2.3),33,[-3,2][k])
    return f
A(50,[f50(0),f50(1)],'3D city, real quote','The board turns black. He admires it. A cash register rings. The board turns green.','Angelic choir, cash register, record scratch','JLCPCB, 22 December 2026, five boards: $220.91 black against $165.31 green')
def f51():
    world('dawn'); ground(); block(y=40,seed=51,x0=-70,x1=70,hmin=12,hmax=26); N=['f_pion','e_gamma','f_decay','e_life','f_ion','e_surv','f_brem','e_sqrt','f_ann','e_cos','f_g2','e_dirac','f_pair','e_mass','e_poisson','e_accid','e_schw']; T_=['brick_b','brick_p','brick_o','brick_t','brick_y','brick_r','brick']
    for i,n in enumerate(N): r_=0 if i<5 else 1 if i<11 else 2; c=i-[0,5,11][r_]; m=[5,6,6][r_]; y=6+r_*6; x=(c-(m-1)/2)*(4.6+r_*.9); h=3.0; z0=r_*2.7; w=4.2+r_*.6; box((x,y,z0/2+h/2),(w,.5,z0+h),cel('#6a5a9c'),1.3); obj([(x-w/2,y-.27,0),(x+w/2,y-.27,0),(x+w/2,y-.27,z0+h),(x-w/2,y-.27,z0+h)],[(0,1,2,3)],cel(tex=T_[i%7],flat=True),0,False,[[(0,0),(w/6,0),(w/6,(z0+h)/6),(0,(z0+h)/6)]],fix=False); graf(n,x,z0+h/2+.1,2.3 if n[0]=='f' else 1.3,y-.3,maxw=w*.92)
    host(-2.8,-.4,0,6,'shrug','sad',k=1.05); say('17',(3.2,.2,2.0),2.6,YEL,'tag',(0,-6,0)); cam((0,-8.4,3.0),(0,5,3.7),33)
A(51,[f51],'3D city','The counter stops at 17. He turns to camera. Behind him, seventeen walls, all signed by him.','Ratchet stops. One cough','17 faults found and fixed, listed in the README')
# ===== final level
def f52(): world('night'); block(y=30,z=-14,seed=52,x0=-60,x1=60,hmin=6,hmax=14); building(0,4,9,6,9,3,0,-9.4,top=.99,seed=3); station(.6,3,2.0,.62,glow=True); static(0,34,13,9.5,0,'grin',2); host(-2.2,2,-.02,150,'stand','flat',k=.62); cam((0,-10.5,2.0),(0,8,4.4),32,2)
A(52,[f52],'3D city','One small station on one roof, glowing. Static fills the whole sky behind it.','Low choir of static','158 muons a minute, smallest tile shape, simulated')
def f53(k):
    def f(): roofs('dawn',53,[],24); q=random.Random(4); [tube([(x:=q.uniform(-7,7),y:=q.uniform(-1,4.5),z:=q.uniform(.5,7)),(x-.05,y,z+.8)],[.07,.01],cel(YEL),6,.8) for _ in range(34)]; big(f's_drops{k}',1.2,3.8,7.2,4.6,0,CYA); host(-3.8,-.4,0,16,['stand','shrug'][k],['flat','smirk'][k],hd=(-16,0,0)); cam((0,-8.2,2.1),(0,3,2.9),33,-2)
    return f
A(53,[f53(0),f53(1)],'3D city + diagram','Rain on a tin roof. Bars go up, one an hour, never quite level.','Rain on tin, each bar a different note','158 a minute is 9,480 an hour, give or take 97. Bars are random examples')
def f54a():
    street('day',54,[('e_sqrt',-10.8,8.4,3.2,20,'brick_p',10,11),('e_poisson',10.6,9.4,2.0,20,'brick_o',11,11.6)])
    for g,c,y,h in((lambda t:t*7.4,MAG,7.4,1),(lambda t:3.4*math.sqrt(t),CYA,3,1)):
        P=[(-5.5+11.5*t,g(t)) for t in[i/20 for i in range(21)]]; loft([[(a,y+s,b+.12) for a,b in P]+[(P[-1][0],y+s,0),(P[0][0],y+s,-.02)] for s in(0,1.7)],cel(c),1.5,False)
    say('MUONS COUNTED',(-.6,7.0,6.5),.8,WHT,'plain',(0,-33,0)); say('HOW SURE I AM',(2.2,2.6,1.3),.85,WHT); host(3.2,3.6,2.95,-8,'skate','bored',k=.95,lean=(6,4,0),sh=False); cam((0,-9,3.0),(.2,4,3.1),33,3)
def f54b(): roofs('dawn',55,[],24); big('s_wob1',1.0,3.7,7.4,4.4,0,ORG); host(-3.8,-.3,0,14,'sad','sad'); cam((0,-8.2,2.1),(0,3,2.9),33,-2)
A(54,[f54a,f54b],'3D city + diagram','Two curves built as ramps. One climbs. The other flattens out. He skates up the flat one and runs out of speed.','Wheels slowing to a stop','Counting statistics: relative wobble is 1/√N, so half the wobble needs four times the muons')
def f55(): walls('brick',[]); host(-1.6,1.2,0,150,'stand','flat',holdr=can()); big('s_score0',4.8,4.6,3.4,3.2,-10,ORG,440/1280); cam((-2.2,-4.8,1.7),(.6,3,2.7),31,-3)
A(55,[f55],'3D city','He stops. He looks at the scoreboard. He looks at the bare wall. The spray can stops rattling.','Everything drops out but wind','New drawing')
def f56(n):
    def f():
        world('dawn'); q=random.Random(1); H=grid(56,11,9,10,4,13,0,4); K=sorted(H,key=lambda a:(abs(a[0]-5)+a[1]*1.2)); [ (box((H[a][0],H[a][1],H[a][2]+1.1),(3.6,3.6,.3),cel(YEL,flat=True),1.2),box((H[a][0],H[a][1],H[a][2]+1.8),(3.6,3.6,.3),cel(YEL,flat=True),1.2),box((H[a][0],H[a][1],H[a][2]+2.5),(3.6,3.6,.3),cel(YEL,flat=True),1.2),star3((H[a][0],H[a][1]+2.4,H[a][2]+1.8),3.4,cel(ORG,flat=True),10,.6,.1,0,a[0]+a[1])) for a in K[:n]]; cam((0,-32,34),(0,34,2),32,-3)
    return f
A(56,[f56(1),f56(14),f56(99)],'3D city','Stamp. Stamp. Stamp. The little board multiplies down the street, roof after roof lighting up.','Stamps doubling in speed until they become a drum roll','New drawing')
def f57(k):
    def f():
        world('dawn'); ground('road',160,0,11,60); block(y=30,seed=57,x0=-80,x1=80,hmin=5,hmax=15); v=[];fc=[]; q=random.Random(7)
        for i in range(96):
            a=2*math.pi*i/96
            for j in range(4):
                if k and (i*7+j*3)%10<6: continue
                r0,r1=15,23; t=a+.55; y=48+j*5; er=V((math.cos(a),0,math.sin(a))); dr=V((math.cos(t),0,math.sin(t))); n=V((-dr.z,0,dr.x)); c=V((0,y,21)); b=len(v); v+=[tuple(c+er*r0+n*s+V((0,d,0))) for s in(-.12,.12) for d in(0,4.6)]+[tuple(c+er*r0+dr*9+n*s+V((0,d,0))) for s in(-.12,.12) for d in(0,4.6)]; fc+=[(b+p[0],b+p[1],b+p[2],b+p[3]) for p in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5))]
        obj(v,fc,cel(YEL),1.2,False); 
        if k: 
            for i in range(26): x,y,z=q.uniform(-26,26),q.uniform(14,34),q.uniform(9,24); [box((x,y,z+j*.62),(2.2,1.5,.18),cel([MAG,CYA,LIME][i%3]),1,(8,q.uniform(-4,4),q.uniform(-20,20))) for j in range(3)]
        host(-3.4,-1,0,150 if not k else 158,'stand' if not k else 'cheer','flat'); say('6,144 TILES' if not k else '≈ 2,000 STATIONS',(3.2,1,2.2),1.4,YEL if not k else LIME,'tag',(0,-4,0)); cam((0,-10,2.2),(0,20,10.5),29,[0,-3][k])
    return f
A(57,[f57(0),f57(1)],'3D city','A colossal ring of tiles rises behind the city, and comes apart into flocks of three.','A huge slow gong, then wings','sPHENIX inner calorimeter: 6,144 tiles, last collisions February 2026 (BNL). The ring here has fewer, bigger tiles. 6,144 / 3 = 2,048')
def f58(n,i):
    def f(): roofs(['night','night','dawn','day'][i],58,[],24); big(f's_storm{n}',.9,3.9,8.2,4.4,0,[MAG,ORG,YEL,LIME][i]); host(-4.6,-.4,0,16,['shrug','think','point','cheer'][i],['bored','flat','open','grin'][i]); [box((-1.6+(j%25)*.24,1.2,.18+(j//25)*.24),(.16,.16,.16),cel(YEL),.6) for j in range(n)]; cam((0,-8.4,2.2),(0,3,2.9),33)
    return f
A(58,[f58(1,0),f58(4,1),f58(24,2),f58(100,3)],'3D city, worked example','The same storm four times. The scribble tightens into a clean dip. The label stays on screen throughout.','Scratchy violin; more join; an orchestra in tune','Invented 3 % storm with real counting statistics: an example, not data')
def f59(k):
    def f():
        roofs('dawn',59,[('f_decay',-5.4,3.6,4.2,14,'brick_p',9.6,6.8),('e_life',5.6,3.8,2.6,14,'brick_o',9,6.6)]); host(0,-1.2,0,-6,'stand','sideL' if k else 'side',hd=(0,0,14 if not k else 10)); static(*[(1.75,-1.0,1.7),(.36,-1.25,1.86)][k],[.55,.16][k],-10,'small',2); cam((0,-5.2,1.9),(.25,0,1.85),36,[3,-2][k])
    return f
A(59,[f59(0),f59(1)],'3D city','Static shrinks, and shrinks, until it is the size of a cat. It sits on his shoulder. He lets it.','A deflating balloon, then purring made of radio noise','Original character')
# ===== the empty slot
def f60(k): 
    def f(): roofs('night',60,[('f_ann',-10.6,5.6,4.4,15,'brick_b',8)],24); big(f's_final{k}',.9,3.7,8.0,4.6,0,ORG,560/1280); [tube([(a,4.7,5.4),(a,4.7,18)],.07,cel(CON),5) for a in(-2.6,4.4)]; host(-4.4,-.2,0,16,['point','cheer'][k-1],['flat','open'][k-1]); static(-3.98,-.25,1.86,.14,-10,'small',2); cam((0,-8.4,2.0),(0,3,3.0),33,[2,-2][k-1])
    return f
A(60,[f60(1),f60(2)],'3D city','The scoreboard, final. Each line slams in with its before and after.','Four slams, four crowd hits','Listing, quote, simulation and source code, in that order')
def f61(): roofs('night',61,[],24); big('s_final3',0,3.7,8.4,4.6,0,ORG,200/1280); [tube([(a,4.7,4.5),(a,4.7,18)],.07,cel(CON),5) for a in(-3.6,3.6)]; host(-4.2,.2,0,162,'stand','flat',hd=(-14,0,0)); static(-4.6,.3,1.86,.14,170,'small',2); cam((0,-7.8,1.5),(0,3,2.6),32)
A(61,[f61],'3D city','One line left on the board. The space next to it is empty. Hold for as long as it is uncomfortable.','Chains creak. Nothing else','No board has been built or powered. This box stays blank until one counts a muon')
def f62():
    walls('brick_p',[('e_bethe',0,4.55,.95),('f_brem',-6.6,3.8,2.8),('f_g2',6.8,3.7,3.0)]); box((0,1.2,1.0),(9.4,2.4,.2),cel('#c99056'),1.5); [box((s*4.4,1.2,.45),(.25,2,.9),cel('#8a5a2a')) for s in(-1,1)]; board3(.5,.9,1.15,.62,(8,0,6)); host(-.6,2.3,0,0,'sad','flat','gog',ra=((.35,-.7,-.45),(.45,-.8,-.05)),la=((-.4,-.7,-.5),(.3,-.8,-.05))); tube([(.55,1.0,1.75),(.62,.75,1.28)],[.05,.02],cel(CON),6); tube([(.3,1.5,2.05),(.55,1.0,1.75)],.07,cel(ORG),7); star3((.62,.6,1.35),.17,cel(YEL,flat=True),8,.5,.04,0,3); cyl((3.0,1.2,1.1),(3.0,1.2,2.2),.08,cel(BLK),7); tube([(3.0,1.2,2.2),(2.0,1.0,2.7)],.07,cel(BLK),6); tube([(2.0,1.0,2.75),(1.7,.9,2.45)],[.15,.4],cel(YEL),9,1.2,1,.95,False); static(-2.9,1.0,1.42,.24,10,'small',2); [box((3.6+i*.05,1.3,1.18+i*.14),(.9,.6,.13),cel([RED,CYA,LIME][i])) for i in range(3)]; cam((0,-5.6,2.3),(0,1.5,2.05),33,-3)
A(62,[f62],'3D city','Goggles down. Soldering iron lit. A very small green board on a very large bench.','Iron hiss, a chair creak','The first five boards are green')
def f63(k):
    def f():
        if k==2: world('black'); return cam((0,-5,1),(0,0,1),40)
        roofs('dawn',63,[('f_pion',-8.8,5.2,4.6,14,'brick_o',9)],20); tiles(1.2,2.0,1.9,.7,(0,0,0),12,.75,14); [cyl((1.2+a,2.0+b,0),(1.2+a,2.0+b,2.0),.05,cel(CON),6) for a,b in((-1.0,.5),(1.4,.5))]
        k==0 and hatch(1.0,9,10.2,.9); muon(*[(1.1,8,8.6),(1.25,1.9,3.9)][k],[.8,.95][k],(0,10,0),(-.06,0,1),[1.8,7][k]); host(-3.0,.4,0,150,'stand','flat',hd=(-24,0,0)); static(-3.4,.5,1.86,.14,150,'small',2); cam((0,-8.6,1.2),(0,3,[4.6,2.7][k]),30,2)
    return f
A(63,[f63(0),f63(1),f63(2)],'3D city','Dawn. Three dark tiles on the roof. High above, a hatch opens. A yellow skater drops. Cut to black before it lands.','Birds. Clang. Rattle, rattle. Cut','New drawing')
def f64(i):
    def f():
        t=[('Georgia State University','El Alto','brick_b',LIME,ORG),('Istanbul','Nara','brick_p',CYA,YEL),('Colombo','Chacaltaya','brick_t',MAG,LIME)][i]; g=[('f_decay','e_cos'),('f_ann','e_gamma'),('f_pair','e_energy')][i]; walls(t[2],[(g[0],-6.0,2.3,2.7),(g[1],5.8,4.9,1.4)]); say(t[0],(-1.6,3.9,4.9),1.3,t[3],'tag',(0,-3,0)); say(t[1],(3.2,3.9,2.8),1.5,t[4],'tag',(0,-3,0)); host(-2.6+i*.35,.3,0,-16,'skate','grin',holdr=can()); static(1.9+i*.8,-.3,.34,.24,-24,'small',2); cam((0,-7.2,1.9),(0,3.6,2.9),33,-3)
    return f
A(64,[f64(0),f64(1),f64(2)],'3D city','Credits as fresh paint. The camera skates past wall after wall, each tagged with the name of a real station. Cat-sized Static chases the spray can.','Full track, no voice','Station names from cosmic.gsu.edu, December 2026')
_M=json.load(open(HERE+'/data/meta1.json')) if os.path.exists(HERE+'/data/meta1.json') else {}
for n,p in PAN.items():
    if str(n) in _M: m=_M[str(n)]; p.update(move=m['move'],sound=m['sound'],src=m['src'])
# ---------- cover and model sheets
def x_cover(): walls('brick_p',[('f_pair',-8.4,5.0,3.4),('g_fifteen',-1.2,5.6,4.0),('g_instructions',.6,2.9,3.5,3.88),('f_decay',8.0,5.6,3.6)]); muon(5.0,1.0,4.9,.95,(0,30,0),(.5,0,1),5); host(-3.7,-.6,0,-14,'skate','grin',holdr=can(),k=1.15); static(4.7,.4,1.25,.92,-20,'grin',4); cam((0,-8.6,2.0),(0,3.4,3.35),33,-3)
def x_cast(): world('dawn'); ground('pave',60,0,5,0); [host(-5.6+i*1.75,1,0,a,'stand',f,s,k=.98) for i,(a,f,s) in enumerate(((0,'flat','round'),(-70,'smirk','round'),(180,'flat','round'),(0,'grin','gog')))]; muon(1.9,1,1.15,.95,(0,8,0),(-.3,0,1),3); static(4.9,1.6,1.65,1.22,-12,'grin'); static(1.7,-1.1,.32,.24,0,'small',2); cam((0,-9.2,2.0),(0,1,1.75),34)
def x_face(): world('mag',.4); [(host(-1.2+i*.8,0,-1.98,0,'stand',f,s,sh=False),) for i,(f,s) in enumerate((('flat','round'),('grin','round'),('open','round'),('o','round')))]; cam((0,-3.3,.2),(0,0,.2),42)
A(0,[x_cover,x_cast,x_face])
