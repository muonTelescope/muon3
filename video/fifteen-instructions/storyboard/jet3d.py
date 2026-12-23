"""Cel-shaded low-poly kit for Blender (Cycles). Two flat tones chosen in the shader from one fixed sun, ink from flipped, inflated hulls, painted textures. No lights."""
import bpy,bmesh,math,random,os,json
from mathutils import Vector as V,Matrix,Euler,Quaternion
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=HERE+'/tex/'
SUN=V((-.5,-.62,.62)).normalized()
INK,LIME,ORG,MAG,CYA,YEL,PUR,RED,WHT,CON,SKIN,KHA,BLK='#130b20','#B4EE1F','#FF6B14','#FF2F87','#12C9E8','#FFD60A','#5A2FC2','#E8262F','#FFFFFF','#C9C3D6','#D8A06C','#8a7842','#1f1830'
def hx(c): c=c.lstrip('#'); return [int(c[i:i+2],16)/255 for i in (0,2,4)]
lin=lambda c:[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
rgba=lambda c:(*lin(hx(c)),1)
def shade(c,k=.6,t='#2b1470',f=.22): a,b=hx(c),hx(t); return '#%02x%02x%02x'%tuple(int(255*(x*k*(1-f)+y*f)) for x,y in zip(a,b))
MATS={}; CUR=[Matrix()]; OBJ=[]
class at:
    def __init__(s,loc=(0,0,0),rot=(0,0,0),k=1): s.m=Matrix.Translation(loc)@Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()@Matrix.Scale(k,4)
    def __enter__(s): CUR.append(CUR[-1]@s.m)
    def __exit__(s,*a): CUR.pop()
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); OBJ.clear(); CUR[:]=[Matrix()]
def nodes(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); N=lambda k,**q:(lambda x:([setattr(x,a,b) for a,b in q.items()],x)[1])(t.nodes.new(k)); return m,t,o,N,t.links.new
def cel(c=WHT,dark=None,tex=None,gloss=False,thr=.08,flat=False,near=False,window=False,rep=True,rim=None):
    k=(c,dark,tex,gloss,thr,flat,near,window,rim)
    if k in MATS: return MATS[k]
    m,t,o,N,L=nodes('cel'); g=N('ShaderNodeNewGeometry'); d=N('ShaderNodeVectorMath',operation='DOT_PRODUCT'); d.inputs[1].default_value=SUN; L(g.outputs['Normal'],d.inputs[0])
    s=N('ShaderNodeMath',operation='GREATER_THAN'); s.inputs[1].default_value=thr; L(d.outputs['Value'],s.inputs[0]); mx=N('ShaderNodeMix',data_type='RGBA'); e=N('ShaderNodeEmission'); al=None
    if flat: mx.inputs['Factor'].default_value=1
    else: L(s.outputs[0],mx.inputs['Factor'])
    A,B=[i for i in mx.inputs if i.type=='RGBA'][:2]
    if tex:
        i=N('ShaderNodeTexImage'); i.image=bpy.data.images.load(TEX+tex+'.png',check_existing=True); i.interpolation='Closest' if near else 'Linear'; i.extension='REPEAT' if rep else 'CLIP'; al=i.outputs['Alpha']
        if window: c_=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(window*16/9,window,1); L(c_.outputs['Window'],mp.inputs[0]); L(mp.outputs[0],i.inputs[0])
        u=N('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); u.inputs['Factor'].default_value=1; q=[z for z in u.inputs if z.type=='RGBA'][:2]; L(i.outputs['Color'],q[0]); q[1].default_value=(.36,.27,.55,1) if not dark else rgba(dark); L(i.outputs['Color'],B); L([z for z in u.outputs if z.type=='RGBA'][0],A)
    else: B.default_value=rgba(c); A.default_value=rgba(dark or shade(c))
    col=[z for z in mx.outputs if z.type=='RGBA'][0]
    if gloss:
        h=N('ShaderNodeVectorMath',operation='ADD'); L(g.outputs['Incoming'],h.inputs[0]); h.inputs[1].default_value=SUN; z=N('ShaderNodeVectorMath',operation='NORMALIZE'); L(h.outputs[0],z.inputs[0]); w=N('ShaderNodeVectorMath',operation='DOT_PRODUCT'); L(z.outputs[0],w.inputs[0]); L(g.outputs['Normal'],w.inputs[1]); y=N('ShaderNodeMath',operation='GREATER_THAN'); y.inputs[1].default_value=.965; L(w.outputs['Value'],y.inputs[0]); x=N('ShaderNodeMix',data_type='RGBA'); L(y.outputs[0],x.inputs['Factor']); p,q=[i for i in x.inputs if i.type=='RGBA'][:2]; L(col,p); q.default_value=(1,1,1,1); col=[i for i in x.outputs if i.type=='RGBA'][0]
    L(col,e.inputs['Color'])
    if al: tr=N('ShaderNodeBsdfTransparent'); ms=N('ShaderNodeMixShader'); L(al,ms.inputs[0]); L(tr.outputs[0],ms.inputs[1]); L(e.outputs[0],ms.inputs[2]); L(ms.outputs[0],o.inputs[0])
    else: L(e.outputs[0],o.inputs[0])
    MATS[k]=m; return m
def ink(c=INK):
    if ('ink',c) in MATS: return MATS['ink',c]
    m,t,o,N,L=nodes('ink'); g=N('ShaderNodeNewGeometry'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=rgba(c); tr=N('ShaderNodeBsdfTransparent'); ms=N('ShaderNodeMixShader'); L(g.outputs['Backfacing'],ms.inputs[0]); L(e.outputs[0],ms.inputs[1]); L(tr.outputs[0],ms.inputs[2]); L(ms.outputs[0],o.inputs[0]); MATS['ink',c]=m; return m
def glass(c,a):
    m,t,o,N,L=nodes('gl'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=rgba(c); tr=N('ShaderNodeBsdfTransparent'); ms=N('ShaderNodeMixShader'); ms.inputs[0].default_value=a; L(tr.outputs[0],ms.inputs[1]); L(e.outputs[0],ms.inputs[2]); L(ms.outputs[0],o.inputs[0]); return m
def obj(v,f,m,line=1.,smooth=True,uv=None,fix=True,ic=INK):
    """line: ink weight, 0 for none. uv: list of per-face lists."""
    me=bpy.data.meshes.new('m'); me.from_pydata([CUR[-1]@V(p) for p in v],[],f)
    if uv:
        l=me.uv_layers.new(); k=0
        for q in uv:
            for a in q: l.data[k].uv=a; k+=1
    if fix: b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    for p in me.polygons: p.use_smooth=smooth
    me.materials.append(m if not isinstance(m,str) else cel(m)); o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o)
    if line: me.materials.append(ink(ic)); o['line']=float(line); OBJ.append(o)
    return o
# ---------------------------------------------------------------- shapes
def box(c,s,m,line=1.,rot=(0,0,0),uv=None,taper=1.,**k):
    x,y,z=[a/2 for a in s]; t=taper; v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x*t,-y*t,z),(x*t,-y*t,z),(x*t,y*t,z),(-x*t,y*t,z)]; f=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]
    if uv: a,b,h=s[0]/uv,s[1]/uv,s[2]/uv; uv=[[(0,0),(w,0),(w,h),(0,h)] for w in (a,b,a,b)]+[[(.01,.01)]*4]*2
    with at(c,rot): return obj(v,f,m,line,False,uv,fix=False,**k)
