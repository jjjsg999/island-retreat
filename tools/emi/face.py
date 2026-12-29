# face.py: our own face. Lengths in mm from the point between the eyes (x to her left, y up, z forward).
from sculpt import *
LID=[7783,11718,7782,7781,7780,7779,7778,7777,7776,7775,7773,7774,7791,7792,7793,7798,7794,7795,7796,7797,7790,11719,7789,7788,7787,7786,7785,7784]
import cv2
_u=np.zeros((NB,2)); [_u.__setitem__(a,VT[b]) for q in FB for a,b in q]; EAR=(lambda im:im[np.clip(((1-_u[:,1])*2048).astype(int),0,2047),np.clip((_u[:,0]*2048).astype(int),0,2047)]/255.)(cv2.GaussianBlur(cv2.imread(mh.D+'textures/mpfb_ears.jpg',0),(0,0),6))
HEAD=np.array(sorted({a for n in (1,6,7,8) for i in ISL[n] for a,_ in FB[i]}))
SOCK=np.array(sorted({a for n in (7,8) for i in ISL[n] for a,_ in FB[i]}))
from who import ME
F_=ME['face']; EYE=F_['eye']; UP,LOW=list(F_['up']),list(F_['low'])   # the eyeball (its middle, its size, how far forward it comes), and the opening of the eye seen from the front
bez=lambda p,t:(lambda a,b,c,d:a*(1-t)**3+b*3*t*(1-t)**2+c*3*t*t*(1-t)+d*t**3)(*[np.array(q,float)[None] for q in p])
NOSTRIL=[]
def mirror(V):
    from scipy.spatial import cKDTree
    d,i=cKDTree(V[:NB]).query(V[:NB]*[-1,1,1]); return i,d
