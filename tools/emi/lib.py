# lib.py: small tools: smoother mesh, picture painting by place, light, noise, the file writer
from sculpt import *
import cv2,json,struct
hx=lambda h: np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def subdivide(q,cols,uvs,lin=()):
    """Catmull-Clark. q: n x 4 points; cols: name -> per point values; uvs: name -> n x 4 x k values; lin: names that are only averaged. Edges of the sheet stay where they are."""
    n=len(next(iter(cols.values()))); m=len(q); e=np.stack([q,np.roll(q,-1,1)],-1).reshape(-1,2); es=np.sort(e,1); u,inv,cnt=np.unique(es,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); ne=len(u); bd=cnt==1; vb=np.zeros(n,bool); vb[u[bd].ravel()]=True; fid=np.repeat(np.arange(m),4); val=np.bincount(u.ravel(),minlength=n); out={}
    for k,X in cols.items():
        F_=X[q].mean(1); mid=X[u].mean(1); ef=np.zeros((ne,X.shape[1])); np.add.at(ef,inv,F_[fid]); ef/=cnt[:,None]
        if k in lin: E_=mid; V_=X
        else:
            E_=np.where(bd[:,None],mid,(mid+ef)/2); fs=np.zeros_like(X); np.add.at(fs,q.ravel(),F_[fid]); nf=np.bincount(q.ravel(),minlength=n); fs/=np.maximum(nf,1)[:,None]; rs=np.zeros_like(X); np.add.at(rs,u[:,0],mid); np.add.at(rs,u[:,1],mid); rs/=np.maximum(val,1)[:,None]; v=np.maximum(val,1)[:,None]; V_=(fs+2*rs+(v-3)*X)/v; V_=np.where(vb[:,None],X,V_)
        out[k]=np.concatenate([V_,E_,F_])
    ei=n+inv.reshape(m,4); fi=n+ne+np.arange(m); Q2=np.stack([np.stack([q[:,i],ei[:,i],fi,ei[:,i-1]],1) for i in range(4)],1).reshape(-1,4); U2={}
    for k,a in uvs.items(): c=a.mean(1); md=(a+np.roll(a,-1,1))/2; U2[k]=np.stack([np.stack([a[:,i],md[:,i],c,md[:,i-1]],1) for i in range(4)],1).reshape(-1,4,a.shape[2])
    return Q2,out,U2
tri=lambda q: np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def weld(q,uv,ids=None):
    """one point for every (place, picture place) pair: returns the place of each point, its uv, and triangles"""
    k=np.c_[q.reshape(-1,1),np.round(uv.reshape(-1,2)*1e6)].astype(np.int64); u,first,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); return u[:,0],uv.reshape(-1,2)[first],tri(inv.ravel().reshape(-1,4))
def raster(Z,uv,t,cols):
    """draws per point values into a Z x Z picture. uv has y down, 0 to 1. Returns pictures and where something was drawn"""
    A_=np.concatenate(cols,1).astype(np.float32); im=np.zeros((Z,Z,A_.shape[1]),np.float32); hit=np.zeros((Z,Z),bool); p=uv[t]*Z-.5
    lo=np.floor(p.min(1)).astype(int); hi=np.ceil(p.max(1)).astype(int); d=(p[:,1,0]-p[:,0,0])*(p[:,2,1]-p[:,0,1])-(p[:,2,0]-p[:,0,0])*(p[:,1,1]-p[:,0,1])
    for i in range(len(t)):
        if abs(d[i])<1e-9: continue
        x0,y0=np.maximum(lo[i],0); x1,y1=np.minimum(hi[i],Z-1)
        if x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); a,b,c=p[i]; w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d[i]; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d[i]; k=(w1>=-.02)&(w2>=-.02)&(w1+w2<=1.02)
        if k.any(): im[Y[k],X[k]]=A_[t[i,0]]*(1-w1[k]-w2[k])[:,None]+A_[t[i,1]]*w1[k][:,None]+A_[t[i,2]]*w2[k][:,None]; hit[Y[k],X[k]]=True
    return im,hit
def spread(im,hit):
    "fills the gaps between the pieces with the nearest colour"
    from scipy.ndimage import distance_transform_edt as edt
    i=edt(~hit,return_distances=False,return_indices=True); return im[i[0],i[1]]
def light(P,N,mesh,far,n=48,seed=3,push=.0008):
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    tr=BVHTree.FromPolygons([Vector(v) for v in mesh[0]],mesh[1].tolist()); r=np.random.default_rng(seed); d0=r.normal(size=(n,3)); d0/=np.linalg.norm(d0,axis=1,keepdims=True); o=np.zeros(len(P))
    for i in range(len(P)):
        d=d0+N[i]*1.02; d/=np.linalg.norm(d,axis=1,keepdims=True); h=0.; q=Vector(P[i]+N[i]*push)
        for v in d:
            k=tr.ray_cast(q,Vector(v),far)[3]
            if k is not None: h+=1-k/far
        o[i]=1-h/n
    return o
def noise(Z,s,seed): n=cv2.GaussianBlur(np.random.default_rng(seed).normal(size=(Z,Z)).astype(np.float32),(0,0),s); return n/n.std()
def over(c,col,a): return c+(np.asarray(col,np.float32)-c)*np.clip(a,0,1)[...,None]
def dist(x,y,line):
    "distance from points to a line of points, and how far along (0 to 1) the nearest place is"
    l=np.asarray(line,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))]; s/=s[-1]; best=np.full(x.shape,1e9,np.float32); t=np.zeros(x.shape,np.float32); side=np.zeros(x.shape,np.float32)
    for i in range(len(l)-1):
        a,b=l[i],l[i+1]; d=b-a; k=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/(d@d),0,1); ex=x-a[0]-k*d[0]; ey=y-a[1]-k*d[1]; r=np.hypot(ex,ey); m=r<best; best=np.where(m,r,best); t=np.where(m,s[i]+(s[i+1]-s[i])*k,t); side=np.where(m,np.sign(d[0]*ey-d[1]*ex),side)
    return best,t,side
def save(f,im,q=88,z=None):
    a=np.clip(im*255+.5,0,255).astype(np.uint8)[...,[2,1,0]+([3] if im.shape[-1]==4 else [])]
    if z: a=cv2.resize(a,(z,z),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f,a,[cv2.IMWRITE_WEBP_QUALITY,q])

def rim(q,n):
    "the points on the edge of a sheet of 4-sided pieces, and its edges"
    e=np.sort(np.stack([q,np.roll(q,-1,1)],-1).reshape(-1,2),1); u,c=np.unique(e,axis=0,return_counts=True); return u,c==1
def seam(q,N,N0):
    "after subdivide: on the edge of the sheet use the normals of the whole body, so that no line shows where two pieces meet"
    n=len(N0); u,b=rim(q,n); k=u[b]; v=np.unique(k); N=N.copy(); N[v]=N0[v]; m=N0[k].sum(1); N[n+np.where(b)[0]]=m/np.linalg.norm(m,axis=1,keepdims=True); return N
def cut(p,k=3):
    "rounds the corners of an outline"
    p=np.array(p,float)
    for _ in range(k): a=p; b=np.roll(p,-1,0); p=np.stack([a*.75+b*.25,a*.25+b*.75],1).reshape(-1,2)
    return [tuple(x) for x in p]