def loft(R,m,line=1.,smooth=True,cap=True,uv=None,close=True):
    n=len(R[0]); v=[p for r in R for p in r]; f=[];q=[]
    for i in range(len(R)-1):
        for j in range(n if close else n-1): a=i*n+j; b=i*n+(j+1)%n; f.append((a,b,b+n,a+n)); q.append([(j/n*(uv or 1),i/(len(R)-1)),((j+1)/n*(uv or 1),i/(len(R)-1)),((j+1)/n*(uv or 1),(i+1)/(len(R)-1)),(j/n*(uv or 1),(i+1)/(len(R)-1))])
    if cap and close: f+=[tuple(range(n))[::-1],tuple(range((len(R)-1)*n,len(R)*n))]; q+=[[(.5,.02)]*n,[(.5,.98)]*n]
    return obj(v,f,m,line,smooth,q if uv else None)
def tube(P,r,m,n=7,line=1.,flat=1.,capr=.55,smooth=True,uv=None):   # tapered tube through points; r one value or one per point
    P=[V(p) for p in P]; r=r if isinstance(r,(list,tuple)) else [r]*len(P); D=[]
    for i in range(len(P)): a=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; D.append(a.normalized())
    u=D[0].cross(V((0,1,0))); u=u if u.length>.05 else D[0].cross(V((1,0,0))); u.normalize(); R=[]; Q=[(P[0]-D[0]*r[0]*capr*.8,D[0],r[0]*capr)]+[(p,d,s) for p,d,s in zip(P,D,r)]+[(P[-1]+D[-1]*r[-1]*capr*.8,D[-1],r[-1]*capr)]
    for p,d,s in Q: u=(u-d*u.dot(d)).normalized(); w=d.cross(u); R.append([p+u*s*math.cos(2*math.pi*j/n)+w*s*flat*math.sin(2*math.pi*j/n) for j in range(n)])
    return loft(R,m,line,smooth,uv=uv)
def ball(c,r,m,n=10,k=6,line=1.,s=(1,1,1),smooth=True):
    R=[]; 
    for i in range(1,k): a=math.pi*i/k; R.append([(c[0]+r*s[0]*math.sin(a)*math.cos(2*math.pi*j/n),c[1]+r*s[1]*math.sin(a)*math.sin(2*math.pi*j/n),c[2]-r*s[2]*math.cos(a)) for j in range(n)])
    v=[p for q in R for p in q]+[(c[0],c[1],c[2]-r*s[2]),(c[0],c[1],c[2]+r*s[2])]; N_=len(R)*n; f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(R)-1) for j in range(n)]+[(N_,(j+1)%n,j) for j in range(n)]+[(N_+1,(len(R)-1)*n+j,(len(R)-1)*n+(j+1)%n) for j in range(n)]
    return obj(v,f,m,line,smooth)
def cyl(a,b,r,m,n=10,line=1.,r2=None):   # flat-ended
    a,b=V(a),V(b); d=(b-a).normalized(); u=d.cross(V((0,1,0))); u=(u if u.length>.05 else d.cross(V((1,0,0)))).normalized(); w=d.cross(u); r2=r if r2 is None else r2
    return loft([[p+(u*math.cos(2*math.pi*j/n)+w*math.sin(2*math.pi*j/n))*q for j in range(n)] for p,q in((a,r),(b,r2))],m,line,False)
def ring(c,r,t,m,n=14,rot=(0,0,0),line=1.,k=5):
    v=[((r+t*math.cos(b))*math.cos(a),t*math.sin(b),(r+t*math.cos(b))*math.sin(a)) for i in range(n) for a in [2*math.pi*i/n] for j in range(k) for b in [2*math.pi*j/k]]; f=[(i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j) for i in range(n) for j in range(k)]
    with at(c,rot): return obj(v,f,m,line)
def quad(c,w,h,tex,rot=(0,0,0),flat=True,**k):   # picture plane, faces -Y before rotation
    with at(c,rot): return obj([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],cel(tex=tex,flat=flat,rep=False,**k),0,False,[[(0,0),(1,0),(1,1),(0,1)]],fix=False)
