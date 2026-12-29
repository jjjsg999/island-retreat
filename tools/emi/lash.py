# lash.py: lashes as thin curved spikes along the edge of the lid
from lib import *
DARK=(.97,.03)   # where the dark colour is in the hair picture
def make(fc,eb,ey,one,k_=1.):
    'k_: how long the lashes are. 0: only the dark edge of the lid'
    rg=np.random.default_rng(2); P=[];N=[];I=[];BLK=[]; c=np.array([*fc.EYE['c'],fc.EYE['front']-fc.EYE['R']]); up=fc.bez(fc.UP,np.linspace(0,1,200)[:,None])[::-1]; lo=fc.bez(fc.LOW,np.linspace(0,1,200)[:,None]); ls=np.r_[0,np.cumsum(np.linalg.norm(np.diff(up,axis=0),axis=1))]; ls/=ls[-1]
    on=lambda x,y,k: np.array([x,y,fc.ball(x,y,fc.EYE['R']+k)])
    def spike(t,L,w,low=False,lean=0.):
        q=np.array([np.interp(t,ls,up[:,0]),np.interp(t,ls,up[:,1])]) if not low else np.array([np.interp(t,np.linspace(0,1,200),lo[:,0]),np.interp(t,np.linspace(0,1,200),lo[:,1])]); b=on(*q,.7); r=(b-c)/np.linalg.norm(b-c); sg=-1 if low else 1; out=np.array([1,0,0.]); d0=r*.75+np.array([0,sg*.35,0])+out*((t-.45)*.9+lean); d1=r*.35+np.array([0,sg*.95,0])+out*((t-.45)*1.25+lean); d0/=np.linalg.norm(d0); d1/=np.linalg.norm(d1); side=np.cross(d1,r); side/=np.linalg.norm(side); n0=len(P); q2=on(q[0],np.interp(q[0],lo[:,0],lo[:,1])+.6,.9); r2=(q2-c)/np.linalg.norm(q2-c); e0=r2*.8+np.array([0,-.25,0])+out*(t-.45)*.8; e1=r2*.6+np.array([0,-.55,0])+out*(t-.45)*1.1; e0/=np.linalg.norm(e0); e1/=np.linalg.norm(e1)
        for k in range(5):
            f=k/4; p=b+(d0*f*(1-f*.5)+d1*f*f*.5)*L; ww=w*(1-f)**.8+.02; pb=(q2+(e0*f*(1-f*.5)+e1*f*f*.5)*L) if not low else p
            for s in (-1,1): P.append(p+side*s*ww/2); N.append(r); BLK.append(pb-p)
        for k in range(4): a=n0+2*k; I.extend([[a,a+1,a+3],[a,a+3,a+2]])
    if k_:
      for t in np.linspace(.10,.985,30): L=np.interp(t,[0,.3,.7,.92,1],[1.4,3.0,4.6,5.8,4.6])*k_*rg.uniform(.85,1.12); spike(t+rg.normal()*.006,L,1.15,lean=rg.normal()*.10)
      for t in (.80,.88,.95,.99): spike(t,7.2*(.8+.2*t)*k_,2.0*k_)
      for t in np.linspace(.42,.95,11): spike(t,np.interp(t,[.4,1],[1.1,2.3])*k_*rg.uniform(.8,1.15),.42,low=True)
    # the thick edge of the lid itself
    n0=len(P); ts=np.linspace(.03,1,40)
    for t in ts:
        q=np.array([np.interp(t,ls,up[:,0]),np.interp(t,ls,up[:,1])]); b=on(*q,.55); r=(b-c)/np.linalg.norm(b-c); q2=on(q[0],min(q[1],np.interp(q[0],lo[:,0],lo[:,1])+.55),.75); h=np.interp(t,[0,.3,.7,1],[.5,1.3,2.0,1.8])*(1 if k_ else np.interp(t,[0,.7,.9,1],[.8,.8,.6,.1])); o=r*h*.75+np.array([0,h*.7,0])
        P.append(b-np.array([0,.25,0])); P.append(b+o); N+= [r,r]; BLK.append(q2-b); BLK.append(q2+r*h*.75-np.array([0,.0,0])-(b+o)+np.array([0,.25,0]))
    for k in range(39): a=n0+2*k; I.extend([[a,a+1,a+3],[a,a+3,a+2]])
    P,N,BLK,I=np.array(P),np.array(N),np.array(BLK),np.array(I); n=len(P); m=np.array([-1,1,1]); A2=np.r_[P,P*m]; W=np.tile(one('head'),(2*n,1)); return dict(P=(A2+[0,ey,0])/1000,N=np.r_[N,N*m],U=np.tile(np.array(DARK),(2*n,1)),W=W,I=np.r_[I,I+n],blink=np.r_[BLK,BLK*m]/1000)
