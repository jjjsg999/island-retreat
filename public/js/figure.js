// figure.js: turns a pose, which is a plain list of numbers, into the turn of every joint.
// Feet and hands are given as places to be, and the knees and elbows are worked out from them, so planted feet stay planted.
import * as T from 'three';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), D = Math.PI / 180, { min, max, abs, sin, cos, acos, hypot } = Math, clamp = (v, a, b) => max(a, min(b, v)), lerp = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t), S = (a, b, x) => ease(clamp((x - a) / (b - a), 0, 1));
const m4 = new T.Matrix4(), X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1);
// The turn that carries one pair of directions onto another. The first of each pair is matched exactly.
const frame = (d, n) => { const a = d.clone().normalize(), b = n.clone().addScaledVector(a, -n.dot(a)).normalize(), c = a.clone().cross(b); return Q().setFromRotationMatrix(m4.makeBasis(a, b, c)); };
const turn = (d, n, d0, n0) => frame(d, n).multiply(frame(d0, n0).invert()), euler = (p, y, r) => Q().setFromEuler(new T.Euler(p * D, y * D, -r * D, 'YXZ')), about = (axis, deg) => Q().setFromAxisAngle(axis, deg * D);
// How much of a turn is about one axis.
const twistOf = (q, a) => { const d = q.x * a.x + q.y * a.y + q.z * a.z, t = new T.Quaternion(a.x * d, a.y * d, a.z * d, q.w); return t.lengthSq() < 1e-9 ? Q() : t.normalize(); };
// to: the palm goes to a place instead. fr says what the place is measured from: 0 the base of the neck, 1 the head, 2 the floor between the feet, 3 the hips, 4 and 5 the left and right shin just under the knee.
// t is the place, n the way the palm faces, f the way the fingers point, e the way the elbow points. x is always outwards from the hand's own side
function hand(s) { const o = {}; for (const [k, v] of Object.entries({ to: 0, fr: 0, tx: 0, ty: 0, tz: 0, nx: 0, ny: 0, nz: 1, fx: 0, fy: 1, fz: 0, ex: 1, ey: -.5, ez: 0 })) o[s + k] = v; return o; }
export const HAND = ['fr', 'tx', 'ty', 'tz', 'nx', 'ny', 'nz', 'fx', 'fy', 'fz', 'ex', 'ey', 'ez'];
export const STAND = {
  // hips: place from the resting one in body heights, and turn. side is a lean to the figure's own left
  px: 0, py: 0, pz: 0, pp: 0, pyaw: 0, pside: 0, cp: 0, cyaw: 0, cside: 0, hp: 0, hyaw: 0, hside: 0,
  // each arm: up = 0 hanging, 90 level, 180 overhead; fwd = 0 out to the side, 90 in front; bend at the elbow; el turns the elbow about the arm; palm turns the hand about the forearm
  Lup: 9, Lfwd: 8, Lbend: 10, Lel: 0, Lpalm: 0, Rup: 9, Rfwd: 8, Rbend: 10, Rel: 0, Rpalm: 0,
  // meet: the hands come to a place before the chest or above the head instead. mx apart, my up, mz forward, from the base of the neck, in body heights. point: which way the fingers go, 0 forward, 90 up
  meet: 0, mx: .0135, my: -.09, mz: .115, point: 90, curl: 14, spread: 0,
  // feet: ankle places in body heights from the middle of the mat, how far the toes turn out, heel lift. kn turns the knee outwards
  Lx: .055, Lz: 0, Ly: 0, Lout: 8, Lheel: 0, Lkn: 0, Rx: -.055, Rz: 0, Ry: 0, Rout: 8, Rheel: 0, Rkn: 0,
  // perch: one foot rests against the other leg, at this share of the way from the ankle to the knee
  Lperch: 0, Rperch: 0, at: .62, face: 0, gx: 0, gy: 0,
  // tuck: the head glides back over the shoulders. shr lifts both shoulders, prt brings them forward, in degrees. Lfc, Rfc: how far a foot is still turned from the way the body faces
  tuck: 0, shr: 0, prt: 0, Lfc: 0, Rfc: 0,
  // things in the room: bf a band under the feet, bh a band between the hands, wall a piece of wall to work at
  bf: 0, bh: 0, wall: 0,
  // on the mat: low says that the feet do not carry the body. The hips then rest at the height of a lying body (lie) or of thighs that stand on their knees (kneel), and hy is added.
  // kp: which way a knee points, 0 forward, 90 up, -90 down. fp: how far a foot is tipped about its ankle, 90 toes down, 180 the top of the foot on the mat. fs: how far it is rolled about its own length. prop: tips the back until straight arms reach the mat
  // shut: how far the eyes are closed
  shut: 0,
  // own: for Sayo, how much of her own gentle tilt of the head she keeps
  // sit: on a sofa the hips stay where they are. Lcu, Rcu: how much more one hand is curled than the other
  own: 0, sit: 0, Lcu: 0, Rcu: 0, low: 0, lie: 0, kneel: 0, hy: 0, prop: 0, Lkp: 0, Rkp: 0, Lfp: 0, Rfp: 0, Lfs: 0, Rfs: 0,
  ...hand('L'), ...hand('R')
};
// From one direction to another, some of the way along the shortest arc.
const arc = (a, b, t) => a.clone().applyQuaternion(Q().slerp(Q().setFromUnitVectors(a, b), t));
const CLOSED = [0, 0, 0];
// Eyes rest on whoever watches (life.watch, a place in the body's own space), however the head turns, and now and then glance aside (life.glance, in degrees). The upper lids go a little of the way with them: down when she looks down, up when she looks up.
// turn and at: how the head is turned and where its joint is now, joint: where that is at rest. most: how far the eyes go, in degrees
const aim = V(), back = Q();
function watch(b, turn, at, joint, o, life, most = 24) {
  const e = b.eyes, g = life.glance || CLOSED, r = e.roll * D; let x = o.gx, y = -o.gy; if (life.watch?.isVector3 && Math.abs(o.gx) + Math.abs(o.gy) < .5) { aim.copy(e.at).sub(joint).applyQuaternion(turn).add(at); aim.subVectors(life.watch, aim).applyQuaternion(back.copy(turn).invert()); const u = aim.x * cos(r) - aim.y * sin(r), v = aim.x * sin(r) + aim.y * cos(r); x = Math.atan2(u, aim.z) / D; y = Math.atan2(v, hypot(u, aim.z)) / D; }
  // when the head is turned far away, the eyes do not try to follow
  const far = 1 - S(most, most + 18, hypot(x, y)); x = clamp(x * far, -most, most) + g[0]; y = clamp(y * far, -16, 15) + g[1]; e.gaze.set(x * D + (e.turn || 0), y * D); return clamp(-y * .013, -.10, .30);
}
// Grace was supplied with a wide smile. life.face.smile says how much of it there is now: at 0 her face rests with the lips lightly parted, and from there her own smile opens. Her lips are never held closed, which looked tense: they only meet for a moment, for m, b and p. Cheeks, lower lids and the folds of the smile go with it.
function graces(b, F, m) { const x = F.smile ?? 1, s = clamp(x * .64 * S(.25, .85, x), 0, 1), rest = 1 - s, close = .76 * Math.pow(rest, .8); b.eyes.uniforms.eEase.value = .78 * rest; b.morph('calm', .52 * rest); b.morph('close', close + (.97 - close) * (m[3] || 0)); b.morph('open', m[0] * (.64 + .52 * close)); b.morph('wide', m[1] * .3); b.morph('round', m[2] * .9); for (const k of ['browL', 'browR', 'tender']) b.morph(k, F[k] || 0); }
export function figure(b) {
  const { rest: J, bones, parent, seat } = b, level = b.roll && euler(0, 0, -b.roll), H = seat ? seat.tall : 1.0 * (J.head.y + .16), G = {}, P0 = {}, w = {}; // G: turns, P0: places, both in the body's own space
  const order = Object.keys(J), kids = n => order.filter(k => parent[k] === n);
  const put = (n, q) => { G[n] = q.clone(); const p = parent[n]; P0[n] = p ? J[n].clone().sub(J[p]).applyQuaternion(G[p]).add(P0[p]) : P0[n] || J[n].clone(); };
  const placeOf = (n, q, at) => J[n].clone().sub(J[parent[n]]).applyQuaternion(q).add(at);
  const side = {};
  for (const s of ['L', 'R']) {
    const k = n => J[n + '.' + s], S0 = k('upperarm01'), E0 = k('lowerarm01'), W0 = k('wrist'), a = E0.clone().sub(S0), f = W0.clone().sub(E0), sg = s === 'L' ? 1 : -1, fd = k('finger3-1').clone().sub(W0).normalize(), ac = k('finger2-1').clone().sub(k('finger5-1')).normalize(), palm = fd.clone().cross(ac).normalize().multiplyScalar(sg);
    if (palm.y > 0) palm.negate(); // at rest the palms look down
    // how curled and how spread each finger is at rest, so that a pose can ask for a straight finger and get one
    const hg = fd.clone().cross(palm).normalize(), fing = {}; for (let i = 1; i <= 5; i++) { const p = [1, 2, 3].map(j => k(`finger${i}-${j}`)), d = [p[1].clone().sub(p[0]), p[2].clone().sub(p[1])]; d.push(d[1]); fing[i] = d.map(v => { v = v.clone().normalize(); return { curl: Math.atan2(v.dot(palm), v.dot(fd)) / D, lat: Math.asin(clamp(v.dot(hg), -1, 1)) / D }; }); }
    const h = k('upperleg01'), kn = k('lowerleg01'), an = k('foot'), th = kn.clone().sub(h), sh = an.clone().sub(kn), toe = k('toes').clone().sub(an).setY(0).normalize();
    side[s] = { hg, fing, sg, a, f, La: a.length(), Lf: f.length(), an0: a.clone().cross(f).normalize(), fd, palm, th, sh, Lt: th.length(), Ls: sh.length(), toe, kn0: th.clone().cross(toe.clone().negate()).normalize(), sole: an.y, out0: Math.atan2(toe.x * sg, toe.z) / D };
  }
  // Which way a positive turn about each hand axis goes is worked out once, by trying it.
  for (const q of Object.values(side)) { q.latSign = q.fd.clone().applyQuaternion(about(q.palm, -10)).dot(q.hg) < 0 ? 1 : -1; if (q.fd.clone().applyQuaternion(about(q.hg, -10)).dot(q.palm) < 0) q.hg = q.hg.clone().negate(), q.curlFlip = true;
    // some hands need a few degrees more for the palm to lie flat: palms together, then palm on the head or the floor
    q.lie = (b.tilt || [0, 0]).map(a => [q.fd.clone().applyQuaternion(about(q.hg, a)), q.palm.clone().applyQuaternion(about(q.hg, a))]); }
  let tipped = 0; // how far the back tips, on all fours, for this body's own arms to be nearly straight. learn() finds it
  const info = { H, side, G, P: P0, palm: { L: V(), R: V() }, o: STAND };
  // Hands and forearms stay outside of the body: b.relief is a coarse map of it. Where one of a few places along the forearm and the hand would lie deeper than its own thickness allows, the wrist is moved out just as far as that takes.
  // off: the way from the wrist to the fingers. slack: how much deeper a hand may lie that is meant to rest on something. Gives back how far the wrist was moved, and how near the hand is to the thigh
  const M_ = b.relief, STEP = M_.step, PI = Math.PI, HAND_ = [[0, .028], [.046, .034], [.080, .030], [.110, .016]], ARM_ = [[.35, .040], [.7, .033]], bump = (d, s = .004) => d > .06 ? d : s * Math.log1p(Math.exp(clamp(d / s, -20, 20))), net = (m, nx, ny, x, y) => { const i = Math.floor(x), j = Math.floor(y); if (i < 0 || j < 0 || i > nx - 2 || j > ny - 2) return -9; const a = m[j * nx + i], c = m[j * nx + i + 1], d = m[(j + 1) * nx + i], e = m[(j + 1) * nx + i + 1], u = x - i, v = y - j; return min(a, c, d, e) < -1 ? max(a, c, d, e) : (a * (1 - u) + c * u) * (1 - v) + (d * (1 - u) + e * u) * v; };
  const outside = (s, r, off, slack, fist, to) => {
    const g = side[s].sg, qc = G.spine01, qp = G.pelvis, legs = ['L', 'R'], push = V(), out = V(), l = V(), n = V(); let most = 0, gap = 1; const take = (v, d) => { if (d > most) most = d; for (const k of ['x', 'y', 'z']) if (abs(v[k]) > abs(out[k])) out[k] = v[k]; };
    const spots = [...HAND_.map(([k, w]) => [r.e.clone().addScaledVector(off, k * H), w + (k ? fist : 0), k]), ...ARM_.map(([k, w]) => [r.M.clone().lerp(r.e, k), w, -1])];
    for (const [p, w, k] of spots) { const thick = w - slack;
      // chest, belly and lap: the upper part goes with the chest, the lower one with the hips. Out by the shortest way: forwards, to the side, or up from the lap
      const up = l.copy(p).sub(P0.spine01).applyQuaternion(qc.clone().invert()).add(J.spine01).clone(), dn = l.copy(p).sub(P0.pelvis).applyQuaternion(qp.clone().invert()).add(J.pelvis).clone(), h = S(J.spine04.y, J.spine02.y, (up.y + dn.y) / 2), q0 = dn.clone().lerp(up, h), W = net(M_.flank, M_.NZ * 2, M_.NY, (q0.z - M_.z1) / STEP, (q0.y - M_.y0) / STEP), F = net(M_.front, M_.NX, M_.NY, q0.x / STEP + 14, (q0.y - M_.y0) / STEP), Lp = M_.lap ? net(M_.lap, M_.NX, M_.NZ, dn.x / STEP + 14, (dn.z - M_.z0) / STEP) : -9;
      const aside = W > -1 ? W + thick - abs(q0.x) : -1, ahead = F > -1 && q0.z > J.spine01.z - .01 ? F + thick - q0.z : -1, above = Lp > -1 && dn.z > .02 ? Lp + thick - dn.y : -1;
      const by = (list, q) => { if (!list.length) return; const [d0, way] = list.reduce((a, b) => b[0] < a[0] - .035 ? b : a) /* to the side only where that is much shorter: a hand that lies on the lap stays there */, d = min(bump(d0), .14); if (d > 1e-4) take((way === 0 ? n.set(0, 0, d) : way === 1 ? n.set(d * (q0.x < 0 ? -1 : 1), 0, 0) : n.set(0, d, 0)).applyQuaternion(way !== 2 && h > .5 ? qc : qp), d); };
      if (F > -1 && q0.z > J.spine01.z - .01 && (W > -1 || ahead < .05)) by([[ahead, 0], ...(W > -1 ? [[aside, 1]] : [])]); else if (W > -1 && !M_.lap && aside < .05) by([[aside, 1]]);
      if (Lp > -1 && dn.z > .02) by([[above, 2], ...(W > -1 ? [[aside, 1]] : [])]); else if (M_.lap && k >= 0 && W > -1 && dn.z <= .02 && dn.y < J.pelvis.y + .10) by([[aside, 1]]);
      for (const L of M_.limbs) for (const z of legs) { const e = z === 'L' ? 1 : -1, tq = G[L.turn + '.' + z], first = L.from === 'upperleg01', q = l.copy(p).sub(P0[L.from + '.' + z]).applyQuaternion(tq.clone().invert()); q.x *= e; const t = q.dot(L.dir), x = clamp(t / L.len * 8 + 4, 0, 11.999); if (t / L.len < (first ? -.6 : -.1) || t / L.len > 1.08) continue; q.addScaledVector(L.dir, -t); const a = (Math.atan2(q.z, q.x) / (PI / 4) + 8) % 8, i = Math.floor(x), j = Math.floor(a), at = (u, v) => L.wide[u * 8 + v % 8] || .05, R = lerp(lerp(at(i, j), at(i, j + 1), a - j), lerp(at(i + 1, j), at(i + 1, j + 1), a - j), x - i) + thick, d = q.length(); if (first && k > 0 && z === s) gap = min(gap, d - R + slack); const m = bump(R - d); if (m < 1e-4) continue;
        // outwards rather than forwards, when it hangs beside the leg
        n.copy(q).divideScalar(max(d, 1e-4)); const c = clamp(n.x, -1, 1); if (first && c > -.2) { n.x += .8; n.z *= n.z < 0 ? .1 : .5; } n.normalize(); const f = min(m / max(.45, n.dot(q) / max(d, 1e-4)), .16); n.multiplyScalar(f); n.x *= e; take(n.applyQuaternion(tq), f); } }
    to.add(out); return [most, gap];
  };
  // two bones from A towards B, bending away from the pole
  const two = (A, B, l1, l2, pole) => { const d = B.clone().sub(A), L = clamp(d.length(), abs(l1 - l2) + .001, (l1 + l2) * .9995); d.normalize(); const c = clamp((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1), p = pole.clone().addScaledVector(d, -pole.dot(d)).normalize(), M = A.clone().addScaledVector(d, l1 * c).addScaledVector(p, l1 * Math.sqrt(1 - c * c)); const e = A.clone().addScaledVector(d, L); return { M, e, d1: M.clone().sub(A).normalize(), d2: e.clone().sub(M).normalize(), n: d.clone().cross(p.clone().negate()).normalize() }; };
  function set(o, life = {}) {
    const br = life.breath || 0, sway = life.sway || [0, 0, 0], face = about(Y, o.face);
    info.o = o; const qp = face.clone().multiply(euler(o.pp - tipped * o.prop, o.pyaw, o.pside)); const loose = (1 - o.low) * (1 - o.sit); P0.pelvis = J.pelvis.clone().add(V(o.px * H + sway[0] * loose, o.py * H, o.pz * H + sway[1] * loose).applyQuaternion(face)); G.pelvis = qp;
    if (o.low && !seat) P0.pelvis.y = lerp(P0.pelvis.y, o.lie * b.fit.back + o.kneel * b.fit.kneel + o.hy * H, o.low);
    // where the feet want to be
    const feet = {};
    for (const s of ['L', 'R']) { const q = side[s], fa = about(Y, o.face + o[s + 'fc']), out = o[s + 'out'], fwd = V(sin(out * D) * q.sg, 0, cos(out * D)).applyQuaternion(fa), lift = o[s + 'heel'], tip = lift + o[s + 'fp'], up = V(0, 1, 0), r = V().crossVectors(up, fwd), f2 = fwd.clone().applyAxisAngle(r, tip * D), u2 = up.clone().applyAxisAngle(r, tip * D).applyAxisAngle(f2, o[s + 'fs'] * q.sg * D), at = V(o[s + 'x'] * H, q.sole + o[s + 'y'] * H, o[s + 'z'] * H).applyQuaternion(fa); if (lift > 0) { const len = J['toes.' + s].clone().sub(J['foot.' + s]).setY(0).length(); at.y += sin(lift * D) * len; at.addScaledVector(fwd, (1 - cos(lift * D)) * len); } feet[s] = { at, fwd: fwd.clone().lerp(V(0, 0, 1).applyQuaternion(fa), o.low), f2, u2, lift }; }
    // the hips come down until both legs reach
    if (o.low < .5 && !o.sit && !seat) for (let i = 0; i < 3; i++) for (const s of ['L', 'R']) { if (o[s + 'perch'] > .02 || o[s + 'y'] > .02) continue; const h = placeOf('upperleg01.' + s, qp, P0.pelvis), t = feet[s].at, R = (side[s].Lt + side[s].Ls) * .9965, dx = hypot(h.x - t.x, h.z - t.z); if (dx >= R) continue; const top = t.y + Math.sqrt(R * R - dx * dx); if (h.y > top) P0.pelvis.y -= h.y - top; }
    // back, neck and head
    const ch = life.chest || CLOSED, tuck = o.tuck - (life.slide || 0), cr = euler(o.cp - br * 2.6 + ch[0], o.cyaw + sway[2] * .6 + ch[1], o.cside + ch[2]), hr = euler(o.hp + br * 1.4 + (life.nod || 0), o.hyaw + (life.look || 0), o.hside + (life.tilt || 0)); if (level) hr.multiply(Q().slerp(level, 1 - o.own)); [['spine05', .13], ['spine04', .32], ['spine03', .56], ['spine02', .8], ['spine01', 1]].forEach(([n, k]) => put(n, qp.clone().multiply(Q().slerp(cr, k)))); const qc = G.spine01; [['neck01', .22], ['neck02', .45], ['neck03', .7], ['head', 1]].forEach(([n, k]) => put(n, qc.clone().multiply(Q().slerp(hr, k)).multiply(about(X, n === 'head' ? 3 * tuck : -21 * tuck))));
    // a mentor who sits on her heels keeps her legs as they are
    if (seat) { for (const n of order) if (/leg|foot|toes/.test(n)) put(n, qp); } else { for (const s of ['L', 'R']) leg(o, s, qp, feet, face, 0); for (const s of ['L', 'R']) if (o[s + 'perch'] > 0) leg(o, s, qp, feet, face, 1); }
    for (const s of ['L', 'R']) { put('eye.' + s, G.head.clone().multiply(euler(o.gy + (life.gaze?.[1] || 0), o.gx + (life.gaze?.[0] || 0), 0))); arm(o, s, qc, br, face); }
    // a ponytail hangs down, falls over the shoulder when the face looks at the floor, and falls to the far side when the back lies on it. One that is tied high (high) also never goes through the head or neck
    if (J.tail) { const c = V(0, 0, 1).applyQuaternion(qc).y, over = S(.25, .8, -c), dir = V(0, -(1 - c * c) - .5 * over, 0).addScaledVector(V(0, -1, -.1).applyQuaternion(qc), .12 + .5 * over).addScaledVector(V(-1, 0, 0).applyQuaternion(qc), .75 * over).addScaledVector(V(1, 0, 0).applyQuaternion(qc), max(0, c) * 1.3).normalize(), d0 = V(0, -1, -.06).normalize().applyQuaternion(G.head); if (b.high) { const l = dir.applyQuaternion(G.head.clone().invert()); l.z = min(l.z, -.06); l.normalize().applyQuaternion(G.head); } put('tail', Q().setFromUnitVectors(d0, dir).multiply(G.head)); }
    // hand the turns to the joints
    for (const n of order) { const p = parent[n]; if (p) bones[n].quaternion.copy(G[p]).invert().multiply(G[n]); else { bones[n].quaternion.copy(G[n]); bones[n].position.copy(P0[n]); } }
    const lid = b.eyes ? watch(b, G.head, P0.head, J.head, o, life) : 0, m = life.mouth || CLOSED, f = life.face, shut = clamp(max(lid + (life.blink || 0) * (1 - lid), o.shut), -.14, 1); if (b.eyes) b.eyes.uniforms.eShut.value = shut; b.morph('breath', br); b.morph('blink', shut); 
    if (b.faces?.includes('calm')) { graces(b, f || {}, m); return; } b.morph('open', m[0]); b.morph('wide', m[1]); b.morph('round', m[2]); if (b.faces) for (const k of b.faces) b.morph(k, f?.[k] || 0);
  }
  function arm(o, s, qc, br, face) {
    const q = side[s], g = q.sg, on = o[s + 'to'], M = (x, y, z) => V(x * g, y, z).applyQuaternion(qc); let up = o[s + 'up'] + br * 1.2, fwd = o[s + 'fwd'], up2 = up, spot, el2, hq, flatten = 0;
    if (on > 0) { // where the wrist has to be for the palm to lie on its place
      const place = o => {
        const fr = o[s + 'fr'], shin = fr > 4.5 ? 'lowerleg01.R' : 'lowerleg01.L', fq = fr > 3.5 ? G[shin] : fr > 2.5 ? G.pelvis : fr > 1.5 ? face : fr > .5 ? G.head : qc, W = n => V(o[s + n + 'x'] * g, o[s + n + 'y'], o[s + n + 'z']).applyQuaternion(fq), base = fr > 3.5 ? P0[shin] : fr > 2.5 ? P0.pelvis : fr > 1.5 ? V() : fr > .5 ? P0.head : P0.neck01, n = W('n').normalize(), f = W('f').normalize(), mat = o.low && fr > 1.5 && fr < 2.5;
        const u = V(o[s + 'tx'] * g, o[s + 'ty'], o[s + 'tz']), z = b.skull; if (z && fr > .5 && fr <= 1.5) u.set(u.x * z[0] + z[3], u.y * z[1] + z[4], u.z * z[2] + z[5]);
        return { at: base.clone().add(u.applyQuaternion(fq).multiplyScalar(H)).addScaledVector(f, -.052 * H).addScaledVector(n, -.013 * H), el: W('e').normalize(), turn: turn(f, n, ...(mat ? [q.fd, q.palm] : q.lie[1])), flat: fr < 1.5 || o.low && fr < 3.5 ? 1 - o.bh : 0 };
      }, now = place(o); if (o[s + 'was']) { const was = place(o[s + 'was']), k = o[s + 'way']; now.at.lerpVectors(was.at, now.at, k); now.el.lerpVectors(was.el, now.el, k).normalize(); now.turn.copy(was.turn.slerp(now.turn, k)); now.flat = lerp(was.flat, now.flat, k); }
      spot = now.at; el2 = now.el; hq = now.turn; flatten = now.flat; const l = spot.clone().sub(placeOf('upperarm01.' + s, qc, placeOf('shoulder01.' + s, qc, placeOf('clavicle.' + s, qc, P0.spine01)))).applyQuaternion(qc.clone().invert()).normalize(); up2 = lerp(up, acos(clamp(-l.y, -1, 1)) / D, on); fwd = lerp(fwd, clamp(Math.atan2(l.z, max(.15, l.x * g)) / D, -40, 95), on);
    }
    const high = S(35, 175, lerp(up2, lerp(25, 165, S(-.06, .27, o.my)), o.meet));
    // the shoulder blade lifts as the arm goes up, and comes forward as it reaches in front
    const lift = high * 23 + br * 2.2 + o.shr, ahead = (fwd / 90) * S(20, 90, up2) * (1 - S(110, 170, up2)) * 12 + o.prt, qk = qc.clone().multiply(Q().setFromEuler(new T.Euler(0, -ahead * g * D, lift * g * D, 'YXZ'))); put('clavicle.' + s, qk);
    let sh = qk.clone(), A, r, u, p, hang = 0; /* hang: the hand is right beside the thigh */ const l1 = q.La, l2 = q.Lf;
    for (let i = 0; i < 2; i++) {
      put('shoulder01.' + s, sh); A = placeOf('upperarm01.' + s, G['shoulder01.' + s], P0['shoulder01.' + s]);
      const e = up * D, a = o[s + 'fwd'] * D, d = M(sin(e) * cos(a), -cos(e), sin(e) * sin(a)), bend = clamp(o[s + 'bend'], 2, 150) * D, reach = Math.sqrt(l1 * l1 + l2 * l2 + 2 * l1 * l2 * cos(bend)), f = clamp(o[s + 'fwd'] / 90, -1, 1), mid = V(lerp(0, .5, max(0, f)), lerp(-.5, -1, max(0, f)), lerp(-1, -.05, max(0, f))), pl = up < 90 ? V(.25, 0, -1).lerp(mid, up / 90) : mid.lerp(V(1, 0, -.45), min(1, (up - 90) / 90)); p = M(pl.x, pl.y, pl.z).applyAxisAngle(d, o[s + 'el'] * g * D);
      let to = A.clone().addScaledVector(d, reach);
      if (o.meet > 0) { const neck = P0.neck01, m = neck.clone().add(M(o.mx * H, o.my * H, o.mz * H)), pm = M(.9, -.75, -.25).lerp(M(1, .1, -.12), S(-.06, .27, o.my)).normalize(); const v1 = to.clone().sub(A), v2 = m.sub(A), len = lerp(v1.length(), v2.length(), o.meet), k = Q().setFromUnitVectors(v1.clone().normalize(), v2.clone().normalize()); to = A.clone().add(v1.normalize().applyQuaternion(Q().slerp(k, o.meet)).multiplyScalar(len)); p.lerp(pm, o.meet).normalize(); }
      if (on > 0) { const v1 = to.clone().sub(A), v2 = spot.clone().sub(A), len = lerp(v1.length(), v2.length(), on); v1.normalize(); v2.normalize();
        // a hand that has far to go swings out to the side and round, the way an arm does
        const far = S(60, 125, acos(clamp(v1.dot(v2), -1, 1)) / D), way = arc(arc(v1, v2, .5), M(.86, -.12, .50).normalize(), far); to = A.clone().addScaledVector(arc(arc(v1, way, on), arc(way, v2, on), on), len); p.lerp(el2, on).normalize(); }
      r = two(A, to, l1, l2, p); if (!o.sit && i) { const curl = .020 * S(25, 60, o.curl + o[s + 'cu']) * (1 - max(on, o.meet)), way = o[s + 'was'] ? o[s + 'way'] : 1, there = S(.85, 1, on) * S(.75, 1, max(way, 1 - way)), slack = max(.012 * o.meet, lerp(.012 * on, .10, there)), off = V(); /* a hand that has arrived where it was sent stays there; on its way it keeps clear */ for (let k = 0; k < 7; k++) { off.copy(r.d2); if (on > 0) off.lerp(V().copy(q.fd).applyQuaternion(hq), on).normalize(); if (o.meet > 0) off.lerp(M(-.02, sin(o.point * D), cos(o.point * D)), S(.35, 1, o.meet)).normalize(); const [m, gap] = outside(s, r, off, slack, curl, to); hang = (1 - on) * (1 - o.meet) * S(.045, .012, gap); if (m < 2e-4) break; r = two(A, to, l1, l2, p); } }
      u = turn(r.d1, r.n, q.a, q.an0); const swing = Q().setFromUnitVectors(q.a.clone().normalize().applyQuaternion(qk), r.d1).multiply(qk); var half = swing.slerp(u, .5); sh = qk.clone().slerp(half, .3 + .25 * high);
    }
    put('upperarm01.' + s, half); put('upperarm02.' + s, u); const way = r.d1.clone().applyQuaternion(qc.clone().invert()); way.x *= g; b.arm(s, way); const fo = turn(r.d2, r.n, q.f, q.an0);
    // the hand carries on from the forearm, or lies flat against the other hand
    let ha = Q().setFromAxisAngle(r.d2, o[s + 'palm'] * g * D).multiply(fo); if (o.meet > 0) { const e = o.point * D, fd = M(-.02, sin(e), cos(e)), pn = M(-1, 0, 0); ha.slerp(turn(fd, pn, ...q.lie[0]), S(.35, 1, o.meet)); }
    if (on > 0) ha.slerp(hq, S(.3, 1, on)); info.palm[s].copy(r.e).add(q.fd.clone().multiplyScalar(.052 * H).addScaledVector(q.palm, .013 * H).applyQuaternion(ha));
    const tw = twistOf(fo.clone().invert().multiply(ha), q.f.clone().normalize()); put('lowerarm01.' + s, fo.clone().multiply(Q().slerp(tw, .15))); put('lowerarm02.' + s, fo.clone().multiply(Q().slerp(tw, .6))); put('wrist.' + s, ha);
    const close = on * flatten, flat = S(.5, 1, o.meet), snug = max(flat, S(.3, 1, close)), cu = lerp(lerp(o.curl + o[s + 'cu'], 9, close), 0, flat); for (let i = 1; i <= 5; i++) {
      const F = q.fing[i]; let sum = 0;
      for (let j = 1; j <= 3; j++) {
        const n = `finger${i}-${j}.${s}`; let c, l;
        if (i === 1) { c = F[j - 1].curl * lerp(.8, .25, max(flat, hang)); l = lerp(F[j - 1].lat * .8, Math.sign(F[0].lat) * 17, max(snug, hang)); } /* a thumb next to the thigh lies along the hand, not across the palm */
        else { sum += cu * (.55 + .14 * i) * (j === 1 ? .8 : j === 2 ? 1.2 : .7); c = sum + (j > 1 ? 2 : 0); l = (3.4 - i) * lerp(1.6 + o.spread, .5, snug) * Math.sign(q.fing[2][0].lat - q.fing[5][0].lat); }
        put(n, ha.clone().multiply(about(q.palm, (F[j - 1].lat - l) * -q.latSign)).multiply(about(q.hg, F[j - 1].curl - c)));
      }
    }
  }
  function leg(o, s, qp, feet, face, pass) {
    const q = side[s], t = feet[s], g = q.sg, A = placeOf('upperleg01.' + s, qp, P0.pelvis); let to = t.at.clone(), pole = t.fwd.clone().multiplyScalar(cos(o[s + 'kp'] * D)).addScaledVector(Y, sin(o[s + 'kp'] * D)).applyAxisAngle(Y, o[s + 'kn'] * g * D), fd = t.f2.clone(), u = t.u2.clone(); const k = o[s + 'perch'];
    if (pass) { // the sole rests on the inside of the standing leg, toes down, knee out to the side
      const z = s === 'L' ? 'R' : 'L', an = P0['foot.' + z], kn = P0['lowerleg01.' + z], hp = P0['upperleg01.' + z], h = o.at, on = h < 1 ? an.clone().lerp(kn, h) : kn.clone().lerp(hp, h - 1), out = V(g, 0, .12).applyQuaternion(face).normalize(), e = ease(k), side_ = .052 + .028 * S(.3, 1.4, h) + q.sole * .62; const spot = on.clone().addScaledVector(out, side_ * H / 1.6).add(V(0, .035, 0)); to.lerp(spot, e); to.addScaledVector(V(0, 0, 1).applyQuaternion(face), sin(k * Math.PI) * .10); pole.lerp(V(g * 1, .1, .42).applyQuaternion(face), S(0, .8, k)).normalize(); const sole = turn(V(.10 * g, -1, .28).applyQuaternion(face), out, q.toe, Y), now = turn(fd, u, q.toe, Y).slerp(sole, S(.1, .95, k)); var fq = now;
    }
    const r = two(A, to, q.Lt, q.Ls, pole), up = turn(r.d1, r.n, q.th, q.kn0), lo = turn(r.d2, r.n, q.sh, q.kn0), swing = Q().setFromUnitVectors(q.th.clone().normalize().applyQuaternion(qp), r.d1).multiply(qp); put('upperleg01.' + s, swing.slerp(up, .45)); put('upperleg02.' + s, up); const way = r.d1.clone().applyQuaternion(qp.clone().invert()); way.x *= g; b.leg(s, way); fq ||= turn(fd, u, q.toe, Y);
    const tw = twistOf(lo.clone().invert().multiply(fq), q.sh.clone().normalize()); put('lowerleg01.' + s, lo); put('lowerleg02.' + s, lo.clone().multiply(Q().slerp(tw, .4))); put('foot.' + s, fq); const toe = t.lift * (1 - k); put('toes.' + s, toe > 0 ? about(V().crossVectors(Y, t.fwd), -toe).multiply(fq) : fq.clone().multiply(about(V().crossVectors(Y, q.toe), -4 * k)));
  }
  const learn = p => { for (tipped = -10; tipped < 11; tipped += 1) { set({ ...STAND, ...p }); if (P0['wrist.L'].distanceTo(P0['upperarm01.L']) > (side.L.La + side.L.Lf) * .982) break; } };
  // free: how much the head moves by itself. own: which way it likes to lean, in degrees
  // lively: her face can move, and how far she lifts her head to look at you, in degrees (sitting, she would look up from under her brows)
  return { set, info, learn, manner: b.manner, free: b.roll ? 1 : .5, own: b.roll ? 2.5 : 0, lively: b.faces ? (seat ? -3.6 : -.8) : 0 };
}
// The guide who lies on her front stays as she is. She only breathes, blinks, speaks, moves her head by a few degrees together with the hand it rests on, and sways her feet.
export function lying(b) {
  const J = b.rest, info = { H: b.seat.tall, lies: true, o: { ...STAND, low: 0 }, P: {} }, few = (v, m) => m * Math.tanh(v / m), at = J.head.clone().sub(J.pelvis);
  const set = (o, life = {}) => {
    const br = life.breath || 0, f = life.feet || [0, 0], m = life.mouth || CLOSED, q = b.bones.head.quaternion.copy(euler(few(o.hp * .4 + (life.nod || 0) * .7 - br * .7, 4), few(o.hyaw * .3 + (life.look || 0) * .6, 4.6), few(o.hside * .3 + (life.tilt || 0) * .5, 3.8))); b.bones.shin.quaternion.copy(euler(f[0], 0, f[1]));
    const lid = watch(b, q, J.head, J.head, o, life, 22), shut = clamp(max(lid + (life.blink || 0) * (1 - lid), o.shut), -.14, 1); b.eyes.uniforms.eShut.value = shut; b.morph('breath', br); b.morph('blink', shut); graces(b, life.face || {}, m);
  };
  // lively: see figure(). manner: she rests most of the time, and her smiles are short (alive.js). A small smile while she speaks hardly shows; one that is meant does
  return { set, info, manner: { warm: [.72, 1.0], spell: [4, 7.5], calm: [11, 20] }, learn() {}, free: 1, own: 0, lively: b.faces ? -.4 : 0 };
}
export const blend = (a, b, t) => { const o = {}; for (const k in STAND) o[k] = lerp(a[k] ?? STAND[k], b[k] ?? STAND[k], t); return o; }, pose = p => ({ ...STAND, ...p });