def disc(c,r,m,ry=None,n=18): ry=ry or r; return obj([(c[0]+r*math.cos(2*math.pi*i/n),c[1]+ry*math.sin(2*math.pi*i/n),c[2]) for i in range(n)],[tuple(range(n))],m,0,False,fix=False)
def shadow(x,y,r=.55,ry=None,z=.012): disc((x,y,z),r,glass('#1c0b45',.55),ry)
def star3(c,r,m,n=11,inn=.6,d=.12,rot=0,seed=1,line=1.2,tilt=(0,0,0)):
    q=random.Random(seed); p=[((r if i%2==0 else r*inn)*q.uniform(.86,1.12)*math.cos(rot+i*math.pi/n),(r if i%2==0 else r*inn)*q.uniform(.86,1.12)*math.sin(rot+i*math.pi/n)) for i in range(2*n)]
    with at(c,tilt): return loft([[(a,d/2,b) for a,b in p],[(a,-d/2,b) for a,b in p]],m,line,False)
# ---------------------------------------------------------------- people
def nz(a): return V(a).normalized()
def skate(p,yaw=0,pitch=0,roll=0,c=MAG):   # ankle at p, toe towards -Y
    with at(p,(pitch,roll,yaw)):
        S=lambda x,y,z:[(-x,y[1],z),(x,y[1],z),(x*.9,y[0],z),(-x*.9,y[0],z)]
        loft([S(.1,(-.27,.13),-.13),S(.105,(-.27,.135),-.06),S(.098,(-.13,.13),.0),S(.09,(-.09,.12),.09)],cel(c),1); loft([S(.112,(-.29,.15),-.165),S(.112,(-.29,.15),-.125)],cel(WHT),.8,False); loft([S(.094,(-.1,.115),.05),S(.086,(-.09,.1),.09)],cel(WHT),.8,False)
        box((0,-.08,-.2),(.05,.4,.07),cel('#4a3f66'),.8)
        for y in (-.24,-.13,-.02,.09): cyl((-.028,y,-.245),(.028,y,-.245),.055,cel(LIME),8,.8)
def hand(p,d,m,k=1.):
    d=nz(d); ball(p,.078*k,m,8,5,s=(1,1,1.05)); s=d.cross(V((0,1,0))); s=s.normalized() if s.length>.1 else V((1,0,0)); tube([V(p)+s*.05*k,V(p)+s*.1*k+d*.06*k],[.032*k,.024*k],m,5,.8)
def face(tex,z0,z1,R,y0=.01):   # painted face on the front of the head
    A=[math.radians(a) for a in range(-84,85,14)]; K=len(R); v=[];uv=[];f=[]
    for z,rx,ry,cy in R:
        for a in A: v.append((rx*1.03*math.sin(a),cy-ry*1.035*math.cos(a),z))
    n=len(A); xx=max(r[1] for r in R)*1.03; U=lambda i:((v[i][0]+xx)/(2*xx),(v[i][2]-z0)/(z1-z0))
    for i in range(K-1):
        for j in range(n-1): q=(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j); f.append(q); uv.append([U(a) for a in q])
    obj(v,f,cel(tex=tex,rep=False,thr=-.12),0,True,uv,fix=False)
HEAD=[(-.235,.045,.05,-.085),(-.2,.085,.085,-.06),(-.12,.128,.13,-.03),(-.02,.155,.158,-.008),(.08,.166,.17,.0),(.16,.155,.165,.008),(.225,.11,.12,.012),(.25,.05,.06,.012)]
rg=lambda z,rx,ry,cy,n=12,o=0,g=0:[((rx+g)*math.sin(2*math.pi*(j+o)/n),cy-(ry+g)*math.cos(2*math.pi*(j+o)/n),z) for j in range(n)]
def arcring(z,rx,ry,cy,a0,a1,t=.02,n=11,dz=None,dx=0,dy=0):   # closed band: outer arc then inner arc; angle 0 is the front
    A=[math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]; o=[(dx+(rx+t)*math.sin(a),dy+cy-(ry+t)*math.cos(a),z+(dz[i%len(dz)] if dz else 0)) for i,a in enumerate(A)]; i_=[(dx+rx*math.sin(a),dy+cy-ry*math.cos(a),z+(dz[i%len(dz)] if dz else 0)) for i,a in enumerate(A)]; return o+i_[::-1]
