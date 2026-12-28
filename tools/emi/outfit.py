# outfit.py: the body below the neck, with a fitted sports top and high leggings
from rig import *
import head as hd
COL=dict(top=hx('D63E5E'),trim=hx('F6E6DA'),leg=hx('20263F'),side=hx('D63E5E'),nail=hx('E9A096'))
TRIMUV=np.array([.86,.50])   # an empty corner of the picture, filled with the colour of the binding
def poly(x,y,pts):
    "distance to an outline, more than 0 inside"
    d,_,_=dist(x,y,np.array(list(pts)+[pts[0]])); c=np.zeros(np.shape(x),bool); n=len(pts)
    for i in range(n):
        (ax,ay),(bx,by)=pts[i],pts[(i+1)%n]; k=(ay>y)!=(by>y); c^=k&(x<(bx-ax)*(y-ay)/((by-ay) if by!=ay else 1e-9)+ax)
    return np.where(c,d,-d)
def fields(P,J,arm,N):
    "how far inside each piece of cloth a point is, in metres"
    x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x); sh=J['upperarm01.L']; a=sh[1]-.082; tp=sh[1]+.12; ny=J['neck01'][1]; hemy=J['spine02'][1]-.022; zm=J['spine01'][2]+.018
    F=[(-.3,hemy),(.3,hemy),(.3,a),(.150,a),(.128,a+.035),(.116,a+.070),(.110,a+.092),(.110,a+.098),(.110,tp),(.054,tp),(.054,ny-.048),(.054,ny-.054),(.048,ny-.085),(.028,ny-.112),(-.028,ny-.118)]; K=[(-.3,hemy),(.3,hemy),(.3,a),(.140,a),(.098,a+.028),(.088,a+.060),(.098,a+.085),(.110,a+.103),(.110,a+.109),(.110,tp),(.054,tp),(.054,ny-.036),(.054,ny-.042),(.036,ny-.062),(-.036,ny-.068)]
    f1,f2=poly(ax,y,cut(F)),poly(ax,y,cut(K)); w=S(-.50,-.02,N[...,2]); top=f1*w+f2*(1-w); top=np.minimum(top,(.62-arm)*.12)
    wy=J['spine04'][1]+.004; leg=np.minimum(wy+.012*np.cos(np.clip(x/.13,-1,1)*np.pi)*-1-y,y-(J['foot.L'][1]+.045)); leg=np.minimum(leg,np.where(arm>.2,-.05,1)); return top,leg
