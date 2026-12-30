// alive.js: what makes a face live between and during the words. For whoever has a face that can move (Sayo, in both of her figures).
// It gives, for every moment, the shapes of the face, where the eyes glance, the blink, and the small moves of the head. figure.js puts them on her.
//   At rest two faces take turns: her calm one, which is there first, and a warm one with a small smile.
//   While she speaks, brows and head go with the words that carry weight (sound/<voice>/beats.json, made by tools/sound/beats.py), and the face takes the mood of the sentence.
//   She looks at you most of the time, looks aside now and then as people do when they think, and blinks where a part of a sentence ends.
const any = (a, b) => a + (b - a) * Math.random(), { min, max, exp, sin, PI } = Math, clamp = (v, a, b) => max(a, min(b, v)), S = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
// How each mood looks: smile, tender brows, brows a little up
const MOOD = { w: [1.05, 0, .10], p: [.50, 0, 0], c: [.10, .85, 0], q: [.62, .20, .18] };
// Things that she answers with: how long, smile, tender, nods as [when, how far down in degrees, how long], and a lean of the head
const ANSWER = { yes: [2.4, 1.15, 0, [[.05, 3.6, .50], [.55, 2.0, .45]], 1.5], praise: [3.6, 1.4, .1, [[.10, 2.6, .60]], 2.5], care: [3.2, .10, 1, [[.15, 2.4, .85]], 3.5] };
// Written beats: the mood, then time and weight of each beat. A weight of 0 is the end of a part.
export const beats = code => { const l = []; for (let i = 1; i + 2 < code.length; i += 3) l.push({ t: parseInt(code.slice(i, i + 2), 36) / 50, w: +code[i + 2] }); return { mood: code[0], list: l }; };
// A value that follows its goal without a jump and without swinging: w is how quickly.
const follow = (w, v = 0) => { let d = 0; return { get v() { return v; }, to(goal, dt, q = w) { const n = max(1, Math.ceil(dt * q / .5)), h = dt / n; for (let i = 0; i < n; i++) { d += (q * q * (goal - v) - 2 * q * d) * h; v += d * h; } return v; }, set(x) { v = x; d = 0; } }; };
export function alive() {
  let clock = 0, warm = 0, turn = 0, line = null, plan = null, answer = null, since = 9, was = 0;
  const f = { smile: follow(4.2), cheek: follow(4.6), tender: follow(4), browL: follow(15), browR: follow(15) }, head = { nod: follow(9), look: follow(3.4), tilt: follow(3) }, eye = [follow(70), follow(70)], hold = [0, 0, 0]; let still = 1, moveAt = 2.5, glance = [0, 0], backAt = 0, glanceAt = 3, tiny = [0, 0], tinyAt = 0, shut = null, blinkAt = 1.6, inhale = follow(7), slow = 1;
  let shutAt = -9; const close = (often = 1) => { if (Math.random() < often && !shut && (often === 1 || clock - shutAt > 1.8)) shutAt = clock, blinkAt = max(blinkAt, clock + any(2.2, 5)), shut = { at: clock, len: slow * any(.92, 1.1), again: Math.random() < .08 }; };
  const aside = (len, x = any(6, 12) * (Math.random() < .5 ? -1 : 1), y = any(-5, 4)) => { glance = [x, y]; backAt = clock + len; if (Math.abs(x) > 7) close(.35); };
  // a new sentence: which of its beats lift the brows, which make her nod, and where the head goes for each part
  const begin = code => {
    const b = beats(code); let part = 0; plan = { mood: MOOD[b.mood] ? b.mood : 'p', hits: [], stops: [], end: b.list.at(-1)?.t || 0 };
    for (const { t, w } of b.list) { if (!w) { plan.stops.push({ t }); part = 0; continue; } const strong = w > 5, r = Math.random(); plan.hits.push({ t, w: w / 9, brow: strong || r < .38 ? any(.35, .6) + w * .05 : 0, uneven: any(-.16, .16), nod: r > .22 || strong ? any(.7, 1.15) * (.9 + w * .26) : 0, sway: r <= .5 ? any(-1.6, 1.6) : 0, first: !part++ }); }
    pose(1); const first = plan.hits[0]; if (first && first.t > .35 && Math.random() < .4) aside(first.t - .12);
  };
  const pose = k => { hold[0] = any(-1, 1.2) * k; hold[1] = clamp(-hold[1] * .4 + any(-3.6, 3.6), -5, 5) * k; hold[2] = clamp(-hold[2] * .4 + any(-2.8, 2.8), -4.5, 4.5) * k; };
  return {
    // the start of a session, or of a page: her calm face comes first
    start() { warm = 0; turn = clock + any(9, 14); answer = null; line = plan = null; },
    react(kind) { const a = ANSWER[kind]; if (a) { answer = { at: clock, len: a[0], smile: a[1], tender: a[2], nods: a[3], lean: a[4] * (Math.random() < .5 ? -1 : 1) }; glanceAt = max(glanceAt, clock + a[0]); backAt = 0; } },
    // said: the sentence that is spoken now, {k: its name, t: seconds since it began, code: its beats}. free: how much the head may move, 0 to 1. closed: how far the eyes are closed for longer. soon: she is about to speak. led: the breath is led by an exercise. night: 0 to 1
    tick(dt, { said = null, mouth = null, free = 1, closed = 0, soon = false, led = false, night = 0 } = {}) {
      clock += dt; slow = 1 + night * .28; still += (free - still) * min(1, dt * 3); if (said?.code && said.k + said.at !== line) { line = said.k + said.at; begin(said.code); } if (!said) { line = null; if (plan) { plan = null; since = 0; moveAt = clock + any(.8, 2); } since += dt; }
      const t = said && plan ? said.t : -9, talk = t > -1; let nod = 0, sway = 0, brow = 0, uneven = 0, lean = 0, lift = 0, weight = 0;
      // ---- the words ----
      if (talk) {
        for (const h of plan.hits) { const d = t - h.t; if (h.first && !h.done && d > -.30) { h.done = 1; if (h !== plan.hits[0]) pose(1); } if (d < -.3 || d > .7) continue; const up = S(-.20, -.04, d) * (1 - S(.10, .46, d)); brow = max(brow, h.brow * up); uneven += h.uneven * up; weight = max(weight, h.w * S(-.12, 0, d) * (1 - S(.10, .30, d))); if (d > -.14 && d < .42) nod += h.nod * sin(PI * clamp((d + .14) / .56, 0, 1)) ** 2 * 1.5; sway += h.sway * S(-.2, .1, d) * (1 - S(.3, .7, d)); }
        for (const s of plan.stops) if (!s.done && t > s.t) { s.done = 1; close(.5); } if (plan.mood === 'q') lift = .55 * S(plan.end - .55, plan.end, t);
      }
      // ---- the mood ----
      if (clock > turn && !talk && !answer) { warm = warm ? 0 : any(.75, 1.1); turn = clock + (warm ? any(9, 16) : any(7, 12)); if (Math.random() < .5) close(); }
      const m = MOOD[talk ? plan.mood : 'p'], after = talk ? 1 : exp(-since * .55); let smile = talk ? max(m[0], warm * .75 * (plan.mood !== 'c')) : warm, tender = talk ? m[1] : 0; was += ((talk ? m[0] : 0) - was) * min(1, dt * (talk ? 6 : .7)); if (!talk) smile = max(smile, was * after); // a smile does not stop when the sentence does
      if (answer) { const a = clock - answer.at; if (a > answer.len) { answer = null; warm = max(warm, .6); turn = clock + any(6, 10); } else { const k = S(0, .3, a) * (1 - S(answer.len - .9, answer.len, a)); smile = answer.tender > .5 ? smile * (1 - k) + answer.smile * k : max(smile, answer.smile * k); tender = max(tender, answer.tender * k); lean = answer.lean * k; for (const [at, far, len] of answer.nods) if (a > at && a < at + len) nod += far * sin(PI * (a - at) / len) ** 2; } }
      smile *= 1 - .14 * night - .30 * closed; const open = mouth ? mouth[0] : 0;
      // ---- the head: it stays for a while, then finds another place ----
      if (!talk && clock > moveAt) { pose(Math.random() < .3 ? 0 : 1.15); moveAt = clock + any(3.2, 7.5) * slow; }
      const breath = inhale.to(soon && !led ? 1 : 0, dt), h = { nod: head.nod.to(hold[0] + nod, dt, 16) - breath * .8, look: head.look.to(hold[1] + sway, dt, talk ? 4.2 : 2.6), tilt: head.tilt.to(hold[2] + lean, dt, talk ? 3.6 : 2.4) };
      // ---- the eyes ----
      if (clock > glanceAt) { if (closed < .3 && !answer) aside(any(.5, 1.3) * slow); glanceAt = clock + (talk ? any(4, 8) : any(4.5, 10)) * slow; } if (backAt && clock > backAt) { backAt = 0; glance = [0, 0]; close(.15); } if (clock > tinyAt) { tiny = [any(-.7, .7), any(-.5, .5)]; tinyAt = clock + any(.5, 1.9); }
      if (clock > blinkAt) { close(); blinkAt = clock + any(2.8, 7.5) * (1 + .25 * night); } let blink = 0; if (shut) { const a = (clock - shut.at) / shut.len; blink = S(0, .085, a) * (1 - S(.115, .30, a)); if (a > .34) { blinkAt = max(blinkAt, clock + 1.3); shut = shut.again ? { at: clock + .05, len: slow, again: false } : null; } }
      const up = 1.05 * Math.tanh((brow + lift + m[2] * talk + breath * .16) / 1.05); // raised, never surprised
      return {
        face: { smile: f.smile.to(smile, dt) * (1 - .22 * open), cheek: f.cheek.to(smile * .95 + weight * .10, dt), tender: f.tender.to(tender * (1 - .4 * closed), dt), browL: f.browL.to((up * (1 + uneven)) * (1 - .7 * closed), dt), browR: f.browR.to((up * (1 - uneven)) * (1 - .7 * closed), dt) },
        nod: h.nod * still, look: h.look * still, tilt: h.tilt * still, glance: [eye[0].to(glance[0] + tiny[0], dt), eye[1].to(glance[1] + tiny[1], dt)], blink, breath: breath * .30,
        // the weighted words open the mouth more, the others less; before she speaks the lips part for a breath
        mouth: mouth ? [mouth[0] * (.80 + .34 * weight), mouth[1] * .85, mouth[2], mouth[3] || 0] : [breath * .13, 0, 0, 0]
      };
    }
  };
}