def swoosh(P,r,m,n=6,flat=.55): return tube(P,r,m,n,1.,flat,capr=.3)
def head(fx='flat',spec='round',pal=None,hat=None):
    sk,ha,dk,cu=pal
    loft([rg(*r) for r in HEAD],cel(sk)); face('face_'+fx,-.235,.16,HEAD[:6]); 
    loft([[(-.022,-.155,-.045),(.022,-.155,-.045),(.012,-.15,.04),(-.012,-.15,.04)],[(-.02,-.205,-.05),(.02,-.205,-.05),(.008,-.172,.03),(-.008,-.172,.03)]],cel(sk),.7)
    loft([arcring(z,rx,ry,cy,68 if z<.1 else 50,292 if z<.1 else 310,.022) for z,rx,ry,cy in ((-.08,.135,.14,-.01),(.0,.155,.16,-.004),(.08,.166,.17,.0),(.17,.15,.16,.008))],cel(dk),1)
    hc=cel(ha,'#e0a63c' if ha!='#8fb7d8' else None); ball((.015,.02,.17),.148,hc,10,6,s=(1.0,1.1,.72))
    for k,(y,h,tx,tz,w) in enumerate(((.13,.25,.27,.03,.062),(.08,.3,.33,.11,.07),(.02,.33,.31,.02,.078),(-.05,.34,.36,.12,.08),(-.11,.31,.31,.0,.08))):
        swoosh([(-.125,y,.17),(-.08,y-.02,h-.05),(.03,y-.05,h),(.16,y-.06,h-.035),(.25,y-.05,h-.13),(tx,y-.03,tz)],(.03,w*.8,w,w*.92,w*.62,.004),hc,6,.6)
    swoosh([(-.1,-.12,.18),(-.03,-.19,.24),(.07,-.215,.225),(.15,-.21,.15),(.175,-.195,.04)],(.03,.052,.055,.036,.004),hc,6,.6); swoosh([(-.12,-.02,.2),(-.14,.0,.3),(-.09,.02,.39)],(.045,.045,.004),hc,6,.6); swoosh([(-.05,.06,.28),(-.05,.09,.37),(.03,.1,.42)],(.05,.045,.004),hc,6,.6)
    for s in (-1,1): cyl((s*.155,.02,-.02),(s*.212,.02,-.02),.08,cel(cu),10); cyl((s*.21,.02,-.02),(s*.226,.02,-.02),.046,cel(MAG if cu==CYA else BLK),8,.7)
    tube([(.195*math.sin(a)*1.0,.05,.03+.34*math.cos(a)) for a in [math.radians(x) for x in range(-88,89,22)]],.024,cel(cu),6)
    if spec=='round':
        for s in (-1,1): ring((s*.071,-.178+.0,.035),.058,.012,cel('#FFC21A','#b9720a'),12,(0,0,s*14),.7)
        box((0,-.187,.045),(.035,.016,.016),cel('#FFC21A'),.6)
    if spec=='gog': loft([arcring(z,.155,.16,-.006,-62,62,.05,8) for z in (-.02,.095)],cel(ORG)); loft([arcring(z,.205,.21,-.006,-50,50,.012,8) for z in (.0,.076)],cel(CYA,'#0a78b8',gloss=True),.6)
    if hat=='note': quad((.0,-.235,.17),.26,.17,'note',(-12,0,4))
POSE=dict(la=((-.45,-.1,-.9),(-.1,-.35,-.9)),ra=((.45,-.1,-.9),(.1,-.35,-.9)),ll=((-.16,-.1,-1),(-.1,.12,-1)),rl=((.2,-.1,-1),(.12,.12,-1)),lean=(0,0,0),hd=(0,0,0),fl=(-14,0,0),fr=(16,0,0),wind=(-.12,.12),air=False)
P_={'stand':{},
 'point':dict(ra=((.9,-.35,.12),(.95,-.3,.25)),hd=(0,0,16)),'pointl':dict(la=((-.9,-.35,.12),(-.95,-.3,.25)),hd=(0,0,-16)),
 'talk':dict(ra=((.6,-.5,-.45),(.45,-.6,.75)),la=((-.5,-.2,-.8),(-.2,-.7,-.2)),hd=(0,0,6)),
 'cheer':dict(la=((-.6,-.1,.8),(-.15,-.1,1)),ra=((.6,-.1,.8),(.15,-.1,1)),ll=((-.35,-.1,-1),(-.2,.1,-1)),rl=((.35,-.1,-1),(.2,.1,-1)),hd=(-10,0,0)),
 'skate':dict(lean=(20,14,10),la=((-.8,.45,-.2),(-.8,.1,.45)),ra=((.75,-.5,.05),(.6,-.6,.4)),ll=((-.75,.35,-.6),(-.85,.35,-.25)),rl=((.42,-.55,-.7),(-.12,.4,-1)),fl=(-50,-28,20),fr=(50,0,0),wind=(-.45,.25),hd=(-12,-8,0)),
 'spray':dict(ra=((.7,.35,.35),(.55,.55,.75)),la=((-.5,.1,-.8),(-.4,-.3,-.7)),lean=(0,4,-20),hd=(0,0,30),ll=((-.35,-.05,-1),(-.2,.1,-1)),rl=((.35,-.05,-1),(.2,.1,-1))),
 'shrug':dict(la=((-.6,-.2,-.65),(-.75,-.35,.45)),ra=((.6,-.2,-.65),(.75,-.35,.45)),hd=(6,8,0)),
 'sad':dict(la=((-.25,-.1,-1),(.02,-.25,-1)),ra=((.25,-.1,-1),(-.02,-.25,-1)),lean=(16,0,0),hd=(20,0,0),wind=(0,.03)),
 'think':dict(ra=((.35,-.45,-.8),(-.35,-.7,.8)),la=((-.4,-.35,-.8),(.75,-.6,.1)),hd=(6,-6,10)),
 'ears':dict(la=((-.85,-.1,.4),(.45,-.1,.75)),ra=((.85,-.1,.4),(-.45,-.1,.75)),lean=(12,0,0),hd=(14,0,0)),
 'sit':dict(ll=((-.22,-1,-.05),(-.05,-.05,-1)),rl=((.22,-1,-.05),(.05,-.05,-1)),la=((-.4,-.1,-.9),(-.1,-.6,-.6)),ra=((.4,-.1,-.9),(.1,-.6,-.6)),fl=(0,0,0),fr=(0,0,0)),
 'crouch':dict(ll=((-.5,-.8,-.3),(-.12,.6,-.8)),rl=((.5,-.8,-.3),(.12,.6,-.8)),lean=(24,0,0),la=((-.5,-.6,-.5),(.1,-.8,-.3)),ra=((.5,-.6,-.5),(-.1,-.8,-.3)),hd=(-14,0,0)),
 'jump':dict(ll=((-.7,-.5,-.3),(-.5,.55,-.5)),rl=((.6,-.3,-.6),(.35,.6,-.5)),la=((-.9,-.1,.5),(-.6,-.2,.9)),ra=((.9,-.1,.35),(.8,-.3,.6)),lean=(6,-10,0),fl=(-30,-20,20),fr=(30,20,-20),wind=(.1,.5),air=True)}
