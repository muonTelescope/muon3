"""Cel-shaded graffiti drawing kit: thick ink outlines, two flat tones per color, tilted city, spray lettering. Everything returns SVG text."""
import math,random,json
W,H=1280,720; INK='#130b20'
LIME,ORG,MAG,CYA,YEL,PUR,RED,WHT,CON='#B4EE1F','#FF6B14','#FF2F87','#12C9E8','#FFD60A','#5A2FC2','#E8262F','#FFFFFF','#C9C3D6'
def hx(c): c=c.lstrip('#'); c=c if len(c)==6 else ''.join(x*2 for x in c); return [int(c[i:i+2],16) for i in (0,2,4)]
def sh(c,k): return '#%02x%02x%02x'%tuple(int(min(255,max(0,v*k if k<1 else v+(255-v)*(k-1)))) for v in hx(c))
def mix(a,b,f): return '#%02x%02x%02x'%tuple(int(x+(y-x)*f) for x,y in zip(hx(a),hx(b)))
pt=lambda q:' '.join(f'{x:.1f},{y:.1f}' for x,y in q)
_n=[0]
def uid(): _n[0]+=1; return f'u{_n[0]}'
def G(s,x=0,y=0,k=1,rot=0,flip=False,sk=0,op=1): return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) skewX({sk}) scale({-k if flip else k} {k})"{f" opacity={chr(34)}{op}{chr(34)}" if op<1 else ""}>{s}</g>'
def P(d,f,w=6,ink=INK,x=''): return f'<path d="{d}" fill="{f}" stroke="{ink}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {x}/>'
def poly(q,f,w=6,ink=INK,x=''): return f'<polygon points="{pt(q)}" fill="{f}" stroke="{ink if w else "none"}" stroke-width="{w}" stroke-linejoin="round" {x}/>'
def R(x,y,w,h,f,s=6,ink=INK,r=0,x_=''): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{f}" stroke="{ink if s else "none"}" stroke-width="{s}" stroke-linejoin="round" {x_}/>'
def C(x,y,r,f,s=6,ink=INK,ry=None): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{ry or r:.1f}" fill="{f}" stroke="{ink if s else "none"}" stroke-width="{s}"/>'
def ln(a,b,c,d,col=INK,w=6,op=1,dash=''): return f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round" opacity="{op}" {f"stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'
def pl(q,col=INK,w=6,op=1,cap='round',dash=''): return f'<polyline points="{pt(q)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="{cap}" opacity="{op}" {f"stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'
def cel(shape,shade): i=uid(); return f'<clipPath id="{i}">{shape}</clipPath><g clip-path="url(#{i})">{shade}</g>'
def star(x,y,r,f,n=10,inn=.55,rot=0,w=6,seed=1):
    q=random.Random(seed); return poly([(x+(r if i%2==0 else r*inn)*q.uniform(.88,1.1)*math.cos(rot+i*math.pi/n),y+(r if i%2==0 else r*inn)*q.uniform(.88,1.1)*math.sin(rot+i*math.pi/n)) for i in range(2*n)],f,w)
def dots(x,y,w,h,col,step=18,r0=7,r1=1,op=.5,ax='y'):
    o=''; j=0; b=y
    while b<y+h:
        a=x+(step/2 if j%2 else 0)
        while a<x+w:
            f=(b-y)/h if ax=='y' else (a-x)/w; r=r0+(r1-r0)*f
            if r>.4: o+=f'<circle cx="{a:.0f}" cy="{b:.0f}" r="{r:.1f}"/>'
            a+=step
        b+=step*.87; j+=1
    return f'<g fill="{col}" opacity="{op}">{o}</g>'
HV='Avenir Next Condensed'
def T(x,y,s,z=40,f=WHT,a='middle',ink=INK,w=None,rot=0,sk=-10,out=None,font=HV,drop=0,wt=900):
    s=str(s).replace('&','&amp;').replace('<','&lt;'); w=z*.16 if w is None else w
    b=lambda c,sw,dx=0,dy=0,st=None: f'<text x="{dx}" y="{dy}" text-anchor="{a}" font-family="{font}" font-weight="{wt}" font-size="{z}" fill="{c}" stroke="{st or c}" stroke-width="{sw}" stroke-linejoin="round">{s}</text>'
    return f'<g transform="translate({x} {y}) rotate({rot}) skewX({sk})">'+(b(ink,w*2,drop,drop) if drop else '')+(b(out,w*3.2) if out else '')+(b(ink,w) if w else '')+b(f,0,st='none')+'</g>'
