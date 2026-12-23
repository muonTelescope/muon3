import math,random,json,csv
PINK,BLK,GOLD,YEL,BLUE='#E8305A','#17171b','#D9A441','#FFC928','#4FB3FF'
W,H=1280,720
def sh(c,k):
    c=c.lstrip('#'); c=c if len(c)==6 else ''.join(x*2 for x in c); r=[int(c[i:i+2],16) for i in (0,2,4)]; r=[int(min(255,max(0,v*k if k<1 else v+(255-v)*(k-1)))) for v in r]; return '#%02x%02x%02x'%tuple(r)
def st(fill,edge=1.18,w=1.6): return f'fill="{fill}" stroke="{sh(fill,edge)}" stroke-width="{w}" stroke-linejoin="round"'
def P(d,fill,edge=1.18,w=1.6,extra=''): return f'<path d="{d}" {st(fill,edge,w)} {extra}/>'
def poly(pts,fill,edge=1.18,w=1.6,extra=''): return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" {st(fill,edge,w)} {extra}/>'
def rough(pts,amp=2,seed=1,n=6):
    r=random.Random(seed); o=[]
    for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]):
        for k in range(n): f=k/n; o.append((a+(c-a)*f+r.uniform(-amp,amp),b+(d-b)*f+r.uniform(-amp,amp)))
    return o
def R(x,y,w,h,fill,amp=1.2,seed=1,**k): return poly(rough([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],amp,seed),fill,**k)
def C(x,y,r,fill,ry=None,seed=1,amp=.02,**k):
    ry=ry or r; q=random.Random(seed); n=30; return poly([(x+r*(1+q.uniform(-amp,amp))*math.cos(t*2*math.pi/n),y+ry*(1+q.uniform(-amp,amp))*math.sin(t*2*math.pi/n)) for t in range(n)],fill,**k)
def ln(x1,y1,x2,y2,c='#fff',w=3,dash='',op=1): return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" {f"stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""} opacity="{op}"/>'
def pl(pts,c='#fff',w=3,op=1,fill='none',dash=''): return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" opacity="{op}" {f"stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'
def dot(x,y,r,c,op=1): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" opacity="{op}"/>'
def esc(s): return str(s).replace('&','&amp;').replace('<','&lt;')
def T(x,y,s,size=30,c='#222',a='middle',f='Avenir Next Condensed',w=600,it=False,rot=0,op=1): return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" font-weight="{w}" fill="{c}" text-anchor="{a}" opacity="{op}" {"font-style=%sitalic%s"%(chr(34),chr(34)) if it else ""} {f"transform={chr(34)}rotate({rot} {x} {y}){chr(34)}" if rot else ""}>{s if "<tspan" in str(s) else esc(s)}</text>'
def M(x,y,s,size=36,c='#fff',a='middle',it=True,**k): return T(x,y,s,size,c,a,'STIX Two Text',400,it,**k)
def G(s,x=0,y=0,k=1,rot=0,flip=False,d=0,op=1): return f'<g transform="translate({x} {y}) rotate({rot}) scale({-k if flip else k} {k})" {f"filter={chr(34)}url(#s{d}){chr(34)}" if d else ""} opacity="{op}">{s}</g>'
def L(s,d=2): return f'<g filter="url(#s{d})">{s}</g>'
def img(h,x,y,w,hh,par='xMidYMid slice'): return f'<image href="{h}" x="{x}" y="{y}" width="{w}" height="{hh}" preserveAspectRatio="{par}"/>'
DEFS='<defs>'+''.join(f'<filter id="s{i}" x="-20%" y="-20%" width="140%" height="145%"><feDropShadow dx="{a}" dy="{b}" stdDeviation="{c}" flood-color="#000" flood-opacity="{o}"/></filter>' for i,a,b,c,o in ((1,1,2,1.5,.35),(2,3,5,4,.38),(3,6,10,8,.42)))+'''<filter id="glow" filterUnits="userSpaceOnUse" x="-3000" y="-3000" width="7000" height="7000"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><filter id="blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="14"/></filter></defs>'''
def glow(s): return f'<g filter="url(#glow)">{s}</g>'
def svg(b): return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{DEFS}{b}</svg>'
# ---------------------------------------------------------------- puppets (origin: feet centre, about 330 tall)
def mouth(k,y=26,c='#7a2f2b'):
    return {'smile':P(f'M-13,{y-2} Q0,{y+13} 13,{y-2} Q0,{y+4} -13,{y-2}Z',c,1,0),'flat':ln(-10,y,10,y,c,3),'open':C(0,y+3,9,c,8,edge=1,w=0)+P(f'M-7,{y-1} L7,{y-1} L6,{y+2} L-6,{y+2}Z','#fff',1,0),'o':C(0,y+2,5.5,c,7,edge=1,w=0),'frown':f'<path d="M-11,{y+5} Q0,{y-5} 11,{y+5}" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round"/>','grin':P(f'M-16,{y-4} Q0,{y+20} 16,{y-4}Z',c,1,0)+P(f'M-14,{y-3} L14,{y-3} L11,{y+2} L-11,{y+2}Z','#fff',1,0)}[k]
