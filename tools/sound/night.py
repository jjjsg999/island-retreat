# night.py wavfolder publicfolder scripts.json : the stream after dark, without birds, and the recordings of the night voice.
# They are whole recordings, not single sentences, so that a phone goes on playing them when its screen is off. The voice grows quieter, and the water fades to silence by itself.
# scripts.json comes from: node tools/sound/scripts.mjs scripts.json
import json, sys, os, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
wav, pub, scripts = sys.argv[1:4]; SR = 32000; os.makedirs(f'{pub}/sound/night', exist_ok=True)
def stream(sec=64, over=6, seed=8):
    n = (sec + over) * SR; t = np.arange(n) / SR; q = np.random.default_rng(seed); amb = np.zeros((n, 2))
    slow = lambda f, s: (lambda z: (z - z.min()) / (z.max() - z.min()))(np.interp(t, np.arange(int(n / SR * f) + 3) / f, np.random.default_rng(s).normal(size=int(n / SR * f) + 3)))
    for c in (0, 1):
        w = np.random.default_rng(40 + c).normal(size=n)
        for lo, hi, g, s in ((180, 520, .62, 1), (520, 1200, .34, 2), (1200, 2600, .10, 3), (2600, 5200, .022, 4)): amb[:, c] += sosfilt(butter(2, [lo, hi], 'bp', fs=SR, output='sos'), w) * g * (.68 + .32 * slow(.7 + s * .25, s * 7 + c))
        amb[:, c] += sosfilt(butter(2, [60, 220], 'bp', fs=SR, output='sos'), w) * .7 * slow(.10, 44) ** 2
    for _ in range(260):
        a = q.uniform(0, n / SR - .2); f = q.uniform(300, 820); d = q.uniform(.03, .08); k = np.arange(int(d * SR)) / SR; s = np.sin(2 * np.pi * (f * k + f * q.uniform(1., 2.6) * k * k)) * np.sin(np.pi * k / d) ** 2 * q.uniform(.01, .045); i = int(a * SR); p = q.uniform(.3, .7); amb[i:i + len(s), 0] += s * (1 - p); amb[i:i + len(s), 1] += s * p
    F = over * SR; S = sec * SR; w = np.linspace(0, 1, F)[:, None]; o = amb[:S].copy(); o[:F] = amb[:F] * np.sqrt(w) + amb[S:S + F] * np.sqrt(1 - w); return o / np.sqrt((o ** 2).mean()) * .040
def mp3(x, f, rate): sf.write('/tmp/night.wav', x, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/night.wav', '-c:a', 'libmp3lame', '-b:a', rate, f], check=True)
water = stream(); mp3(water, f'{pub}/sound/night.mp3', '64k')
# a small, soft room around the voice
r = np.random.default_rng(3); tt = np.arange(int(.9 * SR)) / SR; room = sosfilt(butter(1, [250, 3000], 'bp', fs=SR, output='sos'), r.normal(size=(len(tt), 2)) * np.exp(-tt / .20)[:, None], axis=0); room /= np.sqrt((room ** 2).sum(0))
def said(name):
    a, sr = sf.read(f'{wav}/night/{name}.wav'); return resample_poly(a, SR, sr)
out = {}
for key, s in json.load(open(scripts)).items():
    lead = 3.5; at = lead; put = []
    for name, gap in s['lines']: v = said(name); put.append((at, v)); at += len(v) / SR + gap
    total = at + s['tail']; n = int(total * SR); x = np.zeros((n, 2)); last = put[-1][0]
    for t0, v in put: i = int(t0 * SR); g = 1 - .42 * (t0 / last) ** .8; x[i:i + len(v)] += (v * g)[:, None]
    wet = np.stack([fftconvolve(x[:, c], room[:, c])[:n] for c in (0, 1)], 1); x = x * .92 + wet * .10
    w = np.tile(water, (n // len(water) + 1, 1))[:n]; t = np.arange(n) / SR; env = np.minimum(1, t / 5) * np.interp(t, [0, at + 20, total - 4, total], [1, 1, .03, 0]); x += w * env[:, None]
    pk = np.abs(x).max(); x = np.tanh(x * 1.1) / 1.1; mp3(x, f'{pub}/sound/night/{key}.mp3', '48k'); out[key] = [round(total), round(at)]; print(key, round(total / 60, 1), 'minutes, voice until', round(at / 60, 1), 'peak', pk.round(2), os.path.getsize(f'{pub}/sound/night/{key}.mp3') // 1024, 'KB')
json.dump(out, open('/tmp/night.json', 'w'))
