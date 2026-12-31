// landing.js: the landing page. The three coaches sit on the sofa and look at you. Whoever fits the time of day greets you and suggests one thing; each of the three is one tap away, on her button or on herself.
import { player } from './player.js';
import { sound } from './sound.js';
import { COACHES, greeting, partOf, lateIn } from './welcome.js';
import { SEATS } from './lounge.js';
const FIGURE = { naomi: 'naomi', sayo: 'sayo-stand', grace: 'grace-sit' }, WHO = Object.fromEntries(Object.entries(FIGURE).map(([a, b]) => [b, a]));
export function landing({ $, el, room, now, minutes, yes, meet, awake }) {
  let hello = greeting(now()), crew = [], speaking = null, greeted = false; const came = {}, players = {}, nod = {};
  // In company they smile sooner and longer than when they lead, but never without a pause
  const playerOf = n => players[n] ||= (p => { p.base(SEATS[n].pose); return p; })(player({ warm: n === 'naomi' ? [1.15, 1.45] : [.95, 1.25], spell: [10, 18], calm: [4, 7], rest: n === 'naomi' ? .50 : .30 }));
  // Whoever greets comes first, then Naomi, then the others.
  const order = () => [...new Set([FIGURE[hello.who], 'naomi', ...Object.values(FIGURE)])];
  function draw() {
    hello = greeting(now()); const late = lateIn(now()); $('hellowho').textContent = COACHES.find(c => c[0] === hello.who)[1]; $('hellosay').textContent = hello.say; $('helloyes').replaceChildren(el('span', 'Yes'), el('small', `${minutes(hello.go)} min`)); $('helloyes').onclick = () => { sound.hush(); yes(hello); };
    $('first').replaceChildren(...COACHES.map(([id, name, does, more]) => { const b = el('button', '', { onclick: () => { sound.hush(); meet(id); } }); b.dataset.who = id; b.append(el('b', name), el('i', does), el('small', more)); b.addEventListener('focus', () => b.matches(':focus-visible') && smile(id)); b.addEventListener('pointerenter', e => e.pointerType === 'mouse' && smile(id)); return b; }), ...(late ? [(b => { b.className = 'dark'; b.append(el('b', "I'm awake now"), el('small', 'A dark screen and a quiet voice.')); return b; })(el('button', '', { onclick: awake }))] : []));
  }
  // She notices that you look at her
  let clock = 0; const smile = id => { const n = FIGURE[id]; if (!(clock > (nod[n] || 0))) return; nod[n] = clock + 5; players[n]?.react('hello'); };
  return {
    draw, get hello() { return hello; }, get crew() { return crew; }, FIGURE, players,
    // Fetches the three. there: called when somebody has come, with all who are here by then
    come(there) { return Promise.allSettled(order().map(n => came[n] ||= room.bring(n).then(() => { came[n].here = true; there?.(); }).catch(e => { delete came[n]; throw e; }))).then(r => { if (r.every(x => x.status === 'rejected') || !came.naomi?.here) throw new Error('nobody came'); }); },
    get here() { return order().filter(n => came[n]?.here); },
    sit() { const was = crew.map(c => c.name), l = this.here; crew = room.gather(l).map(c => ({ ...c, who: WHO[c.name], p: playerOf(c.name) })); crew.filter(c => !was.includes(c.name)).forEach((c, i) => { c.p.base(SEATS[c.name].pose); c.hello = clock + .5 + i * .9 + (c.who === hello.who ? 0 : .6); }); this.tick(.01, 0); },
    leave() { if (room.party) room.gather(null); crew = []; speaking = null; },
    // The greeting is spoken once, and only when a press has already allowed sound. In the night the page is silent: somebody may be asleep next to you.
    greet(open) { if (greeted || !open() || !sound.on || partOf(now()) === 'night') return; greeted = true; this.say(open); },
    say(open) { const h = hello, w = FIGURE[h.who]; return sound.voices(w, [h.say]).then(() => { if (!open() || !crew.some(c => c.name === w)) return; speaking = w; sound.say(w, h.say); }); },
    tick(dt, night) { clock += dt; for (const c of crew) { if (c.hello && clock > c.hello) { c.hello = 0; c.p.react('hello'); } const talks = speaking === c.name; c.p.tick(dt, c.b.fig, room.viewerOf(c), talks ? sound.mouth(c.name) : null, talks ? sound.saying(c.name) : null, night); } },
    // a tap on one of them
    at(e) { const n = room.meets(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); return n && WHO[n]; }
  };
}
