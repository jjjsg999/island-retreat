# python pack_places.py folder public/room : turns the finished pictures of the terrace and the resting room into what the page loads.
# Each keeps its colours in three channels, and in the fourth, from half to full, how much the wind may stir it. Also the small pictures for the Room page, and the light that falls on the trainers.
import cv2, numpy as np, os, sys
D,O=sys.argv[1:3]; rd=lambda f: cv2.imread(f'{D}/{f}',cv2.IMREAD_UNCHANGED)
def grade(a,con,sat,gain=1.,bloom=0.):
    a=np.clip(a*gain,0,1); a=np.clip(a+con*(a-.42)*a*(1-a)*2.2,0,1)
    if bloom: b=cv2.GaussianBlur(np.clip(a-.66,0,1),(0,0),a.shape[0]/75); a=1-(1-a)*(1-b*bloom)
    g=a@np.array([.11,.59,.30],np.float32); return np.clip(g[...,None]+(a-g[...,None])*sat,0,1)
def mat_(a,k):
    "in the shade the mat takes on the blue of the sky, and would be the loudest thing in the picture: it is brought back to its own grey green"
    h,w=a.shape[:2]; far,half=(7.,np.tan(np.radians(19.5))) if k=='wide' else (8.4,np.tan(np.radians(10.75))*21/9); px=lambda x,y: ((x/((far+y)*half)*h+w)/2,(1.143/((far+y)*half)*h+h)/2)
    m=np.zeros((h,w),np.float32); cv2.fillPoly(m,[np.round(np.array([px(-1,-3.26),px(1,-3.26),px(1,-2.54),px(-1,-2.54)])*16).astype(np.int32)],1.,cv2.LINE_AA,4); m=cv2.GaussianBlur(m,(0,0),1.)[...,None]; g=(a@np.array([.20,.55,.25],np.float32))[...,None]; return a*(1-m)+(g*np.array([.93,1.0,.90],np.float32)*.86+a*.10)*m
LOOK={('terrace','day'):(.55,1.20,.95,.12),('terrace','night'):(.25,1.10,1.,.35),('rest','day'):(.45,1.14,1.05,.45),('rest','night'):(.20,1.08,1.05,.35)}
for name in ('terrace','rest'):
    p='' if name=='terrace' else 'r-'
    for k in ('wide','tall'):
        m=rd(f'{p}{k}-mask.png')
        for t in ('day','night'):
            a=rd(f'{p}{k}-{t}.png')
            if a is None: print('no',name,k,t); continue
            a=a[...,:3].astype(np.float32)/65535; a=grade(a,*LOOK[(name,t)]); a=mat_(a,k) if (name,t)==('terrace','day') else a; s=np.full(a.shape[:2],0,np.float32)
            if m is not None: s=cv2.resize(m[...,0].astype(np.float32)/65535,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA); s=np.clip(cv2.GaussianBlur(s,(0,0),5)*1.5,0,1)
            n=np.random.default_rng(1).uniform(-.5,.5,a.shape[:2])[...,None]; f=f'{O}/{name}-{k}-{t}.webp'; cv2.imwrite(f,np.dstack([np.clip(a*255+n+.5,0,255),128+127*s]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84 if t=='day' else 86]); print(f,a.shape,os.path.getsize(f)//1024,'kB')
    e=rd(f'{p}env-day.hdr')
    if e is not None: e=cv2.resize(e[...,::-1],(64,32),interpolation=cv2.INTER_AREA).astype(np.float32); print(name,'light',e.mean((0,1)),e.max()); e=np.minimum(e,6.); e*=np.array([.62,.56,.46]).mean()/max(e.mean(),1e-3) *np.array([1.10,1.,.80],np.float32) if name=='terrace' else 1.; np.roll(e[::-1],-16,axis=1).copy().tofile(f'{O}/env-{name}.bin')
# small pictures: the four rooms, by day and after dark
def small(im,f): h,w=im.shape[:2]; x=(w-int(h*16/9))//2; im=im[:,x:x+int(h*16/9)]; cv2.imwrite(f,cv2.resize(im,(400,225),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,80])
for name in ('terrace','rest'):
    for t in ('day','night'):
        a=cv2.imread(f'{O}/{name}-wide-{t}.webp')
        if a is not None: small(a,f'{O}/small-{name}-{t}.webp')
for s in ('summer','autumn'):
    for t in ('day','night'):
        f=f'/tmp/look-{s}-{"eve" if t=="night" else "day"}.png'
        if os.path.exists(f): small(cv2.imread(f),f'{O}/small-{s}-{t}.webp')