def eyes(k='open',x=16,y=-7,look=0):
    if k=='shut': return ''.join(f'<path d="M{s*x-7},{y} Q{s*x},{y+6} {s*x+7},{y}" fill="none" stroke="#1a1210" stroke-width="2.6"/>' for s in (-1,1))
    r=8.5 if k=='wide' else 7; return ''.join(C(s*x,y,r,'#fff',r*(.95 if k!='bored' else .55),edge=.9,w=.6)+dot(s*x+look,y+(0 if k!='bored' else 1),4.3 if k!='wide' else 3.2,'#1f1410')+dot(s*x+look+1.5,y-1.6,1.2,'#fff') for s in (-1,1))
def brows(k,c,x=17,y=-24,w=5):
    a={'flat':(0,0),'up':(-6,-6),'angry':(-3,5),'sad':(4,-4),'one':(0,0)}[k]; o=''
    for s in (-1,1): dy=-8 if (k=='one' and s==1) else 0; o+=ln(s*(x+10),y+a[0]+dy,s*(x-9),y+a[1]+dy,c,w)
    return o
SK='#C68A5E'
def head_s(m='smile',e='open',b='flat',specs='round',hat=False,look=0):
    HB,HD,DK='#EBD28C','#CFAE5E','#2a1d18'; o=''
    o+=P('M-20,-58 C-66,-54 -72,4 -66,44 L-58,40 L-56,58 L-46,46 L-40,60 L-30,40 L-26,-20Z',HD)   # long back hair
    o+=P('M-15,40 L-17,64 L0,99 L17,64 L15,40Z',sh(SK,.88))
    o+=P('M30,-6 C44,-14 48,6 36,14Z',SK)
    o+=P('M-37,-28 C-40,18 -28,48 0,54 C28,48 40,18 37,-28 C32,-60 -32,-60 -37,-28Z',SK)
    o+=P('M-37,6 C-37,36 -22,56 0,57 C22,56 37,36 37,6 C34,24 28,32 17,35 C10,38 -10,38 -17,35 C-28,32 -34,24 -37,6Z','#5b3c2d',1.05,.6,'opacity=".62"')   # stubble
    o+=P('M-15,18 C-8,12 8,12 15,18 L13,21 C6,17 -6,17 -13,21Z',DK,1,0)
    o+=P('M-9,25 L9,25 L7,34 L-7,34Z',SK,1,0,'opacity=".0"')+P('M-3,3 Q-8,12 0,12 Q8,12 5,8',sh(SK,.8),1,0)
    o+=eyes(e,look=look)+brows(b,DK)+mouth(m)
    o+=P('M14,-56 C34,-54 44,-34 42,-2 L36,-4 C36,-20 32,-32 22,-40Z',DK)   # undercut
    o+=P('M22,-48 C8,-72 -34,-70 -46,-40 C-58,-14 -54,16 -58,48 L-49,38 L-46,54 L-39,36 C-36,8 -34,-14 -18,-30 C-4,-42 10,-44 24,-42Z',HB)   # swept front
    o+=pl([(12,-52),(-14,-48),(-34,-28),(-44,6),(-48,34)],HD,1.8)+pl([(6,-58),(-22,-54),(-44,-26),(-50,10)],'#F6E7B8',1.6)
    if specs=='round': o+=''.join(f'<circle cx="{s*16.5}" cy="-6" r="14.5" fill="#fff" fill-opacity=".12" stroke="{GOLD}" stroke-width="3"/>' for s in (-1,1))+ln(-3,-8,3,-8,GOLD,3)+ln(31,-8,38,-9,GOLD,2.6)
    if specs=='aviator': o+=''.join(P(f'M{x-15},-16 L{x+14},-16 C{x+16},6 {x+6},10 {x-2},9 C{x-12},8 {x-16},-4 {x-15},-16Z','#26282b',1,0)+f'<path d="M{x-15},-16 L{x+14},-16 C{x+16},6 {x+6},10 {x-2},9 C{x-12},8 {x-16},-4 {x-15},-16Z" fill="none" stroke="{GOLD}" stroke-width="2.6"/>'+ln(x-9,-11,x-3,-2,'#6d7276',2.4) for x in (-17,17))+ln(-4,-14,4,-14,GOLD,2.6)
    if hat: o+=P('M-34,-50 C-34,-100 34,-100 34,-50Z',BLK,1.5)+P('M-86,-38 C-60,-62 60,-62 88,-36 C60,-48 -56,-50 -86,-38Z',BLK,1.6)+R(-35,-57,70,8,'#3a3a40',.6)
    return o
def head_v(m='flat',e='open',b='flat',look=0,specs=1):
    S='#7A4A32'; o=C(0,-62,22,'#2b2a2e',18,3)+ln(-30,-78,26,-52,'#E9B83B',5)+dot(26,-52,3.4,'#E98')
    o+=C(0,-14,47,'#2b2a2e',50,4)+P('M-14,40 L-16,74 L16,74 L14,40Z',sh(S,.85))+P('M-35,-26 C-38,18 -24,50 0,54 C24,50 38,18 35,-26 C30,-54 -30,-54 -35,-26Z',S)
    o+=P('M-38,-20 C-34,-52 0,-50 4,-50 C28,-52 38,-34 38,-18 C28,-34 10,-40 2,-40 C-12,-42 -30,-34 -38,-20Z','#2b2a2e')+pl([(-32,-32),(-14,-45),(4,-47)],'#b9b6b2',4)
    o+=P('M-3,3 Q-7,11 0,11 Q7,11 4,7',sh(S,.8),1,0)+eyes(e,look=look)+brows(b,'#241c1a',w=3.6)+mouth(m,27,'#8e3140')
    if specs: o+=''.join(f'<rect x="{x-14}" y="-15" width="28" height="18" rx="4" fill="#fff" fill-opacity=".14" stroke="#2D6F7E" stroke-width="3.4"/>' for x in (-17,17))+ln(-3,-9,3,-9,'#2D6F7E',3)
    return o
