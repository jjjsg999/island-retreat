# sleeves.py from to: frees her sleeves from her shirt up to the armpit, so that the shirt hangs from her body when an arm goes out. For both figures, after alive.py.
# In the figure as supplied, sleeve and shirt are one surface from the elbow up to the shoulder. At every height there is a deep crease between them, in front and behind.
# 1. The surface is cut along these creases, and under the arm the two are closed again, each for itself: the side of the shirt, and the underside of the sleeve. At rest both lie hidden between arm and body, so she looks as before.
# 2. Every point of the shirt gets its joints anew: the sleeve goes with the arm, the shirt with the trunk, and between them, round the armhole, one goes over into the other. The top of the shoulder rises with the shoulders.
# 3. The shapes that keep a shoulder full (arms.cjs) are worked out again. 4. Shade that was painted into the creases is taken out of her picture.
import sys, os; os.environ['WHO'] = 'sayo'; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FROM, TO = sys.argv[1:3]; sys.path[:0] = [HERE]; av = sys.argv; sys.argv = ['x', FROM, TO]
import numpy as np, json, cv2; from rig import *; import alive as AL; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix, csr_matrix, diags; from scipy.sparse.csgraph import dijkstra, connected_components as cc; from scipy.sparse.linalg import spsolve; from scipy.ndimage import gaussian_filter1d as gf
sys.argv = av; TOP = .492   # how far up the cut goes, on the seated figure
u_ = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def crease(P, T, g):
    "where sleeve and shirt come closest to each other's far side, at every height: a point in front and one behind"
    ys = np.arange(.362, TOP + .001, .004); out = []
    for y in ys:
        a = P[T]; s = a[:, :, 1] - y; k = (s.min(1) < 0) & (s.max(1) > 0) & (np.abs(a[:, :, 0] * g - .15).max(1) < .05); q = []
        for tri_, sq in zip(a[k], s[k]):
            for i in range(3):
                j = (i + 1) % 3
                if sq[i] * sq[j] < 0: f = sq[i] / (sq[i] - sq[j]); q.append(tri_[i] * (1 - f) + tri_[j] * f)
        q = np.unique(np.round(q, 6), axis=0); x = q[:, 0] * g; q = q[(x > .118) & (x < .163)]; mid = -.052 if y < .40 else -.050; F, B = q[q[:, 2] > mid], q[q[:, 2] <= mid]; d = np.linalg.norm(F[:, None, [0, 2]] - B[None][:, :, [0, 2]], axis=2); i, j = np.unravel_index(d.argmin(), d.shape); out.append((y, F[i], B[j], d.min()))
    return ys, np.array([o[1] for o in out]), np.array([o[2] for o in out]), np.array([o[3] for o in out])

def graph(T, n):
    e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]; G = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); G.data[:] = 1; return G
def even(G): return diags(1 / np.maximum(np.asarray(G.sum(1)).ravel(), 1)) @ G
def fill(G, known, V):
    "gives every other point a value that lies evenly between the known ones"
    n = G.shape[0]; fr = np.where(~known)[0]; L = csr_matrix(diags(np.ones(n)) - even(G)); A_ = (L[fr][:, fr] + diags(np.full(len(fr), 1e-9))).tocsc(); V = V.copy(); rhs = -(L[fr] @ np.where(known[:, None], V, 0)); from scipy.sparse.linalg import splu; V[fr] = splu(A_).solve(np.asarray(rhs)); return V
def near_line(P, L):
    "distance to a line of points, and the nearest place on it"
    best = np.full(len(P), 9.); at = np.zeros_like(P)
    for a, b in zip(L[:-1], L[1:]): d = b - a; t = np.clip((P - a) @ d / max(d @ d, 1e-12), 0, 1); q = a + t[:, None] * d; r = np.linalg.norm(P - q, axis=1); m = r < best; best[m] = r[m]; at[m] = q[m]
    return best, at
def ways(T, box, P, line, n):
    "the edges inside a box, and what each costs: the further from the line, the more"
    e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]; e = np.unique(np.sort(e[box[e].all(1)], 1), axis=0); d = near_line(P, line)[0]; c = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1) * (1 + (d[e].mean(1) / .0022) ** 2) + 1e-7; return coo_matrix((c, (e[:, 0], e[:, 1])), (n, n)).tocsr(), d
def walk(G, a, b):
    _, pr = dijkstra(G, directed=False, indices=a, return_predecessors=True); p = [b]
    while p[-1] != a: assert pr[p[-1]] >= 0, 'no way through'; p.append(int(pr[p[-1]]))
    return p[::-1]
