# alive.py folder out [who ...]: a face that lives, for both of Sayo's figures, for Grace and for Naomi (shapes only: see naomi()). It works on the finished files (…/sayo.body, …/sayo-stand.body, …/grace.body and the pictures …/sayo-head_color.webp, …/grace-head_color.webp in folder), so every point that was there stays where it was.
# 1. Mends the fine gaps round her eyes, where the net had been made finer on one side only.
# 2. Takes the front of the head out as a part of its own, "face", with new shapes: smileL, smileR, cheek, browL, browR, tender, press (the lips press together) and swallow (in her throat). L and R are her own left and right.
# 3. Paints three small pictures of her own eyes, so that body.js can turn them: what is eye and how shaded it is, the white, and the iris.
# Grace was supplied with a wide smile. calm.py gives her a calm face beside it, so that the smile can come and go.
# All places on the face are in tenths of a millimetre, measured on her face held level, from a point between her eyes (EC).
import sys, json, struct, gzip, os, numpy as np, cv2; from scipy.spatial import cKDTree; from scipy import sparse
SRC, OUT = sys.argv[1:3]
def level(roll, at):
    global RL, EC, ex, ey; RL = np.radians(roll); EC = np.array(at); ex = np.array([np.cos(RL), -np.sin(RL)]); ey = np.array([np.sin(RL), np.cos(RL)])
level(16.5, [.022, 1.517]); DOWN = dict(zip(('sayo', 'sayo-stand'), (.72004, 0.)))   # how much lower the seated head is
FRONT, LIDS, RIM = 380, (-306, 349), 0;   # RIM: how broad the dark line along the edge of the upper lid is, which must not be stretched when the lid comes down
DT = dict(float32=np.float32, int8=np.int8, uint8=np.uint8, int16=np.int16, uint16=np.uint16); S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); SHAPES = ('smileL', 'smileR', 'cheek', 'browL', 'browR', 'tender', 'press', 'swallow')
def read(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; B = b[8 + n:]; H = json.loads(b[8:8 + n]); return H, {k: {m: (np.frombuffer(B, DT[v[2]], v[1], v[0]).copy() if isinstance(v, list) else v) for m, v in d.items()} for k, d in H['parts'].items()}
def write(f, H, P):
    blob = b''; parts = {}
    for k, d in P.items():
        parts[k] = {}
        for m, a in d.items():
            if not isinstance(a, np.ndarray): parts[k][m] = a; continue
            parts[k][m] = [len(blob), int(a.size), str(a.dtype)]; blob += a.tobytes(); blob += b'\0' * ((-len(blob)) % 4)
    h = json.dumps({**H, 'parts': parts}, separators=(',', ':')).encode(); h += b' ' * ((-len(h)) % 4); a = b'BODY' + struct.pack('<I', len(h)) + h + blob; open(f, 'wb').write(a); open(f + 'z', 'wb').write(gzip.compress(a, 9, mtime=0)); print(os.path.basename(f), round(len(a) / 1e6, 2), 'MB')
def dense(d):
    "a part with every value beside its point"
    n = len(d['pos']) // 4; o = {k: d[k].reshape(n, -1) for k in ('pos', 'nor', 'uv', 'bi', 'bw', 'blink', 'breath') if k in d}
    for m in ('arms', 'legs', 'mouth'):
        if m in d: a = d[m].reshape(len(d[m + 'Ix']), -1); z = np.zeros((n, a.shape[1]), a.dtype); z[d[m + 'Ix']] = a; o[m] = z
    return o, d['ix'].reshape(-1, 3).astype(int)
def pack(o, T, extra={}):
    d = {k: o[k].ravel() for k in ('pos', 'nor', 'uv', 'bi', 'bw')}; d['ix'] = T.astype(np.uint16).ravel()
    for m in ('blink', 'breath'):
        if m in o and np.abs(o[m]).max() > 0: d[m] = o[m].ravel()
    for m in ('arms', 'legs', 'mouth', 'face', 'faceN'):
        if m in o: j = np.where(np.abs(o[m]).max(1) > 0)[0] if m != 'faceN' else np.where(np.abs(o['face']).max(1) > 0)[0]
        else: continue
        if len(j):
            if m != 'faceN': d[m + 'Ix'] = j.astype(np.uint16)
            d[m] = o[m][j].ravel()
    return {**d, **extra}
where = lambda o, low: o['pos'][:, :3] / 25000 + [0, 1 + low, 0]
flat = lambda p: np.c_[(p[:, :2] - EC) @ np.stack([ex, ey], 1), p[:, 2]] * [1e4, 1e4, 1e4]
def mend(o, T, low):
    "where one side of an edge has a point in its middle and the other has not, the other gets one too, at exactly the same place"
    total = 0
    for turn in range(6):
        q = flat(where(o, low)); w = np.unique(o['pos'][:, :3], axis=0, return_inverse=True)[1].ravel(); zone = (np.abs(q[:, 0]) < 720) & (np.abs(q[:, 1]) < 330) & (q[:, 2] > 300); k = np.where(zone[T].all(1))[0]; e = np.concatenate([np.c_[np.repeat(k, 3), np.tile([0, 1, 2], len(k))]]); a, b = T[e[:, 0], e[:, 1]], T[e[:, 0], (e[:, 1] + 1) % 3]
        all_ = np.sort(w[np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]], 1); key = lambda x: x[:, 0].astype(np.int64) * (w.max() + 1) + x[:, 1]; u, c = np.unique(key(all_), return_counts=True); alone = c[np.searchsorted(u, key(np.sort(np.c_[w[a], w[b]], 1)))] == 1; e, a, b = e[alone], a[alone], b[alone]
        zi = np.where(zone)[0]; tree = cKDTree(q[zi]); cut = {}; new = {m: [] for m in o}; n = len(o['pos'])
        for (t, side), i, j in zip(e, a, b):
            if t in cut: continue
            l = q[j] - q[i]; L = np.linalg.norm(l)
            if L < 1.5: continue
            near = zi[tree.query_ball_point((q[i] + q[j]) / 2, L * .5)]; near = near[(w[near] != w[i]) & (w[near] != w[j])]
            if not len(near): continue
            s = (q[near] - q[i]) @ l / L ** 2; off = np.linalg.norm(q[near] - q[i] - s[:, None] * l, axis=1); ok = (s > .1) & (s < .9) & (off < 1.3); near, s = near[ok], s[ok]
            if not len(near): continue
            h = int(np.argmin(np.abs(s - .5))); m, s_ = near[h], s[h]; cut[t] = (side, n + len(new['pos']))
            for x in o: new[x].append((o[x][i] * (1 - s_) + o[x][j] * s_) if x == 'uv' else o[x][m])
        if not cut: break
        out = []
        for t, (side, m) in cut.items(): i, j, k_ = np.roll(T[t], -side); out += [[i, m, k_], [m, j, k_]]
        T = np.concatenate([np.delete(T, list(cut), 0), out]); o = {x: np.concatenate([o[x], np.array(new[x], o[x].dtype)]) for x in o}; total += len(cut)
    print('gaps mended', total); return o, T