def host(x=0,y=0,z=0,yaw=0,pose='stand',fx='flat',spec='round',k=1.,old=False,hat=None,holdr=None,holdl=None,sh=True,**over):
    """The presenter. Faces the camera at -Y when yaw is 0. la and ll are on screen left."""
    q={**POSE,**P_[pose],**over}; sk,ha,dk,cu,co,sr,kh,ct,pk=(SKIN,'#FFE680','#241b33',CYA,BLK,'#F6F2E8',KHA,'coat',MAG) if not old else ('#8d93b8','#8fb7d8','#16162a','#667088','#1b2140','#c9d2e6','#4a5270','coat_old','#4a6ab8')
    hw=.095; T=.47; kn={};an={}
    for s,n in ((-1,'ll'),(1,'rl')): a,b=q[n]; kn[n]=V((s*hw,0,0))+nz(a)*T; an[n]=kn[n]+nz(b)*T
    zh=0 if q['air'] else .29-min(p.z for p in an.values())
    if sh and not q['air']: 
        with at((x,y,z),(0,0,yaw),k): shadow(.02,.02,.5,.34)
    with at((x,y,z),(0,0,yaw),k),at((0,0,zh)):
        for s,n,f in ((-1,'ll','fl'),(1,'rl','fr')):
            tube([(s*hw,0,.02),kn[n],an[n]+nz(q[n][1])*-.04],[.105,.1,.15],cel(kh),8); skate(an[n],*q[f])
        with at((0,0,0),q['lean']):
            loft([rg(z,a,b,0,10) for z,a,b in ((.02,.165,.125),(.14,.155,.115),(.32,.19,.13),(.46,.175,.12),(.54,.07,.07))],cel(sr)); loft([rg(z,a,b,0,10) for z,a,b in ((-.13,.1,.09),(-.05,.168,.13),(.03,.172,.13))],cel(kh)); box((0,-.128,.02),(.34,.02,.05),cel('#3a2a1c'),.6,(0,0,0)); box((0,-.14,.02),(.06,.02,.055),cel('#FFC21A'),.6)
            for z in (.12,.22,.32): ball((.0,-.133,z),.011,cel(BLK),6,4,0)
            wx,wy=q['wind']; jag=(0,-.05,.02,-.03,.03,-.06,.0,-.04)
            loft([arcring(z,a,b,0,g,360-g,.028,13,j,dx,dy) for z,a,b,g,j,dx,dy in ((-.62,.27,.24,34,jag,wx,wy),(-.34,.235,.2,31,None,wx*.55,wy*.55),(-.06,.19,.15,27,None,wx*.12,wy*.12),(.14,.175,.135,27,None,0,0),(.34,.205,.145,28,None,0,0),(.47,.185,.13,30,None,0,0),(.53,.1,.09,34,None,0,0))],cel(tex=ct),1.,uv=2)
            for s in (-1,1):
                loft([[(s*.02,-.095,.56),(s*.085,-.06,.58),(s*.09,-.1,.57),(s*.03,-.12,.55)],[(s*.012,-.165,.43),(s*.12,-.15,.475),(s*.12,-.17,.47),(s*.014,-.182,.42)]],cel(WHT),.8,False)
                loft([[(s*.1,-.08,.56),(s*.16,-.04,.54),(s*.165,-.08,.53),(s*.11,-.12,.54)],[(s*.085,-.16,.2),(s*.17,-.13,.3),(s*.175,-.155,.3),(s*.09,-.18,.2)]],cel(pk),.8,False)
            for s,n,h_ in ((-1,'la',holdl),(1,'ra',holdr)):
                a,b=nz(q[n][0]),nz(q[n][1]); S=V((s*.19,0,.455)); E=S+a*.33; H=E+b*.3; tube([S-V((s*.05,0,0)),S+a*.06,E,H-b*.05],[.075,.085,.078,.1],cel(co),7); tube([H-b*.1,H-b*.05],[.108,.108],cel(pk),7,.8,capr=.97,smooth=False); hand(H+b*.045,b,cel(sk))
                if h_: 
                    with at(H+b*.05+V((0,-.04,0))): h_()
            tube([(0,0,.5),(0,-.012,.64)],.062,cel(sk),7,.8)
            with at((0,-.02,.88),q['hd'],1.22): head(fx,spec,(sk,ha,dk,cu),hat)
def can(c=MAG,rot=(0,0,0)):
    def f():
        with at((0,0,0),rot): cyl((0,0,-.07),(0,0,.1),.042,cel(c),9,.8); cyl((0,0,-.02),(0,0,.04),.0435,cel(WHT),9,0); cyl((0,0,.1),(0,0,.14),.024,cel(CON),7,.7)
    return f
