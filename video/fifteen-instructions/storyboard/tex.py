"""Paints every texture for the 3D city: faces, coat, facades, ground, graffiti. python3 tex.py"""
import random,math,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from jet import *
TX={}
def sv(w,h,s): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{s}</svg>'
# faces: 866 x 1000, transparent, eyes sit behind the glasses at (253,316) and (613,316)
def fc(m,eye='open',brow=0,out=0):
    D='#241b33'; o=f'<path d="M60,470 C120,560 250,600 300,600 C400,570 470,570 566,600 C640,600 750,560 806,470 L800,760 L600,1000 L266,1000 L66,760Z" fill="{D}" opacity=".3"/>'
    for i,x in enumerate((253,613)):
        s=-1 if i==0 else 1
        if eye=='shut': o+=f'<path d="M{x-90},310 q90,80 180,0" fill="none" stroke="{D}" stroke-width="30" stroke-linecap="round"/>'
        else:
            o+=f'<ellipse cx="{x}" cy="316" rx="112" ry="104" fill="#fff"/><ellipse cx="{x+out}" cy="322" rx="{34 if eye=="wide" else 54}" ry="{38 if eye=="wide" else 66}" fill="{D}"/><circle cx="{x+out+18}" cy="292" r="16" fill="#fff"/>'
            if eye=='bored': o+=f'<path d="M{x-118},205 h236 v112 h-236Z" fill="#b9834f"/><path d="M{x-112},318 h224" stroke="{D}" stroke-width="20"/>'
        a,b=(150-abs(brow)*.4+(-brow if 0 else 0),150); yi=150+brow; yo=150-brow; o+=f'<path d="M{x-s*105},{yi} L{x+s*105},{yo}" stroke="{D}" stroke-width="42" stroke-linecap="round"/>'
    o+=f'<path d="M433,590 C380,560 270,590 235,650 C300,630 380,650 433,640 C486,650 566,630 631,650 C596,590 486,560 433,590Z" fill="{D}"/><path d="M400,850 h66 l-14,60 h-38Z" fill="{D}" opacity=".8"/>'
    K=lambda d,f:f'<path d="{d}" fill="{f}" stroke="{D}" stroke-width="20" stroke-linejoin="round" stroke-linecap="round"/>'
    return sv(866,1000,o+{'flat':K('M340,745 h190','none'),'grin':K('M270,690 C380,730 490,730 600,690 C580,820 500,850 433,850 C366,850 290,820 270,690Z','#fff')+f'<path d="M290,765 C390,795 480,795 580,765" fill="none" stroke="{D}" stroke-width="10"/>','open':K('M290,690 C380,715 490,715 580,690 C590,850 510,900 433,900 C356,900 280,850 290,690Z','#7a1230')+f'<path d="M345,850 C380,800 490,800 522,850 C490,892 380,892 345,850Z" fill="{MAG}"/><path d="M315,712 C390,728 480,728 552,712 L545,752 C480,764 390,764 322,752Z" fill="#fff"/>','o':K('M433,700 a62,74 0 1 0 .1,0Z','#7a1230'),'sad':K('M320,800 C380,725 490,725 546,800','none'),'smirk':K('M330,760 C420,800 530,770 590,700','none')}[m])
for n,a in dict(flat=('flat',),grin=('grin','open',-14),open=('open','open',-20),o=('o','wide',-34),sad=('sad','bored',-30),smirk=('smirk','open',14,30),mad=('open','open',38),shut=('smirk','shut',-10),bored=('flat','bored',6),wide=('open','wide',-34),side=('flat','open',0,46),sideL=('smirk','open',10,-46)).items(): TX['face_'+n]=fc(*a)
def coat(b,p,seed):
    q=random.Random(seed); o=f'<rect width="1024" height="1024" fill="{b}"/>'
    for _ in range(34):
        x,y,r=q.uniform(0,1024),q.uniform(0,1024)**1,q.uniform(18,92); n=q.randint(7,11); o+=f'<polygon fill="{p}" points="'+' '.join(f'{x+r*q.uniform(.35,1.25)*math.cos(i*2*math.pi/n):.0f},{y+r*q.uniform(.35,1.5)*math.sin(i*2*math.pi/n):.0f}' for i in range(n))+'"/>'+''.join(f'<circle cx="{x+q.uniform(-2,2)*r:.0f}" cy="{y+q.uniform(-2,2)*r:.0f}" r="{q.uniform(3,13):.0f}" fill="{p}"/>' for _ in range(5))
    return sv(1024,1024,o)