# ---- the shapes ----
MR, ML, MY = -205., 305., -689.; EYES = dict(R=-326., L=352.); CE, CM = 12, 50   # the corners and the height of the mouth, the middle of each eye, and the middle between the eyes and of the mouth
def field(q):
    "how each shape moves the skin at q, in tenths of a millimetre: right, up, forward on the level face"
    x, y = q[:, 0], q[:, 1]; G = lambda cx, cy, sx, up, dn=None: np.exp(-((x - cx) / sx) ** 2 / 2 - ((y - cy) / np.where(y > cy, up, dn or up)) ** 2 / 2); D = np.zeros((len(q), len(SHAPES), 3))
    for g, c, e in ((-1, MR, EYES['R']), (1, ML, EYES['L'])):
        h = 0 if g > 0 else 1; a = G(c, MY + 8, 88, 84, 78); D[:, h, 0] += g * 29 * a; D[:, h, 1] += 41 * a; D[:, h, 2] -= 17 * a                      # the corners of the mouth go out, up and a little back
        a = G(c + g * 120, MY + 230, 125, 115); D[:, h, 0] += g * 6 * a; D[:, h, 1] += 16 * a; D[:, h, 2] += 15 * a            # the cheek goes with them
        a = G(c + g * 130, -330, 150, 110, 130); D[:, 2, 1] += 17 * a; D[:, 2, 2] += 17 * a; D[:, 2, 0] += g * 3 * a            # the cheek itself rises and fills
        a = G(e, -88, 125, 26, 60); D[:, 2, 1] += 15 * a; D[:, 2, 2] += 3 * a                                                 # and the lower lid with it: a smile that reaches the eyes
        i = 3 if g > 0 else 4; w = S(-40, 120, (x - CE) * g) * S(640, 470, (x - CE) * g); a = np.exp(-((y - 235) / np.where(y > 235, 150, 58)) ** 2 / 2) * w; D[:, i, 1] += 36 * a; D[:, i, 2] += 4 * a   # the brow
        a = G(CE + g * 150, 200, 95, 140, 58); D[:, 5, 1] += 24 * a; D[:, 5, 0] -= g * 5 * a                                  # only its inner end: tender
    a = np.exp(-((x - CM) / 120) ** 2 / 2) * np.exp(-((y - MY - 49) / 60) ** 2 / 2); D[:, 0, 1] -= 1.75 * a; D[:, 1, 1] -= 1.75 * a                          # a smile draws the upper lip flatter
    b = np.exp(-((x - CM) / 175) ** 4) * np.exp(-((y - MY) / 62) ** 2); D[:, 6, 1] += np.clip(-(y - MY) * .34, -13, 13) * b; D[:, 6, 2] -= 15 * b; c_ = G(MR, MY, 70, 60) + G(ML, MY, 70, 60); D[:, 6, 2] -= 6 * c_; D[:, 6, 1] += 5 * c_     # the lips press together and roll in a little
    a = np.exp(-((x - CM + 5) / 125) ** 2 / 2) * np.exp(-((y + 1560) / 150) ** 2 / 2); D[:, 7, 1] += 40 * a; D[:, 7, 2] += 11 * a + 9 * np.exp(-((x - CM + 5) / 80) ** 2 / 2) * np.exp(-((y + 1500) / 70) ** 2 / 2)      # the throat rises when she swallows
    return D
