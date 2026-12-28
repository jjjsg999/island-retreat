# head.py: the head: smoother mesh, its picture, eyes, lashes and the blink
from lib import *; import face as fc
EM={i:hx(c) for i,c in dict(skin='FBD0B8',blush='F26C66',warm='DB8F72',lip='E87B80',lipin='B04A55',liner='2B1616',brow='3B3344',hair='11142E',hair2='35406A',shadow='B5695A').items()}
X0,X1,Y0,Y1=.149,.818,.641,.994
def warp(d,k,s): return .5*((1-k)*(d/.5)+k*np.tanh(d/.5*s)/np.tanh(s))
def place(u,v,isl):
    "where a point of the old layout lies in our picture: x and y from 0 to 1, y down. The face gets the most room"
    if isl==1: x=(v-X0)/(X1-X0); y=(u-Y0)/(Y1-Y0); return .5-warp(x-.5,.62,3.6),.006+.80*(.62+(lambda d:np.where(d<0,-.62*np.tanh(-d*2.6)/np.tanh(.62*2.6)*1,.38*np.tanh(d*2.2)/np.tanh(.38*2.2)))(y-.62))
    b={6:(.758,.924,.012,.136,.21,.36,.835,.985),7:(.012,.077,.547,.633,.38,.49,.835,.985),8:(.086,.151,.547,.633,.51,.62,.835,.985)}[isl]; return b[4]+(u-b[0])/(b[1]-b[0])*(b[5]-b[4]),b[7]-(v-b[2])/(b[3]-b[2])*(b[7]-b[6])
EYEP=(.0975,.905,.0925)   # the eye's own round place in the picture: middle and size
def eyeuv(a):  # angle from the front, in degrees -> how far from the middle, 0 to 1
    return np.where(a<32,.72*a/32,.72+.28*np.clip((a-32)/63,0,1))
HAIRLINE=[(0,60),(20,60),(38,53),(52,40),(62,24),(70,4),(78,-14),(86,-10),(96,6),(110,2),(124,-22),(145,-40),(180,-46)]
def curves():
    up=fc.bez(fc.UP,np.linspace(0,1,80)[:,None]); lo=fc.bez(fc.LOW,np.linspace(0,1,80)[:,None]); return up,lo