TX['coat']=coat('#1f1830',MAG,4); TX['coat_old']=coat('#1b2140','#4a6ab8',4)
q=random.Random(8); TX['snow']=sv(256,144,'<rect width="256" height="144" fill="#8d87a0"/>'+''.join(f'<rect x="{q.randrange(0,256,4)}" y="{q.randrange(0,144,3)}" width="{q.choice([4,4,8,12])}" height="3" fill="{q.choice(["#ffffff","#ffffff","#d9d5e6","#4c4660","#1a1424"])}"/>' for _ in range(2600)))
# facades: 6 m square, 768 px
def facade(i,c,seed):
    q=random.Random(seed); d=sh(c,.72); l=sh(c,1.22); o=f'<rect width="768" height="768" fill="{c}"/>'; W2=lambda x,y,w,h:f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{INK}"/><rect x="{x+9}" y="{y+9}" width="{w-18}" height="{h-18}" fill="{q.choice([YEL,"#2a3f8f","#2a3f8f","#79d8f0","#1f2a66"])}"/><polygon points="{x+9},{y+h*.6} {x+w*.5},{y+9} {x+w*.75},{y+9} {x+9},{y+h*.9}" fill="#fff" opacity=".25"/>'
    if i%4==0: o+=''.join(W2(48+a*240,52+b*256,150,150)+f'<rect x="{36+a*240}" y="{206+b*256}" width="174" height="18" fill="{l}" stroke="{INK}" stroke-width="6"/>' for a in range(3) for b in range(3))
    elif i%4==1: o+=''.join(f'<rect y="{b*192}" width="768" height="26" fill="{d}"/>'+W2(26,b*192+48,340,118)+W2(400,b*192+48,340,118) for b in range(4))
    elif i%4==2: o+=''.join(f'<rect x="{a*96}" y="{b*48+(0)}" width="90" height="42" fill="{q.choice([d,l,sh(c,.9)])}"/>' for a in range(8) for b in range(16) if q.random()<.32)+''.join(W2(96+a*384,70+b*384,180,240) for a in range(2) for b in range(2))
    else: o+=''.join(f'<rect x="{a*192}" width="22" height="768" fill="{d}"/>' for a in range(4))+''.join(W2(48+a*192,34+b*128,118,72) for a in range(4) for b in range(6))
    if i in(1,4): o+=f'<rect x="430" y="300" width="150" height="110" fill="{CON}" stroke="{INK}" stroke-width="9"/><circle cx="505" cy="355" r="38" fill="{d}" stroke="{INK}" stroke-width="7"/>'
    return sv(768,768,o)
for i,c in enumerate(['#f08a4a','#4fb6cf','#d9558f','#7a6fd0','#e8c04a','#5fbf73','#c9574a','#8f86a6']): TX[f'facade_{i}']=facade(i,c,i+3)
q=random.Random(3)
TX['roof']=sv(512,512,'<rect width="512" height="512" fill="#8a7fb0"/>'+''.join(f'<path d="M{a*256},0 V512 M0,{a*256} H512" stroke="#6b5f96" stroke-width="10"/>' for a in range(3))+''.join(f'<circle cx="{q.uniform(0,512):.0f}" cy="{q.uniform(0,512):.0f}" r="{q.uniform(2,7):.0f}" fill="#7a6ea3"/>' for _ in range(40)))
TX['pave']=sv(512,512,'<rect width="512" height="512" fill="#b3a8c9"/>'+''.join(f'<rect x="{a*128+5}" y="{b*128+5}" width="118" height="118" fill="{q.choice(["#bdb2d2","#b3a8c9","#a99dc2"])}"/>' for a in range(4) for b in range(4)))
TX['road']=sv(512,512,'<rect width="512" height="512" fill="#5a4f86"/>'+''.join(f'<circle cx="{q.uniform(0,512):.0f}" cy="{q.uniform(0,512):.0f}" r="{q.uniform(2,6):.0f}" fill="#50467a"/>' for _ in range(70))+'<rect x="244" y="60" width="24" height="230" fill="#ffd60a"/>')
def brick(c,seed):
    q=random.Random(seed); o=f'<rect width="768" height="768" fill="{sh(c,.8)}"/>'
    for j in range(16):
        for i in range(-1,6): f=sh(c,q.choice([1,1,1,1.08,.92])); x=i*153.6+(76.8 if j%2 else 0); o+=f'<rect x="{x+3:.1f}" y="{j*48+3}" width="147.6" height="42" fill="{c}"/>'
    return sv(768,768,o)
