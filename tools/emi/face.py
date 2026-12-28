# face.py: our own face. Lengths in mm from the point between the eyes (x to her left, y up, z forward).
from sculpt import *
LID=[7783,11718,7782,7781,7780,7779,7778,7777,7776,7775,7773,7774,7791,7792,7793,7798,7794,7795,7796,7797,7790,11719,7789,7788,7787,7786,7785,7784]
import cv2
_u=np.zeros((NB,2)); [_u.__setitem__(a,VT[b]) for q in FB for a,b in q]; EAR=(lambda im:im[np.clip(((1-_u[:,1])*2048).astype(int),0,2047),np.clip((_u[:,0]*2048).astype(int),0,2047)]/255.)(cv2.GaussianBlur(cv2.imread(mh.D+'textures/mpfb_ears.jpg',0),(0,0),6))
HEAD=np.array(sorted({a for n in (1,6,7,8) for i in ISL[n] for a,_ in FB[i]}))
SOCK=np.array(sorted({a for n in (7,8) for i in ISL[n] for a,_ in FB[i]}))
EYE=dict(c=(30.0,.4),R=24.,front=134.)       # the eyeball: where its middle is, how big it is, how far forward it comes
UP=[(52.6,2.6),(50.5,12.6),(24.5,14.6),(14.0,-3.8)]; LOW=[(14.0,-3.8),(20,-11.0),(44,-12.2),(52.6,2.6)]   # the opening of the eye, seen from the front
bez=lambda p,t:(lambda a,b,c,d:a*(1-t)**3+b*3*t*(1-t)**2+c*3*t*t*(1-t)+d*t**3)(*[np.array(q,float)[None] for q in p])
def mirror(V):
    from scipy.spatial import cKDTree
    d,i=cKDTree(V[:NB]).query(V[:NB]*[-1,1,1]); return i,d
def ball(x,y,r): return EYE['front']-EYE['R']+np.sqrt(np.maximum(r*r-(x-EYE['c'][0])**2-(y-EYE['c'][1])**2,1))
def face(V,mi):
    P=V[:NB]*1000; ey=P[LID][:,1].mean(); P=P-[0,ey,0]; x,y,z=P.T; h=np.zeros(NB,bool); h[HEAD]=True; X=P.copy()
    f=S(-150,-100,y)*S(20,70,z)                        # how much a point belongs to the face
    # shorter below the eyes, a slim jaw, a small pointed chin
    Y=np.interp(y,[-140,-104,-85,-63,-50,-31,-5,20,60,116],[-134,-84.5,-69.5,-50.5,-37.5,-24,-4,19,57,113]); Y=np.where(h&(y>-140),y+(Y-y)*S(10,60,z),y)
    # the outline seen from the front: half widths wanted at each height
    want=np.array([(-72,36),(-65,43),(-57,49.5),(-48,55.5),(-39,60),(-30,62.5),(-15,65),(0,66),(20,67.5),(45,66),(70,60)],float); kk=np.ones(len(want)); X[:,1]=Y; face_=h&(z>5)&(EAR<.02)&(y>np.interp(z,[20,110],[-57,-112])); fade=S(-10,40,z)*h*S(-34,0,y-np.interp(z,[20,110],[-57,-112]))
    for _ in range(12):
        xs=np.abs(x)*(1+(np.interp(Y,want[:,0],kk)-1)*fade); have=np.array([np.max(xs[face_&(np.abs(Y-q)<4.5)]) for q in want[:,0]]); kk*=(want[:,1]/have)**.7; kk[1:-1]=.25*kk[:-2]+.5*kk[1:-1]+.25*kk[2:]
    k=1+(np.interp(Y,want[:,0],kk)-1)*fade; print('outline',np.round(kk,2),np.round(have,1))
    X[:,0]=x*k; X[:,1]=Y
    # nose: small, short, with a low soft bridge
    ax=np.abs(X[:,0]); yy=X[:,1]; nz=np.exp(-(ax/11.5)**4)*S(-44,-34,yy)*(1-S(6,20,yy)); plane=138.; X[:,2]-=nz*np.maximum(z-plane,0)*np.interp(yy,[-42,-34,-24,-13,0,10],[.10,.20,.28,.40,.30,.1])
    X[:,0]*=1-.36*np.exp(-((yy+30)/10)**2)*np.exp(-(ax/17)**4)*S(134,146,z)
    # smooth forehead and brow
    X[:,2]+=(1-S(34,50,ax))*np.exp(-((yy-9)/11)**2)*1.8+np.exp(-((yy-34)/22)**2)*np.exp(-(ax/45)**2)*1.5
    # fuller cheeks, just below the eyes
    X[:,2]+=3.2*np.exp(-((ax-34)/14)**2-((yy+22)/12)**2); X[:,1]+=1.0*np.exp(-((ax-32)/13)**2-((yy+26)/12)**2)
    X[:,2]+=3.4*np.exp(-((ax-16)/8)**2-((yy-9)/10)**2)
    # chin comes forward a little
    X[:,2]+=4.0*np.exp(-(ax/13)**2-((yy+79)/11)**2)*S(80,120,z)
    # a smaller mouth with the corners just turned up, lips less thick and less pushed out
    ax=np.abs(X[:,0]); yy=X[:,1]; c=-50.2; m=np.exp(-(ax/27)**4-(np.abs(yy-c)/12)**4)*S(110,125,z); X[:,0]*=1-.13*m; X[:,1]+=m*(-(yy-c)*np.where(yy>c,.26,.24)+3.6*S(5,21,ax)); X[:,2]-=m*np.maximum(X[:,2]-141,0)*.36
    # the tip of the nose is finer and turned up a little
    t=np.exp(-(ax/9)**2-((yy+28)/7)**2)*S(144,150,z); X[:,1]-=.6*t
    # the nose is drawn afresh: a smooth sheet between the cheeks, then a small soft nose of our own
    ax=np.abs(X[:,0]); yy=X[:,1]; X=fair(X,h&(ax<np.interp(yy,[-40,-30,-20,0,12],[12,16.5,16,11.5,9]))&(yy>-37.5)&(yy<13)&(X[:,2]>95)); ax=np.abs(X[:,0]); yy=X[:,1]; nz=h&(X[:,2]>95)
    hgt=np.interp(yy,[-33.5,-31.5,-29.5,-27.2,-24.8,-21,-14,-6,2,10,18],[0,1.0,4.2,7.6,8.9,7.8,5.4,3.5,2.2,1.0,0]); sg=np.interp(yy,[-33,-27,-22,-12,0,12],[5.8,5.6,5.2,5.4,6.2,8.0]); X[:,2]+=nz*(hgt*np.exp(-(ax/sg)**2)+1.5*np.exp(-((ax-6.8)/2.8)**2-((yy+28.2)/2.7)**2))
    print('nose',X[nz&(ax<1)][:,2].max().round(1))
    # the neck smooth
    q=h*S(-52,-66,y)*S(62,45,z)*S(-60,-20,z)*S(-150,-120,y)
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
def eyeballs(ey): 
    c=np.array([EYE['c'][0],EYE['c'][1],EYE['front']-EYE['R']]); return {s:((c*[g,1,1]+[0,ey,0])/1000,EYE['R']/1000) for s,g in (('L',1),('R',-1))}
def shape():
    "the whole body in metres, with our face, and the height of the eyes in mm"
    from who import EMI
    V,_,_=mh.shape(EMI); mi,_=mirror(V); P,ey=face(V,mi); V[:NB]=(P+[0,ey,0])/1000; return V,ey
