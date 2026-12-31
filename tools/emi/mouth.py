# mouth.py: a mouth that can speak, for a finished figure whose lips are one closed surface. The lips are parted exactly along the line where they meet, so the face at rest stays as it is.
# Behind them come the inside of the lips, teeth and a tongue. Three shapes move them: open (the jaw turns down), wide (as in "see") and round (as in "you"). lips.py in tools/sound says when.
from rig import *; from scipy.spatial import cKDTree
SHAPES=('open','wide','round'); PIC=(256,128)
def finer(T_,c,pick):
    "each picked triangle becomes four, and its neighbours are cut to fit, so that no gap can open"
    k=pick(T_); w=np.unique(np.round(c['P']*2e6).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); ed=lambda q: np.sort(np.stack([q,np.roll(q,-1,1)],-1).reshape(-1,2),1); pe=np.sort(w[ed(T_[k])],1); cut_={(int(a),int(b)) for a,b in pe}; n=len(c['P']); new={}; add=[]; out=[]
    def mid(a,b):
        key=(min(a,b),max(a,b))
        if key not in new: new[key]=n+len(add); add.append(key)
        return new[key]
    for q in T_:
        q=[int(v) for v in q]; m=[(lambda a,b: (min(w[a],w[b]),max(w[a],w[b])) in cut_)(q[i],q[(i+1)%3]) for i in range(3)]; s=sum(m)
        if s==0: out.append(q)
        elif s==3: a,b,d=q; x,y,z=mid(a,b),mid(b,d),mid(d,a); out+=[[a,x,z],[x,b,y],[z,y,d],[x,y,z]]
        elif s==1: i=m.index(True); a,b,d=q[i],q[(i+1)%3],q[(i+2)%3]; x=mid(a,b); out+=[[a,x,d],[x,b,d]]
        else: i=m.index(False); d,a,b=q[(i+2)%3],q[i],q[(i+1)%3]; x,y=mid(b,d),mid(d,a); out+=[[a,b,x],[a,x,y],[y,x,d]]
    add=np.array(add); return np.array(out),{k_:np.concatenate([v,(v[add[:,0]]+v[add[:,1]])/2]) for k_,v in c.items()}
