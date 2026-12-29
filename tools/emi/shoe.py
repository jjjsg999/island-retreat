# shoe.py: a plain white training shoe, laid round the foot: a sole, an upper that rises from the sole to the collar, and laces
from lib import *
SOLE=.022                                  # how much the sole lifts the whole figure, in metres
BOX=(.800,.040,.190,.580)                  # where the shoe is in the picture: left, top, width, height
H_=dict(sole=(.02,.24),up=(.25,.95))        # shares of the width of that place
M=88
def outline(F):
    "the edge of the sole, seen from above, from the back of the heel along the outside to the toes and back along the inside. x is measured outwards"
    zb,zf=F[:,2].min()-.009,F[:,2].max()+.013; L=zf-zb; s=np.linspace(.04,.93,24); lo=F[F[:,1]<.045]; q=(lo[:,2]-zb)/L; mid=[];hw=[]
    for v in s: k=np.abs(q-v)<.04; a,b=lo[k,0].min(),lo[k,0].max(); mid.append((a+b)/2); hw.append((b-a)/2)
    cp=np.polyfit(s,mid,3); key=np.array([(0,.100),(.10,.112),(.20,.120),(.32,.116),(.45,.122),(.58,.142),(.68,.154),(.78,.152),(.88,.140),(1,.120)]); t=np.linspace(0,1,400); w=np.maximum(np.interp(t,key[:,0],key[:,1])*L,np.interp(t,s,hw)+.0045); w=cv2.GaussianBlur(np.pad(w,40,mode='edge')[None].astype(np.float32),(0,0),12)[0,40:-40]
    end=np.sqrt(np.clip(1-np.clip(1-t/.13,0,1)**2.3,0,1))*np.sqrt(np.clip(1-np.clip(1-(1-t)/.24,0,1)**2.2,0,1)); w=w*end; c=np.polyval(cp,np.clip(t,.04,.93)); z=zb+t*L; P=np.r_[np.c_[c+w,z],np.c_[c-w,z][::-1][1:]]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,d[-1],M+1); return np.c_[np.interp(u,d,P[:,0]),np.interp(u,d,P[:,1])][:-1],zb,L
