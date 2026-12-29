# muscle.py: the build of a top athlete, muscle by muscle. Each one is a soft swelling (or a groove) at a place along a limb and round it.
from lib import *
def frame(P,a,b):
    "how far along the limb from a to b (0 to 1), the angle round it in degrees (0 front, 90 outside, 180 back, -90 inside) and the distance from its middle line"
    u=b-a; l=np.linalg.norm(u); u=u/l; f=np.array([0,0,1.])-u*u[2]; f/=np.linalg.norm(f); o=np.cross(f,u); o*=np.sign(o[0]) if abs(o[0])>.05 else 1; d=P-a; t=d@u/l; d=d-(d@u)[...,None]*u; return t,np.degrees(np.arctan2(d@o,d@f)),np.linalg.norm(d,axis=-1)
def turn(x,at): return (x-at+180)%360-180
def bump(t,t0,lo,hi,a,a0,w): d=t-t0; return np.exp(-(d/np.where(d<0,lo,hi))**2-(turn(a,a0)/w)**2)
# (along, reach up, reach down, round, width, height in mm). A minus height is a groove.
THIGH=[(.42,.24,.28,4,24,5.0),(.52,.28,.24,60,34,11.0),(.78,.15,.080,-46,28,13.0),(.80,.13,.08,48,24,5.0),(.60,.22,.17,29,7,-3.0),(.68,.16,.12,-19,7,-2.8),(.50,.25,.24,172,30,5.5),(.55,.24,.24,-152,20,3.5),(.60,.25,.22,102,11,-2.6),(.25,.14,.16,-88,26,2.5),(.93,.05,.05,62,20,-2.4),(.93,.05,.05,-70,20,-2.0)]
SHANK=[(.26,.13,.15,-140,34,10.5),(.22,.12,.13,142,32,9.0),(.27,.13,.12,180,9,-2.6),(.47,.05,.07,-160,30,-2.6),(.44,.05,.07,155,28,-2.4),(.50,.12,.16,100,22,2.6),(.52,.12,.16,-108,20,2.4),(.28,.14,.20,34,20,2.6),(.36,.2,.25,64,8,-1.4),(.84,.14,.10,0,400,-1.6),(.80,.14,.10,130,16,-2.4),(.80,.14,.10,-130,16,-2.4)]
UPPER=[(.14,.16,.17,95,42,6.0),(.14,.15,.15,30,30,3.5),(.14,.15,.15,160,30,3.2),(.44,.06,.05,92,24,-2.8),(.60,.19,.17,2,34,7.5),(.42,.18,.20,140,26,6.5),(.52,.22,.20,-150,28,4.5),(.62,.18,.18,78,12,-2.4),(.64,.18,.18,-70,12,-2.2),(.74,.08,.10,172,14,-2.0),(.93,.05,.05,0,60,-1.5)]
FORE=[(.17,.16,.18,48,32,6.5),(.22,.14,.20,-42,34,5.5),(.24,.14,.22,140,30,3.2),(.26,.15,.22,4,9,-1.8),(.30,.15,.22,94,9,-1.6),(.80,.2,.12,0,400,-1.2)]
def relief(P,N,J,part,k=1.):
    "how much each point moves outwards, in metres. part: how much of the point belongs to the trunk, the arms and the legs"
    Q_=P*[1,1,1]; Q_=Q_.copy(); Q_[...,0]=np.abs(Q_[...,0]); j=lambda n: J[n+'.L']; h=np.zeros(P.shape[:-1])
    def limb(a,b,L,m,lo,hi):
        t,g,_=frame(Q_,a,b); r=sum(z*bump(t,c,u,d,g,at,w) for c,u,d,at,w,z in L); return r*m*S(lo-.06,lo+.02,t)*S(hi+.06,hi-.02,t)
    h+=limb(j('upperleg01'),j('lowerleg01'),THIGH,part['leg'],.10,1.02); h+=limb(j('lowerleg01'),j('foot'),SHANK,part['leg'],-.02,.97); h+=limb(j('upperarm01'),j('lowerarm01'),UPPER,part['arm'],-.22,1.0); h+=limb(j('lowerarm01'),j('wrist'),FORE,part['arm'],0.,.97)
    # the trunk, seen from the front, from the back and from above
    x,y,z=Q_[...,0],Q_[...,1],Q_[...,2]; fr=S(.05,.50,N[...,2]); bk=S(-.05,-.50,N[...,2]); up=S(.35,.8,N[...,1]); sh=j('upperarm01'); nk=J['neck01']; na=J['spine04'][1]+.02; sx=sh[0]; g=lambda cx,cy,rx,ry,p=2: np.exp(-np.abs((x-cx)/rx)**p-np.abs((y-cy)/ry)**p); line=lambda d,w: np.exp(-(d/w)**2)
    pec=sh[1]-.070; low=pec-.060+.62*np.maximum(x-sx*.46,0)+.20*np.maximum(sx*.30-x,0)   # the lower edge of the chest, higher at the arm
    T_=fr*(8.5*g(sx*.50,pec-.006,sx*.44,.052,2.4)*S(low-.006,low+.012,y)-3.0*line(y-low+.004,.011)*S(.010,.035,x)*S(sx*1.02,sx*.80,x)-3.0*line(x,.0105)*S(pec-.075,pec-.03,y)*S(nk[1]-.03,nk[1]-.08,y)-1.8*line(y-(sh[1]+.004-.10*x),.008)*S(.02,.05,x)*S(sx*.95,sx*.7,x)*0)
    ab0,ab1=na-.085,pec-.075; ab=S(ab0-.03,ab0+.015,y)*S(ab1+.015,ab1-.015,y); t=np.clip((y-na)/.12,-1,1); wa=.058+.016*t-.010*np.clip(-t,0,1)
    T_=T_+fr*ab*(-2.6*line(x,.010)-3.2*line(x-wa,.0125))
    for r,hh in ((na+.110,.025),(na+.057,.026),(na+.002,.028),(na-.062,.036)): T_=T_+fr*ab*3.0*np.exp(-np.abs((x-wa*.53)/(wa*.43))**3.2-np.abs((y-r-.10*(x-.03))/hh)**3.6)
    for i in range(4): cy=pec-.088-.027*i; T_=T_+(fr+.5*(1-fr-bk))*2.6*np.exp(-((x-(sx*.80-.006*i))/.024)**2-((y-cy-.55*(x-sx*.80))/.0095)**2)   # the ribs' muscle at the side
    T_=T_-fr*3.2*line(x-(.074+.85*np.clip(y-(na-.10),0,.2)),.013)*S(na-.14,na-.10,y)*S(na-.005,na-.05,y)   # the line from the hip inwards
    T_=T_+bk*(-4.0*line(x,.013)*S(na-.06,na,y)*S(nk[1],nk[1]-.05,y)+4.2*g(.036,na+.03,.022,.09)+7.0*g(sx*.62,sh[1]-.175,sx*.36,.080)+4.2*g(sx*.34,sh[1]-.02,sx*.30,.05)-1.5*g(sx*.46,sh[1]-.100,sx*.15,.070)+3.0*g(sx*.80,sh[1]-.05,sx*.20,.035))
    side=1-fr-bk; T_=T_+np.clip(side+.4*bk,0,1)*5.0*g(sx*.92,sh[1]-.160,.05,.080)*(x>sx*.55)   # the widest part of the back, seen from the front
    h+=T_*part['trunk']; return h*k/1000