def shapes(o, low, skin):
    q = flat(where(o, low)); k = np.maximum(S(-60, 60, q[:, 2] - 350) * S(-1000, -930, q[:, 1]), S(-1080, -1180, q[:, 1]) * S(150, 260, q[:, 2]) * S(-2050, -1950, q[:, 1])) * skin; D = field(q) * k[:, None, None]; h = 2.; Dx = (field(q + [h, 0, 0]) - field(q - [h, 0, 0])) / (2 * h) * k[:, None, None]; Dy = (field(q + [0, h, 0]) - field(q - [0, h, 0])) / (2 * h) * k[:, None, None]
    n = o['nor'][:, :3] / 127.; nl = np.c_[n[:, :2] @ np.stack([ex, ey], 1), n[:, 2]]; dn = np.stack([-(Dx * nl[:, None]).sum(2), -(Dy * nl[:, None]).sum(2), np.zeros((len(q), len(SHAPES)))], 2)   # how the skin turns with it, so that light and shade follow
    back = lambda V: np.concatenate([V[..., :1] * ex[0] + V[..., 1:2] * ey[0], V[..., :1] * ex[1] + V[..., 1:2] * ey[1], V[..., 2:]], -1); return back(D) * 1e-4, back(dn)
def skin_of(o, T, tex):
    Z = len(tex); uv = o['uv']; c = tex[np.clip(((1 - uv[:, 1]) * Z).astype(int), 0, Z - 1), np.clip((uv[:, 0] * Z).astype(int), 0, Z - 1)]; w = np.unique(o['pos'][:, :3], axis=0, return_inverse=True)[1].ravel(); m = w.max() + 1; hair = (c.mean(1) < .20).astype(float); t = w[T]; e = np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]; A = sparse.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (m, m)).tocsr(); A.data[:] = 1; A = sparse.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; return w, m, A, hair
# ---- the eyelids: a blink that follows the true edges of her eyes, from the outer corner to the tear duct ----
EDGE = dict(R=([(-456, -2), (-440, 18), (-420, 29), (-400, 37), (-380, 44), (-360, 48), (-340, 50), (-320, 50), (-300, 47), (-280, 43), (-265, 38), (-250, 32), (-235, 23), (-220, 13), (-205, 3), (-190, -8), (-175, -21), (-160, -37)], [(-456, -2), (-430, -14), (-410, -25), (-390, -33), (-370, -38), (-350, -41), (-320, -42), (-290, -40), (-270, -36), (-250, -32), (-230, -30), (-212, -31), (-195, -35), (-178, -39), (-160, -37)]),
            L=([(212, -47), (225, -28), (238, -12), (250, 0), (262, 12), (280, 26), (300, 36), (320, 43), (340, 47), (360, 49), (385, 49), (405, 46), (425, 42), (445, 36), (462, 27), (476, 14), (486, 2)], [(212, -47), (230, -44), (245, -38), (262, -34), (280, -34), (300, -36), (320, -38), (340, -40), (370, -40), (395, -37), (410, -32), (430, -24), (450, -14), (468, -6), (486, 2)]))
