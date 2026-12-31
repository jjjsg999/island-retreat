# turned.py [folder]: Grace's own head for a body that sits. It comes from her finished lying figure (folder/grace.body), with everything that her face can do: blink, speak, rest and smile.
# 1. Turns the head so that her nose points straight ahead (x to her left, y up; the origin lies in the middle of the head at the height of the eyes).
# 2. Takes the hand away that she rests on. Where it lay, her jaw, her neck and the loose strand are taken from the other side of her own face, in a mirror, and joined without a step.
# 3. Cuts the neck below the jaw. Writes head.npz: P N U, K (how much darker than her picture a point is), M (how it moves: see WAYS), and the inside of her mouth.
import sys,os; os.environ['WHO']='woman'; HERE=os.path.dirname(os.path.abspath(__file__)); PEOPLE=os.path.join(HERE,'../../../public/people'); FOLDER=sys.argv[1] if len(sys.argv)>1 and os.path.isdir(sys.argv[1]) else PEOPLE; was_,sys.argv=sys.argv,['x',FOLDER,FOLDER]; sys.path[:0]=[os.path.dirname(HERE)]
import numpy as np,cv2,alive as A; from rig import clip,tidy; from lib import S; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
sys.argv=was_; WORK=os.environ['WORK']+'/sitting/'; os.makedirs(WORK,exist_ok=True)
# The plane through the middle of her face, fitted by laying one half on the other: her face is turned by 14 degrees in the lying figure. O: where the origin is.
n_=np.array([.97096327,.02186412,.2382274]); O=np.array([.02508681,.41217461,.31505275]); z_=np.cross(n_,[0,1.,0]); z_/=np.linalg.norm(z_); R=np.stack([n_,np.cross(z_,n_),z_])
FACES=['close','calm','browL','browR','tender']; WAYS=['blink','open','wide','round','shut',*FACES]; SW=[*range(7),8,7,9]   # in a mirror her left brow is her right one
yc=lambda x: np.interp(x,[-.01,.004,.012,.025,.040,.060,.072,.082,.092,.12],[-.160,-.135,-.108,-.088,-.077,-.067,-.056,-.049,-.046,-.044])   # just above the hand, seen from the front
ZC=-.020; hair=lambda c: (c.mean(-1)<.30)|((c[...,0]-c[...,2]<.13)&(c.mean(-1)<.36))
def necky(P):
    "where her neck ends: lower in front, higher under the knot of her hair"
    a=np.degrees(np.arctan2(np.abs(P[:,0]),P[:,2]-.005)); return np.interp(a,[0,40,80,110,140,180],[-.150,-.146,-.132,-.112,-.100,-.100])
key=lambda P: np.unique(np.round(P*4e4).astype(int),axis=0,return_inverse=True)[1].ravel()
def smooth(P,T,v,n=6):
    "a value on the points, evened out along the surface"
    k=key(P); m=k.max()+1; e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; e=k[np.r_[e,e[:,::-1]]]; G=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(m,m)).tocsr(); G.data[:]=1; d=np.asarray(G.sum(1)).ravel()+1; w=np.bincount(k,v,m)/np.bincount(k,minlength=m)
    for _ in range(n): w=(G@w+w)/d
    return w[k]
def pieces(t,P): k=key(P); e=np.r_[t[:,[0,1]],t[:,[1,2]]]; return cc(coo_matrix((np.ones(len(e)),(k[e[:,0]],k[e[:,1]])),(k.max()+1,)*2),directed=False)[1][k]
def biggest(t,c,n=1): l=pieces(t,c['P']); b=np.bincount(l[t[:,0]]); print('pieces',np.sort(b)[::-1][:6]); return tidy(t[np.isin(l[t[:,0]],np.argsort(b)[::-1][:n])],c)
def dense(d):
    "one part of the figure: places, normals, picture places, and how each point moves"
    o,T=A.dense(d); n=len(o['pos']); M=np.zeros((n,len(WAYS),3)); L=np.zeros((n,len(FACES),3)); g=lambda k,s: o[k].reshape(n,-1).astype(float)/32767*s
    if 'blink' in o: M[:,0]=g('blink',.04)[:,:3]
    if 'mouth' in o: M[:,1:5]=g('mouth',.08).reshape(n,4,3)
    if 'faceIx' in d:
        i=d['faceIx'].astype(int); M[i,5:]=d['face'].reshape(len(i),5,3)/32767*.04; L[i]=d['faceN'].reshape(len(i),5,3)/127.
    return dict(P=(o['pos'][:,:3]/25000+[0,1,0]-O)@R.T,N=(o['nor'][:,:3]/127.)@R.T,U=np.c_[o['uv'][:,0],1-o['uv'][:,1]].astype(float),M=(M@R.T).reshape(n,-1),L=(L@R.T).reshape(n,-1)),T