def make(B,legw,J,s,g,K,WHITE):
    F=B[(legw>.5)&(B[:,0]*g>0)&(B[:,1]<J['foot.'+s][1]+.03)]*[g,1,1]; O,zb,L=outline(F); t=np.arange(M)/M; at=lambda y,r=.008: F[np.abs(F[:,1]-y)<r]
    n=np.roll(O,-1,0)-np.roll(O,1,0); n=np.c_[n[:,1],-n[:,0]]; n/=np.linalg.norm(n,axis=1,keepdims=True); n*=np.sign((n*(O-O.mean(0))).sum()); sz=(O[:,1]-zb)/L; spring=.011*S(.76,1.,sz)**1.5+.004*S(.10,0,sz); top=.004+.004*S(.5,.1,sz)+spring*.6    # the sole is thicker at the heel and lifts at the toes
    ring=lambda out,y: np.c_[O[:,0]+n[:,0]*out,np.broadcast_to(y,M),O[:,1]+n[:,1]*out]
    low=-SOLE; rows=[]; hs=[]; add=lambda P,h: (rows.append(P),hs.append(h)); s0,s1=H_['sole']
    for out,y,h in ((-.010,low+spring,0),(-.0035,low+.0006+spring,.10),(-.0005,low+.0040+spring,.22),(.0012,low+.55*(top-low)+.4*spring,.55),(.0008,top-.0030,.86),(-.0004,top-.0006,.95),(-.0026,top+.0002,1.)): add(ring(out,y),s0+(s1-s0)*h)
    # the collar: a loop round the ankle, high at the tongue and at the heel
    a=at(J['foot.'+s][1]+.004); fr=at(J['foot.'+s][1]+.022); f=2*np.pi*t; cx=(a[:,0].min()+a[:,0].max())/2; rx=(a[:,0].max()-a[:,0].min())/2+.0055; z0,z1=a[:,2].min()-.0065,fr[:,2].max()+.0085; cz,rz=(z0+z1)/2,(z1-z0)/2; fy=J['foot.'+s][1]; front=(1-np.cos(f))/2; back=(1+np.cos(f))/2
    C=np.c_[cx+rx*np.sin(f),fy-.012+.034*front**3+.016*back**5,cz-rz*np.cos(f)]; P0=ring(-.0030,top+.0004); d_=np.stack([np.sin(f)*.20,-np.ones(M),-.10*back],1); d_=d_*(1-front**4)[:,None]+np.array([0,-.50,.92])*(front**4)[:,None]; d_/=np.linalg.norm(d_,axis=1,keepdims=True); h1=.024+.058*front**3; h0=.020+.024*S(.62,.98,sz)+.006*S(.3,0,sz); out=np.c_[n[:,0],np.zeros(M),n[:,1]]*(.0045+.002*S(.3,.0,sz))[:,None]
    C1=P0+np.c_[np.zeros(M),h0,np.zeros(M)]+out; C2=C+d_*h1[:,None]; u0,u1=H_['up']; nu=20
    def up(v): v=np.asarray(v)[...,None]; return P0*(1-v)**3+C1*3*v*(1-v)**2+C2*3*v*v*(1-v)+C*v**3
    for v in np.linspace(0,1,nu): add(up(np.full(M,v)),u0+(u1-u0)*v)
    inn=np.stack([-np.sin(f),0*f,np.cos(f)],1)
    for o,y,h in ((.0022,.0022,.962),(.0050,.0018,.972),(.0068,-.0030,.984),(.0066,-.022,1.)): add(C+inn*o+[0,y,0],h)
    R=np.array(rows); k=len(R); idx=np.arange(k*M).reshape(k,M); q=np.stack([idx[:-1],np.roll(idx,-1,1)[:-1],np.roll(idx,-1,1)[1:],idx[1:]],-1).reshape(-1,4); P=R.reshape(-1,3); I=tri(q)
    m=np.r_[P,[[O[:,0].mean(),low+.001,O[:,1].mean()]]]; bot=np.array([[idx[0,(j+1)%M],idx[0,j],len(P)] for j in range(M)]); al=np.concatenate([I,bot]); N=normals(m,al); c=m.mean(0)
    if ((m[idx[4]]-c)*N[idx[4]]).sum()<0: N=-N; al=al[:,::-1]
    # one more column, so that the picture can wrap round
    uv=lambda t,h: np.stack([BOX[0]+BOX[2]*np.asarray(h,float),BOX[1]+BOX[3]*np.asarray(t,float)],-1); V=np.concatenate([np.r_[R[i],R[i][:1]] for i in range(k)]); VN=np.concatenate([np.r_[N[idx[i]],N[idx[i]][:1]] for i in range(k)]); U=np.concatenate([uv(np.arange(M+1)/M,np.full(M+1,hs[i])) for i in range(k)]); ix=lambda i,j: i*(M+1)+j; q=np.array([[ix(i,j),ix(i,j+1),ix(i+1,j+1),ix(i+1,j)] for i in range(k-1) for j in range(M)]); I=tri(q); b0=len(V); V=np.r_[V,m[-1:]]; VN=np.r_[VN,[[0,-1,0]]]; U=np.r_[U,[uv(.5,hs[0])]]; I=np.concatenate([I,[[ix(0,j+1),ix(0,j),b0] for j in range(M)]]); fn=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); flip=(fn*VN[I].mean(1)).sum()<0; I=I[:,::-1] if flip else I
    # laces: five flat bands across the tongue
    Pl=[V];Nl=[VN];Ul=[U];Il=[I]; nb=len(V); smooth=lambda t_,v: (lambda j,w: (lambda A,B_: A*(1-w)[...,None]+B_*w[...,None])(P_(j%M,v),P_((j+1)%M,v)))(np.floor(t_*M).astype(int),t_*M-np.floor(t_*M))
    def P_(j,v): v=v[...,None]; return P0[j]*(1-v)**3+C1[j]*3*v*(1-v)**2+C2[j]*3*v*v*(1-v)+C[j]*v**3
    for i,v0 in enumerate(np.linspace(.50,.93,6)):
        hw=.050+.012*v0; e=np.linspace(-1,1,13); w=np.linspace(-1,1,5); tt=np.broadcast_to(.5+e[:,None]*hw,(13,5)); vv=v0+w[None]*.021+(-1)**i*.012*e[:,None]; X=smooth(tt,vv); du=smooth(tt+.004,vv)-smooth(tt-.004,vv); dv=smooth(tt,vv+.01)-smooth(tt,vv-.01); nn=np.cross(du,dv); nn/=np.linalg.norm(nn,axis=-1,keepdims=True); nn*=np.sign((nn*(X-np.array([cx,fy-.02,cz+.03]))).sum()); X=X+nn*(.0030*np.sqrt(np.clip(1-w[None]**4,0,1))*np.clip((1-e[:,None]**6)*1.6,0,1)+.0002)[...,None]; a_,b_=X.shape[:2]; idn=np.arange(a_*b_).reshape(a_,b_); qn=np.stack([idn[:-1,:-1],idn[1:,:-1],idn[1:,1:],idn[:-1,1:]],-1).reshape(-1,4); tn=tri(qn); xn=X.reshape(-1,3); mn=normals(xn,tn); f_=(mn*nn.reshape(-1,3)).sum()<0; Pl.append(xn); Nl.append(-mn if f_ else mn); Ul.append(np.tile(WHITE,(len(xn),1))); Il.append((tn[:,::-1] if f_ else tn)+nb); nb+=len(xn)
    V,VN,U,I=[np.concatenate(v) for v in (Pl,Nl,Ul,Il)]; tz=J['toes.'+s][2]; w=S(tz-.022,tz+.030,V[:,2]); up_=.30*S(fy-.022,fy+.020,V[:,1])*(1-w); W=np.zeros((len(V),len(K))); W[:,K.index('toes.'+s)]=w; W[:,K.index('lowerleg02.'+s)]=up_; W[:,K.index('foot.'+s)]=1-w-up_
    if g<0: V=V*[-1,1,1]; VN=VN*[-1,1,1]; I=I[:,::-1]
    return I,dict(P=V,N=VN,U=U,W=W,D=np.zeros((len(V),21)))