def head_r(m='grin',e='open',b='up',look=0):
    S='#F0C3A0'; HR='#C8472B'; o=''
    for i,(x,y,r) in enumerate(((-40,-20,26),(40,-20,26),(-46,14,24),(46,14,24),(-30,-52,24),(30,-52,24),(0,-62,26),(-38,40,20),(38,40,20))): o+=C(x,y,r,HR,seed=i,amp=.07)
    o+=P('M-13,40 L-15,74 L15,74 L13,40Z',sh(S,.88))+P('M-36,-26 C-39,18 -26,50 0,53 C26,50 39,18 36,-26 C30,-54 -30,-54 -36,-26Z',S)
    o+=P('M-42,-24 C-30,-54 30,-54 42,-24 C26,-38 -26,-38 -42,-24Z','#1E8C86')+''.join(dot(x,y,2.4,'#F5EBD8') for x,y in ((-26,-36),(-10,-42),(8,-42),(25,-36)))+P('M38,-30 L62,-46 L58,-26 L66,-16 L42,-20Z','#1E8C86')
    o+=''.join(dot(x,y,1.6,'#C97B55') for x,y in ((-24,8),(-18,12),(-28,14),(24,8),(18,12),(28,14)))+P('M-3,3 Q-7,11 0,11 Q7,11 4,7',sh(S,.82),1,0)+eyes(e,look=look)+brows(b,'#8d2f1c',w=4)+mouth(m)
    o+=P('M14,16 L26,20 L20,25Z','#4a4038',1,0,'opacity=".7"'); return o
def arm(x,y,a1,a2,c,sk,l1=54,l2=50,w=22,cuff=None,hold='',hr=0):   # angles in degrees, 0 = straight down, positive = outwards (to the right)
    t=math.radians(a1); u=math.radians(a2); ex,ey=x+l1*math.sin(t),y+l1*math.cos(t); hx,hy=ex+l2*math.sin(u),ey+l2*math.cos(u)
    lim=lambda c,w:pl([(x,y),(ex,ey),(hx,hy)],c,w)
    o=(G(hold,hx,hy,1,hr) if hold else '')+dot(hx+8*math.sin(u),hy+8*math.cos(u),11,sk)+lim(sh(c,1.35),w+2.4)+lim(c,w)
    if cuff: o+=ln(hx-math.sin(u)*3,hy-math.cos(u)*3,hx+math.sin(u)*3,hy+math.cos(u)*3,cuff,w+1).replace('stroke-linecap="round"','')
    return o
def splat(x0,x1,y0,y1,seed,taper=0):
    r=random.Random(seed); n=9; L_=[(x0+r.uniform(-3,3),y0+(y1-y0)*i/n) for i in range(n+1)]; Q=[(x1+r.uniform(-4,4)+taper*i/n,y0+(y1-y0)*i/n) for i in range(n+1)]; o=poly(L_+Q[::-1],PINK,1.1,1)
    for i in range(15):
        f=(i+.5)/15; x=r.uniform(x0+3,x1+taper*f-3); y=y0+(y1-y0)*f; l=r.uniform(6,13); w=r.uniform(2.4,4.6); o+=f'<path d="M0,{-l} C{w},{-l*.2} {w},{l*.7} 0,{l*.6} C{-w},{l*.7} {-w},{-l*.2} 0,{-l}Z" fill="{BLK}" transform="translate({x:.1f} {y:.1f}) rotate({r.uniform(-50,50):.0f})"/>'
    return o
