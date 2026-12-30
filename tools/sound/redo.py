# redo.py : clean starts. Sentences that begin with an S can come out with a faint "uh" before it. This cuts that away.
# Run it after voice.py and before hear.py.
import json, os, numpy as np, soundfile as sf
L = json.load(open('lines.json'))
for who in L:
    for s, t in L[who]:
        if not t.lower().startswith('s'): continue
        f = f'wav/{who}/{s}.wav'; a, r = sf.read(f); n = int(r * .01); c = []
        for i in range(30):
            x = a[i * n:(i + 1) * n + n]; m = np.abs(np.fft.rfft(x * np.hanning(len(x)))); c.append((m * np.fft.rfftfreq(len(x), 1 / r)).sum() / (m.sum() + 1e-9))
        hiss = next((i for i in range(28) if c[i] > 4200 and c[i + 1] > 4200), None)
        if hiss and hiss > 2: a = a[(hiss - 1) * n:]; a[:240] *= np.linspace(0, 1, 240); sf.write(f, a, r); print(who, t[:40], hiss * 10, 'ms'); g = f[:-3] + 'json'; cut = (hiss - 1) * n / r; os.path.exists(g) and json.dump([[p, x - cut, y - cut] for p, x, y in json.load(open(g))], open(g, 'w'))
