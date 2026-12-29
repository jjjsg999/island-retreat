# repose.py: her resting pose with the arms a little further out, as our other trainers have it, so that the shoulder has less far to turn. Only the pose changes.
import os,sys; os.environ['WHO']='woman'; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
from rig import *; import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from scipy.spatial.transform import Rotation as Ro
O=mh.WORK+'/guest/'; UPB,CL=20.,3.
def binder(B,W):
    q2,C2,_=subdivide(np.array(Q),dict(P=B,W=W),{},lin=('W',)); mt=tri(q2); bv=BVHTree.FromPolygons([Vector(v) for v in C2['P']],mt.tolist())
    def f(P,N,X):
        t=np.empty(len(P),int); L=np.empty((len(P),3))
        for i in range(len(P)):
            h=bv.find_nearest(P[i])
            if h[1]@Vector(N[i])<.25:
                g=[x for x in bv.find_nearest_range(P[i],.035) if x[1]@Vector(N[i])>.35]; h=min(g,key=lambda x:x[3]) if g else h
            t[i]=h[2]; L[i]=h[0]
        a,b,c=(C2['P'][mt[t,k]] for k in range(3)); v0,v1,v2=b-a,c-a,L-a; d00,d01,d11,d20,d21=(v0*v0).sum(1),(v0*v1).sum(1),(v1*v1).sum(1),(v2*v0).sum(1),(v2*v1).sum(1); den=np.maximum(d00*d11-d01*d01,1e-18); v=(d11*d20-d01*d21)/den; w=(d00*d21-d01*d20)/den; b=np.clip(np.stack([1-v-w,v,w],1),0,1); b/=b.sum(1,keepdims=True); return [np.einsum('nk,nkj->nj',b,C2[x][mt[t]]) for x in X]
    return f
def graph(T,n): e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; G=sparse.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); G.data[:]=1; return sparse.diags(1/np.maximum(np.asarray(G.sum(1)).ravel(),1))@G
def posed(P,W,T,G,Rk,tk,n,m):
    q=Ro.from_matrix(Rk).as_quat()[:,[3,0,1,2]]; mul=lambda a,b: np.stack([a[...,0]*b[...,0]-(a[...,1:]*b[...,1:]).sum(-1),*np.moveaxis(a[...,:1]*b[...,1:]+b[...,:1]*a[...,1:]+np.cross(a[...,1:],b[...,1:]),-1,0)],-1); d=.5*mul(np.c_[np.zeros(len(tk)),tk],q); w=W*np.where(q[W.argmax(1)]@q.T<0,-1,1); a,b=w@q,w@d; l=np.linalg.norm(a,axis=1,keepdims=True); a/=l; b/=l; cj=a*[1,-1,-1,-1]; X=mul(mul(a,np.c_[np.zeros(len(P)),P]),cj)[:,1:]+2*mul(b,cj)[:,1:]
    nb=np.array([G.indices[G.indptr[i]] if G.indptr[i+1]>G.indptr[i] else i for i in range(len(P))])
    def sm(Y):
        Y=Y.copy()
        for _ in range(n): Y+=(G@Y-Y)*.5
        return Y
    def fr(Y): N=normals(Y,T); t=Y[nb]-Y; t-=N*(t*N).sum(1,keepdims=True); t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-12); return np.stack([t,np.cross(N,t),N],2)
    Bs=sm(P); loc=np.einsum('nji,nj->ni',fr(Bs),P-Bs); Xs=sm(X); return X+(Xs+np.einsum('nij,nj->ni',fr(Xs),loc)-X)*m[:,None]
if __name__=='__main__':
    d=np.load(O+'f2.npz'); B,W=d['B'],d['W']; J=dict(zip(KEEP,d['J'])); PAR=np.load(O+'par.npy',allow_pickle=True).item(); R={};Pn={}
    for k in KEEP:
        p=PAR[k]; g=1 if k.endswith('.L') else -1; own=np.eye(3)
        if k.startswith('clavicle'): own=Ro.from_euler('z',g*CL,degrees=True).as_matrix()
        if k.startswith('upperarm01'): own=Ro.from_euler('z',g*(UPB-CL),degrees=True).as_matrix()
        R[k]=own@R[p] if p else np.eye(3); Pn[k]=J[k] if not p else Pn[p]+R[p]@(J[k]-J[p])
    Rk=np.stack([R[k] for k in KEEP]); tk=np.stack([Pn[k]-R[k]@J[k] for k in KEEP]); mask=lambda P: S(.24,.15,np.linalg.norm(np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],1)-J['upperarm01.L'],axis=1))*S(J['neck01'][1]+.03,J['neck01'][1]-.02,P[:,1])
    B2=posed(B,W,T,AV,Rk,tk,30,mask(B)); s=np.load(O+'s1.npz'); SV,SF=s['V'],s['F']; SN=normals(SV,SF); G=graph(SF,len(SV)); Ws,=binder(B,W)(SV,SN,['W']); hd_=(SV[:,1]>1.45)[:,None]; one=np.zeros(len(KEEP)); one[KEEP.index('head')]=1; Ws=np.where(hd_,one,Ws)
    for _ in range(40): Ws=.5*Ws+.5*(G@Ws)
    Ws/=Ws.sum(1,keepdims=True); S2=posed(SV,Ws,SF,G,Rk,tk,30*12,mask(SV)); ap=np.array([.150,1.255,-.075]); qq=np.stack([np.abs(S2[:,0]),S2[:,1],S2[:,2]],1); km=S(.075,.030,np.linalg.norm(qq-ap,axis=1))[:,None]*.6
    for _ in range(60): S2=S2+(G@S2-S2)*km
    np.savez(O+'s2.npz',V=S2,F=SF); np.savez(O+'f3.npz',B=B2,W=W,J=np.stack([Pn[k] for k in KEEP]),mi=d['mi']); print('elbow',J['lowerarm01.L'],Pn['lowerarm01.L'],'moved',np.linalg.norm(S2-SV,axis=1).max())
    from scipy.spatial import cKDTree; tr=cKDTree(S2); arm=(np.abs(B2[:,0])>.12)&(np.abs(B2[:,0])<.45)&(B2[:,1]>.98); dd,_=tr.query(B2[arm]); print('our body and hers, apart mm',(np.percentile(dd,[50,95])*1000).round(2))
