# blender -b --factory-startup --python render_story.py -- CASE_DIR BOARD_GLB OUTDIR scale samples VIEWS DATA_DIR
import bpy, json, math, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import *
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'render_sims.py')).read(); src=src[src.index("D = a[6]"):src.index("def frame(")]; exec(src)
RES=(1280,720)
def go(sc,n,*k,**q): R.shoot(sc,n,*k,res=RES,**q)
def spot(sc,loc,tgt,e,size=.5,col=(1,.95,.85),blend=.6,r=.05):
    l=bpy.data.lights.new("s","SPOT"); l.energy=e; l.spot_size=size; l.spot_blend=blend; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new("s",l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
def reveal(i,az,el,dist):
    sc=reset(); m=mats(); parts(m); c=(P["RX"]*mm,98*mm,66*mm); dark(sc,c,.42,(P["Z0"]-.2)*mm,.25,2.2)
    spot(sc,(c[0]-.3,c[1]-.9,1.3),c,38,.42); spot(sc,(c[0]+.9,c[1]+.6,.7),c,22,.5,(.5,.7,1)); go(sc,f"reveal{i}",(c[0],c[1]-.015,.062),az,el,dist,60)
def tilemesh(T):
    h=json.load(open(f"{D}/tile{T:02d}.json")); return h
def ring():     # 24 tiles along the beam x 256 round it = 6144; real outlines, simplified arrangement
    sc=reset(); H=[tilemesh(t) for t in range(1,13)]; Rin=1.157; V=[];F=[]; tilt=math.radians(36); random.seed(4)
    me={}
    vin=mat("vin",(.02,.02,.024),.3,0,1,.4); gold=glow("g",(1,.62,.1),6)
    zoff=0
    for side in (1,-1):
        z0=0.0
        for h in H:
            w=max(p[0] for p in h)
            pts=[((p[0]+1)*side/1000,p[1]/1000) for p in h]
            for k in range(256):
                f=2*math.pi*k/256; er=(math.cos(f),math.sin(f)); dr=(math.cos(f+tilt),math.sin(f+tilt)); n=(-dr[1],dr[0]); b=len(V)
                for s in (-.0035,.0035):
                    for z,r in pts: V.append((er[0]*Rin+dr[0]*r+n[0]*s,z,er[1]*Rin+dr[1]*r+n[1]*s))
                F+= [(b,b+1,b+2,b+3),(b+4,b+5,b+6,b+7)]+[(b+j,b+(j+1)%4,b+4+(j+1)%4,b+4+j) for j in range(4)]
    m_=bpy.data.meshes.new("ring"); m_.from_pydata(V,[],F); m_.materials.append(vin); o=bpy.data.objects.new("ring",m_); sc.collection.objects.link(o); print("tiles",len(V)//8)
    g=bpy.data.meshes.new("one"); 
    k0=int(256*150/360); b=((12+3)*256+k0)*8; g.from_pydata(V[b:b+8],[],F[:6]); g.materials.append(gold); q=bpy.data.objects.new("one",g); q.scale=(1.001,1.001,1.001); sc.collection.objects.link(q)
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.02,.035,.09,1); w.node_tree.nodes["Background"].inputs[1].default_value=.35
    for loc,e,z,col in (((-3,-4,3),700,2,(1,.85,.65)),((4,-3,1),300,2,(.5,.7,1)),((0,4,2),420,2,(1,.6,.35)),((0,-.2,0),40,.6,(1,.8,.6))):
        l=bpy.data.lights.new("a","AREA"); l.energy=e; l.size=z; l.color=col; x=bpy.data.objects.new("a",l); x.location=loc; x.rotation_euler=(-Vector(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(x)
    go(sc,"ring1",(0,0,-.1),222,14,9.2,50); go(sc,"ring2",(0,0,0),240,8,7.4,50); 
    e=Vector(((V[b][0]+V[b+2][0])/2,(V[b][1]+V[b+2][1])/2,(V[b][2]+V[b+2][2])/2)); go(sc,"ring3",e*1.0,250,22,2.1,46)
def dock(i,dz,az):
    sc=reset(); m=mats(); gold=mat("tg",(.02,.02,.024),.25,0,1,.5); 
    for n in P["frame"]: stl(n,m["alu"] if "bracket" not in n else m["zinc"])
    for n in P["prints"]: stl(n,m["acc"] if n!="case_base" else m["pla"])
    for k in range(3): o=stl(f"tile_{k}",m["vin"],(0,0,dz if k==2 else 0)); q=stl(f"coupler_{k}",m["brass"],(0,0,dz if k==2 else 0)); (k==2 and dz and setattr(o,"rotation_euler",(0,math.radians(8*dz/160),0)))
    c=(P["RX"]*mm,98*mm,95*mm); dark(sc,c,.42,(P["Z0"]-.2)*mm,.3,2.6); spot(sc,(c[0]-.2,c[1]-.5,1.5),(c[0],c[1],.15+dz*mm),46,.4); spot(sc,(c[0]+.8,c[1]+.7,.8),c,26,.5,(.5,.7,1)); go(sc,f"dock{i}",(c[0],c[1],.115),az,16,1.05,52)
B_=None
def lap(i,car,tgt,az,el,dist,lens=38,trail=True,extra=None,cr=.55):
    sc=reset(); board(); c=(W/2*mm,-H/2*mm,.001); dark(sc,c,.17,-.004,.10,1.2); T=1.72
    b=json.load(open(D+"/board.json")); N=("SIG0","TIA0","CIN0","HIT0")
    segs=[[(t["a"][0],-t["a"][1],T),(t["b"][0],-t["b"][1],T)] for t in b["tracks"] if t["net"] in N]
    if trail: tubes("trk",segs,.16,glow("trk",(1,.55,.08),5))
    for x,y in ((8,-4),(26,-3),(24,-22),(48,-24),(30,-38)): spot(sc,(x*mm+.02,(y-14)*mm,.075),(x*mm,y*mm,0),.55,.55,(.85,.92,1),.5,.004)
    if car: bpy.ops.mesh.primitive_uv_sphere_add(radius=cr*mm,location=(car[0]*mm,-car[1]*mm,(car[2] if len(car)>2 else T+cr)*mm),segments=32,ring_count=16); bpy.context.object.data.materials.append(glow("car",(1,.8,.25),22)); l=bpy.data.lights.new("cl","POINT"); l.energy=.02; l.color=(1,.7,.2); l.shadow_soft_size=.002; o=bpy.data.objects.new("cl",l); o.location=(car[0]*mm,-car[1]*mm,(T+3)*mm); sc.collection.objects.link(o)
    go(sc,f"lap{i}",(tgt[0]*mm,-tgt[1]*mm,.002),az,el,dist,lens)
    cam=sc.camera
def void(i,frac):
    sc=reset(); ed=glow("edge",(.75,.82,1),1.6); q=P["Q"]
    for z in P["zt"]:
        for s in (-3.5,3.5): tubes("o",[[(x,y,z+s) for x,y in q+q[:1]]],.25,ed)
        tubes("v",[[(x,y,z-3.5),(x,y,z+3.5)] for x,y in q],.25,ed)
    for k in range(3): stl(f"tile_{k}",mat("sc",(.2,.3,.7),.1,0,.07))
    d=load("tracks"); L=d["muons"]["triple"]; t=L[3]; top=t[0][2]; bot=t[-1][2]
    if frac<=1:
        zc=top-(top-bot)*frac; p=[u for u in t if u[2]>=zc] or t[:1]; u=t[0]; v=t[-1]; g=[u[k]+(v[k]-u[k])*max(frac,.10) for k in range(3)]; tubes("mu",[p+[g]],.6,glow("mu",(1,.62,.1),7)); bpy.ops.mesh.primitive_uv_sphere_add(radius=2.2*mm,location=Vector(g)*mm); bpy.context.object.data.materials.append(glow("h",(1,.8,.3),14))
    c=(CX*mm-.015,.1,.08); dark(sc,c,.42,-1.2,.03,.8); go(sc,f"void{i}",c,142,14,1.0,55)
def sky(i,n):
    sc=reset(); d=load("tracks"); M_=d["muons"]; src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'render_sims.py')).read(); g=dict(globals()); exec(src[src.index("def frame("):src.index("def muons(")],g); g["frame"](.55,tiles=.30)
    for k,c,s,r in (("triple",(1,.62,.10),5,.55),("pair",(.10,.75,1),3,.42),("single",(.35,.38,.55),1.0,.3)): tubes(k,M_[k][:max(1,int(len(M_[k])*n))] if (n>.2 or k=="triple") else [],r,glow(k,c,s))
    c=(CX*mm,.1,.078); dark(sc,c,.42,(P["Z0"]-.2)*mm,.45,6); go(sc,f"sky{i}",c,142,17,.98,50)
def light(i,blue,green,sip):
    sc=reset(); d=load("tracks"); stl("tile_0",mat("scint",(.45,.62,1),.08,0,.10)); stl("coupler_0",mat("cp",(.93,.36,.06),.5,0,.35)); Fb=[(*p,0) for p in d["fiber"]]
    tubes("fiber",[Fb],.5,mat("fib",(.15,.8,.3),.2,0,.35))
    if blue: tubes("scint",[q[:max(2,int(len(q)*blue))] for q in d["scint"]],.13,glow("blue",(.06,.22,1),5))
    if green: tubes("wls",d["wls"],.09,glow("green",(.05,1,.18),1.6))
    if sip: tubes("sipm",d["sipm"],.22,glow("yel",(.85,1,.15),7))
    S_=[v[0] for v in d["scint"]]; m=[sum(q[k] for q in S_)/len(S_) for k in range(3)]; h=d["hit"]; g=[h["x_mm"],h["y_mm"],h["z_mm"]]; f=(-45-g[2])/(m[2]-g[2]); tubes("mu",[[g,[g[k]+f*(m[k]-g[k]) for k in range(3)]]],.6,glow("mu",(1,.62,.10),6))
    c=(.060,.098,0); dark(sc,c,.3,-.05,.08,1.3); go(sc,f"light{i}",(.062,.100,-.004),58,38,.42,60)
J={ "reveal1":lambda:reveal(1,232,14,1.02),"reveal2":lambda:reveal(2,205,16,.96),"reveal3":lambda:reveal(3,176,12,.9),"reveal4":lambda:reveal(4,40,18,.98),
"ring":ring,"dock1":lambda:dock(1,130,205),"dock2":lambda:dock(2,45,212),"dock3":lambda:dock(3,0,219),
"lap0":lambda:lap(0,(15.7,-3.0),(30,16),200,20,.115,34),"lap1":lambda:lap(1,(15.7,3.4,4.2),(15.9,6),215,24,.040,34),"lap2":lambda:lap(2,(12.6,10.9),(15.5,11),238,24,.036,34),
"lap3":lambda:lap(3,(19.0,16.5),(17.5,16.5),160,26,.040,34),"lap4":lambda:lap(4,(33.4,29),(37.5,30),215,26,.050,34),"lap5":lambda:lap(5,None,(39.5,23),180,58,.118,40),
"void1":lambda:void(1,.05),"void2":lambda:void(2,.55),"void3":lambda:void(3,1.0),"sky1":lambda:sky(1,.08),"sky2":lambda:sky(2,.45),"sky3":lambda:sky(3,1.0),
"light1":lambda:light(1,0,0,0),"light1b":lambda:light("1b",.10,0,0),"light2":lambda:light(2,.35,0,0),"light3":lambda:light(3,1,0,0),"light4":lambda:light(4,1,1,1)}
for v in (a[5].split(",") if a[5]!="all" else list(J)): J[v]()
