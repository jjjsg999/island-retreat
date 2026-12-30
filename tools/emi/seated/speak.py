# speak.py: Sayo's mouth, for both of her figures, which share one head. ../mouth.py does the work; here is only where her lips meet, and what on her head is skin.
import numpy as np; from mouth import make
LINE=[(-.0157,1.4563),(-.0129,1.4543),(-.0064,1.4529),(0,1.4511),(.0057,1.4487),(.0089,1.4480),(.0129,1.4479),(.0171,1.4464),(.0229,1.4443),(.0271,1.4434),(.0296,1.4430)]   # in metres, before she is set down on the floor
def speak(head,J,IX,tex):
    Z=len(tex); U=head['U']; col=tex[np.clip((U[:,1]*Z).astype(int),0,Z-1),np.clip((U[:,0]*Z).astype(int),0,Z-1)]; lum=col.mean(1); warm=col[:,0]-col[:,2]; sk=((lum>.33)&(warm>.075)|(np.linalg.norm(head['P']-[.0085,1.4485,.115],axis=1)<.035)).astype(float)
    c,T,D,ins=make({k:v for k,v in head.items() if k!='I'},head['I'],LINE,sk,J,IX); c['I']=T; c['mouth']=D; ins['breath']=ins['P']*0; ins['blink']=ins['P']*0; return c,ins