def muon(x,y,z,k=1.,rot=(0,0,0),trail=(0,0,1),tl=6,pose=0,fx=True):
    Y='#FFF06A'; D='#FF9A14'; m=cel(Y,D); P=[(((-.6,-.1,.5),(-.5,-.2,1)),((.8,-.3,.1),(.5,-.3,.9)),((-.7,.1,-.6),(-.2,.7,-.6)),((.6,-.5,-.6),(.7,-.1,-.8))),(((-1,0,.2),(-.9,-.2,.6)),((1,0,.4),(.8,-.2,.8)),((-.4,-.6,-.4),(-.2,.6,-.7)),((.5,-.5,-.3),(.2,.7,-.6)))][pose]
    with at((x,y,z),rot,k):
        tube([(0,0,.0),(0,0,.5)],[.12,.15],m,8); loft([arcring(zz,.15,.13,0,-150,-30,.02,6) for zz in (.02,.45)],cel(ORG),.6)
        for (a,b),S,r in zip(P,((-.13,0,.46),(.13,0,.46),(-.07,0,-.02),(.07,0,-.02)),(.055,.055,.075,.075)):
            a,b=nz(a),nz(b); S=V(S); E=S+a*.28; H=E+b*.28; tube([S,E,H],[r,r*.95,r*1.1],m,7)
            if r<.06: ball(H+b*.03,.07,m,7,5)
            else: skate(H+b*.02,20*(1 if S.x>0 else -1),-10,0,CYA)
        ball((0,-.01,.76),.2,cel(MAG,gloss=True),10,7,s=(1,1.05,1)); loft([arcring(zz,.185,.195,-.01,-66,66,.035,8) for zz in (.68,.8)],cel(CYA,'#0a78b8',gloss=True),.8); quad((0,-.2,.885),.15,.15,'mu',(-38,0,0))
    if tl:
        d=nz(trail); O=V((x,y,z))+V((0,0,.35*k)); 
        for r,l,c,e in ((.17,1,ORG,.02),(.11,.8,YEL,-.06),(.05,.62,WHT,-.12)): tube([O+d*.2*k+V((0,e*k,0)),O+d*tl*l+V((0,e*k,0))],[r*k,.004],cel(c,flat=True),6,.8 if r>.15 else 0)
def static(x,y,z,k=1.,yaw=0,mood='grin',seed=1,glasses=False,arms=True):
    q=random.Random(seed); m=cel(tex='snow',near=True,window=3.2,flat=False)
    with at((x,y,z),(0,0,yaw),k):
        me=bpy.data.meshes.new('t'); b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=2,radius=1); v=[]
        for p in b.verts: r=1.5 if q.random()<.24 else q.uniform(.86,1.0); f=p.co.normalized(); r=min(r,1.0) if f.y<-.55 else r; v.append(tuple(V((f.x*1.12,f.y*.85,f.z))*r))
        F=[tuple(w.index for w in f.verts) for f in b.faces]; b.free(); obj(v,F,m,1.6,False)
        for s,r,zz in ((-1,.27,.3),(1,.22,.36)):
            c=V((s*.36,-.86,zz)); ball(c,r,cel(WHT),10,7,1.2,(1,.5,1)); ball(c+V((.03*(mood!='sad'),-.125*r/.27,-.02)),r*.42,cel(RED if mood!='small' else BLK,flat=True),8,5,.6,(1,.35,1))
            if mood in('grin','smug','big'): box(c+V((-s*.02,-.1,r*1.02)),(r*2.1,.1,.09),cel(BLK),0,(0,s*(-20 if mood!='smug' else -4),0))
            if glasses: ring(c+V((0,-.1,0)),r*1.2,.04,cel('#FFC21A'),14,(0,0,0),1.)
        if mood in('grin','big'):
            loft([[(a,-.93,b) for a,b in ((-.62,-.06),(-.3,-.14),(0,-.17),(.35,-.12),(.66,-.02),(.5,-.5),(.05,-.66),(-.42,-.52))],[(a*.9,-1.0,b) for a,b in ((-.62,-.07),(-.3,-.15),(0,-.18),(.35,-.13),(.66,-.03),(.5,-.49),(.05,-.64),(-.42,-.51))]],cel('#2a0a24'),1.2,False)
            for i in range(6): a=-.46+i*.18; tube([(a,-1.03,-.13-.02*(2-abs(i-2.5))),(a+.02,-1.05,-.36)],[.085,.004],cel(WHT),4,.8,.5,1.,False)
            for i in range(4): a=-.32+i*.2; tube([(a,-1.02,-.56),(a,-1.04,-.36)],[.075,.004],cel(WHT),4,.8,.5,1.,False)
        else: tube([(a,-1.0,b) for a,b in {'smug':((-.4,-.2),(-.1,-.36),(.25,-.32),(.52,-.1)),'sad':((-.32,-.42),(-.1,-.25),(.15,-.24),(.36,-.38)),'small':((-.2,-.22),(-.1,-.32),(0,-.22),(.1,-.32),(.2,-.22))}[mood]],.04,cel(BLK),5,0)
        if arms:
            for s in (-1,1): tube([(s*.9,0,-.05),(s*1.55,-.3,.35),(s*1.5,-.7,-.45),(s*1.75,-.95,-.75)],[.15,.17,.15,.17],m,6,1.4); [tube([(s*1.75,-.95,-.75),(s*(1.75+.16*i),-1.15,-.98)],[.08,.03],cel(BLK),5,.6) for i in (-1,0,1)]
        for s in (-1,1): tube([(s*.4,-.1,-.8),(s*.5,-.2,-1.22)],[.14,.1],m,6,1.2); ball((s*.52,-.32,-1.26),.17,cel(BLK),7,4,.8,(1,1.4,.5))