def person(w,x,y,k=1,m=None,e='open',b=None,la=(-18,-8),ra=(18,8),hold='',hr=0,holdl='',hl=0,hat=False,specs='round',flip=False,look=0,d=2,sit=False,legs=True):
    o=''
    if w=='S':
        CO,PA='#1b1b20','#75633f'
        if legs: o+=(P('M-25,-150 L-28,-8 L-6,-8 L-1,-120 L6,-8 L28,-8 L25,-150Z',PA)+P('M-30,-10 L-4,-10 L-4,0 L-36,0Z','#3a2519')+P('M30,-10 L4,-10 L4,0 L36,0Z','#3a2519'))
        o+=P('M-24,-240 L24,-240 L27,-140 L-27,-140Z','#CFC6B4')+''.join(ln(-24,yy,24,yy,'#8fb3b0',1,op=.7) for yy in range(-234,-140,8))+''.join(ln(xx,-240,xx,-140,'#8fb3b0',1,op=.7) for xx in range(-20,24,8))+''.join(dot(0,yy,2.2,'#fff') for yy in (-196,-177,-158))
        
        o+=P('M-30,-240 L-12,-236 L-14,-142 L-32,-142Z','#2C3A57')+P('M30,-240 L12,-236 L14,-142 L32,-142Z','#2C3A57')
        ln_=-66 if legs else -140
        o+=P(f'M-22,-250 C-48,-246 -54,-226 -52,-190 L-60,{ln_} L-22,{ln_+6} L-20,-200Z',CO,1.6)+splat(-41,-22,-200,ln_+2,3)+P(f'M22,-250 C48,-246 54,-226 52,-190 L60,{ln_} L22,{ln_+6} L20,-200Z',CO,1.6)+splat(22,41,-200,ln_+2,8)
        o+=P('M-22,-252 L-40,-232 L-34,-222 L-40,-214 L-20,-186 L-15,-236Z','#2a2a31',1.5)+P('M22,-252 L40,-232 L34,-222 L40,-214 L20,-186 L15,-236Z','#2a2a31',1.5)
        o+=arm(-44,-232,*la,CO,SK,cuff=PINK,hold=holdl,hr=hl)+arm(44,-232,*ra,CO,SK,cuff=PINK,hold=hold,hr=hr)+poly([(-52,-238),(-38,-246),(-34,-236),(-48,-226)],PINK,1,0)+poly([(52,-238),(38,-246),(36,-238),(46,-228)],PINK,1,0)
        o+=G(head_s(m or 'smile',e,b or 'flat',specs,hat,look),0,-302,.98)+''.join(P(f'M{q*15},-247 L{q*29},-238 L{q*25},-196 L0,-205Z','#F1E9D8',.72,1.8)+ln(q*24,-203,q*6,-208,'#8fb3b0',1.2) for q in (-1,1))
    if w=='V':
        SV='#7A4A32'; LC='#F1EFE8'
        if legs: o+=P('M-20,-120 L-20,-8 L-4,-8 L0,-100 L4,-8 L20,-8 L20,-120Z','#3E4A5E')+P('M-24,-9 L-3,-9 L-3,0 L-28,0Z','#5a2430')+P('M24,-9 L3,-9 L3,0 L28,0Z','#5a2430')
        o+=P('M-26,-242 L26,-242 L26,-120 L-26,-120Z','#D9A62E')+P('M-14,-248 L14,-248 L12,-230 L-12,-230Z','#C08F1F')
        b0=-52 if legs else -140
        o+=P(f'M-18,-248 C-44,-244 -48,-226 -46,-190 L-50,{b0} L-14,{b0} L-14,-190Z',LC,.86)+P(f'M18,-248 C44,-244 48,-226 46,-190 L50,{b0} L14,{b0} L14,-190Z',LC,.86)+P('M-18,-248 L-32,-226 L-14,-188Z','#E2DFD4',.85)+P('M18,-248 L32,-226 L14,-188Z','#E2DFD4',.85)+R(24,-176,18,20,'#E6E3DA',.4,edge=.8)+ln(29,-182,29,-166,'#2D6F7E',3)+ln(35,-184,35,-166,'#B5432F',3)
        o+=arm(-40,-230,*la,LC,SV,cuff='#D9D5C9',hold=holdl,hr=hl)+arm(40,-230,*ra,LC,SV,cuff='#D9D5C9',hold=hold,hr=hr)+G(head_v(m or 'flat',e,b or 'flat',look),0,-300,.96)
    if w=='R':
        SR='#F0C3A0'; OV='#3C6FA0'
        if legs: o+=P('M-26,-120 L-27,-10 L-4,-10 L0,-92 L4,-10 L27,-10 L26,-120Z',OV)+P('M-32,-14 L-2,-14 L-2,0 L-36,0Z','#8a5a2c')+P('M32,-14 L2,-14 L2,0 L36,0Z','#8a5a2c')
        o+=P('M-34,-222 C-20,-232 20,-232 34,-222 L32,-120 L-32,-120Z','#F2C14E')+P('M-24,-196 L24,-196 L30,-110 L-30,-110Z',OV)+ln(-22,-194,-26,-224,OV,9)+ln(22,-194,26,-224,OV,9)+dot(-21,-190,3.5,GOLD)+dot(21,-190,3.5,GOLD)+R(-13,-178,26,22,'#34628e',.5)+C(18,-140,9,'#2b4a68',6,edge=1,w=0)+C(-20,-128,6,'#A0522D',4,edge=1,w=0)
        o+=arm(-36,-212,*la,'#F2C14E',SR,l1=44,l2=46,w=21,hold=holdl,hr=hl)+arm(36,-212,*ra,'#F2C14E',SR,l1=44,l2=46,w=21,hold=hold,hr=hr)+G(head_r(m or 'grin',e,b or 'up',look),0,-272,.94)
    return G(o,x,y,k,0,flip,d)