def finer(o, T, pick):
    "each picked triangle becomes four, and its neighbours are cut to fit"
    w = np.unique(o['pos'][:, :3], axis=0, return_inverse=True)[1].ravel(); k = pick(T); ed = lambda q: np.sort(np.stack([q, np.roll(q, -1, 1)], -1).reshape(-1, 2), 1); cut = set(map(tuple, np.sort(w[ed(T[k])], 1))); n = len(w); new = {}; add = []; out = []
    def mid(a, b):
        key = (min(a, b), max(a, b))
        if key not in new: new[key] = n + len(add); add.append(key)
        return new[key]
    for q in T.tolist():
        m = [(min(w[q[i]], w[q[(i + 1) % 3]]), max(w[q[i]], w[q[(i + 1) % 3]])) in cut for i in range(3)]; c = sum(m)
        if c == 0: out.append(q)
        elif c == 3: a, b, d = q; x, y, z = mid(a, b), mid(b, d), mid(d, a); out += [[a, x, z], [x, b, y], [z, y, d], [x, y, z]]
        elif c == 1: i = m.index(True); a, b, d = q[i], q[(i + 1) % 3], q[(i + 2) % 3]; x = mid(a, b); out += [[a, x, d], [x, b, d]]
        else: i = m.index(False); d, a, b = q[(i + 2) % 3], q[i], q[(i + 1) % 3]; x, y = mid(b, d), mid(d, a); out += [[a, b, x], [a, x, y], [y, x, d]]
    a, b = np.array(add).T; res = {}
    for m, v in o.items():
        h = (v[a].astype(float) + v[b].astype(float)) / 2; h = v[a] if m in ('bi', 'bw') else np.round(h) if v.dtype != np.float32 else h; res[m] = np.concatenate([v, h.astype(v.dtype)])
    return res, np.array(out)
def lids(o, T, low):
    "how far each point goes when the eyes are closed, in metres"
    from scipy.interpolate import PchipInterpolator as Smooth; q = flat(where(o, low)); x, y, z = q.T; D = np.zeros((len(q), 3)); f = (z > FRONT) & (np.abs(x - MID) < 560) & (np.abs(y) < 200); tree = cKDTree(q[f][:, :2]); zf = z[f]
    def depth(px, py): d, i = tree.query(np.c_[px, py], k=16); g = np.exp(-(d / 7.) ** 2 / 2) + 1e-9; return (zf[i] * g).sum(1) / g.sum(1)
    for s, g in (('R', -1), ('L', 1)):
        up, lo = (np.array(e, float) for e in EDGE[s]); x0, x1 = up[0, 0], up[-1, 0]; X = np.linspace(x0, x1, 200); G = lambda v, a: np.convolve(np.pad(v, 30, 'edge'), (lambda k: k / k.sum())(np.exp(-(np.arange(-30, 31) / a) ** 2 / 2)), 'valid'); U, Lo = G(Smooth(*up.T)(X), 5), G(Smooth(*lo.T)(X), 5); u, l = np.interp(x, X, U), np.interp(x, X, Lo); gap = np.maximum(u - l, 0); shutline = l + .10 * gap; k = f & (x > x0 - 60) & (x < x1 + 60); out = np.maximum(x0 - x, x - x1).clip(0)
        above, below = k & (y > u), k & (y < l); inside = k & ~above & ~below & (out == 0); H = 118.; t = np.clip((y - u - RIM) / H, 0, 1); near = S(60, 0, out); dy = np.zeros(len(q)); dy[above] = (-(.90 * gap + 1.) * (1 - t) ** 2.7 * near)[above]; dy[below] = (.10 * gap * np.exp(-((l - y) / 34.) ** 2) * near)[below]; dy[inside] = (shutline - 1.5 + (y - l) / np.maximum(gap, 1) * .5 - y)[inside]
        m = k & (np.abs(dy) > .05); dz = depth(x[m], (y + dy)[m]) - depth(x[m], y[m]); lift = np.where(inside[m], -9., 9. * np.clip(-dy[m] / 45, 0, 1) * (1 - t[m]) + 1.5 * (above[m])); dz = dz + lift; D[m] = np.c_[np.zeros(m.sum()), dy[m], dz]
    return np.stack([D[:, 1] * ey[0], D[:, 1] * ey[1], D[:, 2]], 1) * 1e-4
# ---- her eyes ----
X0, X1, Y0, Y1, MID = -480, 544, -80, 80, 12   # the strip of the face that holds both eyes, one pixel to a tenth of a millimetre
LID = dict(R=([(-448, 0), (-438, 18), (-420, 30), (-400, 37), (-380, 44), (-360, 48), (-340, 50), (-320, 50), (-300, 47), (-280, 43), (-265, 38), (-250, 32), (-235, 22), (-220, 12), (-208, 1), (-200, -10)], [(-448, 0), (-430, -13), (-410, -25), (-390, -33), (-370, -38), (-350, -41), (-320, -42), (-290, -40), (-270, -35), (-250, -31), (-230, -28), (-212, -26), (-200, -10)]),
           L=([(246, -14), (252, 1), (262, 12), (280, 26), (300, 36), (320, 43), (340, 47), (360, 49), (385, 49), (405, 45), (425, 42), (445, 37), (460, 25), (468, 14), (471, 3)], [(246, -14), (254, -24), (280, -32), (300, -35), (320, -38), (340, -40), (370, -40), (395, -37), (410, -32), (430, -23), (450, -13), (462, -6), (471, 3)]))
