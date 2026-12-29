import json,numpy as np,soundfile as sf,sys,os,subprocess,time
from kokoro_onnx import Kokoro
from scipy.signal import butter,sosfiltfilt
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin'); L=json.load(open('lines.json'))
# Sayo's voice is a softer, slower blend: half of Hana's voice and half of a hushed one
soft=k.get_voice_style('af_heart')*.52+k.get_voice_style('af_nicole')*.48
V={'woman':('af_heart','en-us',.84),'man':('am_michael','en-us',.86),'sayo':(soft,'en-us',.80),'night':(soft,'en-us',.74)}
for who,(v,lang,sp) in V.items():
    d=f'wav/{who}'; os.makedirs(d,exist_ok=True); t=time.time()
    for s,text in L[who]:
        f=f'{d}/{s}.wav'
        if os.path.exists(f): continue
        a,r=k.create(text,voice=v,speed=sp,lang=lang); a=np.asarray(a,float); a=sosfiltfilt(butter(2,70,'hp',fs=r,output='sos'),a)
        e=np.convolve(np.abs(a),np.ones(240)/240,'same'); i=np.where(e>.006)[0]; a=a[max(0,i[0]-900):i[-1]+3600]; n=min(len(a)//3,1200); a[-n:]*=np.linspace(1,0,n)**2; a[:240]*=np.linspace(0,1,240)
        lvl=np.sqrt((a[np.abs(a)>.01]**2).mean()); a*=.085/lvl; pk=np.abs(a).max(); a=a if pk<.95 else a*.95/pk; sf.write(f,a,r)
    print(who,time.time()-t)
