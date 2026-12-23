"""height map of the assembled board from station.glb: 0.25 mm grid, board coordinates (x right, y down), top side above the board face and underside below it"""
import json,struct,sys,numpy as np
d=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); B=d[20+n+8:]; N=J['nodes']
def M(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
    m=np.eye(4)
    if 'rotation' in n:
        x,y,z,w=n['rotation']; m[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
    if 'scale' in n: m[:3,:3]=m[:3,:3]*np.array(n['scale'])
    if 'translation' in n: m[:3,3]=n['translation']
    return m
def acc(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]; k={'SCALAR':1,'VEC3':3}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride',0)
    if s and s!=np.dtype(t).itemsize*k: return np.stack([np.frombuffer(B,t,k,o+s*q) for q in range(a['count'])])
    return np.frombuffer(B,t,a['count']*k,o).reshape(-1,k)
G=.25; PAD=6; nx,ny=int((79+2*PAD)/G),int((46+2*PAD)/G); T=np.zeros((ny,nx),'f4'); U=np.zeros((ny,nx),'f4'); names={}
def tri(V,F):
    A=V[F]; e=[A[:,1]-A[:,0],A[:,2]-A[:,0],A[:,2]-A[:,1]]; L=np.sqrt(np.max([ (q[:,:2]**2).sum(1) for q in e],0)); 
    for k in np.unique(np.clip(np.ceil(L/(G*.7)).astype(int),1,80)):
        S=A[np.clip(np.ceil(L/(G*.7)).astype(int),1,80)==k]; i,j=np.meshgrid(range(k+1),range(k+1)); q=i+j<=k; u,v=(i[q]/k)[None,:,None],(j[q]/k)[None,:,None]
        for c in range(0,len(S),20000):
            s=S[c:c+20000]; P=(s[:,None,0]*(1-u-v)+s[:,None,1]*u+s[:,None,2]*v).reshape(-1,3); ix=((P[:,0]+PAD)/G).astype(int); iy=((P[:,1]+PAD)/G).astype(int); o=(ix>=0)&(iy>=0)&(ix<nx)&(iy<ny); np.maximum.at(T,(iy[o],ix[o]),P[o,2]-1.6); np.maximum.at(U,(iy[o],ix[o]),-P[o,2])
def walk(i,m,top):
    n=N[i]; m=m@M(n); nm=n.get('name','')
    t=top or (nm if nm and nm.split('_')[0] and not nm.lower().startswith(('muon3','station')) else None)
    if 'mesh' in n and t:
        for p in J['meshes'][n['mesh']]['primitives']:
            V=acc(p['attributes']['POSITION']).astype('f8'); V=(np.c_[V,np.ones(len(V))]@m.T)[:,:3]*1000; V=np.c_[V[:,0],V[:,2],V[:,1]]; F=acc(p['indices']).reshape(-1,3); tri(V,F); l,h=V.min(0),V.max(0); q=names.get(t); names[t]=(np.minimum(l,q[0]),np.maximum(h,q[1])) if q else (l,h)
    for c in n.get('children',[]): walk(c,m,t)
for r in J['scenes'][0]['nodes']: walk(r,np.eye(4),None)
np.savez_compressed(sys.argv[2],T=T,U=U); json.dump({k:[a.round(2).tolist(),b.round(2).tolist()] for k,(a,b) in names.items()},open(sys.argv[3],'w'))
for k,(a,b) in sorted(names.items(),key=lambda q:-q[1][1][2])[:36]: print(k[:40],a.round(2),b.round(2))
print(len(names),'max top',T.max(),'max under',U.max())