def paint(Z,c,rough,H,accent):
    x0,y0,w,h=[int(round(v*Z)) for v in BOX]; t=((np.arange(h)+.5)/h)[:,None]*np.ones((1,w)); v=((np.arange(w)+.5)/w)[None]*np.ones((h,1)); d=np.abs(t-.5); (s0,s1),(u0,u1)=H_['sole'],H_['up']; u=(v-u0)/(u1-u0); line=lambda f,a: np.exp(-(f/a)**2); X=lambda a: np.broadcast_to(hx(a),(h,w,3)).astype(np.float32).copy()
    mesh=(np.sin(t*np.pi*2*210)*np.sin(v*np.pi*2*62)); a=X('F2F2F0')*(1+.025*mesh)[...,None]; hh=.30*mesh; r=np.full((h,w),.78)
    panel=lambda f,col,q=1.: (over(a,hx(col),S(-.004,.004,f)*q),np.where(f>0,0,hh)-.6*line(f,.004))
    a,hh=panel(.30-u-1.1*np.clip(d-.08,0,1)**1.0,'E3E5E8')                                  # the toe
    a,hh=panel(np.minimum(d-.375+.10*(u-.5),.86-u),accent)                              # the heel
    a,hh=panel(np.minimum(.082+.02*u-d,u-.42),'E3E5E8')                                    # where the laces go through
    k=S(.004,-.004,np.maximum(d-(.040+.016*u),.44-u)); a=a*(1-k[...,None])+X('D4D7DC')*k[...,None]
    a=over(a,a*.55,.5*S(.05,0,np.abs(u))*(u<.05)); sole=v<(s1+u0)/2; e=(v-s0)/(s1-s0); sc=X('F7F7F5'); sc=over(sc,hx(accent),S(.03,.0,np.abs(e-.60)-.035)); sc=over(sc,hx('8D929C'),S(.16,.08,e)); a=np.where(sole[...,None],sc,a); hh=np.where(sole,0,hh); r=np.where(sole,.6,r)
    lip=v>.955; a=np.where(lip[...,None],X(accent),a); hh=np.where(lip,0,hh); 
    c[y0:y0+h,x0:x0+w]=a; rough[y0:y0+h,x0:x0+w]=r; H[y0:y0+h,x0:x0+w]=hh; m=4; c[y0-m:y0,x0:x0+w]=a[:1]; c[y0+h:y0+h+m,x0:x0+w]=a[-1:]; c[y0:y0+h,x0-m:x0]=a[:,:1]; c[y0:y0+h,x0+w:x0+w+m]=a[:,-1:]