WRENCH=P('M-5,-60 L5,-60 L6,6 L-6,6Z','#9aa3ab')+P('M-14,-82 L-6,-70 L6,-70 L14,-82 L16,-66 L8,-56 L-8,-56 L-16,-66Z','#9aa3ab')
RULE=R(-7,-92,14,104,'#F4E7C2',.6)+R(-3,-70,6,58,'#fff',.3,edge=.8)+''.join(ln(-7,-88+i*8,-2,-88+i*8,'#444',1) for i in range(12))+R(-10,-52,20,14,'#9fd3e6',.4,extra='opacity=".7"')
# ---------------------------------------------------------------- vehicles (origin: ground centre, facing right)
def wheel(x,y,r,hub='#c9ccd0'): return C(x,y,r,'#22242a',seed=int(x)%7,amp=.012)+C(x,y,r*.55,hub)+''.join(ln(x,y,x+r*.45*math.cos(t),y+r*.45*math.sin(t),sh(hub,.6),2.4) for t in (0,1.26,2.51,3.77,5.03))+dot(x,y,r*.13,'#444')
def rig(k=1,n=3,h=150,w=90,cab=False,board=None,straps=0,lean=0):
    o=''
    if cab:
        r=random.Random(5)
        for i in range(7): x=r.uniform(-w*.4,w*.5); o+=f'<path d="M{x:.0f},{-h*.7:.0f} C{x+r.uniform(-70,70):.0f},{-h*.3:.0f} {x+r.uniform(-60,60):.0f},{-h*.1:.0f} {r.uniform(-w*.8,w*.8):.0f},{r.uniform(-8,10):.0f}" fill="none" stroke="#2F9E57" stroke-width="4.4"/>'
    o+=R(-w/2-6,-6,w+12,8,'#b9bfc6',.4)+R(-w/2-6,-h-2,w+12,8,'#b9bfc6',.4)
    for i in range(n): y=-h+18+i*(h-36)/(n-1); o+=R(-w/2,y-3,w,8,'#bfe3ea',.4,extra='opacity=".85"')+R(-w/2+14,y-6,w-28,10,'#1c1d22',.6)
    o+=R(-w/2-6,-h,8,h,'#d2d7dc',.4)+R(w/2-2,-h,8,h,'#d2d7dc',.4)
    if board: o+=R(-16,-h*.42,32,22,board,.5)+''.join(dot(-10+7*i,-h*.42+6,1.8,GOLD) for i in range(4))
    for i in range(straps): a=-w/2-24+i*(w+48)/(max(1,straps-1)); o+=ln(a,14,-a*.6,-h-6,'#E9B83B',5)
    return G(o,0,0,k,lean)
def face(w,**k): return G({'S':head_s,'V':head_v,'R':head_r}[w](**k),0,0,.5)
def pickup(x,y,k=1,drv='R',flip=False,rg=True,lean=0,hood=False,d=2,**f):
    c='#2F8F8A'; o=''
    if rg: o+=G(rig(cab=True,h=150,w=84),-104,-78,1,lean)
    o+=P('M14,-84 L34,-140 L92,-140 L112,-84Z',c)+P('M26,-88 L42,-130 L84,-130 L98,-88Z','#CDE8EE',.9)
    if drv: o+=G(face(drv,**f),62,-102)
    o+=P('M26,-88 L98,-88 L112,-84 L14,-84Z',c,1,0)
    o+=P('M-190,-84 L-10,-84 L-10,-74 L14,-86 L112,-86 L186,-78 L196,-40 L192,-24 L-190,-24Z',c)+P('M-184,-80 L-16,-80 L-16,-66 L-184,-66Z',sh(c,.8))
    if hood: o+=P('M114,-86 L186,-78 L150,-150 L104,-140Z',c)+P('M116,-84 L182,-78 L180,-66 L116,-70Z','#26282b')
    for i,(a,b,r) in enumerate(((-150,-44,16),(-60,-34,12),(130,-62,13),(40,-40,10),(170,-36,9))): o+=C(a,b,r,'#9C5A2E',r*.6,seed=i,amp=.16,edge=1.1)
    o+=R(186,-66,14,14,'#FCE79A',.6)+R(-196,-34,30,9,'#aeb4ba',.5)+R(180,-34,30,9,'#aeb4ba',.5)+wheel(-118,-24,31)+wheel(122,-24,31); return G(o,x,y,k,0,flip,d)
def wagon(x,y,k=1,drv='V',flip=False,rg=True,hood=False,d=2,**f):
    c='#E7DDC2'; o=''
    if rg: o+=G(rig(h=120,w=84,board='#2F8F4E'),-50,-146)+R(-120,-150,160,7,'#6b6f75',.4)
    o+=P('M-184,-80 L-166,-142 L58,-142 L100,-84Z',c)+P('M-170,-84 L-156,-132 L-90,-132 L-90,-84Z','#CDE8EE',.9)+P('M-80,-84 L-80,-132 L-10,-132 L-10,-84Z','#CDE8EE',.9)+P('M0,-84 L0,-132 L52,-132 L86,-84Z','#CDE8EE',.9)
    if drv: o+=G(face(drv,**f),34,-102)
    o+=P('M-192,-86 L100,-86 L184,-74 L194,-40 L190,-24 L-190,-24Z',c)+R(-184,-70,300,26,'#A8743F',.8)+ln(-90,-84,-90,-30,sh(c,.8),2)+ln(-4,-84,-4,-30,sh(c,.8),2)+R(182,-64,13,14,'#FCE79A',.6)+R(-196,-32,24,8,'#aeb4ba',.4)+R(182,-32,24,8,'#aeb4ba',.4)
    if hood: o+=P('M102,-86 L182,-74 L146,-148 L98,-138Z',c)+P('M104,-84 L180,-74 L178,-62 L104,-66Z','#26282b')
    o+=wheel(-122,-24,29,'#e6e6e6')+wheel(124,-24,29,'#e6e6e6'); return G(o,x,y,k,0,flip,d)
