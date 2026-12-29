# sport.py: the training kit, the same for every trainer: a close, supportive top, high opaque full length tights, white crew socks and plain training shoes. Our own design, no brand.
import os
from rig import *
import head as hd, muscle, shoe; from who import ME
COL=dict(top=hx(ME['kit'].get('top','E3EDF9')),trim=hx('F6FAFF'),leg=hx(ME['kit']['leg']),sock=hx('EAF0F8'),nail=hx('DDA08E'))
TRIMUV=np.array([.90,.76])   # an empty corner of the picture, filled with the colour of the binding
SKIN=None
BARE=bool(os.environ.get('BARE'))   # to look at the build without the top
def poly(x,y,pts):
    "distance to an outline, more than 0 inside"
    d,_,_=dist(x,y,np.array(list(pts)+[pts[0]])); c=np.zeros(np.shape(x),bool); n=len(pts)
    for i in range(n):
        (ax,ay),(bx,by)=pts[i],pts[(i+1)%n]; k=(ay>y)!=(by>y); c^=k&(x<(bx-ax)*(y-ay)/((by-ay) if by!=ay else 1e-9)+ax)
    return np.where(c,d,-d)
def waist(J): return J['spine04'][1]+ME['kit']['waist']
def cuff(J): return J['lowerleg01.L'][1]+(J['foot.L'][1]-J['lowerleg01.L'][1])*.70   # where the tights end and the socks show
def hemline(J): return waist(J)+ME['kit']['gap'] if 'gap' in ME['kit'] else J['spine02'][1]-.050   # where the short top ends
def fields(P,J,arm,N,K_):
    "how far inside the top, the tights and the socks a point is, in metres"
    x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x); sh=J['upperarm01.L']; X=sh[0]; tp=sh[1]+.16; ny=J['neck01'][1]; wy=waist(J)
    if 'wrap' in K_:
        # a scoop neck, slim straps, and a wide band that ends well above the tights
        h=hemline(J); top_=sh[1]+.045; a=sh[1]-.070; i,o=.0665,.0855; low=top_-.118
        F=[(-.3,h),(.3,h),(.3,a),(X+.004,a),(X-.022,a+.020),(X-.042,a+.046),(o+.003,a+.074),(o,a+.096),(o,tp),(i,tp),(i,top_-.030),(i-.002,top_-.052),(.057,top_-.084),(.034,low+.004),(-.034,low)]; B_=[(-.3,h),(.3,h),(.3,a),(X,a),(X-.034,a+.022),(X-.052,a+.050),(o+.002,a+.078),(o,a+.098),(o,tp),(i,tp),(i,top_-.030),(i-.002,top_-.050),(.052,top_-.080),(-.052,top_-.088)]
    elif K_['crop']:
        h=J['spine02'][1]-.050; a=sh[1]-.080; i,o=.070,.098
        F=[(-.3,h),(.3,h),(.3,a),(.150,a),(.132,a+.026),(.116,a+.054),(.103,a+.086),(o,a+.110),(o,tp),(i,tp),(i,ny-.034),(i-.001,ny-.046),(.063,ny-.078),(.040,ny-.106),(-.040,ny-.113)]; B_=[(-.3,h),(.3,h),(.3,a),(.142,a),(.116,a+.026),(.102,a+.056),(.098,a+.088),(o,a+.110),(o,tp),(i,tp),(i,ny-.030),(i-.001,ny-.040),(.052,ny-.072),(-.052,ny-.082)]
    else:
        h=wy-.20; a=sh[1]-.090; i,o=.062,X-.082
        F=[(-.4,h),(.4,h),(.4,a),(X+.004,a),(X-.030,a+.032),(X-.058,a+.064),(o-.003,a+.095),(o,a+.112),(o,tp),(i,tp),(i,ny-.030),(i-.003,ny-.040),(.048,ny-.066),(.026,ny-.084),(-.026,ny-.088)]; B_=[(-.4,h),(.4,h),(.4,a),(X+.002,a),(X-.040,a+.030),(X-.068,a+.065),(o-.010,a+.098),(o,a+.118),(o,tp),(i,tp),(i,ny-.020),(i-.004,ny-.028),(.040,ny-.040),(-.040,ny-.044)]
    f1,f2=poly(ax,y,cut(F)),poly(ax,y,cut(B_)); w=S(-.50,-.02,N[...,2]); top=f1*w+f2*(1-w); u_=J['lowerarm01.L']-sh; u_=u_/np.linalg.norm(u_); along=(ax-sh[0])*u_[0]+(y-sh[1])*u_[1]+(z-sh[2])*u_[2]; top=-.005*np.logaddexp(-top/.005,-((.40-arm)*.10+S(a+.005,a+.050,y))/.005) if 'wrap' in K_ else np.minimum(top,np.where(arm>.3,.050-along,1))-9*BARE; off=np.where(arm>.2,-.05,1)
    leg=np.minimum(np.minimum((K_['line'](x,z) if 'line' in K_ else wy-.004*np.cos(np.clip(x/.13,-1,1)*np.pi))-y,y-cuff(J)),off); fy=J['foot.L'][1]; sock=np.minimum(np.minimum(cuff(J)+.020-y,np.maximum(y-fy-.004,np.minimum(y-fy+.030,J['foot.L'][2]+.030-z))),off); return top,leg,sock
