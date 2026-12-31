// alive.js: what makes a face live between and during the words. For whoever has a face that can move: Sayo and Grace, in all of their figures, and Naomi.
// It gives, for every moment, the shapes of the face, where the eyes glance, the blink, and the small moves of the head. figure.js puts them on her.
//   At rest two faces take turns: her calm one, which is there first, and a warm one with a small smile.
//   While she speaks, brows and head go with the words that carry weight (sound/<voice>/beats.json, made by tools/sound/beats.py), and the face takes the mood of the sentence.
//   She looks at you most of the time, looks aside now and then as people do when they think, and blinks where a part of a sentence ends.
const any = (a, b) => a + (b - a) * Math.random(), { min, max, exp, sin, PI } = Math, clamp = (v, a, b) => max(a, min(b, v)), S = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
// How each mood looks: smile, tender brows, brows a little up
const MOOD = { w: [1.05, 0, .10], p: [.50, 0, 0], c: [.10, .85, 0], q: [.62, .20, .18] };
// Things that she answers with: how long, smile, tender, nods as [when, how far down in degrees, how long], and a lean of the head
const ANSWER = { hello: [4.6, 1.15, .05, [[.12, 2.6, .60]], 1.8], yes: [2.4, 1.15, 0, [[.05, 3.6, .50], [.55, 2.0, .45]], 1.5], praise: [3.6, 1.4, .1, [[.10, 2.6, .60]], 2.5], care: [3.2, .10, 1, [[.15, 2.4, .85]], 3.5] };
// Written beats: the mood, then time and weight of each beat. A weight of 0 is the end of a part.
export const beats = code => { const l = []; for (let i = 1; i + 2 < code.length; i += 3) l.push({ t: parseInt(code.slice(i, i + 2), 36) / 50, w: +code[i + 2] }); return { mood: code[0], list: l }; };
// A value that follows its goal without a jump and without swinging: w is how quickly.
const follow = (w, v = 0) => { let d = 0; return { get v() { return v; }, to(goal, dt, q = w) { const n = max(1, Math.ceil(dt * q / .5)), h = dt / n; for (let i = 0; i < n; i++) { d += (q * q * (goal - v) - 2 * q * d) * h; v += d * h; } return v; }, set(x) { v = x; d = 0; } }; };
// warm: how much she smiles in a warm spell. spell: how many seconds one lasts. calm: how many seconds she rests in between. rest: how much of the smile stays while she rests
export function alive({ warm: much = [.75, 1.1], spell = [9, 16], calm = [7, 12], rest = 0 } = {}) {
  let clock = 0, warm = 0, turn = 0, line = null, plan = null, answer = null, since = 9, was = 0;
  const f = { smileL: follow(4.6), smileR: follow(3.9), press: follow(8), cheek: follow(4.6), tender: follow(4), browL: follow(15), browR: follow(15) }, head = { nod: follow(9), look: follow(3.4), tilt: follow(3), slide: follow(2.6) }, chest = [follow(2.2), follow(1.7), follow(1.6)], eye = [follow(70), follow(70)], hold = [0, 0, 0, 0]; let uneven = 0, small = null, smallAt = 4, calmTill = 0, gulp = null, gulpAt = any(9, 16), still = 1, moveAt = 2.5, glance = [0, 0], backAt = 0, glanceAt = 3, tiny = [0, 0], tinyAt = 0, shut = null, blinkAt = 1.6, inhale = follow(7), slow = 1;
  let shutAt = -9; const close = (often = 1) => { if (Math.random() < often && !shut && (often === 1 || clock - shutAt > 1.8)) shutAt = clock, blinkAt = max(blinkAt, clock + any(2.2, 5)), shut = { at: clock, len: slow * any(.92, 1.1), again: Math.random() < .08 }; };
  const aside = (len, x = any(6, 12) * (Math.random() < .5 ? -1 : 1), y = any(-5, 4)) => { glance = [x, y]; backAt = clock + len; if (Math.abs(x) > 7) close(.35); };
  // a new sentence: which of its beats lift the brows, which make her nod, and where the head goes for each part
  const begin = code => {
    const b = beats(code); let part = 0; plan = { mood: MOOD[b.mood] ? b.mood : 'p', hits: [], stops: [], end: b.list.at(-1)?.t || 0 };
    for (const { t, w } of b.list) { if (!w) { plan.stops.push({ t }); part = 0; continue; } const strong = w > 5, r = Math.random(); plan.hits.push({ t, w: w / 9, brow: strong || r < .38 ? any(.35, .6) + w * .05 : 0, uneven: any(-.16, .16), nod: r > .18 || strong ? any(.75, 1.25) * (1.2 + w * .36) : 0, sway: r <= .6 ? any(-3, 3) : 0, lean: any(-1.6, 1.6), first: !part++ }); }
    pose(1); const first = plan.hits[0]; if (first && first.t > .35 && Math.random() < .4) aside(first.t - .12);
  };
  // where the head rests for a while: down, aside, leaning, and how far the neck slides forward (or, less than 0, back). It tends to go to the other side from where it was
  const pose = k => { hold[0] = any(-2.2, 2.4) * k; hold[1] = clamp(-hold[1] * .45 + any(-6.5, 6.5), -9.5, 9.5) * k; hold[2] = clamp(-hold[2] * .4 + any(-5, 5), -7.5, 7.5) * k; hold[3] = any(-.14, .26) * k; uneven = any(-.26, .26); };
  // small things that a face does by itself: the lips press together, a brow goes up, half a smile (not in the first seconds, when she is calm)
  const little = () => { const r = Math.random(); small = { at: clock, kind: r < .4 ? 'press' : r < .7 || clock < calmTill ? 'brow' : 'half', len: any(.9, 1.7), side: Math.random() < .5 ? -1 : 1, size: any(.55, 1) }; };
  return {
    // the start of a session, or of a page: her calm face comes first
    start() { warm = 0; turn = calmTill = clock + any(9, 14); answer = null; line = plan = null; },
    react(kind) { const a = ANSWER[kind]; if (a) { answer = { at: clock, len: a[0], smile: kind === 'hello' ? max(a[1], much[1]) : a[1], tender: a[2], nods: a[3], lean: a[4] * (Math.random() < .5 ? -1 : 1) }; glanceAt = max(glanceAt, clock + a[0]); backAt = 0; } },
    // said: the sentence that is spoken now, {k: its name, t: seconds since it began, code: its beats}. free: how much the head may move, 0 to 1. closed: how far the eyes are closed for longer. soon: she is about to speak. led: the breath is led by an exercise. night: 0 to 1
    tick(dt, { said = null, mouth = null, free = 1, closed = 0, soon = false, led = false, night = 0 } = {}) {
      clock += dt; slow = 1 + night * .28; still += (free - still) * min(1, dt * 3); if (said?.code && said.k + said.at !== line) { line = said.k + said.at; begin(said.code); } if (!said) { line = null; if (plan) { plan = null; since = 0; moveAt = clock + any(.8, 2); } since += dt; }
      const t = said && plan ? said.t : -9, talk = t > -1; let nod = 0, sway = 0, tip = 0, brow = 0, slant = 0, lean = 0, lift = 0, weight = 0;
      // ---- the words ----
      if (talk) {
        for (const h of plan.hits) { const d = t - h.t; if (h.first && !h.done && d > -.30) { h.done = 1; if (h !== plan.hits[0]) pose(1); } if (d < -.3 || d > .7) continue; const up = S(-.20, -.04, d) * (1 - S(.10, .46, d)); brow = max(brow, h.brow * up); slant += h.uneven * up; weight = max(weight, h.w * S(-.12, 0, d) * (1 - S(.10, .30, d))); if (d > -.14 && d < .42) nod += h.nod * sin(PI * clamp((d + .14) / .56, 0, 1)) ** 2 * 1.5; { const k = S(-.2, .1, d) * (1 - S(.3, .7, d)); sway += h.sway * k; tip += h.lean * k; } }
        for (const s of plan.stops) if (!s.done && t > s.t) { s.done = 1; close(.5); } if (plan.mood === 'q') lift = .55 * S(plan.end - .55, plan.end, t);
      }
      // ---- the mood ----
      if (clock > turn && !talk && !answer) { warm = warm ? 0 : any(...much); turn = clock + (warm ? any(...spell) : any(...calm)); if (Math.random() < .5) close(); }
      const m = MOOD[talk ? plan.mood : 'p'], after = talk ? 1 : exp(-since * .55); let smile = talk ? max(m[0], warm * .75 * (plan.mood !== 'c')) : warm, tender = talk ? m[1] : 0; was += ((talk ? m[0] : 0) - was) * min(1, dt * (talk ? 6 : .7)); if (!talk) smile = max(smile, was * after); // a smile does not stop when the sentence does
      if (answer) { const a = clock - answer.at; if (a > answer.len) { answer = null; warm = max(warm, .6); turn = clock + any(6, 10); } else { const k = S(0, .3, a) * (1 - S(answer.len - .9, answer.len, a)); smile = answer.tender > .5 ? smile * (1 - k) + answer.smile * k : max(smile, answer.smile * k); tender = max(tender, answer.tender * k); lean = answer.lean * k; for (const [at, far, len] of answer.nods) if (a > at && a < at + len) nod += far * sin(PI * (a - at) / len) ** 2; } }
      smile = max(smile, rest * (1 - tender)); smile *= 1 - .14 * night - .30 * closed; const open = mouth ? mouth[0] : 0;
      // ---- small things in between, and now and then she swallows ----
      let press = 0, half = 0, swallow = 0; if (!talk && !answer && clock > smallAt) { little(); smallAt = clock + any(3.5, 8.5) * slow; } if (small) { const a = (clock - small.at) / small.len, k = S(0, .3, a) * (1 - S(.55, 1, a)) * small.size; if (a > 1 || talk && small.kind === 'press') small = null; else if (small.kind === 'press') press = k; else if (small.kind === 'brow') { brow = max(brow, k * .55); slant += small.side * .45 * k; } else half = small.side * k; }
      if (!talk && !soon && clock > gulpAt) { gulp = clock; gulpAt = clock + any(16, 34); } if (gulp !== null) { const a = clock - gulp; swallow = S(0, .28, a) * (1 - S(.38, .85, a)); press = max(press, .45 * S(0, .2, a) * (1 - S(.4, .7, a))); if (a > .95) gulp = null; }
      // ---- the head: it stays for a while, then finds another place. The neck slides with it, and the chest follows later and less ----
      if (!talk && clock > moveAt) { pose(Math.random() < .3 ? 0 : 1.15); moveAt = clock + any(2.6, 6) * slow; }
      const breath = inhale.to(soon && !led ? 1 : 0, dt), h = { nod: head.nod.to(hold[0] + nod, dt, 16) - breath * .8, look: head.look.to(hold[1] + sway, dt, talk ? 4.2 : 2.6), tilt: head.tilt.to(hold[2] + lean + tip, dt, talk ? 3.6 : 2.4) }, slide = head.slide.to(hold[3] + (talk ? .05 : 0) + weight * .16, dt, talk ? 5 : 2.4), body = [chest[0].to((hold[0] * .5 + hold[3] * 7 + weight * 1.2) * still, dt), chest[1].to(h.look * .30 * still, dt), chest[2].to(h.tilt * .28 * still, dt)];
      // ---- the eyes ----
      if (clock > glanceAt) { if (closed < .3 && !answer) aside(any(.5, 1.3) * slow); glanceAt = clock + (talk ? any(4, 8) : any(4.5, 10)) * slow; } if (backAt && clock > backAt) { backAt = 0; glance = [0, 0]; close(.15); } if (clock > tinyAt) { tiny = [any(-.7, .7), any(-.5, .5)]; tinyAt = clock + any(.5, 1.9); }
      if (clock > blinkAt) { close(); blinkAt = clock + any(2.8, 7.5) * (1 + .25 * night); } let blink = 0; if (shut) { const a = (clock - shut.at) / shut.len; blink = S(0, .085, a) * (1 - S(.115, .30, a)); if (a > .34) { blinkAt = max(blinkAt, clock + 1.3); shut = shut.again ? { at: clock + .05, len: slow, again: false } : null; } }
      const up = 1.05 * Math.tanh((brow + lift + m[2] * talk + breath * .16) / 1.05); // raised, never surprised
      return {
        face: { ...(l => ({ smileL: l[0], smileR: l[1], smile: (l[0] + l[1]) / 2 }))([f.smileL.to(max(0, smile * (1 + uneven) + max(0, half) * .7), dt) * (1 - .22 * open), f.smileR.to(max(0, smile * (1 - uneven) + max(0, -half) * .7), dt) * (1 - .22 * open)]), press: f.press.to(press, dt), swallow, cheek: f.cheek.to(smile * .95 + weight * .10, dt), tender: f.tender.to(tender * (1 - .4 * closed), dt), browL: f.browL.to((up * (1 + slant)) * (1 - .7 * closed), dt), browR: f.browR.to((up * (1 - slant)) * (1 - .7 * closed), dt) },
        nod: h.nod * still, look: h.look * still, tilt: h.tilt * still, slide: slide * still, chest: body, glance: [eye[0].to(glance[0] + tiny[0], dt), eye[1].to(glance[1] + tiny[1], dt)], blink, breath: breath * .30,
        // the weighted words open the mouth more, the others less; before she speaks the lips part for a breath
        mouth: mouth ? [mouth[0] * (.80 + .34 * weight), mouth[1] * .85, mouth[2], mouth[3] || 0] : [breath * .13, 0, 0, 0]
      };
    }
  };
}