def monster(x,y,k=1,drv='S',flip=False,rg=True,straps=6,pipes=8,hood=False,d=2,puff=False,**f):
    f.setdefault('specs','aviator'); c='#1d1d24'; o=''
    for i in range(pipes):
        a=-150+i*13; h=66+(i%2)*18; o+=R(a,-190-h,9,h+20,'#c4c9ce',.4)+R(a-2,-194-h,13,7,'#8d9298',.3)
        if puff: o+=C(a+4,-214-h,13+(i%3)*5,'#8c8c93',seed=i,amp=.1,extra='opacity=".8"')
    if rg: o+=G(rig(h=120,w=84,straps=straps),22,-232)
    o+=P('M-14,-176 L6,-232 L82,-232 L108,-176Z',c,1.7)+P('M2,-180 L16,-222 L74,-222 L94,-180Z','#CDE8EE',.9)
    if drv: o+=G(face(drv,**f),46,-196)
    o+=P('M-186,-178 L108,-178 L186,-164 L194,-124 L-190,-124Z',c,1.7)
    o+=P('M190,-128 C150,-150 120,-134 96,-156 C92,-136 60,-148 40,-164 C44,-138 6,-142 -20,-162 C-14,-138 -60,-138 -92,-150 C-70,-128 40,-124 190,-126Z',PINK)+P('M188,-126 C150,-140 120,-128 92,-142 C80,-130 40,-134 10,-146 C20,-128 100,-122 188,-126Z','#FFC928',1.05,1)
    o+=R(184,-156,13,15,'#FCE79A',.6)
    if hood: o+=P('M110,-178 L184,-164 L150,-240 L104,-230Z',c,1.7)
    o+=pl([(-118,-124),(-90,-96),(-118,-70)],'#E9B83B',7)+pl([(118,-124),(90,-96),(118,-70)],'#E9B83B',7)+wheel(-118,-62,62,PINK)+wheel(122,-62,62,PINK); return G(o,x,y,k,0,flip,d)
# ---------------------------------------------------------------- props
def muon(x,y,k=1,gog=True):
    o=glow(dot(0,0,13,YEL))+C(0,0,13,'#FFD95A')
    if gog: o+=R(-13,-8,26,5,'#5a3b22',.2)+''.join(f'<circle cx="{s*5}" cy="-5" r="5.4" fill="#CDE8EE" stroke="#5a3b22" stroke-width="2.4"/>'+dot(s*5+1,-5,1.8,'#222') for s in (-1,1))+f'<path d="M-4,5 Q0,9 4,5" stroke="#7a4a00" stroke-width="2" fill="none"/>'
    return G(o,x,y,k)
def cloud(x,y,k=1,c='#fff',seed=1,d=2): return G(''.join(C(a,b,r,c,r*.8,seed=seed+i,edge=.94) for i,(a,b,r) in enumerate(((-50,6,28),(-18,-12,36),(24,-8,32),(56,8,24),(0,12,40)))),x,y,k,0,False,d)
def tile(x,y,k=1,rot=0,c='#CFEAF0',loop=True,glowc=None,d=1):
    o=poly([(-70,-14),(60,-26),(78,18),(-58,30)],c,.85)+poly([(-58,30),(78,18),(78,26),(-58,39)],sh(c,.8),.8)
    if loop: o+=f'<path d="M66,-2 C30,-22 -50,-16 -46,6 C-44,26 30,18 66,-2" fill="none" stroke="{glowc or "#39B868"}" stroke-width="4"/>'
    return G(o,x,y,k,rot,False,d)
def polaroid(h,x,y,w,hh,rot=0,cap='',d=2,cs=22): return G(R(-w/2-12,-hh/2-12,w+24,hh+24+(34 if cap else 14),'#FBF8F0',.8,edge=.9)+img(h,-w/2,-hh/2,w,hh)+(T(0,hh/2+30,cap,cs,'#333',f='Bradley Hand',w=700) if cap else ''),x,y,1,rot,False,d)
def pin(x,y,c='#C8362E'): return L(dot(x,y,8,c)+dot(x-2,y-3,2.6,'#fff',.7),1)
def cap(s,x=40,y=686,a='start',size=26,c='#fff',bg='#1c1d24'): w=len(s)*size*.47+26; x0=x-13 if a=='start' else x-w/2; return L(R(x0,y-size-3,w,size+18,bg,.8,edge=1.3),1)+T(x if a=='start' else x,y,s,size,c,a)
def bub(x,y,s,k=1,c='#FFF8E6',size=30): w=len(s)*size*.46+36; return L(R(x-w/2,y-size-6,w,size+26,c,1,edge=.9),2)+T(x,y+4,s,size,'#222')
# ---------------------------------------------------------------- places
def bands(cs,y0=0,y1=720,amp=9,seed=1):
    o=''; n=len(cs)
    for i,c in enumerate(cs):
        r=random.Random(seed+i); y=y0+(y1-y0)*i/n; pts=[(-10,-10 if i==0 else y)]+([] if i==0 else [(x,y+amp*math.sin(x/90+seed*i)+r.uniform(-amp*.5,amp*.5)) for x in range(-10,1300,45)])+[(1290,-10 if i==0 else y),(1290,730),(-10,730)]; o+=L(poly(pts,c,1.08,1),1)
    return o