def wrap(B,W,J,hem,k=.92,sy=.017,sa=13.,vert=.62):
    "cloth pulled tight round the chest: across, it goes straight over every hollow; up and down it is smooth. Returns the place of the cloth"
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from scipy.spatial import ConvexHull; from scipy.ndimage import map_coordinates as mc
    arm=W[:,[i for i,q in enumerate(KEEP) if q.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(1); t=T[arm[T].max(1)<.55]; bv=BVHTree.FromPolygons([Vector(v) for v in B],t.tolist()); y0,y1=J['spine03'][1]-.03,J['neck01'][1]; ys=np.arange(y0,y1,.004); th=np.radians(np.arange(-180,180,2.)); sec=lambda y: np.interp(y,[J['spine04'][1],J['spine02'][1],J['spine01'][1],J['neck01'][1]],[J[q][2] for q in('spine04','spine02','spine01','neck01')])+.02
    R=np.full((len(ys),len(th)),np.nan)
    for i,y in enumerate(ys):
        c=Vector((0,y,sec(y)))
        for j,a in enumerate(th): h=bv.ray_cast(c,Vector((np.sin(a),0,np.cos(a))),.4); R[i,j]=h[3] if h[0] is not None else np.nan
    for i in range(len(ys)): bad=np.isnan(R[i]); R[i,bad]=np.interp(np.where(bad)[0],np.where(~bad)[0],R[i,~bad],period=len(th)) if (~bad).any() else .1
    H=R.copy()
    for i in range(len(ys)):
        p=np.c_[R[i]*np.sin(th),R[i]*np.cos(th)]; h=ConvexHull(p); q=p[h.vertices]; e=np.roll(q,-1,0)-q
        for j,a in enumerate(th):
            d=np.array([np.sin(a),np.cos(a)]); den=d[0]*e[:,1]-d[1]*e[:,0]; s=(q[:,0]*e[:,1]-q[:,1]*e[:,0])/np.where(abs(den)<1e-9,1e-9,den); u=((q+0)[:,0]*d[1]-q[:,1]*d[0])/np.where(abs(den)<1e-9,1e-9,den); ok=(s>0)&(u>=-1e-6)&(u<=1+1e-6); H[i,j]=s[ok].max() if ok.any() else R[i,j]
    # up and down: below the fullest part the cloth goes on in a straight line towards the band
    V_=R+k*(H-R); E_=V_.copy(); lo=int((hem-y0)/.004); hi_=int((J['neck01'][1]-.10-y0)/.004)
    for j in np.where(np.abs(th)<np.radians(100))[0]:
        r=V_[lo:hi_,j]; n=len(r); h=[0]
        for i in range(1,n):
            while len(h)>1 and (r[h[-1]]-r[h[-2]])*(i-h[-1])<=(r[i]-r[h[-1]])*(h[-1]-h[-2]): h.pop()
            h.append(i)
        E_[lo:hi_,j]=np.interp(np.arange(n),h,r[h])
    ap=np.argmax(V_[lo:hi_,:].max(1))+lo; under=S(ap+2,ap-4,np.arange(len(ys)))[:,None]; V_=V_+(E_-V_)*(vert*under+.35*(1-under)); C=V_
    C=cv2.GaussianBlur(np.tile(C,(1,3)).astype(np.float32),(0,0),sigmaX=sa/2,sigmaY=sy/.004,borderType=cv2.BORDER_REPLICATE)[:,len(th):2*len(th)]
    c=np.c_[np.zeros(len(B)),B[:,1],sec(B[:,1])]; d=B-c; rr=np.hypot(d[:,0],d[:,2]); a=np.degrees(np.arctan2(d[:,0],d[:,2])); fi=(B[:,1]-y0)/.004; fj=(a+180)/2
    Cw=np.c_[C,C[:,:1]]; tgt=mc(Cw,[np.clip(fi,0,len(ys)-1),fj%len(th)],order=1,mode='nearest'); return tgt-rr,d/np.maximum(rr,1e-6)[:,None]
def make(B,W,J,Z,log,AD):
    K_=ME['kit']; crop=K_['crop']; N=normals(B,T)
    guest='guest' in K_   # a finished figure from elsewhere: only the tights, socks, shoes and hands are made here
    if crop and 'wrap' not in K_ and not guest:
        # the hollow behind the collarbone is filled a little, since a strap lies straight across it
        ax=np.abs(B[:,0]); ny=J['neck01'][1]; q=S(.022,.045,ax)*S(.150,.115,ax)*S(ny-.13,ny-.09,B[:,1])*S(ny+.035,ny+.005,B[:,1]); X=B.copy()
        for _ in range(60): X+=(AV@X-X)*(.6*q)[:,None]
        B=B+N*np.maximum(((X-B)*N).sum(1),0)[:,None]; N=normals(B,T)
    pick=lambda *n: W[:,[i for i,k in enumerate(KEEP) if k.startswith(n)]].sum(1); armw=pick('upperarm','lowerarm','wrist','finger'); legw=pick('upperleg','lowerleg','foot','toes'); ft,fl,fk=fields(B,J,armw,N,K_)
    # cloth: the body made simpler and smoother, then a little further out
    def sheet(off,it,k,where,least=.0016):
        X=B.copy(); m=np.clip(where,0,1)[:,None]
        for _ in range(it): X=X+(AV@X-X)*k*m
        d=((X-B)*N).sum(1)+off; return B+N*np.maximum(d,least)[:,None]   # only outwards, so that painted lines stay straight
    tuck=0 if crop else S(waist(J)+.030,waist(J)+.004,B[:,1]); nav=0 if crop else np.exp(-(((B-(J['spine04']+np.array([0,.02,.12])))/[.05,.05,.12])**2).sum(1)); XT=sheet(.0028-.0030*tuck,14 if crop else 16,.5,np.maximum(S(.006,.035,ft)*.5*(1-tuck),nav),-.0002)
    if guest: XT=B
    elif 'wrap' in K_:
        g,d_=wrap(B,W,J,hemline(J)); near_=S(.050,.004,ft)*S(.20,-.35,N[:,2]); g=g*(1-near_)+np.minimum(g,.0030)*near_; deep=S(.006,.030,ft)*S(hemline(J),hemline(J)+.05,B[:,1])
        lie=1-S(.12,.45,N[:,1])*S(J['upperarm01.L'][1]-.055,J['upperarm01.L'][1]-.015,B[:,1]); XT=B+d_*(np.maximum(g,(.0026+.0014*S(.030,.004,ft))*(1-deep)-.030*deep)*S(-.012,.004,ft)*lie)[:,None]
        # the straps lie flat on the shoulder: there the cloth follows the skin, made smoother, and always stays above it
        XT=XT+N*(.0030*(1-lie))[:,None]; q=(1-lie)*S(-.02,.0,ft)
        X0=XT.copy()
        for _ in range(10): XT=XT+(AV@XT-XT)*(.5*q)[:,None]
        XT=X0+N*((XT-X0)*N).sum(1)[:,None]
        d=((XT-B)*N).sum(1); XT=XT+N*np.maximum(.0026-d,0)[:,None]*(S(-.02,-.005,ft)*(1-lie))[:,None]
    elif crop:
        # the front of the top is one round, even shape on each side
        UV0=np.zeros((NB,2)); [UV0.__setitem__(a,VT[b]) for q in FB for a,b in q]; au=(lambda im:im[np.clip(((1-UV0[:,1])*2048).astype(int),0,2047),np.clip((UV0[:,0]*2048).astype(int),0,2047)]/255.)(cv2.GaussianBlur(cv2.imread(mh.D+'textures/mpfb_aureolae.jpg',0),(0,0),9)); far=np.full(NB,1.)
        for g in (1,-1):
            k=(au*(B[:,0]*g>0))**2; c0=(B*k[:,None]).sum(0)/k.sum(); r=np.linalg.norm(XT-c0,axis=1); n=(N*k[:,None]).sum(0)*[.55,.4,1]; n/=np.linalg.norm(n); e1=np.cross([0,1,0],n); e1/=np.linalg.norm(e1); e2=np.cross(n,e1); d=XT-c0; u,v,q=d@e1*20,d@e2*20,d@n; ring=(r>.034)&(r<.072)&(N@n>.1); G=lambda u,v: np.stack([np.ones_like(u),u,v,u*u+v*v,u*v],1); co=np.linalg.lstsq(G(u[ring],v[ring]),q[ring],rcond=None)[0]; w=S(.062,.022,r)*(N@n>-.2); XT=XT+n*((G(u,v)@co-q)*w)[:,None]; XT=XT-n*(.0115*np.exp(-(r/.030)**2))[:,None]; far=np.minimum(far,r)
        for _ in range(14): XT=XT+(AV@XT-XT)*S(.085,.04,far)[:,None]*.5
        d=((XT-B)*N).sum(1); XT+=N*np.maximum(.0012*(ft>0)-d,0)[:,None]*(far>.085)[:,None]
    cr=np.exp(-((np.linalg.norm((B-(J['pelvis']+np.array([0,-.075,.05])))/np.array([.075,.09,.13]),axis=1))**2)); XL=sheet(np.full(NB,.0023)+(.0016*S(-.06,-.0,B[:,1]-K_['line'](B[:,0],B[:,2])) if guest else 0),40,.5,S(-.01,.02,fl)*np.clip(cr*1.6+.06,0,1)); XL=fair(XL,np.linalg.norm((B-(J['pelvis']+np.array([0,-.085,.05])))/K_['seat'],axis=1)<K_['reach']); XK=B+N*.0017
    ao=light(B,N,(B,T),.08,40); log('light')
    # trunk, arms and legs are made smoother; hands have points enough. The muscles go on here
    def group(isl,fine):
        ff=[i for n in isl for i in ISL[n]]; q=np.array([Q[i] for i in ff]); uv=np.array([[VT[t] for _,t in FB[i]] for i in ff]); hv,q=np.unique(q,return_inverse=True); q=q.reshape(-1,4); C_=dict(P=B[hv],T=XT[hv],L=XL[hv],K=XK[hv],W=W[hv],a=armw[hv][:,None],l=legw[hv][:,None],o=ao[hv][:,None],D=AD[hv].reshape(len(hv),-1)); n0=N[hv]
        if fine:
            q2,C_,U_=subdivide(q,C_,dict(u=uv),lin=('W','a','l','o','D')); uv=U_['u']; n1=seam(q,normals(C_['P'],tri(q2)),n0)
            if K_['muscle']:
                a_,l_=C_['a'][:,0],C_['l'][:,0]; edge=np.ones(len(n1)); u,b=rim(q,len(n0)); edge[np.unique(u[b])]=0; edge[len(n0)+np.where(b)[0]]=0; r=muscle.relief(C_['P'],n1,J,parts_(a_,l_),K_['muscle'])*edge
                for k,lo in (('P',1.),('T',.90),('L',.85),('K',1.)): C_[k]=C_[k]+n1*np.where(r>0,r,r*lo)[:,None]
            C_['N']=seam(q,normals(C_['P'],tri(q2)),n0); q=q2
        else: C_['N']=n0
        for k in 'TLK': C_['N'+k]=normals(C_[k],tri(q))
        v,u,t=weld(q,uv); return {k:x[v] for k,x in C_.items()}|{'U':np.c_[u[:,0],1-u[:,1]],'uo':u},t
    G1,t1=group((0,),True); G2,t2=group((2,3,4,5),False); n=len(G1['P']); A_={k:np.concatenate([G1[k],G2[k]]) for k in G1}; t=np.concatenate([t1,t2+n]); ft,fl,fk=fields(A_['P'],J,A_['a'][:,0],A_['N'],K_)
    parts=[]; col=lambda k: dict(P=A_[k],N=A_['N'+k],U=A_['U'],W=A_['W'],D=A_['D'])
    hands="hands" in K_   # only the hands and forearms are made here
    if not hands: parts.append(hem(*clip(t,col('L'),fl),.0020)); parts.append(clip(t,col('K'),fk))
    if not BARE and not guest:
        # the binding along the edges of the top is a strip of its own, so that its lines are sharp
        TW=.0068+(.010*S(J['upperarm01.L'][1]-.005,J['upperarm01.L'][1]+.012,A_['P'][:,1]) if 'wrap' in K_ else 0.); parts.append(clip(t,col('T'),np.minimum(ft-TW,1 if crop else A_['P'][:,1]-waist(J)+.022))); tb,cb=clip(t,col('T')|{'f':(ft-TW)[:,None]},np.minimum(ft,1 if crop else A_['P'][:,1]-waist(J)-.05)); tb,cb=clip(tb,cb,-cb['f'][:,0]); cb['P']=cb['P']+cb['N']*.0008; cb['U']=np.tile(TRIMUV,(len(cb['P']),1)); cb.pop('f'); parts.append(hem(tb,cb,.0028))
    low=A_['P'][:,1]-(cuff(J)+.010); fm=np.maximum(np.maximum(np.minimum(ft,1 if crop else A_['P'][:,1]-waist(J)+.022),fl),np.where(A_['a'][:,0]>.2,-1,-low)); skin_=dict(P=A_['P'],N=A_['N'],U=A_['U'],W=A_['W'],D=A_['D']); parts.append(clip(t,skin_,K_['guest'](A_['P'])) if guest else clip(t,skin_,.0032-fm) if 'wrap' in K_ else tidy(t[~(fm[t].min(1)>.0055)],skin_))   # skin that goes on far under the cloth would come through it when a limb moves
    for s,g in (('L',1),('R',-1)) if not hands else (): parts.append(shoe.make(B,legw,J,s,g,KEEP,TRIMUV))
    n=0; P={k:[] for k in 'PNUWD'}; I=[]
    for a,c in parts: I.append(a+n); n+=len(c['P']); [P[k].append(c[k]) for k in P]
    part={k:np.concatenate(v) for k,v in P.items()}; part['I']=np.concatenate(I); log('body',len(part['P']))
    im,hit=raster(Z,A_['U'],t,[A_['P'],A_['N'],A_['o'],A_['a'],A_['uo']]); im=spread(im,hit); im[...,6]=np.clip(im[...,6],0,1); log('body drawn'); return (part,*paint(Z,im,J,K_))
def parts_(a,l): return dict(arm=S(.25,.8,a),leg=S(.3,.8,l),trunk=S(.6,.15,a)*S(.8,.4,l)*ME['kit']['trunk'])
def paint(Z,im,J,K_):
    global SKIN; SKIN=np.ones(im.shape[:2],np.float32)
    P=im[...,:3]; N=im[...,3:6]; ao=im[...,6]; arm=im[...,7]; ou=im[...,8:10]; x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x); E_=getattr(hd,ME['skin']); mask=lambda n:cv2.remap(cv2.GaussianBlur(cv2.imread(mh.D+f'textures/mpfb_{n}.jpg',0),(0,0),1.2).astype(np.float32)/255,(ou[...,0]*2048).astype(np.float32),((1-ou[...,1])*2048).astype(np.float32),cv2.INTER_LINEAR)
    H=np.zeros(x.shape,np.float32); c=np.broadcast_to(E_['skin'],P.shape).astype(np.float32).copy(); n1=noise(Z,30,1); n2=noise(Z,6,2); c*=(1+.013*n1+.009*n2)[...,None]; c=over(c,E_['warm'],.36*(1-ao)**1.1); dip=np.zeros_like(H); tip=dip
    if K_['muscle']:
        # muscles read more clearly when the hollows are a little warmer and the tops a little lighter
        hy=J['upperleg01.L'][1]; r=(muscle.relief(P,N,J,parts_(arm,S(hy+.02,hy-.06,y)),K_['muscle'])*1000).astype(np.float32); r=cv2.GaussianBlur(r,(0,0),Z/2048*3); wide=cv2.GaussianBlur(r,(0,0),Z/2048*26); dip=np.clip((wide-r)/3.2,0,1); tip=np.clip((r-wide)/3.2,0,1); c=over(c,E_['deep'],.72*dip); c=over(c,E_['high'],.42*tip)
    near=lambda p,rr: np.exp(-(((P-p)**2).sum(-1))/rr**2)
    if 'wrap' in K_:
        cb=muscle.collar(P,N,J); step=np.linalg.norm(np.diff(P,axis=1),axis=-1)*1000*Z/2048; H+=1.15*cb/np.median(step[(np.abs(cb[:,1:])>.3)]); c=over(c,E_['deep'],.20*np.clip(-cb/2.4,0,1)); c=over(c,E_['high'],.16*np.clip(cb/2.4,0,1))
    for s in 'LR':
        for j,rr,a in (('lowerarm01',.045,.16),('upperarm01',.05,.07)): c=over(c,E_['blush'],a*near(J[j+'.'+s],rr))
        for i in range(1,6): c=over(c,E_['blush'],.21*near(J[f'finger{i}-1.{s}'],.012)); c=over(c,E_['blush'],.18*near(J[f'finger{i}-3.{s}'],.016))
    if K_['crop']:
        # toned middle: soft lines, and the same lines as gentle relief
        fr=S(.02,.06,z-J['spine03'][2]); y0=J['spine04'][1]+.01; y1=J['spine02'][1]+.02; band=S(y0-.05,y0,y)*S(y1+.05,y1,y)*fr; wab=.052+.12*(y-y0); mid=np.exp(-(ax/.0045)**2); sid=np.exp(-((ax-wab)/.014)**2); H-=band*(1.6*mid+1.9*sid)
        for yy_ in (y0+.045,y0+.098): H-=band*.9*np.exp(-((y-yy_-.15*ax**2*10)/.006)**2)*S(wab,wab-.012,ax)
        c=over(c,E_['warm'],.34*band*(mid*.7+sid*.55)); nv=((x/.0042)**2+((y-J['spine04'][1]-.018)/.0075)**2); c=over(c,hx('9A5B45'),.75*np.exp(-nv)*fr); H-=2.2*np.exp(-nv*.6)*fr
    ft,fl,fk=fields(P,J,arm,N,K_); nl=S(.4,.6,np.maximum(mask('fingernails'),mask('toenails'))); c=over(c,COL['nail'],nl*.8); rough=np.full(x.shape,.48,np.float32); rough=np.where(nl>.5,.24,rough)
    if 'bake' in K_: c=K_['bake'](P,c,Z)
    rg=noise(Z,.8,11); wk=K_.get('weave',1.); wv=1+wk*(.022*rg+.006*noise(Z,18,12)); sh=(.80+.20*ao) if wk==1 else .88+.12*ao; line=lambda f,at,w: np.exp(-((f-at)/w)**2); on=lambda c,a,k: c*(1-k[...,None])+a*k[...,None]
    # socks: knitted ribs
    k=S(-.0024,-.0012,np.maximum(fk,np.minimum(cuff(J)+.02-y,np.where(arm>.2,-1,1))))*(0 if 'bare' in K_ else 1); j=np.where(x>0,1,-1); an=np.arctan2((x*j-J['foot.L'][0]),z-J['foot.L'][2]); rib=np.sin(an*44); SKIN*=1-k; c=on(c,COL['sock']*((1+.030*rib)*sh)[...,None],k); rough=on(rough[...,None],.88,k)[...,0]; H=np.where(k>.5,.45*rib,H)
    # the top, with a panel seam at each side
    k=S(.0010,.0022,ft); a=COL['top']*(wv*sh)[...,None]; sh_=J['upperarm01.L'][1]; a=over(a,a*[.70,.70,.73],dip*(.20+.42*S(sh_-.16,sh_-.11,y)));   # the cloth is opaque: only the big shapes show
    lowr=S(.03,.0,y-J['spine01'][1]-.03); a=a if 'wrap' in K_ else over(a,a*.7,.4*line(ft,.0125,.0006)); X=J['upperarm01.L'][0]; pn=ax-(np.where(y>hemline(J)+.052,0,9) if 'wrap' in K_ else (.052+.175*np.clip(y-J['spine02'][1],0,1)**1.2) if K_['crop'] else (X*.68-.10*np.clip(J['spine02'][1]-y,-.1,.2))); a=over(a,a*.62,.55*line(pn,0,.0011)*S(.012,.016,ft)*lowr); H=np.where(k>.5,-.5*line(pn,0,.0012)*S(.012,.016,ft)*lowr,H)
    if K_['crop']: ub_=.052 if 'wrap' in K_ else .040; ub=line(y-hemline(J),ub_,.0009); a=over(a,a*.66,.7*ub); a=over(a,a*(.97+.03*np.sin(y*np.pi*2/.0032))[...,None],S(ub_,ub_-.001,y-hemline(J))); H=np.where(k>.5,H-.7*ub,H)
    SKIN*=1-k; c=on(c,a,k); rough=rough*(1-k)+(.84 if wk==1 else .66)*k
    # the tights: a wide waistband and a side stripe
    k=S(-.0024,-.0012,fl); a=COL['leg']*(wv*sh)[...,None]; a=over(a,a*1.22,.5*np.clip(-dip+.35,0,1)*bool(K_['muscle'])); a=over(a,a*.62,.55*dip*(1 if wk==1 else .6)); wy=waist(J); up=S(J['upperleg01.L'][1]-.06,J['upperleg01.L'][1],y); bd=.066+.010*np.cos(np.clip(x/.13,-1,1)*np.pi); wb=line(fl,bd,.0010)*up
    hipz=np.interp(y,[J['foot.L'][1],J['lowerleg01.L'][1],J['upperleg01.L'][1],wy],[J['foot.L'][2]-.005,J['lowerleg01.L'][2]-.012,J['upperleg01.L'][2]-.012,J['spine04'][2]+.03]); outw=np.where(x>0,N[...,0],-N[...,0]); st=np.abs(z-hipz); so=S(.35,.6,outw); sm=so*line(st,.0,.0008)*np.where(up>0,S(bd,bd+.002,fl),1); a=over(a,a*.62,.75*sm); a=over(a,a*.5,.8*wb); a=over(a,a*1.25,.35*line(fl,bd+.0025,.0009)*up); a=over(a,a*.6,.6*line(fl,.013,.0008)); SKIN*=1-k; c=on(c,a,k); rough=rough*(1-k)+(.72 if wk==1 else .60)*k; H=np.where(k>.5,-.7*wb-.5*line(fl,.013,.001)-.5*sm,H)
    H=(H+.03*wk*rg*np.maximum(S(0,.001,ft),S(0,.001,fl))).astype(np.float32); q=int(.03*Z); u_,v_=(TRIMUV*Z).astype(int); c[v_-q:v_+q,u_-q:u_+q]=COL['trim']; rough[v_-q:v_+q,u_-q:u_+q]=.8; SKIN[v_-q:v_+q,u_-q:u_+q]=0; H[v_-q:v_+q,u_-q:u_+q]=0; c0=c.copy(); "hands" in K_ or shoe.paint(Z,c,rough,H,ME["kit"]["leg"]); SKIN[np.abs(c-c0).sum(-1)>0]=0
    s=2048/Z; gx=cv2.Sobel(H,cv2.CV_32F,1,0,scale=1/8)/s; gy=cv2.Sobel(H,cv2.CV_32F,0,1,scale=1/8)/s; k=.8; n=np.stack([-gx*k,gy*k,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return np.clip(c,0,1),rough.astype(np.float32),(n*.5+.5).astype(np.float32)
