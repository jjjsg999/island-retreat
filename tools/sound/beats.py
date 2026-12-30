# beats.py wavfolder publicfolder lines.json [voice ...]: which words of a sentence carry weight, where its parts end, and in what mood it is said, so that the whole face can go with the voice. Run it after lips.py, which leaves the times of the sounds beside each recording.
# Written down for each sentence as: a letter for the mood (w warm, p plain, c caring, q a question), then three signs for every beat: the time in fiftieths of a second as two signs (base 36), and its weight, 1 to 9. A part of the sentence that ends has the weight 0.
import difflib, json, os, re, sys, numpy as np, soundfile as sf
wav, pub, lines = sys.argv[1:4]; L = json.load(open(lines)); D36 = '0123456789abcdefghijklmnopqrstuvwxyz'; EARLY = .075; VOWEL = set('aɑɒæʌəɐɛeɪᵻiɔoʊuɜɚɝAIOWYQ')
WARM = r'\b(hello|good evening|good morning|good night|thank you|well done|you did well|still awake|not a mistake|good for you|for yourself|doing better|lovely|that is enough|i am sayo|keep you company|stay here with me|with me|i will be here|enjoy|all right|gently|kind|kindness|just like that|yes|park|good is enough|rest\.|small is fine|done enough|go gently)\b'
CARE = r'\b(sorry|doctor|please|apnoea|snoring|toilet|legs that will not|pain|afraid|very human|guilt|wide awake, it can help)\b'
def mood(t):
    s = t.lower()
    if t.strip().endswith('?'): return 'q'
    if re.search(CARE, s): return 'c'
    if re.search(WARM, s): return 'w'
    return 'p'
def spread(code):
    "a sentence of lips.json as letters, and the time at which each begins"
    l = [code[i] for i in range(0, len(code), 2)]; return l, np.r_[0, np.cumsum([D36.index(code[i + 1]) for i in range(0, len(code), 2)])] / 40
CLASS = {**dict.fromkeys('mbp', 'M'), **dict.fromkeys('fv', 'F'), **dict.fromkeys('tdnɾʔ', 'T'), **dict.fromkeys('sz', 'S'), **dict.fromkeys('θð', 'H'), 'l': 'L', **dict.fromkeys('ʃʒʧʤ', 'C'), **dict.fromkeys('ɹrɝ', 'R'), **dict.fromkeys('kɡgŋxh', 'K'), 'w': 'W', 'ʍ': 'W', 'j': 'J', **dict.fromkeys('aɑɒ', 'a'), 'æ': 'x', **dict.fromkeys('ʌəɐ', 'u'), **dict.fromkeys('ɛe', 'e'), **dict.fromkeys('ɪᵻ', 'y'), 'i': 'i', 'ɔ': 'o', 'o': 'o', 'ʊ': 'q', 'u': 'w', **dict.fromkeys('ɜɚ', 'r')}
def fit(T, code):
    "the notes laid over the times that the mouth goes by: those were measured on the recording itself"
    l, t = spread(code); n = [(CLASS[p], a) for p, a, z in T if p in CLASS]; A = [x for x, _ in n]; k = [i for i, x in enumerate(l) if x not in ' _']; m = difflib.SequenceMatcher(None, A, [l[i] for i in k], False).get_matching_blocks(); X = [n[b.a + j][1] for b in m for j in range(b.size)]; Y = [t[k[b.b + j]] for b in m for j in range(b.size)]
    if len(X) < 3: return T, 9.
    X, Y = np.array(X), np.array(Y); g = lambda v: float(np.interp(v, X, Y)) + (min(0, v - X[0]) + max(0, v - X[-1])); return [[p, g(a), g(z)] for p, a, z in T], float(np.abs(X - Y).max())
def pitch(x, r):
    "the pitch of a short piece of voice, or 0"
    n = len(x); x = (x - x.mean()) * np.hanning(n); c = np.fft.irfft(np.abs(np.fft.rfft(x, 4 * n)) ** 2)[:n]; a, b = int(r / 420), min(n - 1, int(r / 95)); 
    if b <= a + 2 or c[0] <= 0: return 0.
    j = a + int(np.argmax(c[a:b])); return r / j if c[j] / c[0] > .28 else 0.
for who in sys.argv[4:] or ['sayo']:
    out = {}; per = []; moods = {}; moved = []; lips = json.load(open(f'{pub}/sound/{who}/lips.json'))
    for s, text in L[who]:
        b, r = sf.read(f'{wav}/{who}/{s}.wav'); T = [[p, a - EARLY, z - EARLY] for p, a, z in json.load(open(f'{wav}/{who}/{s}.json'))]; T, far = fit(T, lips[s]); moved.append(far); end = len(b) / r; hits = []; stops = []
        for i, (p, a, z) in enumerate(T):
            if p == 'ˈ':
                v = next((x for x in T[i + 1:i + 4] if x[0] in VOWEL), None)
                if not v: continue
                a, z = max(0, v[1]), min(end, v[2] + .05); x = b[int(a * r):int(z * r)]
                if len(x) < 400: continue
                w = int(.045 * r); f = [pitch(x[k:k + w], r) for k in range(0, max(1, len(x) - w), int(.012 * r))]; f = [q for q in f if q]; hits.append([(a + z) / 2, 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6), 12 * np.log2(np.median(f)) if f else np.nan, z - a])
            elif p in '.!?,;:—…' and hits and (not stops or T[i][1] - stops[-1] > .6): stops.append(max(hits[-1][0] + .1, a))
        if not hits: out[s] = mood(text); continue
        h = np.array(hits); med = np.nanmedian(h[:, 2]) if (~np.isnan(h[:, 2])).any() else 0; h[:, 2] = np.where(np.isnan(h[:, 2]), med, h[:, 2]); z = lambda v: (v - v.mean()) / (v.std() + .6); w = z(h[:, 1]) * .8 + z(h[:, 2]) * 1. + z(h[:, 3] * 40) * .5; w[0] += .35   # loud, high and long: that is how a voice leans on a word
        keep = []
        for i in np.argsort(-w):
            if len(keep) >= max(1, round(end / 1.25)) or keep and w[i] < -.35: break
            if all(abs(h[i, 0] - h[j, 0]) > .5 for j in keep): keep.append(i)
        k = np.array(sorted(keep)); g = np.clip(np.round(4 + 2.3 * w[k]), 1, 9).astype(int); beats = [(h[i, 0], int(q)) for i, q in zip(k, g)] + [(t, 0) for t in stops if t < end - .15]; o = mood(text)
        for t, q in sorted(beats): n = int(round(t * 50)); o += D36[n // 36] + D36[n % 36] + str(q)
        out[s] = o; per.append(len(k) / end); moods[o[0]] = moods.get(o[0], 0) + 1
    f = f'{pub}/sound/{who}/beats.json'; json.dump(out, open(f, 'w'), separators=(',', ':')); print(who, len(out), 'sentences', os.path.getsize(f), 'bytes, beats a second', np.mean(per).round(2), moods, 'notes moved by more than .06 s:', sum(x > .06 for x in moved), 'most', max(moved))
