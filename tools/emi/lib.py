# lib.py: small tools: smoother mesh, picture painting by place, light, noise, the file writer
from sculpt import *
import cv2,json,struct,os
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
def four(W):
    "four joints a point; the fifth is taken off all of them, so that nothing jumps where one joint takes over from another"
    top=np.argsort(-W,1)[:,:5]; w=np.take_along_axis(W,top,1); w=np.maximum(w[:,:4]-w[:,4:],0); R=np.zeros_like(W); np.put_along_axis(R,top[:,:4],w/w.sum(1,keepdims=True),1); return R
def settle(B,W,J,K,drop,soft):
    "natural shoulders: the collar bones sink by drop degrees, and the arms take over from the trunk more softly"
    B=B.copy(); J={k:v.copy() for k,v in J.items()}; I={k:i for i,k in enumerate(K)}; W=W.copy(); e=J['upperarm01.L']; q=np.exp(-((np.abs(B[:,0])-e[0]+.01)/.085)**4-((B[:,1]-e[1]-.02)/.12)**4)
    for _ in range(soft): W+=(AV@W-W)*(.6*q)[:,None]
    W=four(W)
    for s,g in (('L',1),('R',-1)):
        arm=[k for k in K if k.endswith('.'+s) and k.startswith(('upperarm','lowerarm','wrist','finger'))]; col=[k for k in K if k.endswith('.'+s) and k.startswith(('clavicle','shoulder'))]; wa=W[:,[I[k] for k in arm]].sum(1)[:,None]; wc=W[:,[I[k] for k in col]].sum(1)[:,None]
        a=np.radians(-drop*g); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); c=J['clavicle.'+s]; f=lambda p: (p-c)@R.T+c; e=J['upperarm01.'+s]; mv=f(e)-e; B=B*(1-wa-wc)+f(B)*wc+(B+mv)*wa
        for k in arm: J[k]=J[k]+mv
        J['shoulder01.'+s]=f(J['shoulder01.'+s])
    return B,J,W
def yoke(B,W,J,slope=11.,dip=.006,low=.004,past=.012,wide=.050):
    "the top of the shoulders: one easy line from the side of the neck to the end of the shoulder, falling by slope degrees, with the muscle of the neck under it. past: how far the line goes on over the joint"
    B=B.copy(); e=J['upperarm01.L']; xe=e[0]+past
    for g in (1,-1):
        ax=B[:,0]*g; k=(ax>.02)&(ax<xe+.04)&(B[:,1]>e[1]-.03)&(B[:,1]<J['neck02'][1]+.02); xs=np.linspace(.03,xe+.025,28); near_=lambda x: B[k&(np.abs(ax-x)<.009)]; top=np.array([near_(x)[:,1].max() for x in xs]); zt=np.array([(lambda q:q[np.argmax(q[:,1]),2])(near_(x)) for x in xs]); zt=np.convolve(np.r_[[zt[0]]*4,zt,[zt[-1]]*4],np.ones(9)/9,'valid'); x0=.062; yb=np.interp(e[0]-.004,xs,top)+low; line=yb+(xe-xs)*np.tan(np.radians(slope))-dip*np.sin(np.pi*np.clip((xs-x0)/(xe-x0),0,1))-.6*np.maximum(xs-xe+.02,0)**2/.02; want=line-top; w=S(.034,.066,xs)*S(xe+.024,xe-.004,xs); up=np.interp(ax,xs,want*w,left=0,right=0); z0=np.interp(ax,xs,zt); f=np.exp(-((B[:,2]-z0)/wide)**2)*S(.075,.0,np.interp(ax,xs,top)-B[:,1])*(ax>.02)*(ax<xe+.024)*(B[:,1]<J['neck02'][1]+.03); B[:,1]+=up*f
    m=np.exp(-((np.abs(B[:,0])-.12)/.085)**4-((B[:,1]-e[1]-.03)/.06)**4)
    for _ in range(4): B+=(AV@B-B)*(.4*m)[:,None]
    return B
