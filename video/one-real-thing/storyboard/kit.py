"""Sets and props shared with Fifteen Instructions."""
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
