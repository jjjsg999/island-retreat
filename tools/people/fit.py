# fit.py out/woman.body woman : measures a new head, and prints the FIT line for cast.py.
# The places on the head where hands rest were made for the first trainers. Their heads, as shares of the body height, are kept here.
import json,struct,sys,numpy as np
FIRST={'woman':dict(top=.0944,back=-.0892,front=.0540,side=.0501),'man':dict(top=.1081,back=-.0694,front=.0613,side=.0563)}[sys.argv[2]]
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[4:8])[0]; h=json.loads(b[8:8+n]); J={x[0]:np.array(x[2]) for x in h['bones']}; H=J['head'][1]+.16
o,c,t=h['parts']['head']['pos']; P=(np.frombuffer(b,np.int16,c,8+n+o).reshape(-1,4)[:,:3]/25000+[0,1,0]-J['head'])/H; P=P[P[:,1]>0]; up=P[P[:,1]>.03]
new=dict(top=P[:,1].max(),back=up[:,2].min(),front=up[(abs(up[:,0])<.02)&(up[:,1]>.055)][:,2].max(),side=np.abs(up[up[:,1]>.045][:,0]).max()); a=FIRST; sz=(new['front']-new['back'])/(a['front']-a['back'])
print('head',{k:round(float(v),4) for k,v in new.items()}); print('FIT',[round(float(x),4) for x in (new['side']/a['side']*.97,new['top']/a['top']*.965,sz,0,0,new['back']-a['back']*sz)])