# ---------------------------------------------------------------- city
def building(x,y,w,d,h,t=0,yaw=0,z=0,top='rand',seed=1,line=1.3):
    q=random.Random(seed)
    with at((x,y,z),(0,0,yaw)):
        box((0,0,h/2),(w,d,h),cel(tex=f'facade_{t%8}'),line,uv=6.); box((0,0,h+.18),(w+.35,d+.35,.36),cel(['#ff8a3c','#3fc8dc','#e84a9a','#8f7be8','#ffd23a','#5ed06a','#e85a4a','#c9c3d6'][t%8]),line)
        k=q.random() if top=='rand' else top
        if k<.25: [cyl((a*.7,b*.7,h+.3),(a*.7,b*.7,h+1.5),.07,cel('#5a4a7a'),5) for a in(-1,1) for b in(-1,1)]; cyl((0,0,h+1.4),(0,0,h+3),1.05,cel(ORG),10,line); tube([(0,0,h+3),(0,0,h+3.7)],[1.2,.05],cel(RED),10,line,capr=.99,smooth=False)
        elif k<.5: tube([(w*.2,0,h),(w*.2,0,h+4.4)],.09,cel(CON),5); [box((w*.2,0,h+2.2+i*.7),(1.5-i*.35,.07,.07),cel(CON),.7) for i in range(3)]; ball((w*.2,0,h+4.5),.18,cel(RED),7,5)
        elif k<.8: box((-w*.18,0,h+.8),(w*.4,d*.5,1.1),cel(CON)); cyl((-w*.18,0,h+1.3),(-w*.18,0,h+1.45),.4,cel('#5a4a7a'),10)
def block(n=9,x0=-34,x1=34,y=16,dep=8,hmin=8,hmax=26,seed=1,wmin=5,wmax=9,z=0,line=1.2):
    q=random.Random(seed); x=x0; 
    while x<x1: w=q.uniform(wmin,wmax); building(x+w/2,y+q.uniform(-1,1.5),w,dep,q.uniform(hmin,hmax),q.randrange(8),0,z,seed=q.randrange(999),line=line); x+=w+q.choice([0,0,.6,2])