def tag(x,y,s,z=120,f=LIME,rot=-6,f2=None,drip=True,seed=1):   # sprayed lettering: ink, white halo, two-tone fill, drips
    i=uid(); q=random.Random(seed); n=len(s); w=z*.47*n; o=T(x,y,s,z,f,rot=rot,sk=-14,w=z*.17,out=WHT,drop=z*.05)
    o+=f'<g transform="translate({x} {y}) rotate({rot}) skewX(-14)"><clipPath id="{i}"><text x="0" y="0" text-anchor="middle" font-family="{HV}" font-weight="900" font-size="{z}">{s}</text></clipPath><g clip-path="url(#{i})"><rect x="{-w}" y="{-z*.36}" width="{2*w}" height="{z}" fill="{f2 or sh(f,.72)}"/><rect x="{-w}" y="{-z*.42}" width="{2*w}" height="{z*.035}" fill="#fff" opacity=".8"/></g>'
    if drip: o+=''.join(f'<path d="M{a:.0f},{z*.02:.0f} v{q.uniform(.12,.42)*z:.0f}" stroke="{f2 or sh(f,.72)}" stroke-width="{z*.045:.1f}" stroke-linecap="round"/>' for a in [q.uniform(-w*.42,w*.42) for _ in range(max(2,n//2))])
    return o+'</g>'
def arrow(q,col=ORG,w=16):
    (a,b),(c,d)=q[-2],q[-1]; t=math.atan2(d-b,c-a); hd=lambda r:[(c+r*math.cos(t),d+r*math.sin(t)),(c+r*math.cos(t+2.35),d+r*math.sin(t+2.35)),(c+r*math.cos(t-2.35),d+r*math.sin(t-2.35))]
    return pl(q,INK,w+10,cap='butt')+poly(hd(w*2.1),col,8)+pl(q,col,w,cap='butt')+poly(hd(w*1.8),col,0)
def speed(cx,cy,col=WHT,n=40,r0=330,r1=1100,op=.7,seed=2,w=9):
    q=random.Random(seed); o=''
    for _ in range(n): t=q.uniform(0,2*math.pi); a=r0*q.uniform(.9,1.5); d=q.uniform(.004,.014); o+=f'<polygon points="{cx+a*math.cos(t):.0f},{cy+a*math.sin(t):.0f} {cx+r1*math.cos(t-d):.0f},{cy+r1*math.sin(t-d):.0f} {cx+r1*math.cos(t+d):.0f},{cy+r1*math.sin(t+d):.0f}"/>'
    return f'<g fill="{col}" opacity="{op}">{o}</g>'
# ---------------------------------------------------------------- places
def sky(c,y0=0,y1=720,wob=16,seed=3):   # hard-edged color bands
    q=random.Random(seed); n=len(c); o=f'<rect width="{W}" height="{H}" fill="{c[0]}"/>'
    for i in range(1,n):
        y=y0+(y1-y0)*i/n; o+=f'<path d="M-10,{y+q.uniform(-wob,wob):.0f} L{W*.3:.0f},{y+q.uniform(-wob,wob):.0f} L{W*.62:.0f},{y+q.uniform(-wob,wob):.0f} L{W+10},{y+q.uniform(-wob,wob):.0f} V730 H-10Z" fill="{c[i]}"/>'
    return o
NIGHT=['#1b0f3b','#2c1660','#4a1f8c','#8a2a9e','#e0397f']; DAY=['#1192d8','#25b4e8','#6fd6ee','#c9f2ea']; DAWN=['#3b2a86','#8a3f9e','#f0667a','#ffb14a','#ffe07a']; ACID=['#0d5f56','#149a6c','#6fd040','#d8f04a']
def bld(x,y,w,h,c,seed=1,lit=YEL,d=26,win=True,roof=True):   # block with one shaded side, windows and roof clutter
    q=random.Random(seed); o=poly([(x+w,y),(x+w+d,y-d*.55),(x+w+d,y+h),(x+w,y+h)],sh(c,.55))+poly([(x,y),(x+d,y-d*.55),(x+w+d,y-d*.55),(x+w,y)],sh(c,1.25))+R(x,y,w,h,c)
    if win:
        n=max(2,int(w//30)); s=w/n; j=0
        while y+24+j*32<y+h-20:
            for i in range(n):
                if q.random()<.8: o+=f'<rect x="{x+i*s+s*.2:.0f}" y="{y+18+j*32:.0f}" width="{s*.6:.0f}" height="17" fill="{lit if q.random()<.42 else sh(c,.42)}"/>'
            j+=1
    if roof:
        k=q.random()
        if k<.35: o=ln(x+w*.6,y-8,x+w*.6,y-60,INK,7)+C(x+w*.6,y-62,6,RED,3)+o
        elif k<.65: o=R(x+w*.2,y-44,w*.4,40,sh(c,.8),5)+o
        elif k<.85: o=P(f'M{x+w*.25:.0f},{y-30:.0f} h{w*.36:.0f} v-26 l-{w*.18:.0f},-16 l-{w*.18:.0f},16Z',ORG,5)+ln(x+w*.3,y-30,x+w*.3,y,INK,5)+ln(x+w*.55,y-30,x+w*.55,y,INK,5)+o
    return o
def city(y=520,seed=1,pal=(PUR,'#2b3fae','#1d6fb8','#7a2fa8'),hmin=90,hmax=300,k=1.,lit=YEL,x0=-40,x1=1300):
    q=random.Random(seed); o=''; x=x0
    while x<x1: w=q.uniform(80,170)*k; h=q.uniform(hmin,hmax); o+=bld(x,y-h,w,h+400,q.choice(pal),q.randint(0,9999),lit,d=22*k); x+=w+q.uniform(-6,30)*k
    return o
def skyline(y,c,seed=1,hmin=40,hmax=190):   # flat far silhouette
    q=random.Random(seed); x=-10; d=f'M-10,730 L-10,{y}'
    while x<W+20: h=q.uniform(hmin,hmax); w=q.uniform(36,96); d+=f' L{x:.0f},{y-h:.0f} L{x+w:.0f},{y-h:.0f}'; x+=w
    return f'<path d="{d} L1300,730Z" fill="{c}"/>'
def roof(y=560,c='#6d5a8c',lip=26,tilt=0,seed=4):
    q=random.Random(seed); o=poly([(-20,y+tilt),(1300,y-tilt),(1300,760),(-20,760)],c)+poly([(-20,y+tilt),(1300,y-tilt),(1300,y-tilt+lip),(-20,y+tilt+lip)],sh(c,1.35))
    return o+''.join(f'<line x1="{640+(a-640)*.7:.0f}" y1="{y+lip+4}" x2="{640+(a-640)*1.5:.0f}" y2="730" stroke="{sh(c,.72)}" stroke-width="4"/>' for a in range(-200,1500,150))
def wall(c='#8f86a6',brick=True,seed=2):
    q=random.Random(seed); o=f'<rect width="{W}" height="{H}" fill="{c}"/>'
    if brick:
        for j in range(19):
            for i in range(12):
                if q.random()<.34: o+=f'<rect x="{i*114-(57 if j%2 else 0)}" y="{j*39}" width="108" height="33" fill="{sh(c,q.choice([.9,.94,1.07]))}"/>'
    return o
def board(x,y,w,h,f='#1a1130',fr=ORG,rot=0): return G(R(-w/2-14,-h/2-14,w+28,h+28,fr,7,r=8)+R(-w/2,-h/2,w,h,f,5)+''.join(C(a,b,5,WHT,3) for a in (-w/2-7,w/2+7) for b in (-h/2-7,h/2+7)),x,y,1,rot)
def map_(): return json.load(open('data/land.json'))
# ---------------------------------------------------------------- people
def limb(q,c,w,ink=6,sd=1):   # tube limb with a shaded edge
    (a,b),(c1,d1)=q[0],q[-1]; t=math.atan2(d1-b,c1-a)+math.pi/2*sd; ox,oy=math.cos(t)*w*.28,math.sin(t)*w*.28
    return pl(q,INK,w+2*ink)+pl(q,c,w)+pl([(x+ox,y+oy) for x,y in q],sh(c,.66),w*.44)
go=lambda p,a,l:(p[0]+l*math.sin(math.radians(a)),p[1]+l*math.cos(math.radians(a)))
SK='#D8A06C'
def skate(p,a,flip=False,c=MAG):
    s=P('M-20,-30 L16,-30 C20,-14 48,-10 52,6 L52,16 L-24,16Z',c)+P('M-20,-30 L16,-30 L18,-20 L-21,-20Z',WHT,4)+P('M-24,8 L52,8 L52,16 L-24,16Z',WHT,4)+R(-18,16,64,7,'#3a3150',4)+''.join(C(x,28,8.5,LIME,4) for x in (-10,8,26,42)); return G(s,p[0],p[1]+4,1,a,flip)
def head(m='flat',e='open',b='flat',spec='round',hat=None,blue=False):
    hair,dk,sk=('#FFE680','#1d1626',SK) if not blue else ('#8fb7d8','#16162a','#8d93b8')
    f='M-32,-30 L30,-38 C42,-12 40,12 28,34 L8,52 C-10,52 -26,38 -34,16Z'
    o=limb([(-6,40),(-10,72)],sk,24)+P('M-44,-20 C-52,-4 -48,18 -36,30 L-22,14 L-18,-38Z',dk)
    o+=P(f,sk)+cel(f'<path d="{f}"/>',f'<path d="M-40,-40 L-16,-40 C-22,0 -8,34 10,60 L-40,60Z" fill="{sh(sk,.74)}"/><path d="M-36,16 L-16,22 L-2,32 L22,26 L40,14 L30,60 L-30,60Z" fill="{dk}" opacity=".42"/>')
    o+=P('M30,-2 L42,12 L30,15',sk,4)+f'<path d="M4,20 C12,15 24,14 32,18 L33,23 C24,20 14,21 4,25Z" fill="{dk}"/>'
    o+={'flat':ln(10,33,28,31,INK,4.5),'grin':P('M4,28 L34,25 C32,42 14,46 6,38Z',WHT,4),'open':P('M8,28 L30,26 C32,46 12,50 8,38Z','#7a1230',4)+f'<path d="M12,42 C18,38 26,38 28,40 C24,47 16,47 12,42Z" fill="{MAG}"/>','o':C(20,35,7,'#7a1230',4,ry=9),'sad':P('M8,38 C14,30 24,29 30,35','none',4.5),'smirk':P('M8,32 C18,36 26,32 34,24','none',4.5)}[m]
    if spec=='shut' or e=='shut': o+=P('M-16,-6 C-10,0 -2,0 4,-5','none',5)+P('M16,-7 C22,-2 28,-3 33,-8','none',5)
    if spec=='round':
        o+=''.join(C(x,-6,r,'#fff' if e!='shut' else sk,0)+(C(x+3,-5,{'open':5,'wide':3.4,'side':5}.get(e,5),INK,0) if e!='shut' else P(f'M{x-8},-5 q8,7 16,0','none',4))+(f'<path d="M{x-r},-22 h{2*r} v{14 if e=="bored" else 0} h-{2*r}Z" fill="{sh(sk,.85)}"/>' if e=='bored' else '')+f'<circle cx="{x}" cy="-6" r="{r}" fill="none" stroke="{INK}" stroke-width="9"/><circle cx="{x}" cy="-6" r="{r}" fill="none" stroke="#FFC21A" stroke-width="4.5"/>' for x,r in ((-6,14),(25,13)))+ln(8,-8,12,-8,'#FFC21A',4)
    if spec=='gog': o+=P('M-26,-22 L42,-26 L44,2 C34,12 20,8 14,2 C8,10 -10,14 -24,6Z',ORG)+P('M-18,-15 L36,-19 L37,-2 C30,5 20,2 14,-5 C6,4 -8,6 -18,0Z',CYA,4)+poly([(-10,-14),(2,-15),(-6,2),(-14,0)],WHT,0)
    by={'flat':(0,0),'up':(-9,-9),'mad':(5,-5),'sad':(-7,3),'one':(0,-12)}[b]; o+=ln(-18,-26+by[0],6,-25+(by[1] if b=='mad' else by[0]*.6 if b!='sad' else -9),dk,6)+ln(17,-27+(by[0] if b!='one' else -10) if b!='mad' else -21,36,-28+(by[1] if b!='mad' else -4),dk,6)
    o+=P('M-40,-30 C-52,-56 -30,-84 6,-86 C22,-98 50,-92 60,-74 C78,-70 82,-44 66,-26 C64,-38 56,-44 48,-46 C52,-34 48,-24 42,-20 C38,-34 26,-42 14,-40 C-2,-24 -20,-24 -40,-30Z',hair)
    o+=f'<path d="M-34,-34 C-14,-30 0,-34 12,-46 C30,-52 48,-52 62,-34 C64,-60 50,-60 34,-60 C10,-60 -10,-44 -34,-34Z" fill="{sh(hair,.76)}"/>'+P('M-14,-66 C6,-76 26,-78 42,-70','none',4)+P('M4,-52 C18,-60 36,-62 52,-54','none',4)
    o+=P('M-44,-46 C-30,-42 -14,-40 0,-44 L-12,-20 L-30,-4 L-44,-14Z',dk,5)
    o+=P('M-42,-34 C-40,-104 34,-112 44,-88','none',18)+P('M-42,-34 C-40,-104 34,-112 44,-88','none',9,ink=CYA if not blue else '#667')+C(-36,-6,19,CYA if not blue else '#667',6,ry=22)+C(-36,-6,10,INK if blue else MAG,4,ry=12)
    if hat=='note': o+=G(R(-34,-24,68,46,YEL,5)+T(0,-3,'CHECK IF',17,INK,w=0,sk=0)+T(0,16,'STUCK',19,RED,w=0,sk=0),14,-44,1,-7)
    return o
def fig(x,y,k=1,lean=0,hd=0,la=(-30,-20),ra=(30,20),ll=(-8,-4),rl=(10,4),fl=0,fr=0,wind=10,hold='',hr=0,holdl='',flip=False,blue=False,hx_=0,**h):
    """Feet at (x,y) for a standing pose. la/ra: shoulder and elbow angles, 0 hangs down, positive to the right. ll/rl: hip and knee. wind: how far the coat tails swing (positive to the left)."""
    coat,pk,kh,sr=('#1c1626',MAG,'#7a6a3e','#F2EFE6') if not blue else ('#1b2140','#4a6ab8','#4a5270','#c9d2e6')
    legs=max(go(go((0,0),ll[0],78),ll[1],78)[1],go(go((0,0),rl[0],78),rl[1],78)[1])
    hip=(0,-legs-36); s=lambda a,l,p=hip:go(p,180-lean+a,l); nk=go(hip,180-lean,112); L_=(nk[0]-34*math.cos(math.radians(lean)),nk[1]+12-34*math.sin(math.radians(lean))); R_=(nk[0]+34*math.cos(math.radians(lean)),nk[1]+12+34*math.sin(math.radians(lean)))
    leg=lambda a,ft,dx,sd:(lambda j,kn:(limb([j,kn,(kn[0]+78*math.sin(math.radians(a[1])),kn[1]+78*math.cos(math.radians(a[1])))],kh,30,sd=sd)+skate((kn[0]+78*math.sin(math.radians(a[1])),kn[1]+78*math.cos(math.radians(a[1]))),ft)))((hip[0]+dx,hip[1]),go((hip[0]+dx,hip[1]),a[0],78))
    def arm(j,a,sd):
        e=go(j,a[0],60); hnd=go(e,a[1],56); cu=go(e,a[1],40); return limb([j,e,cu],coat,29,sd=sd)+pl([go(e,a[1],14),go(e,a[1],22)],pk,29,cap='butt')+C(*hnd,14,SK if not blue else '#8d93b8'),hnd
    al,hl=arm(L_,la,1); ar,hrn=arm(R_,ra,1)
    t=lambda f,dx,dy:(hip[0]+f+dx,hip[1]+dy)
    tails=poly([(hip[0]-30,hip[1]-20),(hip[0]+30,hip[1]-20),t(44,-wind*1.2,66),t(26,-wind*1.8,92),t(4,-wind*1.3,58),t(-20,-wind*2.2,104),t(-52,-wind*2.4,78)],coat)
    sp=lambda q,sd,n:''.join((lambda r_,a,b:f'<path d="M{a:.0f},{b:.0f} l{r_.uniform(4,12):.0f},{r_.uniform(-14,-4):.0f} l{r_.uniform(4,12):.0f},{r_.uniform(4,12):.0f} l{r_.uniform(-6,6):.0f},{r_.uniform(8,20):.0f} l{r_.uniform(-14,-6):.0f},{r_.uniform(-6,4):.0f}Z" fill="{pk}"/>')(random.Random(sd+i),*q(random.Random(sd+90+i))) for i in range(n))
    tq=[(hip[0]-30,hip[1]-20),(hip[0]+30,hip[1]-20),t(44,-wind*1.2,66),t(26,-wind*1.8,92),t(4,-wind*1.3,58),t(-20,-wind*2.2,104),t(-52,-wind*2.4,78)]
    tails+=cel(f'<polygon points="{pt(tq)}"/>',sp(lambda r_:(hip[0]+r_.uniform(-60,30)-wind,hip[1]+r_.uniform(0,90)),5,9))
    b=[(L_[0]-8,L_[1]-10),(nk[0]-12,nk[1]-4),(nk[0]+14,nk[1]-4),(R_[0]+8,R_[1]-10),(hip[0]+33,hip[1]+6),(hip[0]-33,hip[1]+6)]
    vx=(hip[0]+4,hip[1]-24); body=poly(b,sr)+cel(f'<polygon points="{pt(b)}"/>',poly([(nk[0]-60,nk[1]-20),(nk[0]-12,nk[1]-4),(vx[0]-14,vx[1]+40),(hip[0]-60,hip[1]+20)],coat,5)+poly([(nk[0]+70,nk[1]-20),(nk[0]+22,nk[1]-4),(vx[0]+16,vx[1]+40),(hip[0]+70,hip[1]+20)],coat,5)+sp(lambda r_:(L_[0]+r_.uniform(-6,16),L_[1]+r_.uniform(0,96)),31,6)+sp(lambda r_:(R_[0]+r_.uniform(-12,2),R_[1]+r_.uniform(0,96)),52,6)+''.join(C(nk[0]+(vx[0]-nk[0])*f+4,nk[1]+30+(vx[1]-nk[1])*f,2.6,INK,0) for f in (.15,.45,.75)))+poly(b,'none')
    col=poly([(nk[0]-14,nk[1]-8),(nk[0]+3,nk[1]+24),(nk[0]-22,nk[1]+26),(nk[0]-28,nk[1]+2)],WHT if not blue else sr,5)+poly([(nk[0]+16,nk[1]-8),(nk[0]+5,nk[1]+24),(nk[0]+30,nk[1]+22),(nk[0]+34,nk[1]+0)],WHT if not blue else sr,5)
    H_=G(head(blue=blue,**h),nk[0]+8+hx_,nk[1]-58,1,lean*.4+hd)
    return G(al+(G(holdl,*hl,1,0) if holdl else '')+tails+leg(ll,fl,-14,1)+leg(rl,fr,14,1)+body+H_.replace('<g ','<g ',1)+col+(G(hold,*hrn,1,hr) if hold else '')+ar,x,y,k,0,flip)
CAN=R(-12,-46,24,52,MAG,5,r=3)+R(-12,-30,24,12,WHT,0)+R(-7,-58,14,12,CON,4)+C(10,-54,3,INK,0)
def mu(x,y,k=1,rot=0,trail=(0,-1),n=1,flip=False,tl=420):   # the muon: a skater made of light
    a,b=trail; o=''.join(f'<polygon points="{-26+i*13},{-20} {26-i*13+0},{-20} {a*tl*(1+.25*i)+8-i*4:.0f},{b*tl*(1+.25*i):.0f}" fill="{c}"/>' for i,c in enumerate((ORG,YEL,WHT))); Y2='#FFF27A'
    L=lambda q:pl(q,INK,30)+pl(q,Y2,18)
    f=L([(-4,-64),(-40,-84),(-58,-120)])+L([(-8,-10),(-40,16),(-26,52)])+L([(8,-10),(34,18),(66,28)])+poly([(-20,-74),(20,-76),(18,-4),(-18,-4)],Y2)+poly([(-20,-74),(-6,-74),(-8,-4),(-18,-4)],ORG,0)+L([(6,-64),(44,-52),(70,-78)])+C(4,-104,34,Y2)+P('M-30,-104 C-32,-150 40,-152 38,-104Z',MAG)+T(4,-114,'μ',34,WHT,w=5,sk=0,font='STIX Two Text',wt=700)+P('M-4,-104 L38,-106 L36,-90 L0,-88Z',INK,3)+f'<path d="M4,-101 l26,-2" stroke="{CYA}" stroke-width="5"/>'+''.join(G(R(-20,-8,44,16,WHT,5,r=5)+''.join(C(i,14,7,CYA,4) for i in (-10,2,14)),u,v,1,r_) for u,v,r_ in ((-24,58,14),(76,30,-22)))
    return G(o+f,x,y,k,rot,flip)
def static(x,y,k=1,mood='grin',seed=1,glasses=False,flip=False,arms=True):   # television snow with teeth
    q=random.Random(seed); n=26; pts=[((150 if i%2 else 118)*q.uniform(.86,1.12)*math.cos(i*2*math.pi/n)*1.12,(150 if i%2 else 118)*q.uniform(.86,1.12)*math.sin(i*2*math.pi/n)) for i in range(n)]
    sn=''.join(f'<rect x="{q.randrange(-190,180,10)}" y="{q.randrange(-180,180,8)}" width="{q.choice([10,20,30])}" height="8" fill="{q.choice(["#fff","#fff","#b8b4c8","#5c5670","#1a1424"])}"/>' for _ in range(520))
    o=''
    if arms: o+=''.join(pl(z,INK,44)+pl(z,'#8d87a0',30)+pl(z,'#e8e6f0',30,cap='butt',dash='7 9') for z in ([(-110,20),(-190,-30),(-170,90),(-215,140)],[(110,20),(200,-20),(180,80),(230,130)]))
    o+=poly(pts,'#8d87a0',12)+cel(f'<polygon points="{pt(pts)}"/>',sn)+poly(pts,'none',9)
    ey=lambda a,b,r:C(a,b,r,WHT,7)+C(a+(6 if mood!='sad' else 0),b+4,r*.42,RED if mood!='small' else INK,0)
    o+=ey(-46,-38,34)+ey(44,-46,26)
    if mood in('grin','big'): o+=poly([(-90,22),(-60,34),(0,40),(60,30),(94,8),(70,72),(10,92),(-54,78)],INK,7)+''.join(poly([(-78+i*26,30+(4 if i in(2,3) else 0)),(-54+i*26,32+(4 if i in (2,3) else 0)),(-66+i*26,58)],WHT,0) for i in range(6))+''.join(poly([(-52+i*24,80),(-30+i*24,84),(-41+i*24,60)],WHT,0) for i in range(4))+ln(-80,-84,-22,-66,INK,11)+ln(20,-80,70,-92,INK,11)
    elif mood=='smug': o+=P('M-60,40 C-20,70 40,64 76,20','none',11)+ln(-80,-66,-14,-66,INK,11)+ln(18,-72,72,-72,INK,11)
    elif mood=='sad' : o+=P('M-40,60 C-14,34 24,34 46,54','none',11)
    elif mood=='small': o+=P('M-22,40 C-12,54 0,54 6,42 C12,54 26,52 32,38','none',9)
    if glasses: o+=''.join(f'<circle cx="{a}" cy="{b}" r="{r}" fill="none" stroke="{INK}" stroke-width="18"/><circle cx="{a}" cy="{b}" r="{r}" fill="none" stroke="#FFC21A" stroke-width="9"/>' for a,b,r in ((-46,-38,42),(48,-44,38)))+ln(-4,-44,10,-46,'#FFC21A',9)
    return G(o,x,y,k,0,flip)
def tile3(x,y,k=1,on=(0,0,0),lab=False,w=250):   # three billboards, one above the other
    o=''
    for i in range(3):
        b=i*120; c=YEL if on[i] else '#2b2152'; q=[(-w/2,b),(w/2,b),(w/2+60,b-46),(-w/2+60,b-46)]; o+=(star(30,b-22,w*.72,WHT,14,.72,w=0,seed=i)+star(30,b-22,w*.62,ORG,14,.7,w=0,seed=i+4) if on[i] else '')+poly([(-w/2,b),(w/2,b),(w/2,b+18),(-w/2,b+18)],sh(c,.6))+poly([(w/2,b),(w/2+60,b-46),(w/2+60,b-28),(w/2,b+18)],sh(c,.45))+poly(q,c)+(pl([(-w/2+36,b-12),(w/2-20,b-12),(w/2+16,b-34),(-w/2+70,b-34),(-w/2+36,b-12)],LIME,6))
        if lab: o+=T(-w/2-30,b-4,'ABC'[i],44,WHT)
    return G(o,x,y,k)
def chip(x,y,w=200,h=200,s='',c='#241a38',z=40,legs=8,face=None,k=1,rot=0):
    o=''.join(R(-w/2-20,-h/2+14+i*(h-28)/(legs-1)-6,24,12,CON,4)+R(w/2-4,-h/2+14+i*(h-28)/(legs-1)-6,24,12,CON,4) for i in range(legs))+R(-w/2,-h/2,w,h,c,8,r=6)+cel(f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}"/>',poly([(-w/2,-h/2),(w/2,-h/2),(-w/2,h/2)],sh(c,1.18),0))+C(-w/2+22,-h/2+22,8,sh(c,.5),3)+(T(0,h/2-20,s,z,WHT) if s else '')
    if face: a=h*.02; o+=C(-w*.17,-a-h*.1,w*.11,WHT,5)+C(w*.17,-a-h*.1,w*.11,WHT,5)+C(-w*.15,-a-h*.08,w*.045,INK,0)+C(w*.19,-a-h*.08,w*.045,INK,0)+{'ok':P(f'M{-w*.12},{h*.1} Q0,{h*.2} {w*.12},{h*.1}','none',6),'meh':ln(-w*.1,h*.13,w*.1,h*.13,INK,6).replace(INK,WHT),'yell':C(0,h*.15,w*.12,RED,5)}[face].replace(f'fill="none" stroke="{INK}"',f'fill="none" stroke="{WHT}"')
    return G(o,x,y,k,rot)
def price(x,y,s,k=1,rot=-8,c=YEL,sold=None): n=len(s); w=40+n*30; return G(P(f'M{-w/2-34},0 L{-w/2},-40 H{w/2} V40 H{-w/2}Z',c,7)+C(-w/2-8,0,8,INK,0)+T(4,19,s,56,INK,w=0,sk=-6)+(G(R(-100,-26,200,52,RED,6)+T(0,17,sold,44,WHT,w=0),30,66,1,-9) if sold else ''),x,y,k,rot)
def score(rows,x=640,y=300,k=1,ch=True,hl=None):   # the hanging scoreboard
    n=len(rows); h=70+n*78; o=(''.join(ln(a,-h/2-10,a,-900,'#8d87a0',10,dash='14 9') for a in (-280,280)) if ch else '')+R(-400,-h/2,800,h,'#1a1130',10,ink=INK,r=12)+R(-386,-h/2+14,772,h-28,'none',5,ink=ORG,r=8)
    for i,r in enumerate(rows):
        b=-h/2+88+i*78; o+=T(-350,b,r[0],46,WHT if hl!=i else YEL,'start',w=0)+(T(350,b,r[1],58,r[2] if len(r)>2 else LIME,'end',w=0) if r[1]!='' else R(150,b-46,206,58,'none',4,ink=WHT,x_='stroke-dasharray="12 10"'))
    return G(o,x,y,k)
def panel(q,c=YEL): return poly(q,c,8)
def level(n,t,c=MAG,c2=YEL): return f'<rect width="{W}" height="{H}" fill="{c}"/>'+dots(-10,-10,1300,380,sh(c,.6),26,11,1,.6)+poly([(-20,470),(1300,250),(1300,520),(-20,740)],INK,0)+poly([(-20,450),(1300,230),(1300,500),(-20,720)],c2,8)+T(110,330,n,300,WHT,'start',rot=-9,w=34,drop=14)+T(700,520,t,104,INK,rot=-9.5,w=0)
def frame(s,tone=None): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><clipPath id="pg"><rect width="{W}" height="{H}"/></clipPath></defs><g clip-path="url(#pg)">{s}</g></svg>'