def paint(Z,pos,nor,ou,ao,hit,isl):
    x,y,z=pos[...,0],pos[...,1],pos[...,2]; ax=np.abs(x); front=S(20,60,z); mask=lambda n:(cv2.remap(cv2.GaussianBlur(cv2.imread(mh.D+f'textures/mpfb_{n}.jpg',0),(0,0),1.6).astype(np.float32)/255,(ou[...,0]*2048).astype(np.float32),((1-ou[...,1])*2048).astype(np.float32),cv2.INTER_LINEAR))
    g=lambda cx,cy,rx,ry,p=2: np.exp(-(np.abs((ax-cx)/rx)**p+np.abs((y-cy)/ry)**p)); fm=(isl==1)
    c=np.broadcast_to(EM['skin'],pos.shape).astype(np.float32).copy(); n1=noise(Z,34,1); n2=noise(Z,7,2); c*=(1+.012*n1+.008*n2)[...,None]
    c=over(c,EM['warm'],(.34-.16*front*S(-60,-40,y))*(1-ao)**1.1)                                             # soft shade in the hollows
    c=over(c,EM['blush'],front*(.40*g(39,-20,17,9)+.20*g(0,-25,8,6)+.09*g(0,-79,13,9)+.05)); c=over(c,EM['blush'],.32*S(55,72,ax)*S(-45,-20,y)*S(30,10,y)*S(70,30,z))
    c=over(c,EM['warm'],front*.26*g(58,-48,14,20)); c=over(c,[1,.94,.88],front*(.22*np.exp(-(ax/2.6)**2)*S(-32,-26,y)*S(8,-4,y)+.35*g(0,-26,3,2.6)+.16*g(30,-15,13,4)))
    up,lo=curves(); du,tu,su=dist(ax,y,up); dl,tl,sl=dist(ax,y,lo); ins=(su*0+1); near=front*fm*S(94,106,z)
    above=near*(y>np.interp(ax,up[::-1,0],up[::-1,1])-1.5)
    # eyelids: a warm shade up to the fold, the fold, the dark line with a small wing
    c=over(c,EM['shadow'],above*.50*np.exp(-(du/5.2)**2)*S(12,24,ax)); c=over(c,EM['shadow'],near*.42*g(50,4,6,5)); fold=np.abs(du-(5.0+.9*np.sin(np.pi*np.clip(1-tu,0,1)))); c=over(c,hx('7E3F34'),above*.70*np.exp(-(fold/.55)**2)*S(14,20,ax)*S(56,50,ax))
    c=over(c,[1,.93,.88],above*.28*np.exp(-((du-2.4)/1.1)**2)*S(16,24,ax)*S(48,40,ax))
    w=np.interp(1-tu,[0,.25,.6,1],[.8,1.6,2.4,2.7]); line=above*S(1.,.55,du/w); wing,tw,_=dist(ax,y,[(50.3,6.6),(53,7.0),(56.5,9.4)]); line=line*S(98,108,z)*S(54.2,52.2,ax); line=np.maximum(line,near*S(98,108,z)*S(1.,.5,wing/(1.7*(1-tw*.85)))); c=over(c,EM['liner'],.97*line)
    below=near*(y<np.interp(ax,lo[:,0],lo[:,1])+1.0)*(ax>14); c=over(c,EM['liner'],below*.62*np.exp(-(dl/.75)**2)*S(24,46,ax)); c=over(c,hx('B96F62'),below*.45*np.exp(-(dl/1.0)**2)); c=over(c,[1,.90,.85],below*.30*np.exp(-((dl-3.4)/1.7)**2)*S(16,24,ax)*S(50,42,ax)); c=over(c,EM['warm'],below*.30*np.exp(-((dl-6.4)/1.2)**2)*S(16,26,ax)*S(48,40,ax))
    c=over(c,hx('E58E80'),near*.8*np.exp(-(((ax-14.8)/1.6)**2+((y+3.6)/1.5)**2)))
    # brows: soft, slim, made of short strokes
    br=[(14,23.4),(20,24.8),(30,26.4),(40,26.4),(49,23.8),(56.5,19.0)]; from scipy.interpolate import splprep,splev; tk,_=splprep(np.array(br).T,s=0,k=3); bl=np.array(splev(np.linspace(0,1,60),tk)).T; db,tb,sb=dist(ax,y,bl); wd=np.interp(tb,[0,.12,.45,.7,1],[1.5,2.2,2.3,1.6,.35]); st=cv2.GaussianBlur(noise(Z,.9,5),(0,0),.8); ph=np.sin((ax*1.15+(y-20)*(-.55+tb*1.5))*5.0+n2*1.4)*.5+.5
    c=over(c,EM['brow'],near*.86*S(1.05,.45,db/wd)*(.95+.05*ph)*np.interp(tb,[0,.14,1],[.45,1,1]))
    # lips
    k=fm*S(100,115,z); xs=np.abs(x); seam=-50.6+4.4*(np.clip(xs,0,20)/18.4)**2.2-.6*np.exp(-(xs/2.8)**2); top=np.interp(xs,[0,3.0,6,10.4,14.6,18.4],[5.0,6.0,5.3,3.6,1.7,0]); bot=np.interp(xs,[0,4,8.8,13.3,16.5,18.4],[8.2,8.0,6.6,4.0,1.6,0]); v=np.where(y>seam,(y-seam)/np.maximum(top,.05),-(y-seam)/np.maximum(bot,.05)); lm=k*S(1.06,.80,v)*(xs<18.4); s1=y>seam
    c=over(c,EM['lip'],lm*.86); c=over(c,EM['lipin'],lm*np.where(s1,.42,.34)*S(.75,.0,v)); c=over(c,hx('7A2C38'),k*S(19.2,17.4,xs)*.80*np.exp(-((y-seam)/np.interp(xs,[0,12.5,19.6],[.60,.50,.40]))**2)); c=over(c,[1,.90,.88],lm*.50*np.exp(-(((xs-3)/7.5)**2+((v-.50)/.20)**2))*(~s1)); c=over(c,[1,.88,.86],lm*.20*np.exp(-(((xs-4)/4)**2+((v-.72)/.16)**2))*s1); c=over(c,EM['warm'],k*.30*np.exp(-((xs/9)**2+((y-seam+11.6)/1.8)**2)))
    # nostrils: two small soft marks, and a little shade under the tip
    c=over(c,hx('9C4E42'),front*fm*(.50*g(3.6,-30.6,1.6,.8)+.16*g(0,-31.8,7,2.2)+.18*g(8.2,-28.5,1.3,3.0)))
    # inside of the mouth and the rims of the lids
    c[isl==6]=over(c,hx('7A2A30'),np.ones_like(ax))[isl==6]; rim=(isl==7)|(isl==8); c[rim]=over(c,hx('DB8F80'),np.full_like(ax,.75))[rim]; rk=(S(-1,2,y)*S(17,25,ax)*rim)[...,None]; c=c*(1-rk)+EM['liner']*1.1*rk
    # scalp under the hair
    az=np.degrees(np.arctan2(ax,z-45)); hl=np.interp(az,*np.array(HAIRLINE).T); sc=S(1,9,y-hl+n2*1.0-9*S(80,88,az)*S(118,108,az))*fm; hair=EM['hair']*(1+.14*noise(Z,1.4,8))[...,None]; c=c*(1-sc[...,None])+hair*sc[...,None]
    rough=.50-.06*n2*0; rough=np.where(lm>.5,.33,rough)-.05*g(0,-30,5,8)*front; rough=rough*(1-sc)+.62*sc; rough=np.where(line>.5,.55,rough)
    return np.clip(c,0,1),rough.astype(np.float32),lm,sc