for n,c in dict(brick='#a79ac4',brick_b='#4a86c8',brick_p='#6a4fb8',brick_o='#e07a48',brick_t='#2fa39a',brick_y='#d8b83a',brick_d='#3a2a6a',brick_r='#b8463c').items(): TX[n]=brick(c,4)
TX['note']=sv(520,340,R(8,8,504,324,YEL,14)+T(260,140,'CHECK IF',100,INK,w=0,sk=0)+T(260,270,'STUCK',130,RED,w=0,sk=0))
TX['mu']=sv(200,200,T(100,140,'μ',170,WHT,w=22,sk=0,font='STIX Two Text',wt=700))
# graffiti: transparent pieces
def piece(n,s,w,h,z,f,f2=None,rot=-6,seed=1,ex='',pre=''): TX['g_'+n]=sv(w,h,pre+tag(w/2,h*.5+z*.36,s,z,f,rot,f2,seed=seed)+ex)
def splat(x,y,r,c,seed): 
    q=random.Random(seed); n=22; return f'<polygon fill="{c}" points="'+' '.join(f'{x+r*(1.25 if i%2 else .8)*q.uniform(.7,1.15)*math.cos(i*2*math.pi/n):.0f},{y+r*(1.1 if i%2 else .72)*q.uniform(.7,1.15)*math.sin(i*2*math.pi/n):.0f}' for i in range(n))+'"/>'+''.join(f'<circle cx="{x+q.uniform(-1.6,1.6)*r:.0f}" cy="{y+q.uniform(-1.2,1.2)*r:.0f}" r="{q.uniform(4,18):.0f}" fill="{c}"/>' for _ in range(16))