def cut(P, T, g, cloth):
    """cuts one sleeve free. Returns the places, the triangles, which old point each new one comes from (-1: new), and what lies under the arm: 0 nothing, 1 the side of the shirt, 2 the underside of the sleeve, 3 the armpit between them"""
    n = len(P); ys, F, B, gap = crease(P, T, g); F, B = gf(F, 3, 0, mode='nearest'), gf(B, 3, 0, mode='nearest'); F[:, 1] = B[:, 1] = ys; line = np.r_[F[::-1], B]   # down in front, up behind
    box = (P[:, 0] * g > .10) & (P[:, 0] * g < .19) & (P[:, 1] > .325) & (P[:, 1] < TOP + .006) & (P[:, 2] > -.15) & (P[:, 2] < .05); G, d = ways(T, box, P, line, n); pick = lambda q: np.where(box)[0][np.argmin(np.linalg.norm(P[box] - q, axis=1))]; a, b = pick(line[0]), pick(line[-1]); way = walk(G, a, b)
    # where the two grow together lowest, between arm and body, the surface is tangled: a small piece is taken out there
    low = [k for k in way if P[k, 1] < .368]; m = P[T].mean(1); gone = near_line(m, P[low])[0] < .0065; gone &= (m[:, 1] < .372); T = T[~gone]; e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]; nx = {}; have = set(map(tuple, e.tolist()))
    for x, y in have:
        if (y, x) not in have and near_line(P[[x]], P[low])[0][0] < .03: nx.setdefault(y, []).append(x)
    assert all(len(v) == 1 for v in nx.values()), 'the hole touches itself'; st = next(iter(nx)); loop = [st]
    while nx[loop[-1]][0] != st: loop.append(nx[loop[-1]][0])
    assert len(loop) == len(nx), ('more than one hole', len(loop), len(nx)); loop = np.array(loop); print('taken out', gone.sum(), 'triangles, a hole of', len(loop), 'points')
    front, back = loop[np.argmax(P[loop][:, 2] + P[loop][:, 1])], loop[np.argmax(-P[loop][:, 2] + P[loop][:, 1])]; G, d = ways(T, box & (P[:, 1] > .33), P, line, n); hole = np.zeros(n, bool); hole[loop] = 1
    def side_(top, foot): # stops where it meets the hole for the first time
        p = walk(G, top, foot); k = next(i for i, v in enumerate(p) if hole[v]); return p[:k + 1]
    pf, pb = side_(a, front), side_(b, back); k = np.where(loop == pf[-1])[0][0]; ring = np.roll(loop, -k); k = np.where(ring == pb[-1])[0][0]; ch = [ring[1:k], ring[k + 1:][::-1]]; sl = int(P[ch[1]][:, 0].mean() * g > P[ch[0]][:, 0].mean() * g); print('cut in front', len(pf), 'behind', len(pb), 'below', len(ch[1 - sl]), len(ch[sl]))
    path = np.array(pf + pb); d_, at = near_line(P, line); print('off the crease, most mm', (d_[path].max() * 1000).round(1))
    # the points of the cut are laid on the crease itself, and their neighbours come along
    mv = np.zeros((n, 3)); k = path[P[path][:, 1] > .372]; v = at[k] - P[k]; v[:, 1] = 0; mv[k] = v * np.minimum(1, .006 / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)); Ge = even(graph(T, n)); hold = np.zeros(n, bool); hold[path] = 1; far = np.minimum(near_line(P, P[pf])[0], near_line(P, P[pb])[0]); soft_ = mv.copy()
    for _ in range(12): soft_ = np.where(hold[:, None], mv, Ge @ soft_)
    P = P + soft_ * S(.016, .004, far)[:, None]
    # every point of the cut becomes two: one for the sleeve, one for the shirt
    inner = np.zeros(n, bool); inner[pf[1:]] = 1; inner[pb[1:]] = 1; dirs = {}
    for p, s_ in ((pf, 1), (pb, -1)):
        for x, y in zip(p[:-1], p[1:]): dirs[(x, y)] = s_; dirs[(y, x)] = -s_
    tf = np.where(inner[T].any(1))[0]; E = {}; sg = np.zeros(len(tf))
    for j, t in enumerate(tf):
        for i in range(3):
            x, y = int(T[t][i]), int(T[t][(i + 1) % 3])
            if (x, y) in dirs: sg[j] += dirs[(x, y)]
            elif inner[x] or inner[y]: E.setdefault((min(x, y), max(x, y)), []).append(j)
    pr_ = np.array([v for v in E.values() if len(v) == 2]); _, lb = cc(coo_matrix((np.ones(len(pr_)), (pr_[:, 0], pr_[:, 1])), (len(tf),) * 2), directed=False); tot = np.bincount(lb, sg); [print('odd piece', (lb == k).sum(), P[T[tf[lb == k]]].reshape(-1, 3).round(4).tolist()[:4]) for k in np.where(tot == 0)[0]]; assert (tot != 0).all(); left = tot[lb] > 0; mx = [P[T[tf[k]]].mean((0, 1))[0] * g for k in (left, ~left)]; print('sides', len(tot), np.round(mx, 4)); sleeve = left if mx[0] > mx[1] else ~left
    two = np.array(pf[1:] + pb[1:]); new = np.arange(n); new[two] = n + np.arange(len(two)); T = T.copy(); q = T[tf[sleeve]]; T[tf[sleeve]] = new[q]; src = np.r_[np.arange(n), two]; P = np.r_[P, P[two]]; kind = np.zeros(len(P), int)
    # ---- under the arm: two sheets that meet in the armpit ----
    A0, A1 = P[a], P[b]; s = np.linspace(0, 1, 18)[1:-1]; arc = A0 * (1 - s)[:, None] + A1 * s[:, None]; arc[:, 1] -= .022 * np.sin(np.pi * s); arc[:, 0] += g * .003 * np.sin(np.pi * s); ia = len(P) + np.arange(len(arc)); P = np.r_[P, arc]; src = np.r_[src, np.full(len(arc), -1)]; kind = np.r_[kind, np.full(len(arc), 3)]; from scipy.spatial import Delaunay
    tr, sv = np.r_[pf, ch[1 - sl], pb[::-1]], np.r_[a, new[pf[1:]], ch[sl], new[pb[1:]][::-1], b]
    for side, chain in ((1, tr), (2, sv)):
        # the sheet is laid out inside an oval, its rim evenly round it, so that no part can fold over another; then every point takes its place evenly between the points of the rim
        rim_ = np.r_[chain, ia[::-1]]; R3 = P[rim_]; l = np.linalg.norm(np.roll(R3, -1, 0) - R3, axis=1); at_ = np.r_[0, np.cumsum(l)[:-1]] / l.sum(); th = np.linspace(0, 2 * np.pi, 4001); el = np.c_[.041 * np.cos(th), .070 * np.sin(th)]; k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(el, axis=0), axis=1))]; k /= k[-1]; k0 = at_[len(chain) + len(ia) // 2] - .25; R2 = np.stack([np.interp((at_ - k0) % 1, k, el[:, c]) for c in (0, 1)], 1)
        X, Y = np.meshgrid(np.arange(-.041, .041, .0060), np.arange(-.070, .070, .0052)); X[1::2] += .0030; q = np.c_[X.ravel(), Y.ravel()]; q = q[(q[:, 0] / .0378) ** 2 + (q[:, 1] / .0668) ** 2 < 1]; V2 = np.r_[R2, q]; t = Delaunay(V2).simplices; ar = (lambda a, b: a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])(V2[t[:, 1]] - V2[t[:, 0]], V2[t[:, 2]] - V2[t[:, 0]]); t = np.where((ar > 0)[:, None], t, t[:, ::-1]); m_ = len(rim_); has = {(x, y) for r in t.tolist() for x, y in ((r[0], r[1]), (r[1], r[2]), (r[2], r[0]))}; assert all((i, (i + 1) % m_) in has for i in range(m_)), 'the rim is not whole'
        run = set(map(tuple, np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]].tolist())); same = sum((int(x), int(y)) in run for x, y in zip(chain[:-1], chain[1:])); print('sheet', side, len(q), 'points,', len(t), 'triangles; the rim runs the same way at', same, 'of', len(chain) - 1); t = t[:, ::-1] if same > len(chain) / 2 else t
        G2 = graph(t, len(V2)); kn = np.zeros(len(V2), bool); kn[:m_] = 1; X3 = fill(G2, kn, np.r_[R3, np.zeros((len(q), 3))])[m_:]; deep = 1 - np.sqrt((q[:, 0] / .041) ** 2 + (q[:, 1] / .070) ** 2); X3[:, 0] += g * (.0012 if side == 2 else -.0010) * S(0, .3, deep); ids = np.r_[rim_, len(P) + np.arange(len(q))]; P = np.r_[P, X3]; src = np.r_[src, np.full(len(q), -1)]; kind = np.r_[kind, np.full(len(q), side)]; T = np.r_[T, ids[t]]
    return P, T, src, kind, gone, dict(low=np.r_[ch[0], ch[1], pf[-1], pb[-1], new[pf[-1]], new[pb[-1]]], tr=tr, sv=sv, F1=P[a], B1=P[b], arc=arc, line=line)