def arms(B,W,J,K,PAR,file,part='arm',mesh=None,more=1,mirror=True,names=None):
    """part leg does the same for the hip. How the shoulder has to change when the arm hangs, goes out to the side, overhead and to the front, so that it stays as full
    and as smooth as at rest: joints alone leave folds and pits there.
    The skin is turned by the joints as the app does it and smoothed, and then gets the shape that it had at rest laid back on it. Returns the changes at rest, one after the other, and which way the arm points in each.
    mesh: another surface than our own body: its neighbours and its triangles. more: how many times more smoothing it needs because its points are closer. names: other positions of the leg than the usual three"""
    AV,T=mesh or (globals()['AV'],globals()['T']); NB=len(B)
    PO=names or dict(arm=('down','out','up','front'),leg=('fours','fold','lunge'))[part]; up_,lo_='upper'+part+'01.L','lower'+part+'01.L'
    if not os.path.exists(file) or PO[0] not in json.load(open(file)): print('no',part,'in',file,': run arms.cjs and build again'); return np.zeros((len(B),len(PO),3)),[]
    G=json.load(open(file)); D=np.zeros((len(B),len(PO),3)); dirs=[]; nb=np.array([AV.indices[AV.indptr[i]] for i in range(NB)]); e0=J[up_]; u0=J[lo_]-e0; dirs.append(u0/np.linalg.norm(u0))
    def smooth(X,n):
        X=X.copy()
        for _ in range(n): X+=(AV@X-X)*.5
        return X
    def frame(X): N=normals(X,T); t=X[nb]-X; t-=N*(t*N).sum(1,keepdims=True); t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-12); return np.stack([t,np.cross(N,t),N],2)
    if part=='arm': r=np.linalg.norm((np.abs(B[:,[0]])*[1,0,0]+B*[0,1,1]-e0+[.015,0,0]),axis=1); m=S(.205,.125,r)*S(J['neck01'][1]+.035,J['neck01'][1]-.02,B[:,1])*(B[:,0]>-.01)
    else: m=S(e0[1]+.16,e0[1]+.07,B[:,1])*S(e0[1]-.30,e0[1]-.17,B[:,1])*S(0,.030,B[:,0])*(W[:,[i for i,k in enumerate(K) if k.startswith(('lowerarm','wrist','finger'))]].sum(1)<.01)*(B[:,0]<e0[0]+.16)*(W[:,[i for i,k in enumerate(K) if k.startswith('upperarm')]].sum(1)<.05)
    def rot(q): x,y,z,w=np.array(q)/np.linalg.norm(q); return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    def turned(Rk,tk):
        "the skin turned without shrinking at the joint (dual quaternions)"
        from scipy.spatial.transform import Rotation as Ro
        q=Ro.from_matrix(Rk).as_quat()[:,[3,0,1,2]]; mul=lambda a,b: np.stack([a[...,0]*b[...,0]-(a[...,1:]*b[...,1:]).sum(-1),*np.moveaxis(a[...,:1]*b[...,1:]+b[...,:1]*a[...,1:]+np.cross(a[...,1:],b[...,1:]),-1,0)],-1); d=.5*mul(np.c_[np.zeros(len(tk)),tk],q); top=q[W.argmax(1)]; sg=np.sign(top@q.T); sg[sg==0]=1; w=W*sg; a,b=w@q,w@d; l=np.linalg.norm(a,axis=1,keepdims=True); a/=l; b/=l; v=np.c_[np.zeros(len(B)),B]; cj=a*[1,-1,-1,-1]; return mul(mul(a,v),cj)[:,1:]+2*mul(b,cj)[:,1:]
    for j,n_ in enumerate(PO):
        R={}; P={}
        for k in K:
            p=PAR[k]; R[k]=rot(G[n_][k]) if k in G[n_] else R[p] if p else np.eye(3); P[k]=J[k] if not p else P[p]+R[p]@(J[k]-J[p])
        A=np.einsum('nb,bij->nij',W,np.stack([R[k] for k in K])); X=np.einsum('nij,nj->ni',A,B)+W@np.stack([P[k]-R[k]@J[k] for k in K]); n=dict(up=70,front=45,fold=70,fours=45,lunge=40,half=45,wide=40).get(n_,28)*more; Bs=smooth(B,n); loc=np.einsum('nji,nj->ni',frame(Bs),B-Bs); Xs=smooth(turned(np.stack([R[k] for k in K]),np.stack([P[k]-R[k]@J[k] for k in K])),n); Y=Xs+np.einsum('nij,nj->ni',frame(Xs),loc); k_=m>0; Ak=A[k_]; At=np.swapaxes(Ak,1,2); D[k_,j]=np.linalg.solve(At@Ak+np.eye(3)*.012,At@((Y-X)[k_]*m[k_,None])[...,None])[...,0]; u=P[lo_]-P[up_]; dirs.append(u/np.linalg.norm(u))
    if not mirror: return D,[[round(float(x),4) for x in v] for v in dirs]
    # the right side is the left side in a mirror
    from scipy.spatial import cKDTree
    d,i=cKDTree(B*[-1,1,1]).query(B); k=(B[:,0]<-1e-6)&(d<4e-3); D[k]=D[i[k]]*[-1,1,1]; D[np.abs(B[:,0])<=1e-6]*=0; l=np.linalg.norm(D,axis=2,keepdims=True); D*=np.minimum(1,.075/np.maximum(l,1e-9)); print(part,', most in mm:',(l.max((0,2))*1000).round(1)); return D,[[round(float(x),4) for x in v] for v in dirs]
