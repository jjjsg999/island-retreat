# length.py: how long her shirt is, measured along the cloth of the seated figure: from the line at her waist, where the standing figure takes over, down to its edge, all the way round.
# The standing figure's shirt gets exactly this length. It also notes which place of the old cloth lies under each place of the new one, for the picture.
import numpy as np
from collections import defaultdict
YT=-.170; AX=np.array([0,-.06])   # her own measure
m=np.load('m1.npz'); P,T,side,C=m['P'],m['T'],m['side'],m['C']; k=(side==0)&(P[T][:,:,1].min(1)<YT+.03); T=T[k]; C=C[k]; lum=C.mean(1); cloth=(C[:,0]-C[:,2]<.105)&(lum>.30)
def line(th):
    n=np.array([np.cos(th),0,-np.sin(th)]); d=(P-[AX[0],0,AX[1]])@n; dr=np.array([np.sin(th),0,np.cos(th)]); s=d>0; c=s[T].sum(1); E=defaultdict(list); pt={}
    for f in np.where((c==1)|(c==2))[0]:
        q=T[f]; e=[]
        for i in range(3):
            a,b=q[i],q[(i+1)%3]
            if s[a]!=s[b]:
                key=(min(a,b),max(a,b))
                if key not in pt: w=d[key[0]]/(d[key[0]]-d[key[1]]); pt[key]=P[key[0]]*(1-w)+P[key[1]]*w
                e.append(key)
        E[e[0]].append((e[1],f)); E[e[1]].append((e[0],f))
    best=None
    for a in E:
        for b,f in E[a]:
            if pt[a][1]>=YT>pt[b][1]:
                w=(pt[a][1]-YT)/(pt[a][1]-pt[b][1]); x=pt[a]*(1-w)+pt[b]*w; r=(x-[AX[0],0,AX[1]])@dr
                if 0<r<.215 and (best is None or r>best[0]): best=(r,a,b,f,x)
    if best is None: return None
    _,a,b,f,x=best; L=[x]; S=[0.]; seen={a}; miss=0.
    while True:
        l=np.linalg.norm(pt[b]-L[-1]); L.append(pt[b]); S.append(S[-1]+l); miss=0 if cloth[f] else miss+l
        up=pt[b][1]-min(p[1] for p in L)   # behind, the line turns up again on the inside of the edge: that is where the cloth ends
        if miss>.012 or up>.02+.02*(abs(th)<1.7): break
        nx=[(c,g) for c,g in E[b] if g!=f]
        if not nx: break
        seen.add(b); b,f=nx[0]
        if b in seen: break
    L=np.array(L); S=np.array(S)
    if miss>.012: k=S<=S[-1]-miss+1e-9; L,S=L[k],S[k]
    if abs(th)>1.7: k=np.arange(len(L))<=L[:,1].argmin(); L,S=L[k],S[k]
    return L,S
if __name__=='__main__':
    N=192; th=np.arange(N)/N*2*np.pi-np.pi; R=[line(t) for t in th]; ln=np.array([np.nan if r is None else r[1][-1] for r in R]); 
    for i in range(0,N,6): print('%5d'%np.degrees(th[i]),'long',ln[i].round(3),None if R[i] is None else R[i][0][-1].round(3))
    import pickle; pickle.dump((th,R,ln),open('st/line.pkl','wb'))
