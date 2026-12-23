"""Second look for the storyboard. Import before scenes.py: swaps in the chosen character, and turns the neon city into a muted one with real sun, haze and no ink."""
import colorsys,math
import jet3d as J, hero as H
from jet3d import V,at,hx,rgba,bpy
G=dict(on=False,noink=False,wire=None,wt=.014,gray=None,check=False,chead=False,costume=None)   # noink: no outlines; wire: color of bare edges; gray: 'shade' or 'flat'; check: missing-texture checkerboard; costume: color that replaces the snow
CITY=('facade','brick','road','pave','roof','plaza')
def mute(c):
    h,l,s=colorsys.rgb_to_hls(*hx(c)); r=colorsys.hls_to_rgb(h,l,s*.42); r=[a*b for a,b in zip(r,(.98,.95,.78))]; return '#%02x%02x%02x'%tuple(int(255*x) for x in r)
_cel,_obj,_world,_shoot=J.cel,J.obj,J.world,J.shoot
def cel(c=J.WHT,dark=None,tex=None,**k):
    if G['check']: return _cel(tex='check',near=True,window=5.,flat=True)
    if G['costume'] and tex=='snow': return _cel(G['costume'],'#c98a00')
    if G['gray']:
        fl=G['gray']=='flat'
        if tex and tex.startswith('h_') and not tex.startswith('h_coat'): return _cel(tex='h_dummy' if fl else tex,rep=False,flat=True)
        if tex: c='#4a4850'
        y=sum(a*b for a,b in zip(hx(c),(.3,.59,.11))); v=.60 if fl else .22+.62*y; c='#%02x%02x%02x'%(int(255*v),int(255*v),int(255*min(1,v*1.03))); return _cel(c,**({**k,'flat':True} if fl else k))
    if G['on'] and (not tex or tex.startswith(CITY)): return H.env('#ffffff' if tex else mute(c),tex)
    return _cel(c,dark,tex,**k)
def obj(v,f,m,line=1.,*a,**k):
    if G['wire']:
        o=_obj(v,f,_cel(G['wire'],flat=True),0,*a,**k); w=o.modifiers.new('w','WIREFRAME'); w.thickness=G['wt']; w.use_even_offset=False; w.use_boundary=True; return o
    return _obj(v,f,m,0 if G['on'] or G['noink'] else line,*a,**k)
def city(f):
    def g(*a,**k):
        o=G['on']; G['on']=True
        try: return f(*a,**k)
        finally: G['on']=o
    return g
LIGHT={'day':('#7fb0b4','#ebe5c0','#cfd2b4',(1,.96,.82),4.7,(.17,.19,.40,1)),'dawn':('#6f7a9c','#f2c79a','#dcbfa0',(1,.84,.62),4.8,(.20,.17,.38,1)),'night':('#1f2a4c','#66708c','#4a5676',(.70,.80,1),2.6,(.13,.15,.32,1)),'acid':('#5d8f7c','#dfe2a0','#bccb98',(.95,1,.72),4.6,(.14,.22,.30,1))}
def world(p='day',tilt=.12):
    t,l,hz,c,e,am=LIGHT.get(p,(0,0,'#1b1a33',(.6,.7,1),1.2,(.08,.09,.2,1))); H.HAZE=hz; H.AMB=am; H.MUTE=.5; H.TINT=(.98,.90,.62,1)
    if t: H.sky(t,l)
    else: _world(p,tilt)
    H.sunlamp(); o=bpy.context.scene.collection.objects[-1].data; o.color=c; o.energy=e
def shoot(path,w=1280,h=720,samples=24,lw=.82):
    bpy.context.scene.cycles.diffuse_bounces=0
    for m in bpy.data.materials:
        try: m.cycles.emission_sampling='NONE'
        except Exception: pass
    _shoot(path,w,h,samples,lw)
H.OPT['old']={**H.OPT['S'],'coat':'#56648c','lapel':'#3f4b72','shirt':'#c9d2dc','blazer':'#6d7898','trouser':'#3a4260','skate':('#7f8db2','#c9d2dc','#9fb0c8'),'skin':'#a9a7b4','hair':'#b9c3cc'}
def host(x=0,y=0,z=0,yaw=0,pose='stand',fx='flat',spec='round',k=1.,old=False,hat=None,holdr=None,holdl=None,sh=True,opt=None,**over):
    o=H.OPT['old' if old else 'S']; o={**o,'eyes':'gog'} if spec=='gog' else o; o={**o,**(opt or {})}; q={**H.POSES['stand'],'curl':.2,**J.POSE,**J.P_[pose],**over}; a,b=q['wind']; q['wind']=(a*1.3,b*1.3)
    H.hero(x,y,z,yaw,o,q,fx,.72*k,holdr,holdl,hat)
for n in ('building','block','ground','roofset','wallset'): setattr(J,n,city(getattr(J,n)))
J.cel,J.obj,J.world,J.shoot,J.host=cel,obj,world,shoot,host
H.obj,H.cel=obj,cel
_head=H.head2
def head2(*a,**k):
    o=G['check']; G['check']=o or G['chead']
    try: return _head(*a,**k)
    finally: G['check']=o
H.head2=head2
_quad=J.quad
def quad(*a,**k):   # lettering and pictures cast no shadow
    o=_quad(*a,**k); o.visible_shadow=False; return o
J.quad=quad
import kit
kit.mural=city(kit.mural)