def trim(T,C):
    "only the head and the upper neck: no shoulders, and of her back nothing but the hair that lay on it"
    P=C['P']; H_=smooth(P,T,np.minimum(.30-C['c'].mean(-1),.19-(C['c'][:,0]-C['c'][:,2])).clip(-.10,.10)); x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; front=np.minimum(y-necky(P),np.where(z>.052,.2,np.interp(z,[-.07,-.045,-.02,.02,.05],[.034,.047,.056,.064,.068])+.05*S(-.110,-.088,y)-x))
    knot=np.where(z<-.045,H_*.25,np.where(z<-.02,np.maximum(H_*.25,front),front)); f=np.where(y>-.078,np.where((z<-.05)&(y<-.05),np.maximum(H_*.25,(y+.078)*1.),.02),knot); return clip(T,C,np.where((z>.052)&(x>.045),.02,f))
def build():
    H,P_=A.read(FOLDER+'/grace.body'); assert H['faces']==FACES; tex=cv2.imread(FOLDER+'/grace-head_color.webp')[...,::-1]; Z=len(tex); tb=cv2.GaussianBlur(tex,(0,0),2.2)/255.; at=lambda uv: tb[np.clip((uv[:,1]*Z).astype(int),0,Z-1),np.clip((uv[:,0]*Z).astype(int),0,Z-1)]
    parts=[dense(P_[k]) for k in ('head','face','body')]; n=np.cumsum([0]+[len(p[0]['P']) for p in parts]); C={k:np.concatenate([p[0][k] for p in parts]) for k in parts[0][0]}; T=np.concatenate([p[1]+n[i] for i,p in enumerate(parts)]); k=np.linalg.norm(C['P']-[0,-.02,-.02],axis=1)<.24; T,C=tidy(T[k[T].all(1)],C); C['c']=at(C['U']); t,c=trim(T,C); t,c=biggest(t,c); print('head and neck',len(c['P']),len(t))
    # ---- close to the hand her cheek could hardly move. Without it, both sides move alike ----
    x,y,z=c['P'].T; w=S(.030,.006,y-yc(x))*S(.004,.018,x)*(z>-.03)*(np.linalg.norm(np.c_[(x-.002)/.043,(y+.073)/.020],axis=1)>1); s_=np.where(~hair(c['c'])&(x<.002)&(z>-.04))[0]; i_=np.where((w>.01)&~hair(c['c']))[0]; d,j=cKDTree(c['P'][s_]*[-1,1,1]).query(c['P'][i_],k=5); q=1/(d+3e-4)**2; q/=q.sum(1,keepdims=True); j=s_[j]
    for k,sw in (('M',SW),('L',[0,1,3,2,4])): v=(c[k][j]*q[...,None]).sum(1).reshape(len(i_),-1,3)[:,sw]*[-1,1,1]; c[k][i_]=c[k][i_]*(1-w[i_])[:,None]+v.reshape(len(i_),-1)*w[i_][:,None]
    # ---- her own head without the side where the hand lay, and that side in a mirror ----
    f=np.where((x>-.001)&(z>ZC),y-yc(x),.02); f=np.where((x>-.001)&(z<=ZC)&(z>ZC-.03),np.maximum(y-yc(x),(ZC-z)),f); t1,c1=biggest(*clip(t,c,f)); fl=np.array([-1.,1,1]); m={k:v.copy() for k,v in c.items()}; m['P']=c['P']*fl; m['N']=c['N']*fl
    for k,sw in (('M',SW),('L',[0,1,3,2,4])): m[k]=(c[k].reshape(len(x),-1,3)[:,sw]*fl).reshape(len(x),-1)
    x,y,z=m['P'].T; t2,c2=clip(t[:,::-1],m,np.minimum(np.minimum(yc(x)+.007-y,x+.0015),z-(ZC-.008))); t2,c2=biggest(t2,c2,2); h1,h2=hair(c1['c']),hair(c2['c']); lb=pieces(t2,c2['P']); strand=np.isin(lb,[q for q in np.unique(lb) if c2['P'][lb==q][:,1].max()<-.03 and c2['P'][lb==q].mean(0)[2]>.055]); h2=h2|strand; print('strand',strand.sum())
    # skin: what lies above the cut is laid exactly on her own cheek, and what is below follows less and less
    P1,N1,M1,L1,k1=(c1[k][~h1] for k in 'PNMLc'); kd=cKDTree(P1)
    def onto(X,k=6): d,i=kd.query(X,k=k); w=1/(d+1e-4)**2; w/=w.sum(1,keepdims=True); n=(N1[i]*w[...,None]).sum(1); n/=np.linalg.norm(n,axis=1,keepdims=True); off=(((X[:,None]-P1[i])*N1[i]).sum(-1)*w).sum(1); return X-n*off[:,None],n,d[:,0],off,(M1[i]*w[...,None]).sum(1),(L1[i]*w[...,None]).sum(1)
    X=c2['P'].copy(); over=(X[:,1]>yc(X[:,0])-.0005)&~h2&(X[:,0]>.004)&(X[:,2]>0); Y,n1,d1,off,m1,l1=onto(X[over]); ok=d1<.006; src=np.where(over)[0][ok]; D=Y[ok]-X[src]; dM,dL=m1[ok]-c2['M'][src],l1[ok]-c2['L'][src]; print('laid on her cheek',len(src),'mm',np.abs(off[ok]*1000).mean().round(2),'most different movement mm',np.abs(dM).max().round(4)*1000); col=k1[kd.query(X[src],k=4)[1]].mean(1)/np.maximum(c2['c'][src],.05)
    d,i=cKDTree(X[src]).query(X,k=min(90,len(src))); w=np.exp(-((d-d[:,:1])/.006)**2)+1e-9; w/=w.sum(1,keepdims=True); wk=np.exp(-((d-d[:,:1])/.016)**2)+1e-9; wk/=wk.sum(1,keepdims=True); mid=S(0,.006,X[:,0]); fall=(np.exp(-(d[:,0]/.014)**2)*mid*~h2)[:,None]; K=1+((np.clip(col,.7,1.3)[i]*wk[...,None]).sum(1)-1)*(np.exp(-(d[:,0]/.030)**2)*mid*~h2)[:,None]
    X+=(D[i]*w[...,None]).sum(1)*fall; c2['M']=c2['M']+(dM[i]*w[...,None]).sum(1)*fall; c2['L']=c2['L']+(dL[i]*w[...,None]).sum(1)*fall; nn=c2['N'].copy(); Y,n1,_,_,m1,l1=onto(X[src]); X[src]=Y-n1*.00012; nn[src]=n1; c2['M'][src]=m1; c2['L'][src]=l1; bl=S(.010,0,d[:,0])*~h2; bl[src]=0; nn=nn*(1-.5*bl[:,None])+(nn[src][i]*w[...,None]).sum(1)*(.5*bl[:,None])
    slab=lambda P,h_: P[h_&(P[:,1]-yc(P[:,0])>-.002)&(P[:,1]-yc(P[:,0])<.007)&(P[:,2]>.055)&(P[:,0]>.05)]; a,b=slab(c1['P'],h1),slab(c2['P'],strand); sh=a.mean(0)-b.mean(0)-[0,0,.003]; X[strand]+=sh*S(-.135,-.070,X[strand][:,1])[:,None]; print('strand moved mm',(sh*1000).round(1)); c2['P']=X; c2['N']=nn/np.linalg.norm(nn,axis=1,keepdims=True); c2['K']=np.minimum(K,1.); c1['K']=np.ones((len(c1['P']),3)); hs=S(.02,.0,np.abs(c2['M']).max(1)*0)
    # the knot of hair lay on her back: where it is open below, its inside is dark, so that nobody looks through it
    soft=smooth(c1['P'],t1,h1.astype(float)); k=np.where((c1['P'][t1][:,:,2].max(1)<-.028)&(c1['P'][t1][:,:,1].max(1)<-.034)&(soft[t1].min(1)>.5))[0]; ti,ci=tidy(t1[k][:,::-1],c1); ci['P']=ci['P']-ci['N']*.0006; ci['N']=-ci['N']; ci['K']=np.full((len(ci['P']),3),.40)
    g=(c1['P'][:,2]<-.045)&(c1['P'][:,1]<-.070)&((c1['c'].mean(1)>.27)|(c1['c'][:,0]-c1['c'][:,2]>.16)); c1['K'][g]=(np.array([.17,.115,.085])/np.maximum(c1['c'][g],.1)).clip(0,1); print('inside of the hair',len(ti),'left of her back, now the colour of hair',g.sum())
    out={}; n=0; I=[]
    for t_,c_ in ((t1,c1),(ti,ci),(t2,c2)): I.append(t_+n); n+=len(c_['P'])
    out={k:np.concatenate([c1[k],ci[k],c2[k]]) for k in ('P','N','U','K','M','L','c')}; out['T']=np.concatenate(I)
    m_,Tm=dense(P_['mouth']); np.savez(WORK+'head.npz',**out,**{'m'+k:m_[k] for k in 'PNUML'},mT=Tm,R=R,O=O); print('head',len(out['P']),'points',len(out['T']),'triangles'); return out
if __name__=='__main__': build()