def make(c,T_,line,skin,J,IX,jaw=(.045,-.080),chin=-.040,size=1.,gap=0.,wide=1.,top=None,go=1.,nets=(1.45,1.12)):
    """c: the points of the head (P, N, U, W and whatever else belongs to a point). line: where the lips meet, from her right corner to her left, x and y in metres. skin: which points are skin, 0 to 1.
    jaw: the hinge, up and back from the lips. chin: how far the chin is below them. top: for a face that smiles with its teeth showing, the lower edge of the upper lip; line is then the upper edge of the lower lip, the teeth stay where they are,
    and a fourth shape, shut, brings the lips together over them. go: how much of the way the chin goes along, for a chin that rests on a hand. nets: where the net is made finer, once for each number. Returns the new points and triangles with D (points x 3 shapes x 3), and the inside of the mouth as a part of its own"""
    L_=np.array(line,float); a,b=L_[0],L_[-1]; ex=(b-a)/np.linalg.norm(b-a); ey=np.array([-ex[1],ex[0]]); C0=(a+b)/2; hw=np.linalg.norm(b-a)/2; R=np.array([[ex[0],ex[1],0],[ey[0],ey[1],0],[0,0,1.]]); l=(L_-C0)@np.stack([ex,ey],1); lip=lambda x: np.interp(x,l[:,0],l[:,1])
    loc=lambda P: np.c_[(P[:,:2]-C0)@np.stack([ex,ey],1),P[:,2]]; c={k:np.asarray(v,float) for k,v in c.items()}; c['s']=np.asarray(skin,float).reshape(-1,1); q=loc(c['P']); near_=(np.abs(q[:,0])<hw)&(np.abs(q[:,1]-lip(q[:,0]))<.004)&(c['N'][:,2]>.1); zl=np.percentile(q[near_][:,2],70); zmin=zl-.040; print('mouth',(hw*2000).round(1),'mm wide, turned',np.degrees(np.arctan2(ex[1],ex[0])).round(1),'lips at z',zl.round(3))
    for r in nets: T_,c=finer(T_,c,lambda T: (lambda q: ((np.abs(q[...,0])/(hw*r+.003))**2+((q[...,1]+.001)/(.0155*r*size))**2).max(1)<1.)(loc(c['P'][T].reshape(-1,3)).reshape(-1,3,3))&(c['P'][T][:,:,2].min(1)>zmin))
    q=loc(c['P']); f=q[:,1]-lip(q[:,0]); near=(np.abs(q[T_][:,:,0]).min(1)<hw+.0015)&(q[T_][:,:,2].min(1)>zmin)&(np.abs(f[T_]).min(1)<.006*size); cross=near&(f[T_].min(1)<0)&(f[T_].max(1)>0); f=np.where(f==0,1e-9,f); rest=T_[~cross]; t=T_[cross]; rest_up=f[rest].mean(1)
    c['x']=np.c_[np.arange(len(q))*1.,f]; tu,cu=clip(t,c,f); tl,cl=clip(t,c,-f); n0=len(q); C={k:[v] for k,v in c.items()}; out=[rest]; n=n0; cutp={}
    for nm,(t_,c_) in dict(up=(tu,cu),lo=(tl,cl)).items():   # points that were there before keep their number; those on the line are new
        on=np.abs(c_['x'][:,1])<2e-9; ids=np.where(on,0,np.round(c_['x'][:,0])).astype(int); ids[on]=n+np.arange(on.sum()); [C[k].append(c_[k][on]) for k in C]; cutp[nm]=ids[on]; n+=on.sum(); out.append(ids[t_])
    c={k:np.concatenate(v) for k,v in C.items()}; T_=np.concatenate(out); q=loc(c['P']); N=c['N']/np.maximum(np.linalg.norm(c['N'],axis=1,keepdims=True),1e-12)
    # which side of the lips a point is on: follows the triangles, so it holds also in the crease
    side=np.sign(q[:,1]-lip(q[:,0])); side[cutp['up']]=1; side[cutp['lo']]=-1
    # ---- the jaw: 1 where the skin goes with it, 0 where it stays ----
    x,y,z=q.T; ax=np.abs(x); f=y-lip(np.clip(x,-hw,hw)); inside=np.clip(1-(ax/hw)**2,0,1); s=inside**.62; wc=S(.016,-.020,f)*S(zl-.105,zl-.045,z); wj=np.where(side>0,wc*(1-s)*S(.030,.004,f),wc*(1-s)+s*1.); below=S(chin-.026,chin-.004,y+np.maximum(zl-.030-z,0)*.55); wj=wj*np.where(y<chin*.7,below,1); front=S(zl-.110,zl-.050,z); wj=wj*np.maximum(front,0)*c['s'][:,0]
    w=np.unique(np.round(np.c_[c['P']*2e5,(side>0)*(np.abs(c['x'][:,1])<2e-9)*(ax<hw*.985)*1e3]).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); m=w.max()+1; t=w[T_]; e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]; G=sparse.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(m,m)).tocsr(); G.data[:]=1; G=sparse.diags(1/np.maximum(np.asarray(G.sum(1)).ravel(),1))@G; cnt=np.bincount(w,minlength=m); weld_=lambda v: np.stack([np.bincount(w,v[:,i],minlength=m)/np.maximum(cnt,1) for i in range(v.shape[1])],1); sk=weld_(c['s'])[:,0]
    hold=weld_(((np.abs(f)<.0045)&(ax<hw*.98))[:,None]*1.)[:,0]   # the lips themselves keep a clean edge
    def even(v,it,keep=1.):
        v=weld_(v); v0=v.copy()
        for _ in range(it): v=v+((G@v)-v)*.5*(1-keep*hold)[:,None]; v=v*(sk>.05)[:,None]
        return v[w]
    wj=even(wj[:,None],16)[:,0]; H=np.array([jaw[0],zl+jaw[1]]); ns=4 if top is not None else 3; D=np.zeros((len(q),ns,3)); wj=wj*(1-(1-go)*S(-.010,-.034,f)); al=np.radians(7.2)*size; dy,dz=y-H[0],z-H[1]; D[:,0,1]=wj*(dy*np.cos(al)-dz*np.sin(al)-dy); D[:,0,2]=wj*(dz*np.cos(al)+dy*np.sin(al)-dz)
    up=(side>0)*s*np.exp(-(np.maximum(f,0)/.009)**2); D[:,0,1]+=.0011*up*size
    cor=np.exp(-((ax-hw)/.0125)**2-(f/.0125)**2)*S(zl-.045,zl-.012,z); D[:,1,0]=np.sign(x)*cor*.0034*wide*S(0,.010,ax); D[:,1,1]=cor*.0009*wide-.10*np.clip(f,-.009,.009)*np.exp(-(x/hw)**2)*np.exp(-(f/.012)**2); D[:,1,2]=-cor*.0014
    D[:,2,0]=-np.sign(x)*S(0,.007,ax)*np.exp(-((ax-hw)/.0150)**2-(f/.0135)**2)*.0062*S(zl-.045,zl-.012,z); bell=np.exp(-(x/.0135)**2-(f/.0105)**2)*S(zl-.030,zl-.010,z); D[:,2,2]=bell*.0036; D[:,2,1]=np.where(side>0,1,-1)*s*np.exp(-(f/.006)**2)*.0008
    if top is not None:
        t_=(np.array(top,float)-C0)@np.stack([ex,ey],1); tp=lambda v: np.interp(v,t_[:,0],t_[:,1]); xc=np.clip(x,-hw,hw); over_=y-tp(xc); free=np.where((side>0)&(ax<hw),S(-.0014,.0006,over_),1.); D[:,:3]*=free[:,None,None]; g_=np.maximum(tp(xc)-lip(xc),0)*S(1.,.80,ax/hw)
        lo_,hi_=side<0,side>0; D[lo_,3,1]=(.72*g_*S(-.030,-.007,f))[lo_]; D[lo_,3,2]=(.0026*inside**.5*np.exp(-(f/.010)**2))[lo_]; D[hi_,3,1]=(-.43*g_*S(.017,.002,over_)*free)[hi_]; D[hi_,3,2]=(.0016*inside**.5*np.exp(-(over_/.008)**2)*free-.0030*(1-free))[hi_]; D[:,3,0]+=-np.sign(x)*cor*.0022
    D[:,1:]=even(D[:,1:].reshape(len(q),-1),5,.8).reshape(-1,ns-1,3); D*=c['s'][:,0][:,None,None]; world=lambda V: V@R   # back from her own tilt to the room
    back=lambda Q: np.c_[Q[:,:2]@np.stack([ex,ey],0)+C0,Q[:,2]]
    # ---- the inside ----
    P_=[];N_=[];U_=[];I_=[];Dn=[]; k0=0
    def sheet(Q,Dq,uv,flip=False):   # a net of rows x columns
        nonlocal k0; r,c_=Q.shape[:2]; i=np.arange(r-1)[:,None]*c_+np.arange(c_-1); t=tri(np.stack([i,i+c_,i+c_+1,i+1],-1).reshape(-1,4)); t=t[:,::-1] if flip else t; q_=Q.reshape(-1,3); nn=normals(q_,t); P_.append(q_); N_.append(nn); U_.append(np.asarray(uv,float).reshape(-1,2)/PIC); Dn.append(np.concatenate([Dq,np.zeros((*Dq.shape[:-2],ns-3,3))],-2).reshape(-1,ns,3) if Dq.shape[-2]<ns else Dq.reshape(-1,ns,3)); I_.append(t+k0); k0+=len(q_)
    y0=float(lip(0.)); ends=[]   # both sheets begin and end exactly in the corners
    for x_ in (-hw,hw): j=np.concatenate([cutp['up'],cutp['lo']]); j=j[np.argsort(np.abs(q[j][:,0]-x_))[:6]]; ends.append((np.array([x_,float(lip(x_)),q[j][:,2].mean()]),D[j].mean(0)))
    for nm,g in (('up',1),('lo',-1)):   # the wet inside of each lip, from its edge back into the mouth
        i=cutp[nm]; i=i[np.argsort(q[i][:,0])]; i=i[np.abs(q[i][:,0])<=hw*.995]; e=q[i]; keep=np.r_[True,np.diff(e[:,0])>2e-4]; i=i[keep]; e=np.r_[ends[0][0][None],q[i],ends[1][0][None]]; d0=np.concatenate([ends[0][1][None],D[i],ends[1][1][None]]); sp=np.clip(1-(e[:,0]/hw)**2,0,1)**.5; rows=[]; dr=[]
        # from the lips the two sheets go on back until they meet, so the mouth is a closed bag
        for up_,bk,sh,nar in ((0,0,1.,1.),(.0003,.0026,1.,1.),(.0014,.0056,.95,1.),(.0044,.0086,.9,1.),(.0085,.0120,.85,.98),(.0100,.0190,.6,.92),(.0080,.0270,.3,.75),(.0040,.0330,.0,.45),(.0,.0350,.0,.03)):
            r=e.copy(); r[:,0]*=nar; r[:,1]=y0+(e[:,1]-y0)*nar+g*up_*sp*size; r[:,2]=(e[:,2]*nar+(1-nar)*zl)-bk*size*(.5+.5*sp); rows.append(r); dr.append(d0*sh)
        n=len(e); sheet(np.stack(rows),np.stack(dr),[[[20+(j/(n-1))*(200 if vv<33 else 90),vv] for j in range(n)] for vv in (3,7,14,22,28,31.5,40,46,50)],flip=g>0)
    op=lambda k,sh=1.: (lambda Q: np.stack([np.c_[np.zeros(len(Q)),(Q[:,1]-H[0])*np.cos(al)-(Q[:,2]-H[1])*np.sin(al)-(Q[:,1]-H[0]),(Q[:,2]-H[1])*np.cos(al)+(Q[:,1]-H[0])*np.sin(al)-(Q[:,2]-H[1])]*k,np.zeros((len(Q),3)),np.zeros((len(Q),3))],1))
    # teeth: two arches. The upper one stays, the lower one goes with the jaw
    th=np.radians(np.linspace(-72,72,41)); y0=float(lip(0.))
    for g,edge,hgt,rx,rz,v0 in ((1,-.0010-gap,.0085,.0200,.0215,64),(-1,-.0030-gap,.0070,.0185,.0200,96)):
        if g>0 and top is not None: continue   # she shows her own
        rows=[]
        for u_ in np.linspace(0,1,5): r=np.stack([rx*size*np.sin(th),np.full(len(th),y0+(edge+g*hgt*u_)*size),zl-.0066*size-rz*size*(1-np.cos(th))-.0010*size*(1-np.sin(np.pi*(.25+.6*u_)))],1); rows.append(r)
        Q=np.stack(rows); sheet(Q,op(0. if g>0 else .97)(Q.reshape(-1,3)),[[[8+(j/(len(th)-1))*240,v0-6+u_*24] for j in range(len(th))] for u_ in np.linspace(0,1,5)],flip=g>0)
    # tongue
    a_=np.linspace(-1,1,13); r_=np.linspace(0,1,9); Q=np.stack([np.stack([a_*.0150*size*(1-.35*r**3),y0+(-.0022-.0030*a_**2-.0038*r**2.4)*size+0*a_,np.full(13,zl-.034*size+r*.0215*size)],1) for r in r_]); sheet(Q,op(.72)(Q.reshape(-1,3)),[[[200+a*30,36+r*18] for a in a_] for r in r_],flip=False)
    ins=dict(P=back(np.concatenate(P_)),N=world(np.concatenate(N_)),U=np.concatenate(U_),I=np.concatenate(I_),mouth=world(np.concatenate(Dn).reshape(-1,3)).reshape(-1,ns*3)); wt=np.zeros((len(ins['P']),len(IX))); wt[:,IX['head']]=1; ins['W']=wt
    c.pop('x'); c.pop('s'); c['N']=N; print('mouth: points',len(c['P']),'triangles',len(T_),'inside',len(ins['I']),'most mm',(np.linalg.norm(D,axis=2).max(0)*1000).round(1)); return c,T_,world(D.reshape(-1,3)).reshape(len(q),-1),ins
