"""Second look for the storyboard. Import before scenes.py: swaps in the chosen character, and turns the neon city into a muted one with real sun, haze and no ink."""
import colorsys,math
import jet3d as J, hero as H
from jet3d import V,at,hx,rgba,bpy
G=dict(on=False)
CITY=('facade','brick','road','pave','roof','plaza')
def mute(c):
    h,l,s=colorsys.rgb_to_hls(*hx(c)); r=colorsys.hls_to_rgb(h,l,s*.42); r=[a*b for a,b in zip(r,(.98,.95,.78))]; return '#%02x%02x%02x'%tuple(int(255*x) for x in r)
_cel,_obj,_world,_shoot=J.cel,J.obj,J.world,J.shoot
def cel(c=J.WHT,dark=None,tex=None,**k):
    if G['on'] and (not tex or tex.startswith(CITY)): return H.env('#ffffff' if tex else mute(c),tex)
    return _cel(c,dark,tex,**k)
def obj(v,f,m,line=1.,*a,**k): return _obj(v,f,m,0 if G['on'] else line,*a,**k)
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
def host(x=0,y=0,z=0,yaw=0,pose='stand',fx='flat',spec='round',k=1.,old=False,hat=None,holdr=None,holdl=None,sh=True,**over):
    o=H.OPT['old' if old else 'S']; o={**o,'eyes':'gog'} if spec=='gog' else o; q={**H.POSES['stand'],'curl':.2,**J.POSE,**J.P_[pose],**over}; a,b=q['wind']; q['wind']=(a*1.3,b*1.3)
    H.hero(x,y,z,yaw,o,q,fx,.72*k,holdr,holdl,hat)
for n in ('building','block','ground','roofset','wallset'): setattr(J,n,city(getattr(J,n)))
J.cel,J.obj,J.world,J.shoot,J.host=cel,obj,world,shoot,host
H.obj=obj   # hero's own helpers draw people, never the city
import scenes
scenes.mural=city(scenes.mural)
