# join.py: her head on the body: size, place, and a neck that goes over from one to the other
from body import *; from scipy.spatial import cKDTree; from turned import necky,hair
HS=.94; CHIN=1.434
h=np.load(SIT+'head.npz'); P,N,U,K=h['P'],h['N'],h['U'],h['K']; C=h['c']; ok_=np.abs(K-.40).max(1)>1e-9; P,N,U,C=P[ok_],N[ok_],U[ok_],C[ok_]   # without the inside of the hair
low=P[:,1]-necky(P); ch=P[(np.abs(P[:,0])<.01)&(P[:,2]>.09)][:,1].min(); r_=(low<.0035)&(np.abs(P[:,0])<.0665)&(P[:,2]<.075)&(P[:,2]>-.055)&~hair(C); R0=P[r_]; print('chin at',ch.round(3),'ring',r_.sum(),R0.min(0).round(3),R0.max(0).round(3))
ax=lambda y: np.interp(y,[J[k][1] for k in ('spine01','neck01','neck02','neck03')],[J[k][2] for k in ('spine01','neck01','neck02','neck03')])
DY=CHIN-ch*HS; Q0=R0*HS+[0,DY,0]
# forward or back: the front of her throat and its sides lie around the axis of the neck as evenly as the body's
nW=W[:,[KEEP.index(k) for k in ('neck01','neck02','neck03','spine01')]].sum(1); arm_=W[:,[i for i,k in enumerate(KEEP) if k.startswith(('clav','should','upperarm','head'))]].sum(1)
bn=(nW>.55)&(B[:,1]>1.36)&(B[:,1]<1.47); by=B[bn]; ca=lambda X,dz=0: (np.arctan2(X[:,0],X[:,2]+dz-ax(X[:,1])),np.hypot(X[:,0],X[:,2]+dz-ax(X[:,1])))
ab,rb=ca(by); kb=cKDTree(np.c_[np.cos(ab)*.05,np.sin(ab)*.05,by[:,1]])
def rbody(a,y): d,i=kb.query(np.c_[np.cos(a)*.05,np.sin(a)*.05,y],k=5); w=1/(d+1e-3)**2; return (rb[i]*w).sum(1)/w.sum(1)
def cost(dz): a,r=ca(Q0,dz); return ((r-rbody(a,Q0[:,1])-np.median(r-rbody(a,Q0[:,1])))**2).mean()
zs=np.arange(-.05,.05,.002); DZ=zs[np.argmin([cost(z) for z in zs])]; a,r=ca(Q0,DZ); e=r-rbody(a,Q0[:,1]); print('forward',DZ,'difference mm by angle',[(int(q),(np.median(e[np.abs(np.degrees(np.abs(a))-q)<12])*1000).round(1)) for q in range(0,170,20) if (np.abs(np.degrees(np.abs(a))-q)<12).any()])
OFF=np.array([0,DY,DZ]); X=P*HS+OFF
# the ring as a function of the angle: height, radius, colour; the same on both sides
ang=np.radians(np.arange(0,181,6)); aa=np.abs(a); wt=np.exp(-((aa[None]-ang[:,None])/np.radians(7))**2)+1e-12; wt/=wt.sum(1,keepdims=True); top=np.degrees(aa.max()); RY=wt@Q0[:,1]; RR=wt@r; ne=(low<.016)&(np.abs(P[:,0])<.0665)&(P[:,2]<.075)&(P[:,2]>-.055)&~hair(C); an_,_=ca(X[ne]); w2=np.exp(-((np.abs(an_)[None]-ang[:,None])/np.radians(12))**2)+1e-12; w2/=w2.sum(1,keepdims=True); RC=w2@C[ne]; print('ring to',top.round(0),'degrees; heights',RY.round(3)[::4],'radius',RR.round(3)[::4]); print('colour in front, side, back',RC[0].round(2),RC[15].round(2),RC[-1].round(2))
at_=lambda a,v: np.stack([np.interp(np.abs(a),ang,v[:,i]) for i in range(v.shape[1])],-1) if v.ndim>1 else np.interp(np.abs(a),ang,v)
# the body's neck takes her shape at the ring, and its own again towards the collar bones
a_,r0=ca(B); yr=at_(a_,RY); dl=at_(a_,RR)-rbody(a_,yr); near=(r0<.12)&(arm_<.8)&(B[:,1]>1.25)&(np.abs(B[:,0])<.10); down=yr-B[:,1]; f=S(.085,.0,down)*near; f*=S(.125,.085,r0); B2=B.copy(); d=np.c_[np.sin(a_),0*a_,np.cos(a_)]; B2+=d*((dl-.0002)*f-(.0035*S(-.002,-.010,down)+.010*S(-.010,-.040,down))*near)[:,None]
for _ in range(2): B2+=(AV@B2-B2)*(.35*S(.10,.05,down)*S(-.03,-.005,down)*near)[:,None]
np.savez(SIT+'b1.npz',B=B2,W=W,J=np.array([J[k] for k in KEEP]),off=OFF,sc=HS,ang=ang,RY=RY,RR=RR,RC=RC); np.save(SIT+'par.npy',PAR); print('crown',X[:,1].max().round(3),'eyes',OFF[1].round(3),'body moved mm',(np.linalg.norm(B2-B,axis=1).max()*1000).round(1))