def hills(c,y,amp,seed=1,step=70,d=2): r=random.Random(seed); return L(poly([(-10,730)]+[(x,y-amp*(.5+.5*math.sin(x/170+seed*2))-r.uniform(0,amp*.3)) for x in range(-10,1300+step,step)]+[(1300,730)],c),d)
def stars(n=90,seed=1,ymax=720,c='#fff'): r=random.Random(seed); return ''.join(dot(r.uniform(0,1280),r.uniform(0,ymax),r.choice((1,1.4,2,2.8)),c,r.uniform(.4,1)) for _ in range(n))
def hangar(dusk=False,aud=False,seed=1):
    a,b=(('#6A4B6E','#E08E5B') if dusk else ('#2E5E92','#8CC4E4')); wc='#C9B79A' if not dusk else '#8E7A72'; fl='#8A7358' if not dusk else '#5F4F4C'
    o=bands([a,sh(a,1.18),sh(b,.9),b],0,560,10,seed)+cloud(230,430,.8,seed=3)+cloud(1020,470,.9,seed=6)
    P_=[(-10,-10),(1290,-10),(1290,560),(-10,560)]
    d='M-10,-10 L1290,-10 L1290,566 L-10,566Z '+''.join(f'M{x},150 Q{x+130},60 {x+260},150 L{x+260},440 L{x},440Z ' for x in (90,510,930))
    o+=f'<g filter="url(#s2)"><path d="{d}" fill="{wc}" fill-rule="evenodd" stroke="{sh(wc,1.2)}" stroke-width="2"/></g>'
    for x in (90,510,930): o+=ln(x+130,104,x+130,440,sh(wc,.72),7)+ln(x,290,x+260,290,sh(wc,.72),6)
    o+=''.join(L(R(-10+i*0,18+i*0,1300,14,sh(wc,.7),.8),1) for i in range(1))+L(poly([(-10,548),(1290,548),(1290,730),(-10,730)],fl),2)+''.join(ln(640+(x-640)*.45,552,x,722,sh(fl,.84),2.4) for x in range(-600,2000,170))
    if aud: o+=audience()
    return o
def audience(y=728):
    r=random.Random(3); o=''
    for i in range(17): x=20+i*78; c=r.choice(['#B08D5E','#A47F50','#BE9A6A']); o+=L(C(x,y-58+r.uniform(-8,8),21,c)+P(f'M{x-32},{y} C{x-30},{y-44} {x+30},{y-44} {x+32},{y}Z',c),2)
    return o
def barrel(x,y,k=1,c='#4A6FA5'): return G(P('M-34,0 L-36,-74 C-20,-82 20,-82 36,-74 L34,0 C18,8 -18,8 -34,0Z',c)+ln(-36,-52,36,-52,sh(c,.7),4)+ln(-35,-24,35,-24,sh(c,.7),4)+C(0,-75,36,sh(c,1.2),7),x,y,k,0,False,2)
def road(y=560,c='#4b4d57',edge='#6f7a4b',dash=True): return L(R(-10,y-14,1300,20,edge,1),1)+L(R(-10,y,1300,180,c,1),2)+(''.join(L(R(x,y+72,90,11,'#F3E9C8',.8),1) for x in range(30,1300,180)) if dash else '')
def pine(x,y,k=1,c='#2F5D46'): return G(R(-6,-20,12,22,'#6b4a2f',.6)+''.join(poly([(-44+i*9,-14-i*30),(44-i*9,-14-i*30),(0,-72-i*32)],sh(c,1+i*.08)) for i in range(3)),x,y,k,0,False,1)
def dome(x,y,k=1): return G(R(-52,-52,104,54,'#ECEAE2',.8,edge=.9)+P('M-58,-50 C-54,-122 54,-122 58,-50Z','#F8F7F2',.88)+P('M-10,-104 L10,-106 L16,-50 L-8,-50Z','#4a4e59'),x,y,k,0,False,2)
def duck(x,y,k=1,flip=False,hel=False): return G(P('M-40,-4 C-50,-34 -20,-34 0,-30 C6,-34 4,-50 14,-58 C30,-68 46,-54 42,-40 C40,-30 34,-26 36,-14 C36,10 -30,14 -40,-4Z','#F7F3E8',.88)+P('M40,-50 L62,-44 L42,-38Z','#F08A24')+dot(30,-50,3,'#222')+P('M-24,-14 C-10,-26 12,-22 16,-10 C4,2 -16,2 -24,-14Z','#E3DCCB',.9)+(P('M8,-54 C8,-80 46,-80 46,-54Z','#C8362E') if hel else ''),x,y,k,0,flip,1)
def goose(x,y,k=1,flip=False): return G(P('M-60,0 C-40,-26 10,-26 30,-10 C40,-30 34,-56 44,-66 C54,-74 64,-66 62,-56 L80,-50 L62,-48 C56,-30 54,-6 34,10 C10,22 -40,18 -60,0Z','#8b8378')+P('M40,-62 C48,-72 62,-68 60,-56 C54,-50 46,-52 42,-44Z','#26262a')+C(54,-62,5,'#fff')+dot(55,-62,2.6,'#111')+P('M-30,-8 C-20,-50 -50,-70 -70,-76 C-64,-40 -60,-20 -30,-8Z','#6f675d')+P('M0,-10 C14,-52 -4,-78 -20,-90 C-28,-56 -26,-30 0,-10Z','#7a7267'),x,y,k,0,flip,2)
def supercar(x,y,k=1,rot=0,chute=0,drv=True,d=2):
    o=''
    if chute: o+=pl([(-90,-30),(-150*chute,-210)],'#eee',2.4)+pl([(60,-30),(150*chute,-210)],'#eee',2.4)+pl([(-20,-40),(0,-220)],'#eee',2.4)+P(f'M{-170*chute},-200 C{-150*chute},-330 {150*chute},-330 {170*chute},-200 C{120*chute},-222 {90*chute},-222 {60*chute},-200 C{30*chute},-222 {-30*chute},-222 {-60*chute},-200 C{-90*chute},-222 {-120*chute},-222 {-170*chute},-200Z',PINK)+P(f'M{-60*chute},-200 C{-50*chute},-318 {50*chute},-318 {60*chute},-200 C{30*chute},-222 {-30*chute},-222 {-60*chute},-200Z','#FFC928')
    o+=P('M-60,-44 L-26,-78 L34,-78 L70,-44Z','#8d2f1c')+P('M-46,-46 L-20,-72 L28,-72 L54,-46Z','#CDE8EE',.9)
    if drv: o+=G(face('S',specs='aviator',m='open',b='up'),6,-60,.86)
    o+=P('M-170,-22 L-150,-50 L70,-52 L172,-30 L178,-12 L-168,-10Z','#D8402B')+P('M-172,-84 L-116,-84 L-120,-74 L-134,-74 L-134,-50 L-146,-50 L-146,-74 L-170,-74Z','#8d2f1c')+ln(-140,-32,120,-32,'#FFC928',6)+wheel(-104,-14,25,GOLD)+wheel(108,-14,25,GOLD); return G(o,x,y,k,rot,False,d)