def iris(n=760):
    yy,xx=np.mgrid[:n,:n].astype(np.float32); x=(xx+.5)/n*2-1; y=1-(yy+.5)/n*2; r=np.hypot(x,y); a=np.arctan2(y,x); an=np.where(r<.72,r/.72*32,32+(r-.72)/.28*63); q=an/27.2*np.sqrt((1.03*np.cos(a))**2+(.95*np.sin(a))**2)   # q = 1 at the rim of the coloured part
    rg=np.random.default_rng(4); f=np.zeros_like(r)
    for k in range(1,60): f+=rg.normal()*np.cos(a*k*2+rg.uniform(0,6.28)+q*rg.normal()*1.5)/(k**.35)
    f/=f.std(); c=np.broadcast_to(hx('F6F0EE'),(n,n,3)).astype(np.float32).copy(); c=over(c,hx('D9A79F'),.55*S(34,80,an)); c=over(c,hx('8C6A6C'),.62*S(.02,.40,y/.62)*S(60,20,an))
    deep,mid,lite=hx('04202B'),hx('0E6E78'),hx('8EF3DC'); up=S(-.70,.55,y/ .60); col=mid*(1-up[...,None])+deep*up[...,None]; col=over(col,lite,S(.35,-.85,y/.60)*S(.34,.62,q)*S(.98,.72,q)*(.72+.28*np.clip(f,-1,1))); col=over(col,lite*.8,.28*np.clip(f,0,2)*S(.36,.55,q)*S(.95,.7,q)); col=over(col,hx('C98B3C'),.45*np.exp(-((q-.44)/.10)**2)*(1-up*.6)); col=over(col,hx('0A1F24'),S(.80,.97,q)*.92); col=over(col,hx('070B0E'),S(.42,.37,q)); c=over(c,col,S(1.03,.965,q))
    w=lambda cx,cy,rx,ry,t=0,e=.12:(lambda u,v:S(1+e,1-e,np.sqrt((u/rx)**2+(v/ry)**2)))((x-cx)*np.cos(t)+(y-cy)*np.sin(t),-(x-cx)*np.sin(t)+(y-cy)*np.cos(t)); c=over(c,[1,1,1],w(-.23,.29,.19,.215,.35)); c=over(c,[1,1,1],.92*w(.25,-.27,.085,.085)); c=over(c,[.86,1,.98],.50*w(.10,-.33,.17,.055,.30,.5)*S(1,.9,q)); return np.clip(c,0,1)
