# cloth.py: the picture of her clothes: the colour of her own satin, soft folds that open towards the edges, a narrow hem, and gathers under the waist
import numpy as np,cv2; from lib import raster,spread,S
MEAN=np.array([.761,.612,.616])   # measured on her lying figure
def picture(cl,no,kind,f,log,Z=2048,WT=.940):
    mean=MEAN; I=cl['I'][(cl['I']<no).all(1)]; im,hit=raster(Z,cl['U'],I,[cl['P'],cl['N'],kind[:,None].astype(float),f[:,None]]); im=spread(im,hit); P=im[...,:3]; kn=np.round(im[...,6]); f=im[...,7]; x,y,z=P[...,0],P[...,1],P[...,2]; th=np.arctan2(x,z-.01); rng=np.random.default_rng(3); H=np.zeros(x.shape,np.float32); G=lambda v,a,w: np.exp(-((v-a)/w)**2)
    nz=lambda s,q: (lambda n:n/n.std())(cv2.GaussianBlur(np.random.default_rng(q).normal(size=(Z,Z)).astype(np.float32),(0,0),s))
    # camisole: long soft folds that open towards the edge, and a narrow turned hem
    c=kn==0; d=S(1.21,1.06,y); fold=sum(a*np.cos(k*th+p+q*(y-1.1)*9) for k,a,p,q in zip((7,11,16,23),(1.,.9,.6,.35),rng.uniform(0,6.28,4),rng.uniform(-1,1,4))); cup=sum(G(np.degrees(th)*g,34,17)*np.cos((np.degrees(th)*g-34)/4.2+(y-1.15)*30)*G(y,1.135,.030) for g in (1,-1)); H=np.where(c,1.1*d*fold+.25*cup,H); seam=lambda at,w: G(f,at,w)
    shade=np.where(c,.030*d*fold+.006*cup,0.)
    # shorts: gathers below the elastic, folds that run from the hips to the legs, one seam in front
    s=kn==1; g=S(WT-.016,WT-.024,y)*S(WT-.085,WT-.024,y); el=S(WT-.018,WT-.014,y); a1=np.sin(58*th+1.5*np.sin(5*th)); a2=np.sin(31*th+2.*np.sin(4*th)+y*20); run=sum(a*np.cos(k*th*1.+q*(y-.85)*26+p) for k,a,q,p in ((6,1.,1.,.4),(9,.8,-1.2,2.),(14,.5,.8,4.))); r=1.3*g*(.6*a1+a2)+.8*el*np.sin(110*th)+.95*run*S(WT-.05,WT-.09,y); H=np.where(s,r,H); shade=np.where(s,.030*g*(.6*a1+a2)+.05*el*np.sin(110*th)-.05*G(y,WT-.018,.0016)+.026*run*S(WT-.05,WT-.09,y)-.10*G(x,0,.0009)*(z>0),shade)
    ed=np.where(kn==2,0,seam(.0085,.0007)); rim_=np.where(kn==2,0,G(f,.0,.0022)); H=(H-.9*ed).astype(np.float32); shade=shade-.10*ed+.05*rim_; shade=shade+.010*nz(9,5)+.006*nz(.8,6); full=mean*(1+shade)[...,None]; full=full*np.where(kn==2,1.03,1)[...,None]
    H=cv2.GaussianBlur(H,(0,0),1.2); gx=cv2.Sobel(H,cv2.CV_32F,1,0,scale=1/8); gy=cv2.Sobel(H,cv2.CV_32F,0,1,scale=1/8); k_=2.6*hit*(np.hypot(gx,gy)<.5); n=np.stack([-gx*k_,gy*k_,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); full[-26:,-26:]=mean*.62; n[-30:,-30:]=[0,0,1]; log('cloth painted'); return np.clip(full,0,1).astype(np.float32),np.full((Z,Z),.50,np.float32),(n*.5+.5).astype(np.float32)