def collar(P,N,J):
    "collarbones, the hollows above them, the notch of the throat and the two cords of the neck, in mm. For the fine relief and the painting"
    x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x); c=J['clavicle.L'][1]; f=S(-.05,.25,N[...,2])*S(-.01,.02,z)
    d,t,s=dist(ax*1000,(y-c)*1000,[(15,5),(38,12),(68,21),(98,29),(130,31)]); up=(y-c)*1000-np.interp(ax*1000,[15,38,68,98,130],[5,12,21,29,31]); k=S(0,.10,t)*S(1,.80,t)
    h=1.9*np.exp(-(d/5.2)**2)*k+1.1*np.exp(-(((ax*1000-17)/8)**2+((y-c)*1000-5)**2/36)); h-=2.3*np.exp(-((up-14)/8.5)**2)*S(26,48,ax*1000)*S(118,88,ax*1000)+.9*np.exp(-((up+13)/8)**2)*S(30,60,ax*1000)*S(135,110,ax*1000); h-=2.6*np.exp(-((x*1000/8)**2+(((y-c)*1000-15)/9)**2))
    d,t,_=dist(ax*1000,(y-c)*1000,[(11,10),(18,34),(31,66),(47,104)]); h+=1.7*np.exp(-(d/6.)**2)*S(1.,.6,t)*S(-.0,.10,t)-.8*np.exp(-((d-11)/6)**2)*S(.9,.4,t)*(ax*1000>14)
    return (h*f).astype(np.float32)