def stiff(P, T):
    "how firmly every two neighbours hold each other (cotangents), and the area round each point"
    n = len(P); W_ = []; ar = np.zeros(n)
    for i in range(3):
        a, b, c = T[:, i], T[:, (i + 1) % 3], T[:, (i + 2) % 3]; u, v = P[a] - P[c], P[b] - P[c]; cr = np.linalg.norm(np.cross(u, v), axis=1); w = np.clip((u * v).sum(1) / np.maximum(cr, 1e-9), .02, 6) / 2; W_.append((a, b, w)); np.add.at(ar, a, cr / 6)
    a, b, w = (np.concatenate(q) for q in zip(*W_)); K_ = coo_matrix((np.r_[w, w], (np.r_[a, b], np.r_[b, a])), (n, n)).tocsr(); return diags(np.asarray(K_.sum(1)).ravel()) - K_, np.maximum(ar, 1e-8)
def smooth_out(P, T, free, base=None):
    "lets some points find the smoothest surface that goes over into the rest without an edge"
    K_, ar = stiff(P if base is None else base, T); fr = np.where(free)[0]; B = (K_ @ diags(1 / ar) @ K_).tocsr()[fr]; X = P.copy(); from scipy.sparse.linalg import splu; X[fr] = splu((B[:, fr] + diags(np.full(len(fr), 1e-6))).tocsc()).solve(-(B @ np.where(free[:, None], 0, P))); return X
def posed(P, W, K, J, PAR, G):
    "the points as the joints carry them, and the turn of each"
    def rot(q): x, y, z, w = np.array(q) / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    R, Q = {}, {}; F = np.diag([-1., 1, 1])
    for k in K:
        p = PAR[k]; m = k[:-1] + 'L' if k.endswith('.R') else k; R[k] = (F @ rot(G[m]) @ F if k.endswith('.R') else rot(G[m])) if m in G else R[p] if p else np.eye(3); Q[k] = J[k] if not p else Q[p] + R[p] @ (J[k] - J[p])
    A_ = np.einsum('nb,bij->nij', W, np.stack([R[k] for k in K])); return A_, W @ np.stack([Q[k] - R[k] @ J[k] for k in K])
