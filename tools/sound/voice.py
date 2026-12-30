# voice.py : speaks every sentence of lines.json that has no recording yet, and notes beside it when each sound is spoken (for lips.py). Run it in the folder with the voice model.
import json, os, sys, time, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
from voices import V, model
k = model(); L = json.load(open('lines.json'))
for who in sys.argv[1:] or V:
    v, lang, sp = V[who](k); d = f'wav/{who}'; os.makedirs(d, exist_ok=True); t = time.time()
    for s, text in L[who]:
        f = f'{d}/{s}.wav'
        if os.path.exists(f): continue
        a, r, T = k.create_timed(text, voice=v, speed=sp, lang=lang); a = np.asarray(a, float); a = sosfiltfilt(butter(2, 70, 'hp', fs=r, output='sos'), a)
        e = np.convolve(np.abs(a), np.ones(240) / 240, 'same'); i = np.where(e > .006)[0]; i0 = max(0, i[0] - 900); a = a[i0:i[-1] + 3600]; n = min(len(a) // 3, 1200); a[-n:] *= np.linspace(1, 0, n) ** 2; a[:240] *= np.linspace(0, 1, 240)
        lvl = np.sqrt((a[np.abs(a) > .01] ** 2).mean()); a *= .085 / lvl; pk = np.abs(a).max(); a = a if pk < .95 else a * .95 / pk; sf.write(f, a, r); json.dump([[x.phoneme, x.start - i0 / r, x.end - i0 / r] for x in T], open(f'{d}/{s}.json', 'w'))
    print(who, round(time.time() - t), 's', flush=True)
