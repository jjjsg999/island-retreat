# python pack_near.py folder public/room : the pictures of the four places as they are seen from beside the futon (near.py), after dark, for what the lying guide leads.
# The resting room and the terrace are graded as in pack_places.py. The garden rooms are put together as room.js does it: the garden outside, the room over it, and the light of the paper lantern.
# The fourth channel says, from half to full, how much the wind may stir a place.
import cv2, numpy as np, os, sys, re
D, O = sys.argv[1:3]; NEAR = {'wide': dict(eye=(.072, .497, 4.75), tx=.616, ty=.28, cy=-.04), 'tall': dict(eye=(.068, .470, 4.75), tx=.1886, ty=.44, cy=-.135)}; VIEW = {'wide': (7., np.tan(np.radians(19.5)) * 2.2, np.tan(np.radians(19.5))), 'tall': (8.4, np.tan(np.radians(10.75)), np.tan(np.radians(10.75)) * 21 / 9)}; EYE, LAMP, NIGHT = 1.15, (.66, .22, 2.74), .82
rd = lambda f: (lambda a: None if a is None else a.astype(np.float32) / 65535)(cv2.imread(f'{D}/{f}', cv2.IMREAD_UNCHANGED)); mix = lambda a, b, t: a + (b - a) * t; S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def grade(a, con, sat, gain=1., bloom=0.):
    a = np.clip(a * gain, 0, 1); a = np.clip(a + con * (a - .42) * a * (1 - a) * 2.2, 0, 1); b = cv2.GaussianBlur(np.clip(a - .66, 0, 1), (0, 0), a.shape[0] / 75); a = 1 - (1 - a) * (1 - b * bloom); g = a @ np.array([.11, .59, .30], np.float32); return np.clip(g[..., None] + (a - g[..., None]) * sat, 0, 1)
def disc(a, r): k = np.zeros((2 * int(r) + 3,) * 2, np.float32); cv2.circle(k, (int(r) + 1,) * 2, int(round(r)), 1, -1, cv2.LINE_AA); return cv2.filter2D(a, -1, k / k.sum(), borderType=cv2.BORDER_REPLICATE)
def garden_room(s, k):
    r = rd(f'{s}-{k}.png')
    if r is None: return None
    n = NEAR[k]; ex, ey, ez = n['eye']; h, w = r.shape[:2]; Dz, vx, vy = VIEW[k]; a, b = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); a, b = a * n['tx'], n['cy'] + b * n['ty']; g = cv2.imread(f'{O}/garden-{s}.webp').astype(np.float32) / 255; H, W = g.shape[:2]; gh = np.tan(.21) * 11
    X, Y = ex + a * (ez + 4), ey + b * (ez + 4); out = cv2.remap(g, ((X / (gh * 2000 / 930) * .5 + .5) * W - .5).astype(np.float32), ((.5 - (Y - EYE) / gh * .5) * H - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); out = np.clip(disc(out, .016 * .62 / n['ty'] / 4 * h), 0, 1)
    q = lambda a, b: np.stack([(ex + a * ez) / Dz / vx, ((ey - EYE) + b * ez) / Dz / vy], -1); lamp = q((LAMP[0] - ex) / (ez - LAMP[2]), (LAMP[1] - ey) / (ez - LAMP[2])); l = (q(a, b) - lamp) * [1.15, .95]; d = (l ** 2).sum(-1)[..., None]; glow, wide = np.exp(-d * 1.9), np.exp(-d * .55); room, al = r[..., 2::-1], r[..., 3:]; out = out[..., ::-1]
    c = mix(out, room, al); wood = mix(room, (room @ np.array([.3, .55, .15]))[..., None] * [1.12, 1., .84], .42); in_ = np.maximum(wood, 0) ** 1.12 * (np.array([.070, .062, .078]) + np.array([.92, .60, .33]) * glow * .80 + np.array([.40, .26, .16]) * wide * .55); far = np.maximum(out, 0) ** 1.35 * [.055, .095, .19]; c = mix(c, mix(far, in_, al), NIGHT); return np.clip(c[..., ::-1], 0, 1).astype(np.float32), (1 - al[..., 0]) * S(-.12, .10, b).astype(np.float32) * .8
LOOK = {'terrace': (.25, 1.10, 1., .35), 'rest': (.20, 1.08, 1.05, .35)}
for name in ('rest', 'terrace', 'summer', 'autumn'):
    for k in ('wide', 'tall'):
        if name in LOOK:
            a = rd(f'{name}-{k}.png'); m = rd(f'{name}-{k}-mask.png')
            if a is None: print('no', name, k); continue
            a = grade(a[..., :3], *LOOK[name]); s = np.zeros(a.shape[:2], np.float32) if m is None else np.clip(cv2.GaussianBlur(cv2.resize(m[..., 0], a.shape[1::-1], interpolation=cv2.INTER_LINEAR), (0, 0), 9) * 1.4, 0, 1)
        else:
            t = garden_room(name, k)
            if t is None: print('no', name, k); continue
            a, s = t
        n = np.random.default_rng(1).uniform(-.5, .5, a.shape[:2])[..., None]; f = f'{O}/near-{name}-{k}.webp'; cv2.imwrite(f, np.dstack([np.clip(a * 255 + n + .5, 0, 255), 128 + 127 * s]).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88]); print(f, a.shape, os.path.getsize(f) // 1024, 'kB')