def ground(tex='road',s=90,z=0,rep=8.,y=20): return obj([(-s,-s+y,z),(s,-s+y,z),(s,s+y,z),(-s,s+y,z)],[(0,1,2,3)],cel(tex=tex,flat=True),0,False,[[(0,0),(2*s/rep,0),(2*s/rep,2*s/rep),(0,2*s/rep)]],fix=False)
def roofset(w=16,d=9,h=.0,rail=True,tex='roof'):   # we stand on z=0
    box((0,d/2-3,-6),(w,d,12),cel(tex='facade_7'),1.2,uv=6.); obj([(-w/2,-3,.01),(w/2,-3,.01),(w/2,d-3,.01),(-w/2,d-3,.01)],[(0,1,2,3)],cel(tex=tex,flat=True),0,False,[[(0,0),(w/6,0),(w/6,d/6),(0,d/6)]],fix=False)
    for a,b,c,e in ((0,d-3,w,.35),(-w/2,d/2-3,.35,d),(w/2,d/2-3,.35,d)): box((a,b,.22),(c,e,.45),cel('#ff8a3c'),1.)
    if rail:
        for i in range(int(w//2)+1): cyl((-w/2+i*2,d-3,.4),(-w/2+i*2,d-3,1.35),.035,cel(CON),5,.7)
        for z in (.9,1.35): cyl((-w/2,d-3,z),(w/2,d-3,z),.04,cel(CON),5,.7)
def vending(x,y,yaw=0,c=RED):
    with at((x,y,0),(0,0,yaw)): box((0,0,.95),(1.,.75,1.9),cel(c)); box((-.12,-.385,1.25),(.62,.03,.95),cel('#dff6ff'),.7); [cyl((-.34+.15*i,-.42,.9+.3*j),(-.34+.15*i,-.42,1.08+.3*j),.045,cel([LIME,ORG,CYA,MAG,YEL][(i+j)%5]),6,.5) for i in range(4) for j in range(3)]; box((-.05,-.39,.4),(.6,.04,.2),cel(BLK),.5); box((.36,-.39,1.2),(.14,.03,.5),cel(WHT),.5)
def screen(c,w,h,tex,rot=(0,0,0),fr=ORG,legs=0):   # giant video screen
    with at(c,rot):
        box((0,.22,0),(w+.5,.4,h+.5),cel(fr),1.3); quad((0,-.0,0),w,h,tex); [box((s*(w/2+.12),-.03,0),(.1,.1,h*.9),cel(YEL),.6) for s in(-1,1)]
        for i in range(legs): a=-w*.36+w*.72*i/max(1,legs-1); cyl((a,.25,-h/2-.2),(a,.25,-h/2-8),.16,cel('#5a4a7a'),7)
def wallset(tex='brick',w=44,h=12,y=4.,pave=True):
    obj([(-w/2,y,0),(w/2,y,0),(w/2,y,h),(-w/2,y,h)],[(0,1,2,3)],cel(tex=tex,flat=True),0,False,[[(0,0),(w/6,0),(w/6,h/6),(0,h/6)]],fix=False)
    if pave: ground('pave',60,0,5.,0); box((0,y-.12,.14),(w,.24,.28),cel('#6a5a8c'),.8)
def art(name,x,z,w,h,y=3.95,roll=0): return quad((x,y,z),w,h,name,(0,-roll,0))
def tiles(x,y,z,k=1.,on=(0,0,0),yaw=0,gap=1.5,tilt=0,w=3.2):
    with at((x,y,z),(tilt,0,yaw),k):
        for i in range(3):
            b=-i*gap; c=YEL if on[i] else '#3a2f6a'
            if on[i]: star3((0,.9,b+.05),2.3,cel(ORG,flat=True),13,.68,.08,.1*i,i+2); star3((0,1.1,b+.05),2.7,cel(WHT,flat=True),13,.7,.08,.1*i,i+2)
            loft([[(-w/2,-1,zz),(w/2,-1,zz),(w/2+.5,1,zz),(-w/2+.5,1,zz)] for zz in (b-.1,b+.1)],cel(c,'#d88a00' if on[i] else None),1.2,False); P=[(-w/2+.35,-.75),(w/2-.25,-.75),(w/2+.1,.72),(-w/2+.75,.72)]; tube([(a,c_,b+.12) for a,c_ in P+P[:1]],.035,cel(LIME,flat=True),4,0)
            box((w/2+.12,-.2,b+.05),(.4,.5,.34),cel(BLK),.8,(0,0,14))
def chip3(x,y,z,s=(1.6,1.6,.35),rot=(0,0,0),c='#3a3050',legs=7,k=1.,tex=None,pins=2):
    with at((x,y,z),rot,k):
        a,b,h=s; box((0,0,0),s,cel(c),1.2); cyl((-a*.38,b*.38,h/2-.01),(-a*.38,b*.38,h/2+.015),min(a,b)*.05,cel(BLK),8,0)
        for i in range(legs):
            t=-b*.42+b*.84*i/(legs-1); [box((sg*(a/2+.09),t,-h*.2),(.24,b*.055,.07),cel(CON),.7) for sg in(-1,1)]
            if pins==4: t=-a*.42+a*.84*i/(legs-1); [box((t,sg*(b/2+.09),-h*.2),(a*.055,.24,.07),cel(CON),.7) for sg in(-1,1)]
        if tex: 
            with at((0,0,h/2+.012),(-90,0,0)): quad((0,0,0),a*.8,b*.8,tex)
def cloud(x,y,z,k=1.,c=WHT,seed=1):
    q=random.Random(seed); [ball((x+a*k+q.uniform(-.2,.2)*k,y+q.uniform(-.3,.3)*k,z+b*k),r*k,cel(c,'#bfe3f7'),9,6,1.) for a,b,r in ((-1.5,0,.7),(-.7,.35,.95),(.35,.5,1.1),(1.3,.1,.8),(0,-.1,.9))]
import hashlib
DIM=json.load(open(HERE+'/data/dims.json')) if os.path.exists(HERE+'/data/dims.json') else {}
def graf(n,x,z,h,y=3.95,roll=0,yaw=0,maxw=99): a,b=DIM[n]; k=min(1,maxw/(h*a/b)); return quad((x,y,z),h*k*a/b,h*k,n,(0,-roll,yaw))
def say(t,loc,h,c=WHT,st='plain',rot=(0,0,0)): n='t_'+hashlib.md5(f'{t}|{c}|{st}'.encode()).hexdigest()[:10]; a,b=DIM[n]; return quad(loc,h*a/b,h,n,rot)
# ---------------------------------------------------------------- sky, camera, render
SKY={'black':['#000000']*5,'day':['#0f7fc9','#1f9fe0','#4cc0ee','#9fe3f2','#d8f6ee'],'night':['#150a30','#251356','#40208a','#7a2a9e','#d83f8f'],'dawn':['#33237c','#7a3a98','#d8557f','#ff9550','#ffd86a'],'acid':['#0b4d48','#12806a','#4cbf50','#b8ea3a','#f2f56a'],'space':['#07041a','#0c0726','#120a34','#1a0f48','#251560'],'mag':['#c21468','#e82a80','#ff4f9a','#ff86b4','#ffc0d0'],'dark':['#0a0616','#0e0920','#130c2a','#180f36','#1d1342']}
def world(p='day',tilt=.12):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputWorld'); b=t.nodes.new('ShaderNodeBackground'); c=t.nodes.new('ShaderNodeTexCoord'); d=t.nodes.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; d.inputs[1].default_value=(tilt,1,0); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; C=SKY[p][::-1]
    e=r.color_ramp.elements; e[0].position=0; e[0].color=rgba(C[0]); e[1].position=.99; e[1].color=rgba(C[-1])
    for i in range(1,5): n=e.new(.12+i*.2); n.color=rgba(C[i])
    L=t.links.new; L(c.outputs['Window'],d.inputs[0]); L(d.outputs['Value'],r.inputs[0]); L(r.outputs[0],b.inputs[0]); L(b.outputs[0],o.inputs[0])
def camera(pos,to,lens=32,roll=0):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_end=2000; o=bpy.data.objects.new('c',c); d=V(to)-V(pos); o.matrix_world=Matrix.Translation(pos)@(d.to_track_quat('-Z','Y').to_matrix().to_4x4())@Matrix.Rotation(math.radians(roll),4,'Z'); s=bpy.context.scene; s.collection.objects.link(o); s.camera=o; s['cam']=list(pos); s['lens']=lens
def shoot(path,w=1280,h=720,samples=16,lw=1.):
    s=bpy.context.scene; cp=V(s['cam']); f=s['lens']/36*w
    for o in OBJ:
        b=[o.matrix_world@V(v.co) for v in o.data.vertices]; lo=min((p-cp).length for p in b); mn=V([min(p[i] for p in b) for i in range(3)]); mxx=V([max(p[i] for p in b) for i in range(3)]); dg=(mxx-mn).length; dist=max(lo,.4)+min(dg*.25,4); t=min(4.6*lw*o['line']*dist/f*(w/1280),dg*.16)
        m=o.modifiers.new('ink','SOLIDIFY'); m.thickness=t; m.offset=1; m.use_flip_normals=True; m.material_offset=1; m.material_offset_rim=1; m.use_rim=True; m.use_even_offset=False
    s.render.engine='CYCLES'; c=s.cycles; c.samples=samples; c.use_adaptive_sampling=False; c.use_denoising=False; c.max_bounces=2; c.transparent_max_bounces=40; c.pixel_filter_type='BLACKMAN_HARRIS'; c.filter_width=1.3
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in p.devices]; c.device='GPU'
    r=s.render; r.resolution_x,r.resolution_y=w,h; r.resolution_percentage=100; s.view_settings.view_transform='Standard'; r.image_settings.file_format='JPEG'; r.image_settings.quality=93; r.filepath=path; bpy.ops.render.render(write_still=True); print('wrote',path,flush=True)