def patches():
    "where sleeve and shirt were cut apart the first time (split.py), a few holes were closed with flat pieces: points on these"
    m = np.load(os.environ['WORK'] + '/sayo/m1.npz'); b = np.load(os.environ['WORK'] + '/sayo/b1.npz'); q = (m['P'] * float(b['sc']) + b['off'] - [0, .720030543732834, 0])[m['T'][(np.abs(m['C'] - .8) < 1e-9).all(1)]]; g = np.random.default_rng(1).dirichlet([1, 1, 1], 30); return (q[:, None] * g[None, :, :, None]).sum(2).reshape(-1, 3)
def main(who, low):
    H, Q_ = AL.read(f'{FROM}/{who}.body'); K = [b[0] for b in H['bones']]; assert K == KEEP; J = {b[0]: np.array(b[2]) - [0, low, 0] for b in H['bones']}; o1, t1 = AL.dense(Q_['head']); o2, t2 = AL.dense(Q_['face']); n1 = len(o1['pos'])
    I = np.r_[o1['pos'][:, :3], o2['pos'][:, :3]].astype(int); T0 = np.r_[t1, t2 + n1]; UV = np.r_[o1['uv'], o2['uv']]; bi, bw = np.r_[o1['bi'], o2['bi']], np.r_[o1['bw'], o2['bw']] / 255.; key, first, w = np.unique(np.c_[I, bi, np.round(bw * 255)].astype(int), axis=0, return_index=True, return_inverse=True); w = w.ravel(); P = key[:, :3] / 25000 + [0, 1 - low, 0]; n = len(P); T = w[T0]   # points at one place that follow other joints are two: the sleeve and the shirt were cut apart there before; n = len(P); T = w[T0]
    W = np.zeros((n, len(K))); [np.add.at(W, (np.arange(n), bi[first][:, k]), bw[first][:, k]) for k in range(4)]
    # which points are cloth and which are hair, from the picture
    tex = cv2.imread(f'{FROM}/sayo-head_color.webp')[..., ::-1] / 255.; Z = len(tex); px = tex[np.clip(((1 - UV[:, 1]) * Z).astype(int), 0, Z - 1), np.clip((UV[:, 0] * Z).astype(int), 0, Z - 1)]; col = np.zeros((n, 3)); np.add.at(col, w, px); col /= np.bincount(w, minlength=n)[:, None]; lum, warm = col.mean(1), col[:, 0] - col[:, 2]; hair = (lum < .36) & (P[:, 1] > .44) & (warm < .12); cloth = (warm < .09) & (lum > .45) & (P[:, 1] < .735); print(who, n, 'points, cloth', cloth.sum(), 'hair', hair.sum())
    P1, T1, src, kind, info, row = P, T, np.arange(n), np.zeros(n, int), {}, np.arange(len(T))
    for g in (1, -1):
        P1, T1, s_, k_, gone, info[g] = cut(P1, T1, g, cloth); row = row[~gone]; row = np.r_[row, np.full(len(T1) - len(row), -1)]; src = np.where(s_ >= 0, src[np.maximum(s_, 0)], -1); kind = np.where(s_ >= 0, kind[np.maximum(s_, 0)], k_)
    # ---- joints ----
    N = len(P1); new = src < 0; Gc = graph(T1, N); G = even(Gc); old = np.maximum(src, 0); W1 = np.where(new[:, None], 0, W[old]); cl, hr = np.where(new, True, cloth[old]), np.where(new, False, hair[old]); IX = {k: i for i, k in enumerate(K)}; one = lambda k: np.eye(len(K))[IX[k]]; grp = lambda *k: [i for i, q in enumerate(K) if q.startswith(k)]; ARM = grp('upperarm', 'lowerarm', 'wrist', 'finger'); SH = grp('clavicle', 'shoulder')
    x, y, z = P1.T; ax = np.abs(x); xa = np.interp(y, [.352, .38, .4275, .475, .5225, .57, .6175, .6555], [.1425, .1425, .150, .154, .157, .1596, .158, .152]); s1 = ax - xa
    # how far a point is from the edge of the armhole: over 0 on the sleeve, under 0 on the shirt. Below the armpit, the way down counts as well
    side = np.zeros(N)
    for g in (1, -1):
        k = np.where((x * g > .06) & (y > .17) & (y < min(info[g]['F1'][1], info[g]['B1'][1]) - .0015) & cl & (kind != 3))[0]; ix = np.full(N, -1); ix[k] = np.arange(len(k)); q = T1[(ix[T1] >= 0).all(1)]; e = ix[np.r_[q[:, [0, 1]], q[:, [1, 2]]]]; _, lb = cc(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(k),) * 2), directed=False)
        for q in np.unique(lb): v = k[lb == q]; side[v] = np.sign(np.median(s1[v]) if not (kind[v] > 0).any() else (1 if (kind[v] == 2).any() else -1)); (len(v) > 30) and print('part', g, len(v), 'sleeve' if side[v[0]] > 0 else 'shirt', P1[v].mean(0).round(2))
    arcy = np.full(N, TOP); 
    for g in (1, -1): a = np.r_[info[g]['F1'][None], info[g]['arc'], info[g]['B1'][None]][::-1]; k = x * g > 0; arcy[k] = np.interp(z[k], a[:, 2], a[:, 1], left=TOP, right=TOP)
    dn = np.maximum(arcy - y, 0); s_ = np.where((y >= TOP - .001) | (side == 0), s1, np.where(side > 0, np.hypot(np.maximum(s1, 0), dn), -np.hypot(np.maximum(-s1, 0), dn))); s_[kind == 3] = 0; aw = S(-.036, .040, s_) * (y > .2); aw[(side > 0) & (y < arcy - .045)] = 1; aw[(side < 0) & (y < arcy - .040)] = 0
    # along the sleeve: which part of the arm carries it
    aa = np.zeros((N, len(K)))
    for g, q in ((1, '.L'), (-1, '.R')):
        el, wr, sh = J['lowerarm01' + q], J['wrist' + q], J['upperarm01' + q]; u = u_(wr - sh); a = (P1 - el) @ u; fo = S(-.045, .045, a)[:, None]; r = S(-.10, -.16, a)[:, None]; top_ = .22 * S(.494, .589, y)[:, None]; k = x * g > 0; aa[k] = ((1 - fo) * (one('upperarm01' + q) * (1 - top_) * r + one('shoulder01' + q) * top_ * r + one('upperarm02' + q) * (1 - r)) + fo * one('lowerarm01' + q))[k]
    keep_ = ~new & (side > 0) & (y < .40) & (W1[:, ARM].sum(1) > .97); aa[keep_] = W1[keep_]; aa /= np.maximum(aa.sum(1, keepdims=True), 1e-9)
    # the shirt: the back and the chest as before. The nearer to the shoulder, the more it rises with it, as cloth that hangs from there does
    wt = W1.copy(); wt[:, ARM + SH] = 0; q = wt.sum(1); known = (q > .25) & ~new; wt[known] /= q[known][:, None]; wt[~known] = 0; near_ = (y > .25) & (ax > .02) & cl; kn = known | ~near_; wt = fill(G, kn, wt); wt = np.maximum(wt, 0); wt /= np.maximum(wt.sum(1, keepdims=True), 1e-9)
    c_ = np.clip((ax - .022) / .126, 0, 1) ** 1.2 * S(.36, .575, y) * .94; cv = np.where((x > 0)[:, None], one('clavicle.L'), one('clavicle.R')); wt = wt * (1 - c_[:, None]) + cv * c_[:, None]
    Wn = wt * (1 - aw[:, None]) + aa * aw[:, None]; b = np.where(new | (side != 0), 1, S(.315, .355, y)) * cl * S(.02, .05, ax); b[side < 0] = cl[side < 0];  b *= S(.745, .705, y); Wn = W1 * (1 - b[:, None]) + Wn * b[:, None]
    # hair that lies on the shirt goes with it
    hp = W1[:, IX['head']]; clo = np.where(cl & (y > .40))[0]; hv = np.where(hr & (hp < .995) & (y < .74))[0]; dd, ii = cKDTree(P1[clo]).query(P1[hv], k=6); wd = 1 / (dd + .004) ** 2; wd /= wd.sum(1, keepdims=True); lo = (Wn[clo[ii]] * wd[..., None]).sum(1)
    for g, q in ((1, '.L'), (-1, '.R')):
        j = [IX[k + q] for k in ('upperarm01', 'upperarm02', 'lowerarm01', 'shoulder01')]; lo[:, IX['clavicle' + q]] += lo[:, j].sum(1); lo[:, j] = 0
    L_ = np.zeros_like(Wn); L_[hv] = lo; on = np.zeros(N, bool); on[hv] = 1; Gh = diags(on * 1.) @ Gc @ diags(on * 1.); Gh = even(Gh + diags(np.ones(N)))
    for _ in range(40): L_ = np.where(on[:, None], Gh @ L_, L_)
    L_ = L_ / np.maximum(L_.sum(1, keepdims=True), 1e-9); f_ = S(.36, .46, y)[:, None]; hh = hp[:, None] * one('head') + (1 - hp)[:, None] * L_; Wn = np.where(on[:, None], W1 * (1 - f_) + hh * f_, Wn)
    m = (S(.30, .36, y) * S(.72, .67, y) * S(.03, .06, ax) * (hp < .9))[:, None]
    for _ in range(5): Wn = Wn + (G @ Wn - Wn) * .5 * m
    Wn = np.maximum(Wn, 0); Wn /= Wn.sum(1, keepdims=True)
    # ---- the ragged spots where sleeve and shirt had been grown together, further down: now that one can see them, they are smoothed out ----
    ok = T1[(T1[:, 0] != T1[:, 1]) & (T1[:, 1] != T1[:, 2]) & (T1[:, 2] != T1[:, 0])]; n0_ = normals(P1, ok); g_ = np.sign(x); rag = cKDTree(patches()).query(P1)[0] < .010; rag |= near_line(P1, P1[info[1]['tr']][20:-20])[0] < 0; hole = np.concatenate([info[g]['low'] for g in (1, -1)]); rag |= cKDTree(P1[hole]).query(P1)[0] < .012; rag &= (side != 0) & cl & (kind == 0) & (y < .378) & (np.where(side > 0, -1, 1) * n0_[:, 0] * g_ > -.2)
    if low: rag &= (side > 0) | (y > .325)   # there the rest of the standing shirt begins
    rag |= np.isin(np.arange(N), hole); print('ragged spots', rag.sum()); P1 = smooth_out(P1, ok, rag); x, y, z = P1.T
    # ---- the shapes that keep the shoulder full ----
    fl = np.array([-1., 1, 1]); swap = [IX[k[:-1] + {'L': 'R', 'R': 'L'}[k[-1]]] if k[-2:] in ('.L', '.R') else IX[k] for k in K]; PAR = {b_[0]: b_[1] for b_ in H['bones']}; f_ = HERE + '/arms/sayo.json'; sp = np.sqrt(np.linalg.norm(np.cross(P1[ok[:, 1]] - P1[ok[:, 0]], P1[ok[:, 2]] - P1[ok[:, 0]]), axis=1).mean()); more = int(np.clip((.0125 / sp) ** 2, 1, 12)); print('spacing', sp.round(4), 'x', more); al = np.where(np.asarray(Gc.sum(1)).ravel() == 0)[0]; Gn = G + coo_matrix((np.ones(len(al)), (al, al)), (N, N)).tocsr()
    DL, AT = arms(P1, Wn, J, K, PAR, f_, mesh=(Gn, ok), more=more, mirror=False); DR, _ = arms(P1 * fl, Wn[:, swap], J, K, PAR, f_, mesh=(Gn, ok[:, [0, 2, 1]]), more=more, mirror=False); D = np.where((x > 0)[:, None, None], DL, DR * fl) * S(0, .015, ax)[:, None, None]
    for _ in range(30): D = D + ((G @ D.reshape(N, -1)).reshape(D.shape) - D) * .6
    free = (1 - Wn[:, IX['head']]) * (1 - .8 * hr)
    for _ in range(20): free = .5 * free + .5 * (G @ free)
    D *= free[:, None, None] * S(.27, .31, y)[:, None, None]; l = np.linalg.norm(D, axis=2, keepdims=True); D *= np.minimum(1, .079 / np.maximum(l, 1e-9)); print('most, mm', (l.max((0, 2)) * 1000).round(1))
    # ---- back into the file. Points of the cut that both sides used are there twice now ----
    D[:, 0] = 0   # an arm that hangs is as good as at rest
    # where an arm goes away from the body, the deep crease between them opens, and the cloth lies smooth there: under the arm, round the armpit, and a little way over the front and the back
    rim = np.unique(np.r_[info[1]['tr'], info[1]['sv'], info[-1]['tr'], info[-1]['sv']]); far = cKDTree(np.r_[P1[rim], P1[kind == 3]]).query(P1)[0]; opens = (new | (far < .026)) & cl & (y > .30); print('opens', opens.sum()); GG = json.load(open(f_)); 
    for j, nm in enumerate(('down', 'out', 'up', 'front')):
        if not j: continue
        A_, t_ = posed(P1, Wn, K, J, PAR, GG[nm]); X = np.einsum('nij,nj->ni', A_, P1 + D[:, j]) + t_; Y = smooth_out(X, ok, opens, P1); d = (Y - X)[opens]; q = A_[opens]; qt = np.swapaxes(q, 1, 2); D[opens, j] += np.linalg.solve(qt @ q + np.eye(3) * .01, qt @ d[..., None])[..., 0]; print(nm, 'smoothed by at most, mm', (np.linalg.norm(d, axis=1).max() * 1000).round(1))
        if nm == 'out': fresh = normals(Y, ok); fresh = u_(np.linalg.solve(A_ + np.eye(3) * 1e-6, fresh[..., None])[..., 0])   # the light falls on these places as it does when they can be seen
    l = np.linalg.norm(D, axis=2, keepdims=True); D *= np.minimum(1, .079 / np.maximum(l, 1e-9)); flat_ = normals(P1, ok); fresh = np.where((rag & ~opens)[:, None], flat_, fresh)
    oldN = np.zeros((N, 3)); nn = np.r_[o1['nor'][:, :3], o2['nor'][:, :3]] / 127.; oldN[~new] = u_(nn[first][old[~new]]); k = np.where(new | rag, 1, S(.026, .008, far) * opens)[:, None]
    for _ in range(2): fresh = u_(fresh + G @ fresh)
    Nn = u_(oldN * (1 - k) + fresh * k); breath = np.zeros((N, 3)); br = np.r_[o1['breath'][:, :3], o2['breath'][:, :3]].astype(float); breath[~new] = br[first][old[~new]]; breath = fill(G, ~new | (np.asarray(Gc.sum(1)).ravel() == 0), breath)
    return dict(near=np.minimum(far, cKDTree(patches()).query(P1)[0] + .012), who=who, row=row, tex=tex, H=H, Q=Q_, o1=o1, o2=o2, t1=t1, t2=t2, n1=n1, w=w, P=P1, T=T1, T0=T0, src=src, kind=kind, W=Wn, D=D, N=Nn, breath=breath, moved=np.linalg.norm(P1 - np.where(new[:, None], P1, P[old]), axis=1) > 1e-6, AT=AT, low=low, aw=aw, s=s_, side=side, cl=cl, hr=hr, info=info, first=first, UV=UV, K=K, J=J)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def four(w):
    "the four strongest joints of every point, as whole numbers. The fifth is taken off all of them, so that nothing jumps where one joint takes over from another"
    top = np.argsort(-w, 1)[:, :5]; q = np.take_along_axis(w, top, 1); q = q[:, :4] - q[:, 4:]; top = top[:, :4]; q = q / q.sum(1, keepdims=True); b = np.floor(q * 255 + .5).astype(int); b[:, 0] += 255 - b.sum(1); top[b == 0] = 0; return top.astype(np.uint8), b.astype(np.uint8)