def make(B,W,J,Z,log):
    # the hollow behind the collarbone is filled a little, since a strap lies straight across it
    ax=np.abs(B[:,0]); ny=J['neck01'][1]; q=S(.022,.045,ax)*S(.150,.115,ax)*S(ny-.13,ny-.09,B[:,1])*S(ny+.035,ny+.005,B[:,1]); X=B.copy(); N=normals(B,T)
    for _ in range(60): X+=(AV@X-X)*(.6*q)[:,None]
    B=B+N*np.maximum(((X-B)*N).sum(1),0)[:,None]
    N=normals(B,T); q=S(.10,.17,np.abs(B[:,0]))*S(.30,.24,np.abs(B[:,0]))*(B[:,1]>J['spine02'][1]); W=W.copy()
    for _ in range(8): W+=(AV@W-W)*(.6*q)[:,None]
    armw=W[:,[i for i,k in enumerate(KEEP) if k.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(1); ft,fl=fields(B,J,armw,N)
    # cloth: the body made simpler and smoother, then a little further out
    def sheet(off,it,k,where):
        X=B.copy(); m=np.clip(where,0,1)[:,None]
        for _ in range(it): X=X+(AV@X-X)*k*m
        d=((X-B)*N).sum(1)+off; return B+N*np.maximum(d,.0016)[:,None]   # only outwards, so that painted lines stay straight
    UV0=np.zeros((NB,2)); [UV0.__setitem__(a,VT[b]) for q in FB for a,b in q]; au=(lambda im:im[np.clip(((1-UV0[:,1])*2048).astype(int),0,2047),np.clip((UV0[:,0]*2048).astype(int),0,2047)]/255.)(cv2.GaussianBlur(cv2.imread(mh.D+'textures/mpfb_aureolae.jpg',0),(0,0),9))
    XT=sheet(np.full(NB,.0026),14,.5,S(.006,.035,ft)*.5); far=np.full(NB,1.)
    # the front of the top is one round, even shape on each side
    for g in (1,-1):
        k=(au*(B[:,0]*g>0))**2; c0=(B*k[:,None]).sum(0)/k.sum(); r=np.linalg.norm(XT-c0,axis=1); n=(N*k[:,None]).sum(0)*[.55,.4,1]; n/=np.linalg.norm(n); e1=np.cross([0,1,0],n); e1/=np.linalg.norm(e1); e2=np.cross(n,e1); d=XT-c0; u,v,q=d@e1*20,d@e2*20,d@n; ring=(r>.034)&(r<.072)&(N@n>.1); G=lambda u,v: np.stack([np.ones_like(u),u,v,u*u+v*v,u*v],1); co=np.linalg.lstsq(G(u[ring],v[ring]),q[ring],rcond=None)[0]; w=S(.062,.022,r)*(N@n>-.2); XT=XT+n*((G(u,v)@co-q)*w)[:,None]; XT=XT-n*(.0115*np.exp(-(r/.030)**2))[:,None]; far=np.minimum(far,r)
    for _ in range(14): XT=XT+(AV@XT-XT)*S(.085,.04,far)[:,None]*.5
    d=((XT-B)*N).sum(1); XT+=N*np.maximum(.0012*(ft>0)-d,0)[:,None]*(far>.085)[:,None]
    cr=np.exp(-((np.linalg.norm((B-(J['pelvis']+np.array([0,-.075,.05])))/np.array([.075,.09,.13]),axis=1))**2)); XL=sheet(np.full(NB,.0021),40,.5,S(-.01,.02,fl)*np.clip(cr*1.6+.06,0,1)); XL=fair(XL,np.linalg.norm((B-(J['pelvis']+np.array([0,-.085,.05])))/[.8,1,1.6],axis=1)<.052)
    ao=light(B,N,(B,T),.07,40); log('light')
    # trunk, arms and legs are made smoother; hands and feet have points enough
    def group(isl,fine):
        ff=[i for n in isl for i in ISL[n]]; q=np.array([Q[i] for i in ff]); uv=np.array([[VT[t] for _,t in FB[i]] for i in ff]); hv,q=np.unique(q,return_inverse=True); q=q.reshape(-1,4); C_=dict(P=B[hv],T=XT[hv],L=XL[hv],W=W[hv],a=armw[hv][:,None],o=ao[hv][:,None]); n0=N[hv]
        if fine: q2,C_,U_=subdivide(q,C_,dict(u=uv),lin=('W','a','o')); uv=U_['u']; C_['N']=seam(q,normals(C_['P'],tri(q2)),n0); q=q2
        else: C_['N']=n0
        C_['NT'],C_['NL']=normals(C_['T'],tri(q)),normals(C_['L'],tri(q)); v,u,t=weld(q,uv); return {k:x[v] for k,x in C_.items()}|{'U':np.c_[u[:,0],1-u[:,1]],'uo':u},t
    G1,t1=group((0,),True); G2,t2=group((2,3,4,5),False); n=len(G1['P']); A_={k:np.concatenate([G1[k],G2[k]]) for k in G1}; t=np.concatenate([t1,t2+n]); ft,fl=fields(A_['P'],J,A_['a'][:,0],A_['N']); parts=[]
    parts.append(hem(*clip(t,dict(P=A_['L'],N=A_['NL'],U=A_['U'],W=A_['W']),fl),.0017))
    # the binding along the edges of the top is a strip of its own, so that its lines are sharp
    TW=.0068; c0=dict(P=A_['T'],N=A_['NT'],U=A_['U'],W=A_['W']); parts.append(clip(t,c0,ft-TW)); tb,cb=clip(t,c0|{'f':ft[:,None]},ft); tb,cb=clip(tb,cb,TW-cb['f'][:,0]); cb['P']=cb['P']+cb['N']*.0008; cb['U']=np.tile(TRIMUV,(len(cb['P']),1)); cb.pop('f'); parts.append(hem(tb,cb,.0028))
    fm=np.maximum(ft,fl); ts,cs=tidy(t[~(fm[t].min(1)>.0055)],dict(P=A_['P'],N=A_['N'],U=A_['U'],W=A_['W'])); parts.append((ts,cs)); n=0; P={k:[] for k in 'PNUW'}; I=[]
    for a,c in parts: I.append(a+n); n+=len(c['P']); [P[k].append(c[k]) for k in P]
    part={k:np.concatenate(v) for k,v in P.items()}; part['I']=np.concatenate(I); log('body',len(part['P']))
    im,hit=raster(Z,A_['U'],t,[A_['P'],A_['N'],A_['o'],A_['a'],A_['uo']]); im=spread(im,hit); im[...,6]=np.clip(im[...,6],0,1); log('body drawn'); return (part,*paint(Z,im,J))
def paint(Z,im,J):
    P=im[...,:3]; N=im[...,3:6]; ao=im[...,6]; arm=im[...,7]; ou=im[...,8:10]; x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x); mask=lambda n:cv2.remap(cv2.GaussianBlur(cv2.imread(mh.D+f'textures/mpfb_{n}.jpg',0),(0,0),1.2).astype(np.float32)/255,(ou[...,0]*2048).astype(np.float32),((1-ou[...,1])*2048).astype(np.float32),cv2.INTER_LINEAR)
    c=np.broadcast_to(hd.EM['skin'],P.shape).astype(np.float32).copy(); n1=noise(Z,30,1); n2=noise(Z,6,2); c*=(1+.012*n1+.008*n2)[...,None]; c=over(c,hd.EM['warm'],.34*(1-ao)**1.1)
    near=lambda p,r: np.exp(-(((P-p)**2).sum(-1))/r**2)
    for s in 'LR':
        for j,r,a in (('lowerarm01',.045,.16),('lowerleg01',.06,.10),('upperarm01',.05,.07)): c=over(c,hd.EM['blush'],a*near(J[j+'.'+s],r))
        for i in range(1,6): c=over(c,hd.EM['blush'],.22*near(J[f'finger{i}-1.{s}'],.012)); c=over(c,hd.EM['blush'],.20*near(J[f'finger{i}-3.{s}'],.016))
        c=over(c,hd.EM['blush'],.22*near(J['toes.'+s],.05))
    # toned middle: soft lines, and the same lines as gentle relief
    H=np.zeros(x.shape,np.float32); fr=S(.02,.06,z-J['spine03'][2]); y0=J['spine04'][1]+.01; y1=J['spine02'][1]+.02; band=S(y0-.05,y0,y)*S(y1+.05,y1,y)*fr; wab=.052+.12*(y-y0); mid=np.exp(-(ax/.0045)**2); sid=np.exp(-((ax-wab)/.014)**2); H-=band*(1.6*mid+1.9*sid)
    for yy_ in (y0+.045,y0+.098): H-=band*.9*np.exp(-((y-yy_-.15*ax**2*10)/.006)**2)*S(wab,wab-.012,ax)
    c=over(c,hd.EM['warm'],.34*band*(mid*.7+sid*.55)); ft,fl=fields(P,J,arm,N); nv=((x/.0042)**2+((y-J['spine04'][1]-.018)/.0075)**2); c=over(c,hx('9A5B45'),.75*np.exp(-nv)*fr); H-=2.2*np.exp(-nv*.6)*fr; nl=S(.4,.6,np.maximum(mask('fingernails'),mask('toenails'))); c=over(c,COL['nail'],nl*.8); rough=np.full(x.shape,.50,np.float32); rough=np.where(nl>.5,.22,rough)
    # cloth
    rg=noise(Z,.8,11); wv=1+.022*rg+.010*noise(Z,18,12); sh=(.80+.20*ao)
    def line(f,at,w): return np.exp(-((f-at)/w)**2)
    k=S(-.0024,-.0012,ft); a=COL['top']*(wv*sh)[...,None]; a=over(a,COL['trim'],S(.0050,.0040,ft)); lowr=S(.03,.0,y-J['spine01'][1]-.03); a=over(a,a*.7,.4*line(ft,.0125,.0006)*lowr); panel=ax-(.052+.5*np.clip(y-J['spine02'][1],0,1)**1.2*.35); a=over(a,a*.62,.55*line(panel,0,.0011)*S(.012,.016,ft)*lowr); H=np.where(k>.5,-.5*line(panel,0,.0012)*S(.012,.016,ft),H); c=c*(1-k[...,None])+a*k[...,None]; rough=rough*(1-k)+.86*k
    k=S(-.0024,-.0012,fl); a=COL['leg']*(wv*sh)[...,None]; wy=J['spine04'][1]+.004; wb=line(fl,.052,.0010)*S(J['upperleg01.L'][1]-.06,J['upperleg01.L'][1],y)
    leg=np.where(x>0,1,0); 
    hipz=np.interp(y,[J['foot.L'][1],J['lowerleg01.L'][1],J['upperleg01.L'][1],wy],[J['foot.L'][2]-.005,J['lowerleg01.L'][2]-.012,J['upperleg01.L'][2]-.012,J['spine04'][2]+.03]); outw=np.where(x>0,N[...,0],-N[...,0]); st=z-hipz; so=S(.35,.6,outw); bandw=.0125; stripe=so*S(bandw+.0008,bandw-.0008,np.abs(st))*S(.050,.053,fl)*S(.002,.004,fl); a=over(a,COL['side'],stripe*.95); a=over(a,COL['trim'],so*line(np.abs(st),bandw+.0016,.0011)*S(.052,.055,fl)*.9); a=over(a,a*.5,.8*wb); a=over(a,a*1.5,.35*line(fl,.0545,.0009)*S(J['upperleg01.L'][1]-.06,J['upperleg01.L'][1],y)); a=over(a,a*.6,.6*line(fl,.013,.0008))
    H=np.where(k>.5,-.7*wb-.5*line(fl,.013,.001),H); c=c*(1-k[...,None])+a*k[...,None]; rough=rough*(1-k)+.72*k
    H=H+.03*rg*np.maximum(S(0,.001,ft),S(0,.001,fl)); H=H.astype(np.float32); s=2048/Z*1.0; gx=cv2.Sobel(H,cv2.CV_32F,1,0,scale=1/8)/s; gy=cv2.Sobel(H,cv2.CV_32F,0,1,scale=1/8)/s; k=.8; n=np.stack([-gx*k,gy*k,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); q=int(.03*Z); u_,v_=(TRIMUV*Z).astype(int); c[v_-q:v_+q,u_-q:u_+q]=COL['trim']; rough[v_-q:v_+q,u_-q:u_+q]=.8; n[v_-q:v_+q,u_-q:u_+q]=[0,0,1]; return np.clip(c,0,1),rough.astype(np.float32),(n*.5+.5).astype(np.float32)