IRIS = dict(R=(-326., 16., 64.), L=(349.5, 15., 63.)); SPAN = 1.30; NI = 192
def strip(o, T, low, tex):
    "the strip as it is painted on her"
    q = flat(where(o, low)); W, Hh = X1 - X0, Y1 - Y0; Z = np.full((Hh, W), -1e9); UV = np.zeros((Hh, W, 2)); t = q[T]; X = t[:, :, 0] - X0 - .5; Y = Y1 - t[:, :, 1] - .5; uv = o['uv'][T]
    for i in np.where((X.max(1) > 0) & (X.min(1) < W) & (Y.max(1) > 0) & (Y.min(1) < Hh) & (t[:, :, 2].max(1) > 200))[0]:
        a, b = X[i], Y[i]; u0, u1, v0, v1 = max(0, int(np.ceil(a.min()))), min(W - 1, int(a.max())), max(0, int(np.ceil(b.min()))), min(Hh - 1, int(b.max())); d = (b[1] - b[2]) * (a[0] - a[2]) + (a[2] - a[1]) * (b[0] - b[2])
        if u1 < u0 or v1 < v0 or abs(d) < 1e-9: continue
        gx, gy = np.meshgrid(np.arange(u0, u1 + 1), np.arange(v0, v1 + 1)); l0 = ((b[1] - b[2]) * (gx - a[2]) + (a[2] - a[1]) * (gy - b[2])) / d; l1 = ((b[2] - b[0]) * (gx - a[2]) + (a[0] - a[2]) * (gy - b[2])) / d; l = np.stack([l0, l1, 1 - l0 - l1], -1); m = (l > -1e-6).all(-1); z = l @ t[i, :, 2]; s = Z[v0:v1 + 1, u0:u1 + 1]; m &= z > s; s[m] = z[m]; UV[v0:v1 + 1, u0:u1 + 1][m] = (l @ uv[i])[m]
    N = len(tex); im = cv2.remap(tex.astype(np.float32), (UV[..., 0] * N - .5).astype(np.float32), ((1 - UV[..., 1]) * N - .5).astype(np.float32), cv2.INTER_CUBIC); return np.clip(im, 0, 1)
