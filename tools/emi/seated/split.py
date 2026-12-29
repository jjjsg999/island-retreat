# split.py: her figure comes apart into what moves by itself: the upper body with hair and sleeves, and the seat (the tail of the shirt with the folded legs).
# The sleeves had grown together with the shirt where they touch it. They are cut free along the shortest line, and both holes are closed.
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]; os.environ['WHO']='woman'
from rig import *; from cuff import AX
from scipy.sparse import coo_matrix,csr_matrix; from scipy.sparse.csgraph import connected_components as cc,maximum_flow,breadth_first_order
m=np.load('m0.npz'); P,T=m['P'].copy(),m['T']; C=np.load('c0.npy'); YL=-.128
def near_(T): # which triangles share an edge, and how long it is
    e=np.sort(np.stack([T,np.roll(T,-1,1)],-1).reshape(-1,2),1); f=np.repeat(np.arange(len(T)),3); o=np.lexsort((e[:,1],e[:,0])); e,f=e[o],f[o]; s=(e[1:]==e[:-1]).all(1); return f[:-1][s],f[1:][s],np.linalg.norm(P[e[:-1][s][:,0]]-P[e[:-1][s][:,1]],axis=1)
low=np.where(P[T][:,:,1].max(1)<YL)[0]; t=T[low]; c=P[t].mean(1); a,b,w=near_(t); n=len(t); cap=np.maximum((w*1e6).astype(int),1); side=np.zeros(len(T),int)
for g in (1,-1):
    ax,az=AX(c[:,1],1); x=c[:,0]*g; d=np.hypot(x-ax,c[:,2]-az); src=(d<.07)&(x>ax+.012); snk=(np.abs(c[:,0])<.135)|(c[:,1]<-.33)&(d>.05)&(np.abs(c[:,0])<.212); S0,S1=n,n+1; i=np.r_[a,b,np.full(src.sum(),S0),np.where(snk)[0]]; j=np.r_[b,a,np.where(src)[0],np.full(snk.sum(),S1)]; k=np.r_[cap,cap,np.full(src.sum()+snk.sum(),10**8)]
    G=csr_matrix((k.astype(np.int32),(i,j)),(n+2,n+2)); G.sum_duplicates(); r=maximum_flow(G,S0,S1); R=G-r.flow; R.data=np.maximum(R.data,0); R.eliminate_zeros(); o=breadth_first_order(R,S0,return_predecessors=False); o=o[o<n]; side[low[o]]=g; print('sleeve',g,len(o),'cut, metres',r.flow_value/1e6)
# at the armpit line the sleeve goes on into the shirt; only the lower part gets a side. Points on a cut line are doubled
key=side[T]*1 if 0 else None; pt={}; T2=T.copy(); tops=P[T][:,:,1].max(1)>=YL; both=np.zeros(len(P),bool)
own=np.zeros((len(P),3),bool)
for s_,col in ((0,0),(1,1),(-1,2)): own[np.unique(T[(side==s_)]),col]=True
new=[]; cnt=len(P); topv=np.zeros(len(P),bool); topv[np.unique(T[tops])]=True
for s_,col in ((1,1),(-1,2)):
    d=np.where(own[:,col]&own[:,0]&~topv)[0]; mp=np.arange(cnt); mp=np.r_[np.arange(len(P)+sum(map(len,new)))]; mp[d]=cnt+np.arange(len(d)); k=side==s_; T2[k]=mp[T2[k]]; new.append(P[d]); cnt+=len(d); print('doubled',len(d))
P=np.concatenate([P]+new); T=T2; pre=np.arange(len(T))
def holes(T):
    E={}; 
    for q in T:
        for i in range(3): E[(int(q[i]),int(q[(i+1)%3]))]=1
    nx={b_:a_ for (a_,b_) in E if (b_,a_) not in E}; out=[]; seen=set()
    for s in list(nx):
        if s in seen: continue
        l=[s]; seen.add(s); q=nx[s]
        while q!=s and q in nx and q not in seen: l.append(q); seen.add(q); q=nx[q]
        out.append(l)
    return out
add=[];newp=[];cs=[]; base=len(P); sd=[]
for l in holes(T):
    p=P[l]; print('hole',len(l),p.mean(0).round(3),'long',np.linalg.norm(np.diff(p,axis=0),axis=1).sum().round(3)); c0=base+len(newp); newp.append(p.mean(0)); s=side[(T==l[0]).any(1)]; sd+=[int(np.sign(s.sum()))]*len(l); add+=[[l[i],l[(i+1)%len(l)],c0] for i in range(len(l))]
if newp: P=np.concatenate([P,np.array(newp)]); T=np.concatenate([T,np.array(add)]); side=np.r_[side,sd]; C=np.concatenate([C,np.full((len(add),3),.8)])
print('holes left',len(holes(T))); np.savez('m1.npz',P=P,T=T,side=side,C=C)