piece('fifteen','FIFTEEN',1700,760,360,LIME,'#2f9a2a',seed=1,pre=splat(400,420,260,CYA,3)+splat(1320,330,240,MAG,5))
piece('instructions','INSTRUCTIONS',2300,640,300,MAG,'#8a1a9a',-4,5,pre=splat(500,330,220,YEL,7)+splat(1800,330,240,CYA,9))
piece('instruc','INSTRUC',1500,680,320,ORG,'#c81e4a',-7,3,pre=splat(1150,320,240,YEL,2))
piece('999','99.9%',1500,780,430,YEL,ORG,-7,4,pre=splat(750,390,330,CYA,11)+splat(300,420,200,MAG,12))
piece('1222','$12.22',1500,760,400,LIME,'#2f9a2a',-6,6,pre=splat(760,380,320,PUR,13))
piece('15','15',900,760,460,MAG,'#8a1a9a',8,8,pre=splat(450,380,270,YEL,14))
piece('q','?',600,760,560,WHT,CON,8,14,pre=splat(300,390,220,MAG,20))
def throw(n,w,h,s): TX['g_'+n]=sv(w,h,s)
# ---------- Feynman diagrams and equations, sprayed. Time runs left to right; antiparticle arrows point backwards.
def spray(items,w,h,bg,seed):   # items: ('f',a,b,color) fermion, ('b',a,b,color) photon or W, ('t',x,y,text,size,color) label, ('o',x,y) vertex, ('x',x,y) nucleus
    A=''; B=''; Cc=''; L=''
    def sq(a,b,n=None,am=20):
        d=math.dist(a,b); n=n or max(3,round(d/46)); ux,uy=(b[0]-a[0])/d,(b[1]-a[1])/d; return [(a[0]+ux*d*i/(n*10)-uy*am*math.sin(2*math.pi*i/10),a[1]+uy*d*i/(n*10)+ux*am*math.sin(2*math.pi*i/10)) for i in range(n*10+1)]
    q=random.Random(seed); dr=''
    for it in items:
        if it[0] in 'fbc':
            if it[0]=='f': p=[it[1],it[2]]
            elif it[0]=='b': p=sq(it[1],it[2])
            else: x,y,r,a0,a1=it[1]; p=[(x+r*math.cos(math.radians(a0+(a1-a0)*i/24)),y+r*math.sin(math.radians(a0+(a1-a0)*i/24))) for i in range(25)]
            c=it[-1]; A+=pl(p,WHT,58); B+=pl(p,INK,36); Cc+=pl(p,c,19)
            if q.random()<.6: z=p[len(p)//2]; dr+=f'<path d="M{z[0]:.0f},{z[1]:.0f} v{q.uniform(40,95):.0f}" stroke="{c}" stroke-width="8" stroke-linecap="round"/>'
            if it[0]!='b':
                k=len(p)//2; a,b=(p[k-1],p[k]) if len(p)>2 else p; m=p[k] if len(p)>2 else ((a[0]+b[0])/2,(a[1]+b[1])/2); t=math.atan2(b[1]-a[1],b[0]-a[0]); R3=lambda r:[(m[0]+r*math.cos(t+o_),m[1]+r*math.sin(t+o_)) for o_ in (0,2.4,-2.4)]
                A+=poly(R3(58),WHT,20,WHT); B+=poly(R3(46),INK,14); Cc+=poly(R3(42),c,0)
        elif it[0]=='o': Cc+=C(it[1],it[2],17,INK,0)
        elif it[0]=='x': L+=C(it[1],it[2],44,WHT,30,WHT)+C(it[1],it[2],44,YEL,14)+T(it[1],it[2]+20,'Z',58,INK,w=0,sk=0)
        else: L+=eq(it[1],it[2],it[3],it[4],it[5])
    return sv(w,h,bg+A+dr+B+Cc+L)
def eq(x,y,toks,z=90,f=WHT,rot=0,drop=0,halo=True):
    """toks: 'v^2^' superscript, 'm_e_' subscript, plain letters italic. Built as one text run, painted three times."""
    import re
    sp='';off=0
    for t in re.findall(r'\^[^^]+\^|_[^_]+_|[^\^_]+',toks.replace('&','&amp;').replace('<','&lt;')):
        k={'^':(-.38,.62),'_':(.2,.62)}.get(t[0],(0,1)); u=t.strip('^_') if k[1]<1 else t; d=k[0]*z-off; off=k[0]*z; sp+=f'<tspan dy="{d:.1f}" font-size="{z*k[1]:.0f}">{u}</tspan>'
    b=lambda c,sw,dx=0:f'<text x="{x+dx}" y="{y+dx}" text-anchor="middle" font-family="STIX Two Text" font-style="italic" font-weight="700" font-size="{z}" fill="{c}" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" xml:space="preserve">{sp}</text>'
    return f'<g transform="rotate({rot} {x} {y})">'+(b(WHT if f!=WHT else MAG,z*.42) if halo else '')+(b(INK,z*.26,drop) if drop else '')+b(INK,z*.2)+b(f,0)+'</g>'
def feyn(n,w,h,items,bg='',seed=1): TX['f_'+n]=spray(items,w,h,bg,seed)
def equ(n,s,w,h,z,f,rot=-4,bg='',seed=1):
    q=random.Random(seed); TX['e_'+n]=sv(w,h,bg+eq(w/2,h/2+z*.3,s,z,f,rot,drop=z*.07)+''.join(f'<path d="M{q.uniform(.2,.8)*w:.0f},{h/2+z*.3:.0f} v{q.uniform(.3,.7)*z:.0f}" stroke="{f}" stroke-width="{z*.05:.0f}" stroke-linecap="round"/>' for _ in range(4)))
S_=splat
feyn('pion',1300,800,[('f',(120,170),(430,390),ORG),('f',(430,390),(120,610),ORG),('b',(430,390),(820,390),YEL),('f',(1150,170),(820,390),LIME),('f',(820,390),(1150,610),CYA),('o',430,390),('o',820,390),('t',70,150,'u',110,ORG),('t',74,680,'d̄',110,ORG),('t',625,320,'W^+^',100,YEL),('t',1210,170,'μ^+^',120,LIME),('t',1215,680,'ν_μ_',120,CYA)],S_(650,400,300,PUR,31),2)
feyn('decay',1300,860,[('f',(100,300),(480,300),YEL),('f',(480,300),(1130,130),CYA),('b',(480,300),(800,500),MAG),('f',(800,500),(1140,410),LIME),('f',(1130,720),(800,500),ORG),('o',480,300),('o',800,500),('t',90,240,'μ^−^',120,YEL),('t',1210,150,'ν_μ_',115,CYA),('t',560,510,'W^−^',100,MAG),('t',1220,440,'e^−^',115,LIME),('t',1205,790,'ν̄_e_',115,ORG)],S_(640,420,310,'#1a5ad0',32),3)
feyn('ion',1100,860,[('f',(110,180),(550,250),YEL),('f',(550,250),(990,180),YEL),('b',(550,250),(550,620),CYA),('f',(110,690),(550,620),LIME),('f',(550,620),(990,690),LIME),('o',550,250),('o',550,620),('t',90,130,'μ^−^',110,YEL),('t',1010,130,'μ^−^',110,YEL),('t',660,460,'γ',120,CYA),('t',90,800,'e^−^',110,LIME),('t',1010,800,'e^−^',110,LIME)],S_(550,430,290,MAG,33),4)
feyn('brem',1200,880,[('f',(100,330),(420,330),YEL),('f',(420,330),(740,330),YEL),('f',(740,330),(1090,250),YEL),('b',(740,330),(1050,620),CYA),('b',(420,330),(420,680),ORG),('o',420,330),('o',740,330),('x',420,730),('t',90,270,'e^−^',110,YEL),('t',1110,190,'e^−^',110,YEL),('t',1100,730,'γ',120,CYA)],S_(620,430,290,PUR,34),5)
feyn('ann',1200,760,[('f',(110,140),(420,380),ORG),('f',(420,380),(110,620),ORG),('b',(420,380),(790,380),CYA),('f',(790,380),(1090,140),YEL),('f',(1090,620),(790,380),YEL),('o',420,380),('o',790,380),('t',70,120,'e^−^',105,ORG),('t',74,710,'e^+^',105,ORG),('t',605,310,'γ',115,CYA),('t',1130,130,'μ^−^',110,YEL),('t',1130,710,'μ^+^',110,YEL)],S_(600,380,280,LIME,35),6)
feyn('g2',1000,900,[('f',(130,770),(300,520),YEL),('f',(300,520),(500,250),YEL),('f',(500,250),(700,520),YEL),('f',(700,520),(870,770),YEL),('b',(300,520),(700,520),CYA),('b',(500,250),(500,40),ORG),('o',500,250),('o',300,520),('o',700,520),('t',90,830,'μ',115,YEL),('t',920,830,'μ',115,YEL),('t',500,640,'γ',115,CYA)],S_(500,470,300,MAG,36),7)
feyn('pair',1200,880,[('b',(90,300),(470,300),CYA),('f',(470,300),(1080,150),LIME),('f',(470,560),(470,300),LIME),('f',(1080,640),(470,560),ORG),('b',(470,560),(470,740),YEL),('x',470,790),('o',470,300),('o',470,560),('t',90,220,'γ',120,CYA),('t',1120,160,'e^−^',110,LIME),('t',1125,720,'e^+^',110,ORG)],S_(620,440,290,'#1a5ad0',37),8)
equ('gamma','γ = 1/√(1 − v^2^/c^2^)',1500,420,170,YEL,-4,S_(750,210,170,MAG,41),1); equ('life','t = γτ',900,460,240,LIME,-6,S_(450,230,190,PUR,42),2)
equ('bethe','−⟨dE/dx⟩ = K z^2^(Z/A)(1/β^2^)[½ ln(2m_e_c^2^β^2^γ^2^T_max_/I^2^) − β^2^ − δ/2]',4300,420,140,CYA,-1.5,S_(700,210,150,ORG,43)+S_(2200,220,150,MAG,44),3)
equ('surv','N = N_0_ e^−t/γτ^',1320,480,220,ORG,-5,S_(660,230,180,CYA,45),4); equ('sqrt','σ = √N',1000,500,270,CYA,-6,S_(500,250,200,MAG,46),5); equ('cos','I(θ) = I_0_ cos^2^θ',1400,440,200,LIME,-4,S_(700,220,170,PUR,47),6)
equ('dirac','(iγ^μ^∂_μ_ − m)ψ = 0',1500,460,190,MAG,-4,S_(750,230,170,YEL,48),7); equ('mass','m_μ_ = 105.7 MeV/c^2^',1500,420,170,ORG,-3,S_(750,210,160,LIME,49),8); equ('poisson','P(n) = λ^n^e^−λ^/n!',1460,460,190,YEL,-5,S_(730,230,170,'#1a5ad0',50),9)
equ('accid','R = 2τR_1_R_2_',1200,440,220,WHT,-4,S_(600,220,170,ORG,51),10); equ('pidec','π^+^ → μ^+^ + ν_μ_',1300,440,210,CYA,-5,S_(650,220,170,MAG,52),11); equ('schw','a_μ_ ≈ α/2π',1100,460,230,CYA,-5,S_(550,230,180,ORG,54),13)
equ('energy','E^2^ = p^2^c^2^ + m^2^c^4^',1560,440,190,LIME,-4,S_(780,220,170,MAG,53),12)
import screens; TX.update(screens.SC)
# ---------- lettering used by scenes.py: say('TEXT','color','style') is collected by reading that file with the 3D kit stubbed out
def label(t,c,st):
    n=max(1,len(t)); w=int(n*110+500); h=360
    if st=='price': s=price(w/2,h/2,t,2.2,0,c); 
    elif st=='plate': s=G(R(-n*24-34,-54,n*48+68,108,c,10,r=8)+T(0,32,t,88,INK,w=0),w/2,h/2)
    elif st=='tag': s=tag(w/2,h/2+70,t,200,c,-4)
    elif st=='eq': s=eq(w/2,h/2+50,t,150,c,-3,drop=8)
    else: s=T(w/2,h/2+60,t,170,c,w=26,drop=8)
    return sv(w,h,s)
def labels():
    import stub,json,re; os.makedirs('tex',exist_ok=True); K={k:v for k,v in stub.says().items()}
    def go(k):
        t,c,s=K[k]; f=f'tex/{k}'
        if os.path.exists(f+'.png'): return
        open(f+'.svg','w').write(label(t,c,s)); subprocess.run(f'rsvg-convert {f}.svg -o {f}.png && magick {f}.png -trim +repage {f}.png; rm {f}.svg',shell=True)
    with ThreadPoolExecutor(4) as X: list(X.map(go,K))
    o=subprocess.run('magick identify -format "%f %w %h\\n" tex/*.png',shell=True,capture_output=True,text=True).stdout; json.dump({a[:-4]:[int(b),int(c)] for a,b,c in (l.split() for l in o.strip().split('\n'))},open('data/dims.json','w')); print(len(K),'labels')
def run(names=None):
    os.makedirs('tex',exist_ok=True); K=[k for k in TX if not names or any(k.startswith(n) for n in names)]
    def go(k): open(f'tex/{k}.svg','w').write(TX[k]); r=subprocess.run(['rsvg-convert',f'tex/{k}.svg','-o',f'tex/{k}.png'],capture_output=True,text=True); os.remove(f'tex/{k}.svg'); return k,r.stderr
    with ThreadPoolExecutor(4) as X:
        for k,e in X.map(go,K):
            if e: print(k,e[:200])
    print(len(K),'textures')
if __name__=='__main__': (labels() if sys.argv[1:]==['labels'] else run(sys.argv[1:]))
