# lips.py wavfolder publicfolder lines.json [voice ...]: which sound of a sentence is spoken when, so that the mouth can follow. Run it after pack.py.
# voice.py notes the times beside each recording. Where there is no note, the sentence is spoken once more and laid over its recording to find where that begins.
# Written down as pairs: a letter for the shape of the mouth (see public/js/lips.js) and a length in fortieths of a second, 0 to 9 and a to z.
import json, os, sys, numpy as np, soundfile as sf
from scipy.signal import fftconvolve
wav, pub, lines = sys.argv[1:4]; L = json.load(open(lines)); from voices import V, model
k = None; D36 = '0123456789abcdefghijklmnopqrstuvwxyz'
CLASS = {**dict.fromkeys('mbp', 'M'), **dict.fromkeys('fv', 'F'), **dict.fromkeys('tdnɾʔ', 'T'), **dict.fromkeys('sz', 'S'), **dict.fromkeys('θð', 'H'), 'l': 'L', **dict.fromkeys('ʃʒʧʤ', 'C'), **dict.fromkeys('ɹrɝ', 'R'), **dict.fromkeys('kɡgŋxh', 'K'), 'w': 'W', 'ʍ': 'W', 'j': 'J',
         **dict.fromkeys('aɑɒ', 'a'), 'æ': 'x', **dict.fromkeys('ʌəɐ', 'u'), **dict.fromkeys('ɛe', 'e'), **dict.fromkeys('ɪᵻ', 'y'), 'i': 'i', 'ɔ': 'o', 'o': 'o', 'ʊ': 'q', 'u': 'w', **dict.fromkeys('ɜɚ', 'r')}
EARLY = .075   # what the model notes is three steps late: measured against the hiss of s and sh, and against the vowels
odd = {}
for who in sys.argv[4:] or ['sayo']:
    out = {}; bad = []
    for s, text in L[who]:
        b, r = sf.read(f'{wav}/{who}/{s}.wav'); n = len(b); note = f'{wav}/{who}/{s}.json'
        if not os.path.exists(note):
            k = k or model(); v, lang, sp = V[who](k); a, _, T = k.create_timed(text, voice=v, speed=sp, lang=lang); a = np.asarray(a, float); a_ = np.r_[np.zeros(2400), a, np.zeros(max(0, n - len(a)) + 2400)]
            c = fftconvolve(a_, b[::-1], 'valid'); e = np.sqrt(np.maximum(np.convolve(a_ ** 2, np.ones(n), 'valid'), 1e-9) * (b ** 2).sum()); j = int(np.argmax(c / e)); fit = (c / e)[j]; off = (j - 2400) / r
            if fit < .9: bad.append((round(float(fit), 2), text[:50]))
            json.dump([[x.phoneme, x.start - off, x.end - off] for x in T], open(note, 'w'))
        T = json.load(open(note))
        ev = []   # (start, end, letter), marks for stress and length go to the sound that they belong to
        for x in T:
            p, t0, t1 = x[0], x[1] - EARLY, x[2] - EARLY
            if p in 'ˈˌ': ev.append([t0, t1, '>'])
            elif p == 'ː': ev and ev[-1].__setitem__(1, t1)
            elif p in CLASS: ev.append([t0, t1, CLASS[p]])
            elif p == ' ' : ev.append([t0, t1, ' '])
            else:
                ev.append([t0, t1, '_']); odd[p] = odd.get(p, 0) + 1
        for i in range(len(ev) - 2, -1, -1):
            if ev[i][2] == '>': ev[i][2] = ev[i + 1][2]
        o = ''; now = 0
        def put(l, upto):
            global o, now
            d = max(0, round(upto * 40) - now); now += d
            while d > 0: q = min(d, 35); o += l + D36[q]; d -= q
        for t0, t1, l in ev:
            if t1 <= 0: continue
            if round(t0 * 40) > now: put('_', t0)
            put(l, min(t1, n / r))
        while True:   # the same letter twice in a row is one
            q = [(o[i], D36.index(o[i + 1])) for i in range(0, len(o), 2)]; i = next((i for i in range(len(q) - 1) if q[i][0] == q[i + 1][0] and q[i][1] + q[i + 1][1] < 36), None)
            if i is None: break
            q[i:i + 2] = [(q[i][0], q[i][1] + q[i + 1][1])]; o = ''.join(l + D36[d] for l, d in q)
        out[s] = o
    f = f'{pub}/sound/{who}/lips.json'; json.dump(out, open(f, 'w'), separators=(',', ':')); print(who, len(out), 'sentences', os.path.getsize(f), 'bytes; poor fit:', bad[:8], len(bad))
print('marks without a shape', odd)