def eyes(o, T, low, tex):
    im = strip(o, T, low, tex); B = lambda a, s: cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), s); yy, xx = np.mgrid[0:Y1 - Y0, 0:X1 - X0].astype(np.float32); xx = xx + X0 + .5; yy = Y1 - yy - .5; matte = np.zeros(xx.shape, np.float32); up = np.full(xx.shape, 1e3, np.float32)
    for s in 'RL':
        u, l = LID[s]; pts = np.array(u + l[::-1], float); f = np.zeros(xx.shape, np.uint8); cv2.fillPoly(f, [np.round((pts * [1, -1] + [-X0, Y1]) * 16).astype(np.int32)], 1, cv2.LINE_8, 4); matte = np.maximum(matte, f); k = np.abs(xx - IRIS[s][0]) < 200; up = np.where(k, np.interp(xx, *np.array(u, float).T) - yy, up)
    inner = cv2.erode(matte, np.ones((9, 9))); rr = np.min([np.hypot(xx - c[0], yy - c[1]) / c[2] for c in IRIS.values()], 0); ok = (inner > 0) & (rr > 1.10)
    far = cv2.distanceTransform(ok.astype(np.uint8), cv2.DIST_L2, 5); ok = far > 4; fill = lambda q: B(im * ok[..., None], q) / np.maximum(B(ok, q), 1e-6)[..., None]; t1, t2 = S(.02, .35, B(ok, 9))[..., None], S(.002, .10, B(ok, 26))[..., None]; white = fill(9) * t1 + (fill(26) * t2 + fill(70) * (1 - t2)) * (1 - t1); white = np.where(B(ok, 70)[..., None] > 1e-4, white, im); k = S(4, 11, far)[..., None]; white = im * k + white * (1 - k)
    # the iris: what can be seen of it in both eyes, without the shine; what a lid covers is taken from the half below
    g = (np.arange(NI) + .5) / NI * 2 * SPAN - SPAN; gx, gy = np.meshgrid(g, -g); R = np.hypot(gx, gy); acc = np.zeros((NI, NI, 3)); wt = np.zeros((NI, NI)); lum = im.mean(2)
    for s, (cx, cy, r) in IRIS.items():
        px, py = (cx + gx * r - X0 - .5).astype(np.float32), (Y1 - cy - gy * r - .5).astype(np.float32); c = cv2.remap(im, px, py, cv2.INTER_CUBIC); v = cv2.remap(inner, px, py, cv2.INTER_LINEAR) > .9; l = c.mean(2); prof = np.array([np.median(l[(np.abs(R - q) < .06) & v & (gy < -.05)]) if ((np.abs(R - q) < .06) & v & (gy < -.05)).any() else np.nan for q in np.linspace(0, SPAN * 1.42, 60)]); prof = np.interp(np.arange(60), np.where(~np.isnan(prof))[0], prof[~np.isnan(prof)]); shine = l > np.interp(R, np.linspace(0, SPAN * 1.42, 60), prof) + .035; v &= ~(cv2.dilate(shine.astype(np.uint8), np.ones((11, 11))) > 0) | (R > .92); v &= (gy < .10) | (R > 1.02) & (gy < .3); ww = B(v.astype(np.float32), 1.5) * v * S(.13, -.20, gy); acc += c * ww[..., None]; wt += ww
    acc2, wt2 = acc + acc[::-1] * .5 * (wt[..., None] < .2), wt + wt[::-1] * .5 * (wt < .2); rad = np.linspace(0, SPAN * 1.42, 90); rows = np.full((90, 3), np.nan)
    for n, q in enumerate(rad):
        m = (np.abs(R - q) < .035) & (wt > .2)
        if m.any(): rows[n] = acc[m].sum(0) / wt[m].sum()
    good = np.where(~np.isnan(rows[:, 0]))[0]; mean = np.stack([np.interp(R, rad[good], rows[good, ch]) for ch in range(3)], -1); k = (B(np.clip(wt2 / .5, 0, 1), 3) * (wt2 > .05))[..., None]; iris = acc2 / np.maximum(wt2, 1e-6)[..., None] * k + mean * (1 - k)
    pupil = S(.33, .24, R)[..., None]; iris = iris * (1 - pupil) + np.array([.030, .024, .024]) * pupil; iris = np.clip(iris, 0, 1).astype(np.float32)
    # the upper lid throws its shade on the eye
    shade = .50 + .50 * S(-2, 24, up); shine = np.zeros(xx.shape, np.float32); comp = white.copy()
    for s, (cx, cy, r) in IRIS.items():
        d = np.hypot(xx - cx, yy - cy) / r; m = d < SPAN; c = cv2.remap(iris, ((xx - cx) / r + SPAN) / (2 * SPAN) * NI - .5, (SPAN - (yy - cy) / r) / (2 * SPAN) * NI - .5, cv2.INTER_LINEAR); a = S(1.07, .95, d)[..., None]; comp = np.where(m[..., None], comp * (1 - a) + c * shade[..., None] * a, comp); shine = np.where(d < .92, np.maximum(shine, np.clip(lum - comp.mean(2) - .11, 0, 1) * (yy > cy - 22)), shine)
    shine = B(shine * (inner > 0), .8); shine = np.clip(shine / np.percentile(shine[shine > .02], 92), 0, 1); a = B(matte, 1.6) * np.max([S(LID[s][0][0][0] - 3, LID[s][0][0][0] + 22, xx) * S(LID[s][0][-1][0] + 3, LID[s][0][-1][0] - 18, xx) for s in 'RL'], 0); one = im * (1 - a[..., None]) + np.clip(comp + shine[..., None] * .75 * np.array([1, .98, .96]), 0, 1) * a[..., None]; return np.stack([a, shade, shine], -1), white, iris, np.vstack([im, one, white, np.stack([a, shade, shine], -1)])
def closing(o, T, low):
    "a finer net round the eyes, and lids that close"
    lid = lambda T_: (lambda c: (c[:, 2] > FRONT + 40) & (np.min([np.maximum(np.abs(c[:, 0] - m) / 172, np.abs(c[:, 1] - 12) / 78) for m in LIDS], 0) < 1))(flat(where(o, low))[T_].mean(1)); edge = lambda: np.median(np.linalg.norm(np.diff(flat(where(o, low))[T[lid(T)]][:, [0, 1]], axis=1), axis=2)); print('lid net', edge().round(1), end=' ')
    while edge() > 7: o, T = finer(o, T, lid)
    print('->', edge().round(1), 'tenths of a mm,', len(o['pos']), 'points'); o['blink'] = np.zeros((len(o['pos']), 4), np.int16); o['blink'][:, :3] = np.round(np.clip(lids(o, T, low) / .04, -1, 1) * 32767); return o, T
