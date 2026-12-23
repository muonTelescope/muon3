"""Second character kit: lanky, hard-faceted, big hands and skates, ink on people only, muted daylight city with real cast shadows.
Original designs. blender -b -P hero.py -- OUT job,job"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from jet3d import *
import jet3d
IK='#1a0f14'; jet3d.INK=IK
def dk(c,k=.5): return shade(c,k,'#1c2350',.3)
def C(c,d=None,**k): return cel(c,d or dk(c),**k)
def O(v,f,m,line=1.,**k): return obj(v,f,m,line,False,ic=IK,**k)
def L_(R,m,line=1.,uv=None,cap=True): return loft(R,m,line,False,cap,uv)
def T_(P,r,m,n=6,line=1.,flat=1.,capr=.7,uv=None): return tube(P,r,m,n,line,flat,capr,False,uv)
def B_(c,s,m,line=1.,rot=(0,0,0),taper=1.): return box(c,s,m,line,rot,taper=taper)
class fr(at):
    """Local frame at p with z along d and x kept close to side."""
    def __init__(s,p,d,side=(1,0,0),k=1.):
        z=V(d).normalized(); x=V(side); x=(x-z*x.dot(z)); x=x.normalized() if x.length>.05 else z.orthogonal().normalized(); y=z.cross(x); m=Matrix((x,y,z)).transposed().to_4x4(); m.translation=V(p); s.m=m@Matrix.Scale(k,4)
def hand2(p,d,m,s=1,k=1.,curl=.25,side=None):
    """Oversized blocky hand. s: thumb side."""
    with fr(p,d,side or (1,0,0),k):
        L_([[(-.075,-.045,0),(.075,-.045,0),(.075,.045,0),(-.075,.045,0)],[(-.115,-.055,.1),(.115,-.055,.1),(.115,.05,.1),(-.115,.05,.1)],[(-.11,-.05,.2),(.11,-.05,.2),(.11,.04,.2),(-.11,.04,.2)]],m,1.)
        for i in range(4):
            x=-.084+i*.056; l=(.11,.14,.135,.1)[i if s>0 else 3-i]; T_([(x,-.005,.18),(x*1.12,-.005-curl*.09,.2+l*.62),(x*1.12,-.005-curl*.34,.2+l*(1.35-curl*.5))],[.031,.03,.02],m,5,.8)
        T_([(s*-.085,-.02,.05),(s*-.17,-.06,.12),(s*-.17,-.1,.22)],[.04,.038,.022],m,5,.8)
def skate2(p,yaw=0,pitch=0,roll=0,c='#d8d2c0',c2='#c8324a',w='#b9e23a',k=1.,low=False):
    """Huge angular skate, toe towards -Y."""
    with at(p,(pitch,roll,yaw),k):
        R=lambda x,y0,y1,z,t=.8:[(-x*t,y0,z),(x*t,y0,z),(x,(y0+y1)/2,z),(x*t,y1,z),(-x*t,y1,z),(-x,(y0+y1)/2,z)]
        e=.09 if low else 0; L_([R(.15,-.5,.2,-.2,.62),R(.17,-.5,.22-e,-.1,.62),R(.16-e*.3,-.33,.21-e,.0,.75),R(.145-e*.4,-.18,.2-e,.1)]+([] if low else [R(.155,-.19,.21,.2),R(.165,-.2,.22,.27)]),C(c),1.15)
        L_([R(.162,-.53,-.24,-.21,.6),R(.182,-.53,-.24,-.12,.6),R(.165,-.4,-.24,-.05,.7)],C(c2),.9); low or (L_([R(.175,-.21,.23,.21),R(.185,-.225,.245,.28)],C(c2),.8),L_([[(-.07,-.33,.0),(.07,-.33,.0),(.07,-.24,.0),(-.07,-.24,.0)],[(-.095,-.29,.35),(.095,-.29,.35),(.08,-.2,.33),(-.08,-.2,.33)]],C(c),.9))
        for z,y in ((.03,-.335),(.13,-.255))[:1 if low else 2]: B_((0,y,z),(.27,.05,.04),C(c2),.6,(-20,0,0))
        L_([[(-.05,-.46,-.33),(.05,-.46,-.33),(.05,.24,-.33),(-.05,.24,-.33)],[(-.08,-.5,-.2),(.08,-.5,-.2),(.08,.22,-.2),(-.08,.22,-.2)]],C('#6d7480'),.9)
        for i,y in enumerate((-.42,-.2,.02,.24)): cyl((-.05,y,-.37),(.05,y,-.37),.105,C(w),9,.9); cyl((-.056,y,-.37),(.056,y,-.37),.045,C('#3b3a48'),6,0)
SKD=.475
def lock(P,r,m,n=5,flat=.5): T_(P,r,m,n,1.,flat,.25)
def head2(fx='set',o={}):
    sk,ha,sd=o.get('skin','#DDA680'),o.get('hair','#F3DD84'),'#33263a'
    L_([rg(z,a,b,c,10) for z,a,b,c in ((-.25,.05,.05,-.09),(-.215,.09,.085,-.065),(-.12,.13,.13,-.03),(-.0,.152,.155,-.008),(.09,.16,.165,.0),(.17,.15,.16,.008),(.24,.1,.11,.012))],C(sk)); face('h_'+fx,-.235,.16,HEAD[:6])
    L_([[(-.024,-.15,-.05),(.024,-.15,-.05),(.012,-.15,.05),(-.012,-.15,.05)],[(-.03,-.232,-.062),(.03,-.232,-.062),(.006,-.175,.04),(-.006,-.175,.04)]],C(sk),.7)
    # undercut on screen right and back, parting high, one heavy fall of hair to the jaw on screen left
    L_([arcring(z,a,b,c,58,302,.02,10) for z,a,b,c in ((-.09,.13,.14,-.005),(.0,.152,.16,.0),(.1,.162,.172,.004),(.2,.13,.14,.01))],C(sd),.8)
    h=C(ha,'#c08a45'); L_([rg(z,a,b,c,8) for z,a,b,c in ((.13,.165,.175,.012),(.215,.165,.17,.01),(.285,.11,.12,.02),(.31,.04,.05,.02))],h,.9)
    w=o.get('hw',(0,0))
    for y,x,z,r,e in ((-.13,-.2,-.06,.075,-.05),(-.085,-.27,-.12,.09,-.07),(-.02,-.29,-.17,.095,-.04),(.06,-.27,-.2,.09,-.02),(.13,-.2,-.24,.08,.03)):
        lock([(.1,y*.8-.02,.235),(-.03,y-.03,.33),(-.17,y-.03,.25),(x+w[0]*.4,y-.02+w[1]*.4,.05),(x+e+w[0],y+w[1],z)],[.05,r*.95,r*1.15,r,.012],h)
    lock([(.12,-.1,.22),(.05,-.2,.27),(-.08,-.235,.2),(-.185+w[0]*.3,-.2,.06),(-.17+w[0]*.6,-.19,-.08)],[.03,.055,.062,.05,.008],h)
    for a,b,c,r in (((-.02,.02,.29),(.05,.05,.38),(.14,.08,.4),.05),((-.05,.1,.27),(.02,.16,.33),(.09,.22,.32),.05)): lock([a,b,c],[r,r*.8,.006],h)
    cyl((.15,.02,-.01),(.178,.03,-.01),.042,C(sk),6,.7)
    g=o.get('eyes','round')
    if g in('round','tint'):
        for s in (-1,1):
            ring((s*.071,-.186,.035),.062,.011,C('#E8B33C','#8f5a1c'),8,(0,0,s*14),.7,4)
            if g=='tint':
                with at((s*.071,-.19,.035),(0,0,s*14)): O([(.056*math.cos(i*math.pi/4),0,.056*math.sin(i*math.pi/4)) for i in range(8)],[tuple(range(8))],glass('#ff8a1f',.72),0,fix=False)
        B_((0,-.194,.045),(.034,.014,.014),C('#E8B33C','#8f5a1c'),.6)
    if g=='gog' or o.get('gog'):
        z0=-.022 if g=='gog' else .125; L_([arcring(z,.185,.195,-.004,-60,60,.05,6) for z in (z0,z0+.12)],C('#d8632b')); L_([arcring(z,.236,.246,-.004,-48,48,.012,6) for z in (z0+.022,z0+.098)],C('#8fd3d8','#2f6d8e'),.6)
    if o.get('phones'):
        c=C(o['phones']); 
        for s in (-1,1): cyl((s*.15,.02,-.02),(s*.235,.02,-.02),.095,c,8); cyl((s*.235,.02,-.02),(s*.25,.02,-.02),.055,C('#e8e2cf'),6,.6)
        T_([(.2*math.sin(a),.06,.02+.35*math.cos(a)) for a in [math.radians(x) for x in range(-84,85,28)]],.028,c,4)
POSES=dict(
 stand=dict(la=((-.34,.12,-1),(.16,-.5,-.9)),ra=((.3,.02,-1),(.05,-.3,-1)),ll=((-.2,-.08,-1),(-.12,.1,-1)),rl=((.26,-.16,-1),(.12,.12,-1)),lean=(-3,5,8),hd=(8,-6,-12),fl=(-22,0,0),fr=(20,0,0),wind=(.03,.05),curl=.45),
 carve=dict(la=((-.72,-.25,-.42),(-.5,-.8,-.25)),ra=((.72,.5,.3),(.5,-.1,.85)),ll=((-.5,-.68,-.55),(-.3,-.62,-.72)),rl=((.6,-.1,-.7),(.1,.72,-.72)),ft=((-.5,-.72),(.52,.6)),hz=1.22,pole=((-.35,-1,.2),(.75,-1,0)),lean=(30,14,-16),hd=(-24,-12,14),fl=(-20,0,10),fr=(30,0,0),wind=(.34,.34),curl=.12),
 jump=dict(la=((-.8,.1,.55),(-.35,-.35,.9)),ra=((.75,-.4,-.35),(.45,-.95,-.05)),ll=((-.62,-.72,-.1),(-.2,.45,-.85)),rl=((.42,-.7,-.45),(.45,.2,-.95)),lean=(14,-8,10),hd=(-12,6,-8),fl=(-24,-26,10),fr=(24,-20,12),wind=(.1,.42),curl=0,air=1.),
 grind=dict(la=((-.75,.35,.1),(-.6,-.35,.75)),ra=((.7,-.55,-.2),(.75,-.65,.1)),ll=((-.62,-.35,-.62),(-.3,.25,-.9)),rl=((.62,-.5,-.5),(.5,.1,-.85)),ft=((-.62,0),(.55,0)),hz=1.2,pole=((-.5,-1,.1),(.5,-1,.1)),lean=(22,10,20),hd=(-16,-10,-22),fl=(-84,0,0),fr=(-84,0,0),wind=(.32,.22),curl=.08))
def ik(h,t,pole,a,b):
    d=t-h; l=min(d.length,(a+b)*.995); n=d.normalized(); p=V(pole); p=(p-n*p.dot(n)).normalized(); c=(a*a+l*l-b*b)/(2*a*l); return h+n*a*c+p*a*math.sqrt(max(0,1-c*c)),h+n*l
def hero(x=0,y=0,z=0,yaw=0,opt='A',pose='stand',fx='set',k=.72,holdr=None,holdl=None,hat=None,**over):
    o=OPT[opt] if isinstance(opt,str) else opt; q={**(POSES[pose] if isinstance(pose,str) else pose),**over}; co=C(o['coat']) if not o['coat'].startswith('h_') else cel(tex=o['coat'],dark='#6f6c96'); sh_,tr,sk=C(o['shirt']),C(o['trouser']),C(o.get('skin','#DDA680')); bl=C(o['blazer']); T1,T2,hw=.76,.78,.105; kn={};an={}
    for s,n in ((-1,'ll'),(1,'rl')): a,b=q[n]; kn[n]=V((s*hw,0,0))+nz(a)*T1; an[n]=kn[n]+nz(b)*T2
    zh=q.get('air',0)+SKD*o.get('sk',1)-min(p.z for p in an.values())
    if q.get('air') is True: zh=0
    if q.get('ft'):
        zh=q['hz']+SKD*(o.get('sk',1)-1); q={**q}
        for (s,n),t,po in zip(((-1,'ll'),(1,'rl')),q['ft'],q['pole']): kn[n],an[n]=ik(V((s*hw,0,0)),V((t[0],t[1],-(q['hz']-SKD))),po,T1,T2); q[n]=(None,an[n]-kn[n])
    with at((x,y,z),(0,0,yaw),k),at((0,0,zh)):
        for s,n,f in ((-1,'ll','fl'),(1,'rl','fr')):
            K,A=kn[n],an[n]; u=nz(q[n][1]); H=V((s*hw,0,.0)); w={'slim':(.125,.13,.1,.088,.09),'flare':(.13,.135,.115,.17,.31),'baggy':(.17,.21,.2,.24,.31)}[o['fit']]
            T_([H,H.lerp(K,.45),K,K.lerp(A,.5),A-u*(.12 if o['fit']=='slim' else -.05)],w,tr,6,1.1,1.,.95)
            if o.get('cuff'): T_([A-u*.3,A+u*.07],[.285,.335],cel(tex=o['cuff'],dark='#6f6c96'),6,1.1,1.,.97)
            if o['fit']!='slim': B_(K+V((0,-w[2]*.98,-.02)),(.15,.03,.17),C(o['trouser'],k=.62) if 0 else C(dk(o['trouser'],.8)),.7,(8,0,0))
            skate2(A,*[*q[f]],c=o['skate'][0],c2=o['skate'][1],w=o['skate'][2],k=o.get('sk',1),low=o['fit']!='slim')
        with at((0,0,0),q['lean']):
            L_([rg(a,b,c,0,8) for a,b,c in ((-.16,.14,.13),(-.04,.2,.16),(.05,.18,.145))],tr); L_([rg(a,b,c,0,8) for a,b,c in ((.03,.165,.135),(.28,.165,.13),(.52,.215,.15),(.66,.19,.13),(.74,.07,.07))],sh_); B_((0,-.146,.045),(.33,.03,.05),C('#4a3324'),.6); B_((0,-.166,.045),(.07,.02,.065),C('#E8B33C','#8f5a1c'),.6)
            O([(-.075,-.118,.755),(.075,-.118,.755),(.05,-.168,.66),(0,-.178,.5),(-.05,-.168,.66)],[(0,4,3,2,1)],sk,0,fix=False)
            for zz in (.16,.28,.4): B_((0,-.146-(zz-.16)*.06,zz),(.02,.012,.02),C('#2a2230'),0)
            wx,wy=q['wind']; Lt=o['len']; j=(0,-.09,.03,-.05,.06,-.1,.02,-.06); G=o.get('gap',34)
            if Lt>.3: L_([arcring(zz,a,b,0,g,360-g,.03,10,jj,dx,dy) for zz,a,b,g,jj,dx,dy in ((-Lt,.34,.3,G+16,j,wx,wy),(-Lt*.55,.29,.25,G+8,None,wx*.55,wy*.55),(-.06,.205,.175,G,None,wx*.08,wy*.08),(.2,.185,.155,G-4,None,0,0),(.52,.245,.175,G-4,None,0,0),(.66,.215,.155,G,None,0,0),(.75,.1,.1,G+4,None,0,0))],co,1.1,2)
            else: L_([arcring(zz,a,b,0,g,360-g,.028,10,None) for zz,a,b,g in ((-Lt,.235,.2,G+8),(.2,.19,.158,G-6),(.52,.247,.178,G-6),(.66,.217,.157,G),(.75,.1,.1,G+4))],co,1.1,2)
            for s in (-1,1):
                L_([[(s*.03,-.1,.77),(s*.105,-.06,.8),(s*.11,-.1,.79),(s*.045,-.135,.76)],[(s*.05,-.18,.56),(s*.17,-.165,.62),(s*.17,-.185,.61),(s*.052,-.2,.545)]],sh_,.8)                                  # open shirt collar
                if o['blazer']!=o['shirt']: L_([[(s*.1,-.1,.74),(s*.17,-.08,.7),(s*.17,-.12,.69),(s*.11,-.14,.73)],[(s*.07,-.19,.26),(s*.18,-.185,.44),(s*.18,-.205,.43),(s*.075,-.21,.25)]],bl,.8)       # blazer lapel
                e=.05 if o.get('high') else 0; L_([[(s*.09,.02,.78+e*1.3),(s*.2,-.02,.74+e*1.2),(s*.21,-.06,.73+e*1.1),(s*.115,-.1,.76+e)],[(s*.13,-.17,.3),(s*.235,-.16,.5),(s*.24,-.19,.49),(s*.135,-.2,.29)]],C(o['lapel']),.9)
            if o.get('high'): L_([arcring(zz,a,b,.01,62,298,.03,8) for zz,a,b in ((.7,.13,.11),(.84,.15,.14),(.97,.2,.2))],C(o['lapel']),1.)
            for s,n in ((-1,'la'),(1,'ra')):
                a,b=nz(q[n][0]),nz(q[n][1]); S=V((s*.245,0,.62)); E=S+a*.47; H=E+b*.42; T_([S-V((s*.09,0,-.02)),S+a*.06,S.lerp(E,.6),E,E.lerp(H,.5),H],[.09,.12,.1,.098,.105,.135],co,6,1.1,1.,.9,uv=1.); T_([H-b*.09,H+b*.02],[.142,.15],C(o['lapel']),6,.9,1.,.98); T_([H-b*.02,H+b*.06],[.062,.056],sk,6,.7)
                hand2(H+b*.05,b,C(o['glove']) if o.get('glove') else sk,s,o.get('hand',1.05),q['curl'],V((0,-1,0)) if pose=='stand' or b.z<-.6 else None)
                h_=holdl if s<0 else holdr
                if h_:
                    with at(H+b*.17+V((0,-.07,0)),(0,0,0),1.4): h_()
            if o.get('bag'):
                m=C('#7b6145'); P=[(-.2,-.06,.73),(-.14,-.21,.6),(.0,-.235,.42),(.14,-.23,.22),(.26,-.1,.02)]; L_([[V(p)+V((.035,0,.04)),V(p)+V((-.035,0,-.04)),V(p)+V((-.035,-.022,-.04)),V(p)+V((.035,-.022,.04))] for p in P],m,.8); B_((-.065,-.245,.5),(.1,.03,.1),C('#d9d4c4'),.7,(0,40,0)); L_([[V(p)+V((.035,0,.04)),V(p)+V((-.035,0,-.04)),V(p)+V((-.035,.022,-.04)),V(p)+V((.035,.022,.04))] for p in ((-.2,.0,.74),(-.1,.21,.6),(.08,.24,.36),(.26,.14,.04))],m,.8)
                with at((.4,.06,-.2),(0,-12,80)): B_((0,0,0),(.5,.19,.36),C('#8d9168'),1.,taper=.94); B_((0,-.1,.07),(.52,.03,.26),C('#7a7e58'),.8); [B_((d,-.125,-.05),(.06,.02,.13),C('#7a3b33'),.6) for d in (-.13,.13)]
            T_([(0,.0,.68),(0,-.015,.86)],.068,sk,6,.8)
            with at((0,-.03,1.05),q['hd'],o.get('head',1.0)): head2(fx,{**o,'hw':(q.get('hx',0),q['wind'][1]*.25)})
            if hat=='note':
                with at((0,-.03,1.05),q['hd'],o.get('head',1.0)): quad((-.02,-.3,.2),.27,.19,'note',(-12,0,4))
OPT={
 'A':dict(name='Wool coat',coat='#6f2140',lapel='#571732',shirt='#3f86c6',blazer='#aeb2c2',trouser='#34333f',fit='slim',len=1.0,skate=('#d9d3c2','#9c2f48','#c9d24a'),bag=1,sk=1.0),
 'B':dict(name='Splash coat',coat='h_coatb',lapel='#d23c76',shirt='#efeadb',blazer='#4b4a63',trouser='#9a8a56',fit='flare',len=.86,skate=('#d6457c','#efeadb','#b6d63c'),phones='#3fa9b8',sk=1.05),
 'C':dict(name='Courier',coat='#8f97a8',lapel='#6d7488',shirt='#efeadb',blazer='#efeadb',trouser='#a5905a',fit='baggy',len=.1,cuff='h_cuff',skate=('#3f8f8a','#e9dfc4','#e8b33c'),gog=1,glove='#e9e4d4',bag=1,hand=1.25,sk=1.2,head=.96),
 'D':dict(name='High collar',coat='h_coatd',lapel='#2b3566',shirt='#efeadb',blazer='#59607c',trouser='#3a3547',fit='slim',len=1.12,skate=('#efe8d2','#d8632b','#e8733c'),eyes='tint',high=1,hand=1.15,sk=1.25,head=.94,glove='#3a3547')}
OPT['C']['blazer']=OPT['C']['shirt']
OPT['S']={**OPT['B'],'name':'Sawaiz','trouser':OPT['A']['trouser'],'fit':'slim','phones':None,'len':.95,'sk':1.05}   # the chosen one: B's coat, A's trousers, no headphones
# ---------------- muted daylight city: painted textures, no ink, real sun shadows, haze
HAZE='#cfd2b4'; AMB=(.17,.19,.40,1); MUTE=1.; TINT=(1,1,1,1)
def env(c='#ffffff',tex=None,hz=1.):
    k=('env',c,tex,hz)
    if k in MATS: return MATS[k]
    m,t,o,N,L=nodes('env'); d=N('ShaderNodeBsdfDiffuse'); e=N('ShaderNodeEmission'); a=N('ShaderNodeAddShader'); mu=N('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mu.inputs['Factor'].default_value=1; A,B=[i for i in mu.inputs if i.type=='RGBA'][:2]; B.default_value=AMB; d.inputs[0].default_value=A.default_value=rgba(c)
    if tex: i=N('ShaderNodeTexImage'); i.image=bpy.data.images.load(TEX+tex+'.png',check_existing=True); hs=N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=MUTE; L(i.outputs[0],hs.inputs['Color']); ti=N('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); ti.inputs['Factor'].default_value=1; ta,tb=[z for z in ti.inputs if z.type=='RGBA'][:2]; tb.default_value=TINT; to=[z for z in ti.outputs if z.type=='RGBA'][0]; L(hs.outputs[0],ta); L(to,d.inputs[0]); L(to,A)
    L([z for z in mu.outputs if z.type=='RGBA'][0],e.inputs[0]); L(d.outputs[0],a.inputs[0]); L(e.outputs[0],a.inputs[1])
    cd=N('ShaderNodeCameraData'); mr=N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=10; mr.inputs['From Max'].default_value=120; mr.inputs['To Max'].default_value=.82*hz; L(cd.outputs['View Distance'],mr.inputs['Value']); hzE=N('ShaderNodeEmission'); hzE.inputs[0].default_value=rgba(HAZE); mx=N('ShaderNodeMixShader'); L(mr.outputs[0],mx.inputs[0]); L(a.outputs[0],mx.inputs[1]); L(hzE.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); MATS[k]=m; return m
def E_(c,s,m,uv=None,rot=(0,0,0),taper=1.): return box(c,s,m,0,rot,uv=uv,taper=taper)
def sky(top='#8fb3b0',low='#e9e4bf'):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); N=t.nodes.new; o=N('ShaderNodeOutputWorld'); b=N('ShaderNodeBackground'); g=N('ShaderNodeNewGeometry'); s=N('ShaderNodeSeparateXYZ'); r=N('ShaderNodeValToRGB'); p=N('ShaderNodeLightPath'); L=t.links.new; e=r.color_ramp.elements; e[0].position=.0; e[0].color=rgba(low); e[1].position=.55; e[1].color=rgba(top)
    n=N('ShaderNodeMath'); n.operation='MULTIPLY'; n.inputs[1].default_value=-1; L(g.outputs['Incoming'],s.inputs[0]); L(s.outputs['Z'],n.inputs[0]); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs[0]); L(p.outputs['Is Camera Ray'],b.inputs[1]); L(b.outputs[0],o.inputs[0])
def sunlamp():
    l=bpy.data.lights.new('s','SUN'); l.energy=4.7; l.angle=0; l.color=(1,.96,.82); o=bpy.data.objects.new('s',l); o.rotation_euler=(-SUN).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
def floor(tex='h_pave',s=120,rep=5.,z=0): n=2*s/rep; obj([(-s,-s,z),(s,-s,z),(s,s,z),(-s,s,z)],[(0,1,2,3)],env(tex=tex),0,False,[[(0,0),(n,0),(n,n),(0,n)]],fix=False)
def plaza(mural='f_pion',seed=3):
    sky(); sunlamp(); floor(); q=random.Random(seed); cn=env(tex='h_conc'); st=env('#55618a'); rd=env('#b5533c')
    for i in range(9): E_((9.5,9+i*.62,.19+i*.38),(7,.64,.38),cn,3)                                   # stairs
    for x in (6.1,12.9): 
        for i in range(0,9,2): E_((x,9+i*.62,.95+i*.38),(.1,.1,1.2),st)
        T=[(x,8.7,1.4),(x,9+8*.62,1.55+8*.38)]; tube(T,.07,st,6,0)
    E_((9.5,18.6,1.75),(7,8.2,3.5),cn,3)
    for x in (-15,-2.5,17): E_((x,15,5.5),(1.7,1.7,11),cn,4); E_((x,15,10.4),(3.4,2.6,1.0),cn,4)       # flyover
    E_((0,15,11.7),(90,5.5,1.6),st); E_((0,12.2,12.7),(90,.2,.9),env('#8fa39a'))
    E_((-8.5,11.5,2.1),(9.5,.6,4.2),env('#a9ae8f'),4); E_((-8.5,11.5,4.3),(9.9,.9,.25),cn)
    a,b=jet3d.DIM[mural]; h=min(3.5,8.6*b/a); quad((-8.5,11.15,2.15),h*a/b,h,mural)
    for i in range(7): E_((-5.2+i*1.6,6.8,.45),(.09,.09,.9),rd)
    tube([(-6.4,6.8,.92),(5.6,6.8,.92)],.075,rd,6,0)
    for i in range(26):
        x=-75+i*6+q.uniform(-1,1); y=q.choice((30,38,52,70)); h=q.uniform(12,34)*(1+y/90); w=q.uniform(6,11); E_((x,y+i*.13,h/2),(w,8+i*.07,h),env(tex=f'h_fac{q.randrange(5)}'),12); q.random()<.5 and E_((x+q.uniform(-2,2),y,h+1),(2.4,2.4,2),cn)
    for x,c in ((-13.5,'#c98f3e'),(14.5,'#3f8f8a')): E_((x,8.5,.75),(1.0,1.0,1.5),env(c)); E_((x,8.5,1.55),(1.15,1.15,.12),env('#e4dfc6'))
def studio(): sky('#b9bd9a','#d9d8b4'); sunlamp(); obj([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],env('#c3bf98'),0,False,fix=False)
def go(path,w=1280,h=720,lw=.78):
    s=bpy.context.scene; s.cycles.diffuse_bounces=0
    for m in bpy.data.materials:
        try: m.cycles.emission_sampling='NONE'
        except Exception: pass
    shoot(path,w,h,40,lw)
V_={'A':('carve','grin',26,'f_pion'),'B':('jump','shout',14,'f_g2'),'C':('grind','grin',-18,'f_brem'),'D':('carve','set',10,'f_ann')}
def job(n,out):
    if n[-1]=='S' and n[:-1] in('carve','jump','grind'):
        reset(); p=n[:-1]; plaza({'carve':'f_pion','jump':'f_g2','grind':'f_brem'}[p],{'carve':68,'jump':66,'grind':67}[p])
        if p=='grind': hero(.2,6.8,.995,0,'S',p,'grin'); camera((-1.75,3.5,.75),(.2,6.8,1.98),25,-9)
        elif p=='jump': hero(.4,1.2,.3,14,'S',p,'shout'); camera((-1.25,-1.75,.3),(.3,1.3,1.98),21,8)
        else: hero(-.35,.6,0,10,'S',p,'set'); camera((.95,-2.05,.3),(-.25,.8,1.0),23,9)
        return go(f'{out}/hero_{p}S.jpg',1600,900)
    if n=='facesS': reset(); studio(); [hero(-1.35+i*.9,0,0,(-24,-8,10,-14)[i],'S','stand',f) for i,f in enumerate(('set','grin','shout','grin'))]; camera((0,-5.2,2.15),(0,0,1.98),55); return go(f'{out}/hero_facesS.jpg',1600,700)
    reset(); k,o=n[:-1],n[-1]
    if k=='act':
        p,f,yw,mu=V_[o]; plaza(mu,ord(o)); 
        if p=='grind': hero(.2,6.8,.995,0,o,p,f); camera((-1.75,3.5,.75),(.2,6.8,1.98),25,-9)
        elif p=='jump': hero(.4,1.2,.3,yw,o,p,f); camera((-1.25,-1.75,.3),(.3,1.3,1.98),21,8)
        else: hero(.35 if o=='A' else -.35,.6,0,yw,o,p,f); camera((.75,-2.15,.32) if o=='A' else (.95,-2.05,.3),(.18 if o=='A' else -.25,.8,1.0),23,-7 if o=='A' else 9)
        go(f'{out}/hero_act{o}.jpg',1600,900)
    if k=='turn':
        studio(); [hero(-2.55+i*1.7,0,0,y,o,'stand','set') for i,y in enumerate((0,-42,-90,180))]; camera((0,-9.6,1.5),(0,0,1.13),50); go(f'{out}/hero_turn{o}.jpg',1600,900)
    if k=='face':
        studio(); hero(0,0,0,-24,o,'stand','set' if o in 'AD' else 'grin'); camera((-.1,-2.6,2.25),(0,0,2.05),62); go(f'{out}/hero_face{o}.jpg',900,900)
    if k=='line': plaza('f_decay',9); [hero(-2.7+i*1.8,1.2,0,(8,4,-4,-10)[i],a,'stand',('set','grin','grin','set')[i]) for i,a in enumerate('ABCD')]; camera((0,-5.2,.6),(0,1.2,1.2),29); go(f'{out}/hero_line.jpg',1600,900)
if __name__=='__main__':
    import traceback; a=sys.argv[sys.argv.index('--')+1:]
    for n in a[1].split(','):
        try: job(n,a[0])
        except Exception as e: print('Error',n,repr(e),traceback.format_exc().strip().split('\n')[-3],flush=True)