def envelope(x,y,k=1,rot=0,open_=False): return G(R(-62,-38,124,76,'#E2B23C',.8)+(P('M-62,-38 L0,-92 L62,-38Z','#C99A2A') if open_ else P('M-62,-38 L0,14 L62,-38Z','#EFC75C'))+(C(0,6,12,'#B5302A') if not open_ else ''),x,y,k,rot,False,2)
def sheet(x,y,w,h,seed=2,c='#F2EEE4'): r=random.Random(seed); return L(poly([(x-w*.5,y)]+[(x-w*.5+w*.12,y-h*.55),(x-w*.24,y-h*.95),(x,y-h),(x+w*.22,y-h*.93),(x+w*.4,y-h*.5)]+[(x+w*.5,y)]+[(x+w*.5-w*i/9,y-(9 if i%2 else 0)) for i in range(10)],c,.9),2)+''.join(ln(x+a*w,y-h*.8,x+a*w*1.7,y-8,sh(c,.86),2.6) for a in (-.2,-.08,.06,.2))
def land(): return json.load(open('data/land.json'))
def stations(): return {k:v for k,v in json.load(open('data/stations.json')).items() if v[3] in ('hub','school','active')}
def ortho(lat,lon,cx,cy,r,la0,lo0):
    a,b,c,d=map(math.radians,(lat,lon,la0,lo0)); z=math.sin(c)*math.sin(a)+math.cos(c)*math.cos(a)*math.cos(b-d); return cx+r*math.cos(a)*math.sin(b-d),cy-r*(math.cos(c)*math.sin(a)-math.sin(c)*math.cos(a)*math.cos(b-d)),z
def globe(cx,cy,r,la0=20,lo0=-60,sea='#2C6FA6',ld='#7FAE6B',paper=True):
    o=C(cx,cy,r,sea,seed=2,amp=.003) if paper else dot(cx,cy,r,sea); q=''
    for p in land():
        pts=[ortho(b,a,cx,cy,r,la0,lo0) for a,b in p]; vis=[z>0 for *_,z in pts]
        if not any(vis): continue
        if all(vis): q+=poly([t[:2] for t in pts],ld,1.14,1.2); continue
        k=vis.index(False); pts=pts[k:]+pts[:k]; run=[]
        for x,y,z in pts+[pts[0]]:
            if z>0: run.append((x,y)); continue
            if len(run)>1:
                an=lambda t:math.atan2(t[1]-cy,t[0]-cx); a0,a1=an(run[-1]),an(run[0]); d=(a1-a0+math.pi)%(2*math.pi)-math.pi; m=max(2,int(abs(d)/.08))
                q+=poly(run+[(cx+r*math.cos(a0+d*i/m),cy+r*math.sin(a0+d*i/m)) for i in range(m+1)],ld,1.14,1.2)
            run=[]
    return o+(L(q,1) if paper else q)
def eqmap(x0,y0,w,h,ld='#C9B98E',sea=None,lat=(-60,75)):
    f=lambda la,lo:(x0+(lo+180)/360*w,y0+(lat[1]-la)/(lat[1]-lat[0])*h); q=''
    for p in land():
        if max(b for a,b in p)<lat[0]: continue
        q+=poly([f(max(lat[0],min(lat[1],b)),a) for a,b in p],ld,1.1,1)
    return q,f
def math_bg(): return f'<rect width="{W}" height="{H}" fill="#0a0b0f"/>'