def pictures(who, o, T, low, tex):
    a, white, iris, look = eyes(o, T, low, tex); put = lambda n, v, q: cv2.imwrite(f'{OUT}/{who}-eyes_{n}.webp', np.round(np.clip(v, 0, 1)[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, q]); put('lids', a, 92); put('white', white, 88); put('iris', iris, 92); cv2.imwrite(f'{OUT}/look-{who}.png', np.round(look[..., ::-1] * 255).astype(np.uint8)); cv2.imwrite(f'{OUT}/iris-{who}.png', np.round(iris[..., ::-1] * 255).astype(np.uint8))
def two(name, o, T, face):
    "the front of the head becomes a part of its own; both parts keep their points along the join, so none can open"
    q = flat(where(o, name[1])); eye = (np.abs(q[:, 0] - MID) < 560) & (np.abs(q[:, 1]) < 130) & (q[:, 2] > FRONT + 20); mv = eye | face; 
    for m in ('face', 'mouth', 'blink'):
        if m in o: mv |= (o[m] != 0).any(1)
    f = mv[T].any(1); parts = {}
    for k, t in (('head', T[~f]), ('face', T[f])): ids, ix = np.unique(t, return_inverse=True); parts[k] = pack({m: v[ids] for m, v in o.items()}, ix.reshape(-1, 3)); print(name[0], k, len(ids), 'points', len(t), 'triangles', {m: len(v) for m, v in parts[k].items() if m.endswith('Ix')})
    return parts
small = lambda D, N: (np.where(np.abs(D).max(1, keepdims=True) < 1.2e-5, 0, np.round(np.clip(D / .04, -1, 1) * 32767)).astype(np.int16), np.round(np.clip(N, -1, 1) * 127).astype(np.int8))
see = lambda low: dict(at=[float(EC[0]), float(EC[1] - low)], roll=float(np.degrees(RL)), strip=[X0, Y0, X1 - X0, Y1 - Y0], mid=MID, R=list(IRIS['R']), L=list(IRIS['L']))
def sayo():
    tex = cv2.imread(f'{SRC}/sayo-head_color.webp')[..., ::-1] / 255.
    for who, low in DOWN.items():
        H, P = read(f'{SRC}/{who}.body'); o, T = dense(P['head'])
        if who == 'sayo': pictures(who, o, T, low, tex)
        n0 = len(o['pos']); before = {k: v.copy() for k, v in o.items()}; o, T = mend(o, T, low); assert all((o[k][:n0] == before[k]).all() for k in before), 'a point moved'; o, T = closing(o, T, low)
        D, N = shapes(o, low, np.ones(len(o['pos']))); n = len(D); o['face'], o['faceN'] = small(D.reshape(n, -1), N.reshape(n, -1)); parts = two((who, low), o, T, np.zeros(n, bool))
        m_, Tm = dense(P['mouth']); Dm, Nm = shapes(m_, low, 1.); n = len(Dm); m_['face'], m_['faceN'] = small(Dm.reshape(n, -1), Nm.reshape(n, -1))   # lips, teeth: what is behind the lips goes with the corners
        P = {**{k: v for k, v in P.items() if k not in ('head', 'mouth')}, **parts, 'mouth': pack(m_, Tm)}; H['faces'] = list(SHAPES); H['eyes'] = see(low); write(f'{OUT}/{who}.body', H, P)
def grace():
    global X0, X1, Y0, Y1, MID, FRONT, LIDS, LID, EDGE, IRIS, RIM; import calm; level(0., calm.AT); X0, X1, Y0, Y1, MID, FRONT, LIDS, LID, EDGE, IRIS, RIM = calm.EYES; tex = cv2.imread(f'{SRC}/grace-head_color.webp')[..., ::-1] / 255.
    H, P = read(f'{SRC}/grace.body'); o, T = dense(P['head']); pictures('grace', o, T, 0., tex); before = {k: v.copy() for k, v in o.items()}; n0 = len(o['pos']); o, T = mend(o, T, 0.); assert all((o[k][:n0] == before[k]).all() for k in before), 'a point moved'; o, T = closing(o, T, 0.); o, T = calm.net(o, T, sys.modules[__name__]); m_, Tm = dense(P['mouth'])
    calm.corners(o, sys.modules[__name__]); calm.corners(m_, sys.modules[__name__])
    names, D, N, Dm, Nm, ease = calm.shapes(o, T, m_, Tm, tex, sys.modules[__name__]); n = len(D); o['face'], o['faceN'] = small(D.reshape(n, -1), N.reshape(n, -1)); n = len(Dm); m_['face'], m_['faceN'] = small(Dm.reshape(n, -1), Nm.reshape(n, -1)); cv2.imwrite(f'{OUT}/grace-eyes_calm.webp', np.round(np.clip(ease, 0, 1)[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
    P = {**{k: v for k, v in P.items() if k not in ('head', 'mouth')}, **two(('grace', 0.), o, T, np.zeros(len(D), bool)), 'mouth': pack(m_, Tm)}; H['faces'] = names; H['eyes'] = {**see(0.), 'calm': calm.BOX}; write(f'{OUT}/grace.body', H, P)
def naomi():
    "Naomi was supplied with closed lips and painted eyes. She keeps both, and her face at rest is exactly as it was: she only gets lips that can part when she speaks (mouth.py), and the shapes of a soft smile"
    global MR, ML, MY, EYES, CE, CM, MID, FRONT; level(0., [0., 1.5575]); MR, ML, MY, EYES, CE, CM, MID, FRONT = -262., 258., -675., dict(R=-330., L=330.), 0, 0, 0, 300; tex = cv2.imread(f'{SRC}/naomi-head_color.webp')[..., ::-1] / 255.; H, P = read(f'{SRC}/naomi.body'); assert 'face' not in P, 'she has them already: start from the figure that guest/make.py wrote'
    os.environ.setdefault('WHO', 'woman'); from mouth import make; o, T = dense(P['head']); n0 = len(o['pos']); names = [b[0] for b in H['bones']]; X = where(o, 0.); uv = np.c_[o['uv'][:, 0], 1 - o['uv'][:, 1]]; Z = len(tex); c = tex[np.clip((uv[:, 1] * Z).astype(int), 0, Z - 1), np.clip((uv[:, 0] * Z).astype(int), 0, Z - 1)]; hair = (c.mean(1) < .33) & (X[:, 1] > 1.50) & (np.abs(X[:, 0]) > .05)
    LINE = [(-.0262, 1.4902), (-.0215, 1.4900), (-.0160, 1.4899), (-.0100, 1.4898), (-.0050, 1.4894), (0, 1.4890), (.0050, 1.4893), (.0100, 1.4897), (.0160, 1.4899), (.0215, 1.4900), (.0258, 1.4901)]; more = {m: o[m].astype(float) for m in ('arms', 'legs', 'blink', 'breath') if m in o}
    c, T, D, ins = make(dict(P=X, N=o['nor'][:, :3] / 127., U=uv, was=np.arange(n0)[:, None] * 1., **more), T, LINE, ~hair * 1., None, {k: i for i, k in enumerate(names)}, chin=-.034, size=.95, nets=(1.1,)); n = len(c['P']); print('points', n0, '->', n); put = lambda v, t: np.round(v).astype(t); new = dict(pos=put((c['P'] - [0, 1, 0]) * 25000, np.int16), nor=put(np.clip(c['N'], -1, 1) * 127, np.int8), uv=np.c_[c['U'][:, 0], 1 - c['U'][:, 1]].astype(np.float32), **{m: put(c[m], o[m].dtype) for m in more})
    for m in ('pos', 'nor'): new[m] = np.c_[new[m], np.zeros(n, new[m].dtype)]
    head = names.index('head'); new['bi'] = np.tile(np.array([head, 0, 0, 0], np.uint8), (n, 1)); new['bw'] = np.tile(np.array([255, 0, 0, 0], np.uint8), (n, 1)); assert (np.abs(c['P'][n0:, :2] - [0, 1.485]) < [.05, .05]).all()
    for m in new: new[m][:n0] = o[m]   # every point that was there stays exactly as it was
    new['mouth'] = put(np.clip(D / .08, -1, 1) * 32767, np.int16); o = new; Dm = ins['mouth']; m_ = dict(pos=np.c_[put((ins['P'] - [0, 1, 0]) * 25000, np.int16), np.zeros(len(ins['P']), np.int16)], nor=np.c_[put(np.clip(ins['N'], -1, 1) * 127, np.int8), np.zeros(len(ins['P']), np.int8)], uv=np.c_[ins['U'][:, 0], 1 - ins['U'][:, 1]].astype(np.float32), bi=np.tile(np.array([head, 0, 0, 0], np.uint8), (len(ins['P']), 1)), bw=np.tile(np.array([255, 0, 0, 0], np.uint8), (len(ins['P']), 1)), mouth=put(np.clip(Dm / .08, -1, 1) * 32767, np.int16))
    # her smile takes the inner ends of her brows up a little, which lets go of the stern look. manner: how often she smiles, and that a trace of it stays when she rests
    def soft(o_, skin): D, N = shapes(o_, 0., skin); D[:, :2] = D[:, :2] * 1.22 + .30 * D[:, 5:6]; N[:, :2] = N[:, :2] * 1.22 + .30 * N[:, 5:6]; D[:, 2] *= 1.15; N[:, 2] *= 1.15; k = len(D); return small(D.reshape(k, -1), N.reshape(k, -1))
    q = flat(where(o, 0.)); hr = np.zeros(n); hr[:n0] = hair; o['face'], o['faceN'] = soft(o, np.where(np.abs(q[:, 0]) > 500, 1 - hr, 1.)); m_['face'], m_['faceN'] = soft(m_, 1.); P = {**{k: v for k, v in P.items() if k != 'head'}, **two(('naomi', 0.), o, T, np.zeros(n, bool)), 'mouth': pack(m_, ins['I'].astype(int))}; H['faces'] = list(SHAPES); H['manner'] = dict(warm=[1.0, 1.35], spell=[9, 16], calm=[6, 11], rest=.40); write(f'{OUT}/naomi.body', H, P)
if __name__ == '__main__':
    todo = sys.argv[3:] or ['sayo', 'grace', 'naomi']
    if 'sayo' in todo: sayo()
    if 'grace' in todo: grace()
    if 'naomi' in todo: naomi()