def out(r, tex, spot):
    "writes the figure. spot: a place in her picture with plain bright cloth, which the new sheets use; their shade is kept with their points"
    P, W, D, N, src, w, T0, T1, row, n1 = (r[k] for k in ('P', 'W', 'D', 'N', 'src', 'w', 'T0', 'T', 'row', 'n1')); n0 = len(w); o1, o2 = r['o1'], r['o2']; Z = len(tex); kept = row >= 0; pair = {}; vo, vw = list(range(n0)), w.tolist(); Ts = np.full_like(T1, -1); fr, fc = np.where(kept[:, None] & (T1 != np.where(kept[:, None], w[T0[np.maximum(row, 0)]], -9))); Ts[kept] = T0[row[kept]]
    for a, c in zip(fr, fc):
        v, q = int(T0[row[a], c]), int(T1[a, c]); assert v < n1
        if (v, q) not in pair: pair[(v, q)] = len(vo); vo.append(v); vw.append(q)
        Ts[a, c] = pair[(v, q)]
    fresh = np.unique(T1[~kept]); at = {int(q): len(vo) + i for i, q in enumerate(fresh)}; Ts[~kept] = np.vectorize(at.get)(T1[~kept]); vo += [-1] * len(fresh); vw += fresh.tolist(); vo, vw = np.array(vo), np.array(vw)
    # the shade of the sheets: from the cloth round them, evenly inwards
    at_ = lambda uv: tex[np.clip(((1 - uv[:, 1]) * Z).astype(int), 0, Z - 1), np.clip((uv[:, 0] * Z).astype(int), 0, Z - 1)]; c = np.zeros((len(P), 3)); cnt = np.zeros(len(P)); u_all = r['UV']; cloth_ = lin(at_(u_all)); q = np.isin(vw[:n0], fresh) | np.isin(src[vw], np.unique(src[fresh][src[fresh] >= 0]))[:n0]; np.add.at(c, w[q], cloth_[q]); np.add.at(cnt, w[q], 1); c = np.where(src[:, None] >= 0, c[np.maximum(src, 0)] / np.maximum(cnt[np.maximum(src, 0)], 1)[:, None], 0); kn = (src >= 0); kn[~np.isin(np.arange(len(P)), fresh)] = True; c = fill(even(graph(T1, len(P))) if 0 else graph(T1, len(P)), kn, c); base = lin(tex[int((1 - spot[1]) * Z), int(spot[0] * Z)]); shade = np.clip(c[fresh] / base, 0, 1)
    low = r['low']; pos = np.zeros((len(vo), 4), np.int16); pos[:n0, :3] = np.r_[o1['pos'][:, :3], o2['pos'][:, :3]]; mv = np.r_[r['moved'][vw[:n0]], np.ones(len(vo) - n0, bool)]; pos[mv, :3] = np.round((P[vw[mv]] - [0, 1 - low, 0]) * 25000)
    nor = np.zeros((len(vo), 4), np.int8); near = r['moved'][vw] | (vo < 0) | (np.linalg.norm(N[vw] * 127 - np.r_[np.r_[o1['nor'][:, :3], o2['nor'][:, :3]], np.zeros((len(vo) - n0, 3))], axis=1) > 6); nor[:n0, :3] = np.r_[o1['nor'][:, :3], o2['nor'][:, :3]]; nor[near, :3] = np.round(N[vw[near]] * 127)
    uv = np.where(vo[:, None] >= 0, u_all[np.maximum(vo, 0)], spot).astype(np.float32); top, b = four(W[vw])
    col = np.full((len(vo), 4), 255, np.uint8); col[vo < 0, :3] = np.round(shade * 255); br = np.zeros((len(vo), 4), np.int16); br[:, :3] = np.round(r['breath'][vw]); d = D[vw].reshape(len(vo), -1); arms_ = np.round(np.clip(d / .08, -1, 1) * 32767).astype(np.int16); arms_[np.abs(d).max(1) < 2e-4] = 0
    Q = {k: dict(v) for k, v in r['Q'].items()}; f2 = np.r_[np.zeros(n1, bool), np.ones(n0 - n1, bool), np.zeros(len(vo) - n0, bool)]; hd = np.where(~f2)[0]; ix = np.full(len(vo), -1); ix[hd] = np.arange(len(hd)); th = np.r_[Ts[kept & (row < len(r['t1']))], Ts[~kept]]; th = ix[th]; assert (th >= 0).all()
    used = np.unique(th); assert len(used) < 65536; j = np.full(len(hd), -1); j[used] = np.arange(len(used)); th = j[th]; hd = hd[used]; pick = lambda a, k: a[k]
    def lay(old, k, T=None):
        e = {m: v for m, v in old.items() if m not in ('pos', 'nor', 'uv', 'bi', 'bw', 'ix', 'breath', 'arms', 'armsIx', 'col')}; a = arms_[k]; j_ = np.where(np.abs(a).max(1) > 0)[0]; return dict(pos=pos[k].ravel(), nor=nor[k].ravel(), uv=uv[k].ravel(), bi=top[k].astype(np.uint8).ravel(), bw=b[k].astype(np.uint8).ravel(), ix=old['ix'] if T is None else T.astype(np.uint16).ravel(), breath=br[k].ravel(), armsIx=j_.astype(np.uint16), arms=a[j_].ravel(), col=col[k].ravel(), **e)
    Q['head'], Q['face'] = lay(Q['head'], hd, th), lay(Q['face'], np.where(f2)[0])
    if 'cloth' in Q: # the hem of the upper body no longer moves with the arms, so nor does what hangs from it
        q = Q['cloth']; q.pop('arms', None); q.pop('armsIx', None); m = len(q['pos']) // 4; bi_, bw_ = q['bi'].reshape(m, 4), q['bw'].reshape(m, 4) / 255.; A_ = [i for i, k in enumerate(r['K']) if k.startswith(('upperarm', 'lowerarm', 'clavicle', 'shoulder'))]; q['bi'], q['bw'] = (v.ravel() for v in four((lambda w: w / w.sum(1, keepdims=True))(sum(np.where(np.isin(bi_[:, [k]], A_), 0, np.eye(len(r['K']))[bi_[:, k]] * bw_[:, [k]]) for k in range(4)))))
    H = {**r['H'], 'col': 1, 'armsAt': r['AT']}; H.pop('parts', None); AL.write(f'{TO}/{r["who"]}.body', H, Q); print(r['who'], 'head', len(hd), 'points', len(th), 'triangles')