def picture(tone=(.80,.76,.70),lip_=(.50,.20,.20)):
    "the inside of the mouth: lips, dark, tongue and two rows of teeth"
    w,h=PIC[0]*4,PIC[1]*4; im=np.zeros((h,w,3),np.float32); y,x=np.mgrid[0:h,0:w]/4.; im[:]=(.10,.035,.035); k=S(34,1,y); im=over(im,np.array(lip_,np.float32),k*(y<33)); im[(y>33)&(y<60)&(x<130)]=(.060,.020,.022); t=(y>33)&(y<58)&(x>165); im[t]=(np.array([.46,.19,.19])*(1-.55*np.clip((54-y)/18,0,1))[...,None]*(1-.18*np.exp(-((x-200)/2.5)**2))[...,None])[t]
    wd=np.array([8.6,6.6,7.6,7.0,6.8,9.5]); ed=np.r_[0,np.cumsum(wd)]
    for v0,up in ((58,1),(90,0)):
        k=(y>=v0)&(y<v0+30); u=(x-128)/120*72; mm=21.*np.radians(np.abs(u)); j=np.clip(np.searchsorted(ed,mm)-1,0,5); a=(mm-ed[j])/wd[j]; line_=np.exp(-((np.minimum(a,1-a)*wd[j])/.35)**2)*(mm>0); far=np.clip(mm/26,0,1); r=(y-v0)/24.; gum=S(.78,.92,r+.10*np.cos(a*2*np.pi)*.6); c=np.array(tone)*(1-.50*far**1.5)[...,None]*(1-.42*line_)[...,None]*(.90+.10*S(0,.25,r))[...,None]*(1 if up else .72); c=c*(1-gum[...,None])+np.array([.50,.22,.22])*(1-.5*far)[...,None]*gum[...,None]*(1 if up else .7); im[k]=c[k]
    return np.concatenate([cv2.GaussianBlur(im,(0,0),1.2),np.ones((h,w,1),np.float32)],2)