def ball(x,y,r): return EYE['front']-EYE['R']+np.sqrt(np.maximum(r*r-(x-EYE['c'][0])**2-(y-EYE['c'][1])**2,1))
def face(V,mi):
    P=V[:NB]*1000; ey=P[LID][:,1].mean(); P=P-[0,ey,0]; x,y,z=P.T; h=np.zeros(NB,bool); h[HEAD]=True; X=P.copy()
    # each part of the face at the height we want
    Y=np.interp(y,*F_['heights']); Y=np.where(h&(y>F_['heights'][0][0]),y+(Y-y)*S(10,60,z),y)
    # the outline seen from the front: half widths wanted at each height
    want=np.array(F_['outline'],float); jaw=F_['jaw']; kk=np.ones(len(want)); X[:,1]=Y; face_=h&(z>5)&(EAR<.02)&(y>np.interp(z,[20,110],jaw)); fade=S(-10,40,z)*h*S(-34,0,y-np.interp(z,[20,110],jaw))
    for _ in range(12):
        xs=np.abs(x)*(1+(np.interp(Y,want[:,0],kk)-1)*fade); have=np.array([np.max(xs[face_&(np.abs(Y-q)<4.5)]) for q in want[:,0]]); kk*=(want[:,1]/have)**.7; kk[1:-1]=.25*kk[:-2]+.5*kk[1:-1]+.25*kk[2:]
    k=1+(np.interp(Y,want[:,0],kk)-1)*fade; print('outline',np.round(kk,2),np.round(have,1))
    X[:,0]=x*k; X[:,1]=Y
    # the old nose goes back
    n_=F_['nose']; tipy=n_['tip']; ax=np.abs(X[:,0]); yy=X[:,1]; nz=np.exp(-(ax/11.5)**4)*S(tipy-19.2,tipy-9.2,yy)*(1-S(6,20,yy)); X[:,2]-=nz*np.maximum(z-n_['plane'],0)*np.interp(yy-tipy,[-17.2,-9.2,.8,11.8,24.8,34.8],[.10,.20,.28,.40,.30,.1])
    X[:,0]*=1-n_['narrow']*np.exp(-((yy-tipy+5.2)/10)**2)*np.exp(-(ax/17)**4)*S(n_['plane']-4,n_['plane']+8,z)
    # smooth forehead and brow
    X[:,2]+=(1-S(34,50,ax))*np.exp(-((yy-9)/11)**2)*F_['brow'][0]+np.exp(-((yy-34)/22)**2)*np.exp(-(ax/45)**2)*F_['brow'][1]
    # cheeks, eye sockets and the hollow under the cheekbone: (how much, x, y, width, height)
    for am,cx,cy,rx,ry in F_['swell']: X[:,2]+=am*np.exp(-((ax-cx)/rx)**2-((yy-cy)/ry)**2)
    X[:,1]+=F_['lift']*np.exp(-((ax-32)/13)**2-((yy+26)/12)**2)
    am,cy,rx,ry=F_['chin']; X[:,2]+=am*np.exp(-(ax/rx)**2-((yy-cy)/ry)**2)*S(80,120,z)
    # the mouth: its height, how much narrower, how much thinner above and below, how far the corners turn up, how far it goes back
    c,nr,tu_,tl_,cor,back,pl=F_['mouth']; ax=np.abs(X[:,0]); yy=X[:,1]; m=np.exp(-(ax/27)**4-(np.abs(yy-c)/12)**4)*S(110,125,z); X[:,0]*=1-nr*m; X[:,1]+=m*(-(yy-c)*np.where(yy>c,tu_,tl_)+cor*S(5,21,ax)); X[:,2]-=m*np.maximum(X[:,2]-pl,0)*back
    # the nose is drawn afresh: a smooth sheet between the cheeks, then a nose of our own
    ax=np.abs(X[:,0]); yy=X[:,1]; X=fair(X,h&(ax<np.interp(yy,*n_['patch']))&(yy>n_['from'])&(yy<13)&(X[:,2]>95)); ax=np.abs(X[:,0]); yy=X[:,1]; nz=h&(X[:,2]>95)
    hgt=np.interp(yy,*n_['height']); sg=np.interp(yy,*n_['width']); am,cx,rx,cy,ry=n_['wing']; X[:,2]+=nz*(hgt*np.exp(-(ax/sg)**2)+am*np.exp(-((ax-cx)/rx)**2-((yy-cy)/ry)**2))
    print('nose',X[nz&(ax<1)][:,2].max().round(1))
    # the neck smooth
    q=h*S(jaw[0]+5,jaw[0]-9,y)*S(62,45,z)*S(-60,-20,z)*S(-150,-120,y)
    for _ in range(14): X+=(q*.5)[:,None]*((AV@X)-X)
    P1=X
    # the eyelids take our own shape and lie on the eyeball
    a=P1[LID]; o=3; i=17; lp=LID
    def arc(ids,p):
        q=P1[ids]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s/=s[-1]; t=np.linspace(0,1,400); c=bez(p,t[:,None]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; l/=l[-1]; return c[np.searchsorted(l,s).clip(0,399)]
    up=lp[o:i+1]; lo=lp[i:]+lp[:o+1]; to={}
    for ids,p in ((up,UP),(lo,LOW)):
        for v,(px,py) in zip(ids,arc(ids,p)): to[v]=np.array([px,py,ball(px,py,EYE['R']+.55)])
    ctr=np.array([33,0,130.]); near=np.linalg.norm((P1-ctr)/[1.2,1,1.2],axis=1)<33; free=h&(near|near[mi]); free&=~((np.abs(P1[:,0])<9)&(P1[:,1]<-12))
    for v,p in list(to.items()): to[mi[v]]=p*[-1,1,1]
    P2=pull(P1,to,60.,free)
    # skin beside the opening never sinks into the eyeball
    for g in (1,-1):
        c=np.array([EYE['c'][0]*g,EYE['c'][1],EYE['front']-EYE['R']]); d=P2-c; r=np.linalg.norm(d,axis=1); k=free&(r<EYE['R']+1.0)&(d[:,2]>-2)&~np.isin(np.arange(NB),SOCK); P2[k]=c+d[k]/r[k,None]*(EYE['R']+1.0)
    q=free&~np.isin(np.arange(NB),list(to)+list(SOCK))
    for _ in range(3): P2[q]+=.4*((AV@P2)-P2)[q]
    return P2,ey
def depth(x,y,k):
    "how far forward the edge of the lid is at a place seen from the front, k mm above it"
    if 'rim' not in F_: return ball(x,y,EYE['R']+k)
    r=F_['rim']; w=1/((r[:,0]-x)**2+((r[:,1]-y)*1.6)**2+.3)**2; return (r[:,2]*w).sum()/w.sum()+k
def natural(V,mi):
    "a face that keeps the free body's own eyelids, nose and lips, set by its sliders. We only find where things are, for the eyes, the lashes and the painting"
    G=mh.groups(); ey=V[LID][:,1].mean()*1000; P=V*1000-[0,ey,0]; a,b=G['helper-l-eye'][0]; e=P[a:b+1]; c=(e.max(0)+e.min(0))/2; R=(e.max(0)-e.min(0))[0]/2; X=P[:NB].copy(); ax=np.abs(X[:,0]); y=X[:,1]; h=np.zeros(NB,bool); h[HEAD]=True
    for am,cx,cy,rx,ry,to in F_.get('push',()): X+=h[:,None]*np.array(to)*np.c_[np.sign(X[:,0]),np.ones((NB,2))]*(am*np.exp(-((ax-cx)/rx)**2-((y-cy)/ry)**2)*S(20,60,X[:,2]))[:,None]
    EYE.update(c=(c[0],c[1]),R=R,front=c[2]+R); fit=lambda ids:(lambda q:(lambda t:[tuple(q[0])]+[tuple(v) for v in np.linalg.lstsq(np.c_[3*t*(1-t)**2,3*t*t*(1-t)],q-np.outer((1-t)**3,q[0])-np.outer(t**3,q[-1]),rcond=None)[0]]+[tuple(q[-1])])((lambda s:s/s[-1])(np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))])))(X[ids][:,:2])
    UP[:]=fit(LID[3:18]); LOW[:]=fit(LID[17:]+LID[:4]); F_['rim']=X[LID]; m=set(a for i in ISL[6] for a,_ in FB[i])&set(a for i in ISL[1] for a,_ in FB[i]); q=X[sorted(m)]; q=q[np.argsort(q[:,0])]; b_=np.linspace(q[0,0],q[-1,0],15); F_['seam']=np.array([[v,np.average(q[:,1],weights=np.exp(-((q[:,0]-v)/1.2)**2)+1e-9)] for v in b_]); F_['nosey']=X[NOSTRIL][:,1].mean() if len(NOSTRIL) else -36.; k=(ax<2)&h&(X[:,2]>60)&(y<-85); F_['chiny']=float(X[k][:,1].min()) if k.any() else -103.; print('seam',np.round(F_['seam'][[0,3,7]],1).tolist(),'nose',F_['nosey'],'chin',F_['chiny']); print('eye',np.round(c,1),round(R,1),'lids',np.round(UP,1).tolist(),np.round(LOW,1).tolist()); return X,ey
def eyeballs(ey): 
    c=np.array([EYE['c'][0],EYE['c'][1],EYE['front']-EYE['R']]); return {s:((c*[g,1,1]+[0,ey,0])/1000,EYE['R']/1000) for s,g in (('L',1),('R',-1))}
def shape():
    "the whole body in metres, with our face, and the height of the eyes in mm"
    V,_,_=mh.shape(ME); V=V*ME['pre']
    if 'waist' in ME: k,at,sp=ME['waist']; H=V[:NB,1].max(); V[:,0]*=1+k*np.exp(-((V[:,1]/H-at)/sp)**2)*S(.24,.19,np.abs(V[:,0]))   # the sliders make the waist of a strong man too narrow
    mi,_=mirror(V); P,ey=(natural if F_.get('natural') else face)(V,mi); V[:NB]=(P+[0,ey,0])/1000; return V,ey
