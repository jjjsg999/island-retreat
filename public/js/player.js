// player.js: takes the trainer through a list of steps, keeps the breathing ring in time, and gives the body its small signs of life.
import { STAND, HAND, pose } from './figure.js';
import { alive } from './alive.js';
import { P } from './poses.js';
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, ease = t => t * t * t * (t * (6 * t - 15) + 10), soft = t => .5 - .5 * Math.cos(Math.PI * t), part = (a, b, t) => ease(clamp((t - a) / (b - a), 0, 1));
// How the body is held: standing, on the back, on hands and knees, or on one side. Between two of these the picture fades, and the trainer is there already.
const held = o => !o.low ? 'up' : o.lie ? 'back' : Math.abs(o.pside) > 40 ? o.pside > 0 ? 'left' : 'right' : 'knees'; const DIP = .5;
// manner: how much and how long somebody smiles, where that differs from her own way (alive.js)
export function player(manner = {}) {
  let base = P.stand, from = pose(P.stand), to = pose(P.stand), cur = { ...STAND }, t = 1e9, T = 1, list = [], i = -1, left = 0, on = null, playing = false, breath = 0, idle = 0, clock = 0, blinkAt = 2, blink = 0, b0 = 0, step = null, along = 0, cut = false, talking = 0, mouth = [0, 0, 0, 0], face = null, whose = null;
  // Now and then the head tips to one side, turns or nods a little, stays there for a while and comes upright again: tilt, turn, nod in degrees
  let was = [0, 0, 0], will = [0, 0, 0], gone = 9, takes = 1, next = 3; const head = [0, 0, 0], any = (a, b) => a + (b - a) * Math.random();
  function gesture(dt, fig, still) { gone += dt; if (clock > next) { was = [...head]; const up = Math.abs(will[0]) + Math.abs(will[1]) > 1 && Math.random() < .6, side = Math.random() < .5 ? -1 : 1; will = up ? [0, 0, 0] : [side * any(2, 5) + (fig.own || 0), side * any(-2, 6), any(-1.5, 2.6)]; takes = any(1.3, 2.3); gone = 0; next = clock + takes + (up ? any(2.5, 6) : any(1.8, 4.5)); } const e = ease(clamp(gone / takes, 0, 1)); for (let i = 0; i < 3; i++) head[i] = lerp(was[i], will[i], e); return head.map(v => v * still * (fig.free || 0)); }
  function at(k) { // the shape k of the way along, with the feet picked up and set down one after the other
    const e = ease(k), o = {}; for (const n in STAND) o[n] = lerp(from[n], to[n], e);
    // hands join last and part first
    o.meet = to.meet > from.meet ? lerp(from.meet, to.meet, part(.42, 1, k)) : lerp(from.meet, to.meet, part(0, .62, k)); for (const n of ['mx', 'my', 'mz', 'point']) if (from.meet < .01) o[n] = to[n]; else if (to.meet < .01) o[n] = from[n];
    // joined hands go round the face, not through it
    if (from.meet > .5 && to.meet > .5) o.mz += Math.sin(Math.PI * e) * Math.min(.13, Math.abs(from.my - to.my) * .36);
    // a hand sent to a place goes straight there, wherever that place was before. From one part of the body to another, it has two places for a while
    for (const s of ['L', 'R']) if (from[s + 'to'] < .01 || to[s + 'to'] < .01) for (const n of HAND) o[s + n] = (from[s + 'to'] < .01 ? to : from)[s + n]; else if (from[s + 'fr'] !== to[s + 'fr']) { for (const n of HAND) o[s + n] = to[s + n]; o[s + 'was'] = from; o[s + 'way'] = e; }
    // turning round: the body turns, and the feet follow one after the other
    const spin = to.face - from.face; if (Math.abs(spin) > 5) ['L', 'R'].forEach((s, i) => { const u = part(...((spin > 0) === (s === 'L') ? [.04, .56] : [.44, .96]), k); o[s + 'fc'] = from.face + spin * u - o.face; o[s + 'y'] += Math.sin(Math.PI * u) * .03; });
    let n = 0; const moves = ['L', 'R'].filter(s => (from[s + 'perch'] + to[s + 'perch'] === 0) && (Math.abs(from[s + 'x'] - to[s + 'x']) + Math.abs(from[s + 'z'] - to[s + 'z']) > .02 || Math.abs(from[s + 'out'] - to[s + 'out']) > 12));
    for (const s of moves) { const w = moves.length > 1 ? (n++ ? [.46, .96] : [.04, .54]) : [.1, .9], u = part(w[0], w[1], k), far = Math.hypot(from[s + 'x'] - to[s + 'x'], from[s + 'z'] - to[s + 'z']); for (const q of ['x', 'z', 'out', 'heel']) o[s + q] = lerp(from[s + q], to[s + q], u); o[s + 'y'] += Math.sin(Math.PI * u) * Math.min(.034, far * .22 + .004); }
    return o;
  }
  const go = n => { i = n; step = list[i]; if (!step) { playing = false; on.done?.(); return; } from = { ...cur }; to = pose(step.p || to); cut = held(from) !== held(to); T = Math.max(Math.abs(to.face - from.face) > 70 ? 2.6 : .01, step.t || 2); t = 0; along = 0; left = step.len; b0 = breath; on.step?.(step, i, cut, !!to.low); };
  return {
    // steps need a length in seconds, worked out beforehand from the words
    start(steps, handlers, k = 0) { if (!k) face?.start(); list = steps; on = handlers; playing = true; go(k); }, stop() { playing = false; list = []; step = null; from = { ...cur }; to = pose(base); cut = false; t = from.low && base === P.stand ? 1e9 : 0; T = 2.4; },
    // outside a session: an easy change of shape
    go(p) { if (playing) return; from = { ...cur }; to = pose(p); cut = false; t = 0; T = 2.8; },
    // the shape that this trainer waits in: standing, or sitting on her heels
    base(p) { base = p; face?.start(); from = to = cur = pose(p); cut = false; t = 1e9; },
    get step() { return step; }, get left() { return left; }, get index() { return i; }, get playing() { return playing; }, jump(n) { go(n); }, get shape() { return cur; }, get dark() { return cut && t < DIP; }, set(p) { from = to = cur = pose(p); t = 1e9; },
    // 0 to 1, how full the ring is, and which way it is going
    get ring() { if (!playing || !step?.b) return null; const k = clamp((step.len - left) / step.len, 0, 1); return { way: step.b, k, full: step.b === 'in' ? soft(k) : 1 - soft(k) }; },
    // the face of the one who has one: start() begins with her calm look, react() answers with a nod and a smile
    react(kind) { face?.react(kind); },
    // watch: where the person who watches is. lips: the shape of the mouth just now. said: the sentence that is spoken, and how far it is
    tick(dt, fig, watch, lips, said, night = 0) {
      clock += dt; t += dt; idle += dt; const k = clamp(t / T, 0, 1); cur = cut ? { ...(t < DIP ? from : to) } : k < 1 ? at(k) : { ...to }; if (step?.f) { along += dt; const m = step.f(along), w = ease(clamp(along / .8, 0, 1)); for (const n in m) cur[n] = lerp(cur[n], m[n], w); } const r = this.ring; const want = r ? r.full : .5 - .5 * Math.cos(clock * 2 * Math.PI / 5.2); breath += (want - breath) * (1 - Math.exp(-dt * 5));
      if (clock > blinkAt) { blink = 1; blinkAt = clock + 2.4 + Math.random() * 3.6; } blink = Math.max(0, blink - dt * 6.5); const c = clock, w = Math.sin; const calm = Math.max(cur.Lperch, cur.Rperch);
      // The head keeps still where the exercise is for the neck or the eyes are closed, and moves less on the mat.
      const busy = Math.abs(cur.hp) + Math.abs(cur.hyaw) + Math.abs(cur.hside) + cur.tuck * 20 + (Math.abs(cur.cp) + Math.abs(cur.cyaw) + Math.abs(cur.cside)) / 2, free = clamp(1 - busy * (1 - .8 * cur.sit) / 26, 0, 1) * (1 - .6 * cur.shut), live = Math.min(1, dt * 30); for (let i = 0; i < 4; i++) mouth[i] += ((lips ? lips[i] : 0) - mouth[i]) * live;
      const sway = [(w(c * .53) * .0022 + w(c * .91 + 1) * .0014) * (1 + calm * 1.6), (w(c * .41 + 2) * .002 + w(c * .83) * .0012), w(c * .37) * .7], feet = [w(c * .55) * 3.2 + w(c * .21 + 1) * 2.4, w(c * .37 + 2) * 1.3];
      if (fig.lively) { // a face that can move: alive.js leads it
        if (!face || whose !== fig) { whose = fig; face = alive({ ...fig.manner, ...manner }); face.start(); } const a = face.tick(dt, { said, mouth: lips || mouth[0] > .02 ? mouth : null, free, closed: cur.shut, soon: playing && left < .42 && !!list[i + 1]?.say, led: !!r, night }); fig.set(cur, { ...a, breath: Math.min(1.25, breath + a.breath), sway, nod: a.nod + w(c * .47 + .6) * .35 * free + fig.lively * free, look: a.look + w(c * .29) * .5 * free, watch, feet });
      } else {
        const h = gesture(dt, fig, free * (cur.low && !fig.info.o.own ? .3 : 1)); talking += ((lips ? 1 : 0) - talking) * Math.min(1, dt * 3);
        fig.set(cur, { breath, blink: blink > 0 ? Math.sin(Math.min(1, (1 - blink) * 1.15) * Math.PI) : 0, sway, nod: w(c * .47 + .6) * .5 + h[2] + talking * (w(c * 2.3) * .7 + w(c * 3.7 + 1) * .5), look: w(c * .29) * .9 + h[1] + talking * w(c * 1.3) * .8, tilt: h[0] + talking * w(c * .9 + 2) * .7, mouth, feet });
      }
      if (playing) { left -= dt; if (left <= 0) go(i + 1); }
    }
  };
}