def clean(r):
    "takes the shade out of her picture that was painted into the creases: there the cloth gets the colour of the cloth round it, with its own fine grain"
    from lib import raster; tex = r['tex'].astype(np.float32); Z = len(tex); nm = cv2.imread(f'{FROM}/sayo-head_normal.webp')[..., ::-1].astype(np.float32) / 255; P, T1, row, w, T0, src, UV = (r[k] for k in ('P', 'T', 'row', 'w', 'T0', 'src', 'UV')); N = len(P); soft_ = cv2.GaussianBlur(tex, (0, 0), 4); px = soft_[np.clip(((1 - UV[:, 1]) * Z).astype(int), 0, Z - 1), np.clip((UV[:, 0] * Z).astype(int), 0, Z - 1)]; c = np.zeros((r['first'].size, 3)); np.add.at(c, w, px); c /= np.bincount(w, minlength=len(c))[:, None]; c = np.where(src[:, None] >= 0, c[np.maximum(src, 0)], 0)
    y = P[:, 1]; zone = r['cl'] & (r['near'] < .034) & (src >= 0) & (y > .17); zone = np.where(src >= 0, zone, True); G = graph(T1, N); lone = np.asarray(G.sum(1)).ravel() == 0; kn = ~zone | lone; dirty = ~kn & False; good = c.min(1) > .80; kn &= good | ~r['cl'] | lone; kn |= ~r['cl']; kn &= ~(r['hr'] & False); K2 = kn & r['cl'] & (src >= 0); lab = K2 | ~r['cl'] | lone; V = np.where((r['cl'] & ~lone)[:, None], c, np.median(c[K2], 0)); want = fill(G, lab, V); print('cloth repainted at', (~lab).sum(), 'points'); fade = S(.034, .022, r['near']) * r['cl']; fade[~lab & (r['near'] > .034)] = 1
    k = np.where(row >= 0)[0]; k = k[(fade[T1[k]] > 0).any(1) & r['cl'][T1[k]].all(1)]; tv = T0[row[k]]; u = np.unique(tv); ix = np.full(len(UV), -1); ix[u] = np.arange(len(u)); vw = np.full(len(UV), -1); vw[tv.ravel()] = T1[k].ravel(); q = vw[u]; uv = np.c_[UV[u, 0], 1 - UV[u, 1]]; im, hit = raster(Z, uv, ix[tv], [want[q], c[q], fade[q][:, None], np.clip(r['near'][q], 0, 1)[:, None]])
    hit = hit & (tex.mean(-1) > .30); a = im[..., 6:7]; gain = im[..., :3] / np.maximum(im[..., 3:6], .3); new = np.clip(tex * gain, im[..., :3] * .955, im[..., :3] * 1.035); tex = np.where(hit[..., None], tex * (1 - a) + new * a, tex); h2 = cv2.resize((hit * S(.022, .008, im[..., 7])).astype(np.float32), (len(nm),) * 2, interpolation=cv2.INTER_AREA)[..., None] * .85; nm = nm * (1 - h2) + np.array([.5, .5, 1], np.float32) * h2
    cv2.imwrite(f'{TO}/sayo-head_color.webp', np.round(np.clip(tex, 0, 1)[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92]); cv2.imwrite(f'{TO}/sayo-head_normal.webp', np.round(np.clip(nm, 0, 1)[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92]); return tex
def plain(r):
    "a place with even, bright cloth and no folds, well inside a piece of the picture"
    tex = r['tex']; nm = cv2.imread(f'{FROM}/sayo-head_normal.webp')[..., ::-1] / 255.; Z = len(tex); k = np.where(np.bincount(r['w'][:r['n1']], minlength=len(r['cl'])) == 1)[0]; first = r['first']; best = None
    for v in k:
        if v >= len(first) or not r['cl'][v]: continue
        u = r['UV'][first[v]]; a, b = int((1 - u[1]) * Z), int(u[0] * Z); q = tex[max(a - 9, 0):a + 10, max(b - 9, 0):b + 10].reshape(-1, 3); a2, b2 = int((1 - u[1]) * len(nm)), int(u[0] * len(nm)); m = nm[max(a2 - 5, 0):a2 + 6, max(b2 - 5, 0):b2 + 6].reshape(-1, 3); score = q.std(0).sum() * 6 + np.abs(m - [.5, .5, 1]).max(0).sum() * 1.5 - 1.2 * q.min()
        if best is None or score < best[0]: best = (score, u, q.mean(0))
    print('plain cloth at', best[1], best[2].round(3)); return best[1]
if __name__ == '__main__':
    rs = [main(who, low) for who, low in (('sayo', 0.), ('sayo-stand', .720030543732834))]; spot = plain(rs[0]); tex = clean(rs[0])
    for r in rs: out(r, tex, spot)
