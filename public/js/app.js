// app.js: the menu, the sessions, and everything the buttons and the TV remote's keys do.
import { makeRoom } from './room.js';
import { player } from './player.js';
import { sound, LEVELS } from './sound.js';
import { SESSIONS, ORDER, CLOSE } from './sessions.js';
import { COURSES, SRC } from './courses.js';
import { SLEEP, SRC2, LESSONS } from './sleep.js';
import { sleepPages } from './sleepui.js';
import { landing } from './landing.js';
import { lateIn, partOf } from './welcome.js';
import { P } from './poses.js';
const $ = i => document.getElementById(i), get = (k, d) => { try { return localStorage.getItem('ir.' + k) || d; } catch { return d; } }, put = (k, v) => { try { localStorage.setItem('ir.' + k, v); } catch { /* private window */ } };
// Who leads by day. Hana ('woman'), Ren ('man') and Emi ('emi') are parked: their files stay, and a name put back in this list is in the menu again.
const TRAINERS = [['naomi', 'Naomi']], PLACES = [['summer', 'Garden room, summer'], ['autumn', 'Garden room, autumn'], ['terrace', 'Cherry terrace'], ['rest', 'Resting room']], page = p => document.body.dataset.page = p, tall = () => innerWidth < innerHeight;
// The time of day. ?hour=21 in the address shows the page as it is then
const HOUR = +(/[?&]hour=(\d+)/.exec(location.search)?.[1] ?? -1), nowIs = () => { const d = new Date(); if (HOUR >= 0) d.setHours(HOUR, 0); return d; };
let feet = get('stance', 'sit') === 'stand', lie = get('stance', 'sit') === 'lie', who = get('who', ''), season = get('season', 'autumn'), nest = get('nest', 'rest'), light = get('light', ''), plan = [], picked = null, paused = false, last = 0, clock = 0, wake = null, quietAt = 0; if (!TRAINERS.some(t => t[0] === who)) who = TRAINERS[0][0];
// A browser that cannot draw 3D, or a connection that drops, gets a plain sentence instead of an endless wait.
const LOST = 'The room could not be loaded. Check your connection, then open this page again.', sorry = t => { $('loading').firstElementChild.textContent = t; $('loading').classList.add('sorry'); $('home').hidden = $('play').hidden = true; page('load'); }; let ready = false; for (const n of ['error', 'unhandledrejection']) addEventListener(n, () => { if (!ready && !$('loading').classList.contains('sorry')) sorry(LOST); });
{ const c = document.createElement('canvas'); if (!c.getContext('webgl2')) { sorry('This browser cannot draw the room. Please open this page in Chrome, Edge or Safari.'); throw new Error('no 3D'); } }
const room = makeRoom($('view')), body = player(), open_ = () => document.body.dataset.page === 'home' && !level && !sayo;
/* ---- how long things take ---- */
// What was picked is the name of a course, or a list of poses. Both come apart into parts, one after the other.
const BOOK = { ...COURSES, ...SLEEP }, SOURCES = { ...SRC, ...SRC2 }, SMALL = Object.fromEntries(LESSONS.map(l => [l.id, l])), asleep = p => p && (typeof p === 'string' ? p in SLEEP : p[0] in SMALL), guide = p => !asleep(p) ? who : SLEEP[p]?.lie ? 'grace' : (Array.isArray(p) ? feet : SLEEP[p].stand) ? 'sayo-stand' : 'sayo';
const parts = p => typeof p === 'string' ? BOOK[p].blocks : p.map(id => SESSIONS[id] || SMALL[id]), GAP = .35, len = (s, w) => { const v = s.say ? sound.length(w, s.say) + GAP + (s.pause || 0) : 0; return Math.max(s.t || 0, s.d || 0, v); };
// A small lesson is told sitting or standing, the way she is just now.
const onFeet = s => s.p === P.sit ? { ...s, p: P.rise } : s.p === P.sitOut ? { ...s, p: P.riseOut } : s;
const stepsOf = p => { const l = parts(p), told = feet && Array.isArray(p) && asleep(p); return l.flatMap((b, n) => b.steps.map(s => ({ ...(told ? onFeet(s) : s), title: b.name, n, dim: b.dim }))).concat(typeof p !== 'string' && l.length > 1 ? CLOSE.map(s => ({ ...s, title: l.at(-1).name, n: l.length - 1 })) : []); }, minutes = p => Math.max(1, Math.round(stepsOf(p).reduce((a, s) => a + len(s, guide(p)), 0) / 60));
/* ---- the menu ---- */
const el = (tag, text, more = {}) => Object.assign(document.createElement(tag), { textContent: text, ...more });
const card = (name, text, foot, onclick) => { const b = el('button', '', { onclick }); b.append(el('b', name), el('small', text), el('i', foot)); return b; };
// The menu has three steps: the landing page with the three coaches (landing.js), what to move for, and the four poses. Naomi leads to Move, Sayo and Grace lead to Rest, which has its own pages (sleepui.js).
const STEPS = [['Island Retreat', 'Come and sit with us.', 'first'], ['Move', 'What would you like to do?', 'goals'], ['A gentle stretch', 'Choose a pose, or take all four.', 'poses']], lead = t => $('lead').textContent = t; let level = 0;
function menu() {
  land.draw();
  $('goals').replaceChildren(...Object.entries(COURSES).map(([id, c]) => card(c.short, c.good, `${minutes(id)} min`, () => ask(id))), card('A gentle stretch', 'Four easy yoga poses.', `${minutes(ORDER)} min for all`, () => list(2)));
  $('poses').replaceChildren(...ORDER.map(id => { const s = SESSIONS[id]; return card(s.name, s.good, `${s.kind}, ${minutes([id])} min`, () => pick([id])); })); $('allmin').textContent = `${minutes(ORDER)} min`;
  const row = (f, list, now, set) => { const l = $(f).firstElementChild; $(f).replaceChildren(l, ...list.map(([k, t]) => { const b = document.createElement('button'); b.textContent = t; b.setAttribute('aria-pressed', k === now()); b.onclick = () => { set(k); $(f).querySelectorAll('button').forEach((x, i) => x.setAttribute('aria-pressed', list[i][0] === k)); }; return b; })); };
  $('who').hidden = TRAINERS.length < 2; row('who', TRAINERS, () => who, k => { who = k; put('who', k); room.trainer(k); menu(); });
}
// Going back, the card that was open has the focus again.
function list(to, focus = true) { const from = level; level = to; document.body.dataset.level = to; $('hello').hidden = !!to; if (!to) land.draw(); STEPS.forEach(([, , id], i) => $(id).hidden = i !== to); $('soon').hidden = to !== 1; $('all').hidden = to !== 2; $('back').hidden = !to; $('name').textContent = STEPS[to][0]; lead(STEPS[to][1]); dress(); if (focus) (to ? to < from && [...$(STEPS[to][2]).children].at(-1) || $(STEPS[to][2]).firstElementChild : $('first').firstElementChild).focus({ preventScroll: true }); if (to !== from) cast(); }
let near = '', dipped = false; const place = () => { const home = document.body.dataset.page !== 'play'; document.body.dataset.view = home ? '' : near; if (room.party) { room.look(...(tall() ? [0, -.36, 1.24] : innerWidth > innerHeight * 2 ? [-.40, -.30, 1.30] : [-.34, 0, 1])); return; } if (sayo && lie) { room.look(...(home ? tall() ? [0, -1, 1.72, 'menu'] : [-.42, -.80, 1.9, 'menu'] : tall() ? [0, -.36, 1.36, 'lead'] : [0, -.84, 2.0, 'lead'])); return; } if (sayo && !feet) { room.look(...(home ? tall() ? [0, -.78, 1.46] : [-.40, -.92, 1.78] : tall() ? [0, -.20, 1.28] : [0, -.86, 1.66])); return; } room.look(...(home ? tall() ? [0, -.36, sayo ? 1.5 : 1] : innerWidth > innerHeight * 2 && !sayo ? [-.62, -.04, 1.28] : [sayo ? -.44 : -.34, 0, 1] : near === 'mat' ? tall() ? [0, -.55, 1.04] : [0, -1, Math.max(1, 1.95 * Math.min(1, innerWidth / innerHeight / 1.66))] : near ? tall() ? [0, .10, 1.8] : [0, .64, 2.15] : tall() ? [0, -.10, 1] : [0, 0, 1])); };
function home() { dusk(false); if (asleep(picked) && document.body.dataset.page === 'play') { rested(); return; } near = ''; lift(); page('home'); $('home').hidden = false; $('play').hidden = true; paused = false; sound.pause(false); sound.hush(); body.stop(); dress(); cast(); place(); sleepOk(); }
/* ---- who is in the room: all three on the sofa while the landing page is open, one trainer everywhere else ---- */
const land = landing({ $, el, room, now: nowIs, minutes: go => minutes(go === 'stretch' ? ORDER : go), yes: h => h.go === 'stretch' ? pick(ORDER) : h.go in COURSES ? ask(h.go) : (rest_(h.who), show(h.go)), meet: id => id === 'naomi' ? (sound.wake(), list(1)) : rest_(id), awake: () => { rest_(lie ? 'grace' : 'sayo'); pages.night(); } });
// To Sayo or Grace. Sayo sits or stands, the way she was last
let from_ = 'naomi'; function rest_(w) { from_ = w; lie = w === 'grace'; feet = !lie && get('stance', 'sit') === 'stand'; put('stance', lie ? 'lie' : feet ? 'stand' : 'sit'); mentor(true); }
// After dark the paper is dark too
function dress() { const on = !sayo && document.body.dataset.page === 'home' && after() > 0; if (!sayo) document.body.classList.toggle('evening', on); }
const wait = ms => new Promise(r => setTimeout(r, ms));
async function cast() { // the picture goes dark for a moment while they change places
  const want = open_(); if (sayo || document.body.dataset.page !== 'home' || want === !!room.party || !ready) return; const mine = cast.now = {}; $('veil').classList.add('on'); await wait(460); try { if (want) await Promise.race([land.come(), wait(9000)]); else await room.trainer(who); } catch { /* whoever is here stays */ } if (mine !== cast.now || sayo || document.body.dataset.page !== 'home') return;
  if (open_()) land.sit(); else { land.leave(); body.base(P.stand); } place(); room.snap(); $('veil').classList.remove('on');
}
/* ---- which room. The daytime pages and the sleep pages each remember their own; after dark is a choice by day, and always so on the sleep pages ---- */
// The light follows the clock until somebody chooses one.
const after = () => light === 'evening' || !light && lateIn(nowIs()) ? .82 : 0;
function rooms() {
  const dark = sayo || after() > 0, now = sayo ? nest : season; $('rooms').replaceChildren(...PLACES.map(([k, t]) => { const b = el('button', '', { type: 'button', onclick: () => { if (sayo) put('nest', nest = k); else put('season', season = k); move(k); rooms(); $('rooms').querySelector('[aria-pressed=true]').focus({ preventScroll: true }); } }); b.append(el('img', '', { src: `room/small-${k}-${dark ? 'night' : 'day'}.webp`, alt: '', width: 320, height: 180 }), el('span', t)); b.setAttribute('aria-pressed', k === now); return b; }));
  $('lights').hidden = sayo; $('lights').replaceChildren(...[['day', 'By day'], ['evening', 'After dark']].map(([k, t]) => { const b = el('button', t, { type: 'button', onclick: () => { put('light', light = k); evening(after()); dress(); sound.scene(k === 'evening' ? 1 : 0, 1); rooms(); $('lights').querySelector('[aria-pressed=true]').focus({ preventScroll: true }); } }); b.setAttribute('aria-pressed', (k === 'evening') === after() > 0); return b; }));
}
// From one room to another the picture goes dark for a moment.
async function move(k) { const mine = move.now = {}; $('veil').classList.add('on'); await new Promise(r => setTimeout(r, 460)); await Promise.race([room.season(k).catch(() => {}), new Promise(r => setTimeout(r, 9000))]); if (mine === move.now) $('veil').classList.remove('on'); }
/* ---- the sleep pages have their own mentors, and the light of an evening. Sayo has two figures: one that sits on her heels (sayo) and one on her feet (sayo-stand). Grace lies on her front, and leads what you do lying down ---- */
let sayo = false, pages = null, shown = ''; const evening = v => room.night(v), ease = nod => lie ? nod ? P.liesNod : P.lies : feet ? nod ? P.riseOut : P.rise : nod ? P.sitOut : P.sit;
// The picture goes dark for a moment while one of the two takes the place of the other.
async function take(w) { if (shown === w && room.who) { await room.trainer(w); return; } const mine = take.now = {}; $('veil').classList.add('on'); await new Promise(r => setTimeout(r, 460)); await room.trainer(w); if (mine !== take.now) return; shown = w; body.base(ease()); place(); room.snap(); $('veil').classList.remove('on'); }
const speaker = () => sayo ? shown || now_() : guide(picked), now_ = () => lie ? 'grace' : feet ? 'sayo-stand' : 'sayo';
function stance(way) { feet = way === 'stand'; lie = way === 'lie'; put('stance', way); pages.open(false); sound.hush(); take(now_()).then(() => pages.hello()).catch(() => $('veil').classList.remove('on')); }
// What light a session is in: evening, day, or whatever it is outside.
const lit = p => p === 'company' ? 1 : p === 'day' || SLEEP[p]?.light === 'clock' && (h => h > 5 && h < 18)(new Date().getHours()) ? 0 : .82;
async function mentor(on) { // the picture goes dark for a moment while one trainer takes the place of the other
  $('veil').classList.add('on'); sound.hush(); sound.wake(); if (on) { sayo = true; pages.open(); } else { sayo = false; page('home'); list(0, false); cast.now = {}; $('home').hidden = false; $('sleep').hidden = true; dress(); document.querySelector('meta[name=theme-color]').content = '#1c130d'; sound.scene(after() ? 1 : 0, 1); picked = null; }
  const mine = mentor.now = {}; await new Promise(r => setTimeout(r, 460)); room.night(on ? .82 : after(), true); await Promise.race([Promise.all([room.season(on ? nest : season), on ? room.trainer(shown = now_()) : land.come()]).catch(() => {}), new Promise(r => setTimeout(r, 9000))]); if (mine !== mentor.now) return; if (on) land.leave(); else if (open_()) land.sit(); body.base(sayo ? ease() : P.stand); place(); room.snap(); $('veil').classList.remove('on'); if (on) pages.hello(); if (!on && open_()) $('first').querySelector(`[data-who=${from_}]`).focus({ preventScroll: true });
}
// Back from one of Sayo's sessions to her menu, or, after an hour out of bed, to the dark.
function rested() { dusk(false); near = ''; lift(); sound.pause(false); sound.hush(); paused = false; body.stop(); go.token = {}; sleepOk(); const back = picked; picked = null; $('play').hidden = true; if (back === 'company') { pages.sleepy(); return; } evening(.82); pages.open(false); place(); if (Array.isArray(back)) { pages.lessons(); [...$('lessons').children][LESSONS.findIndex(l => l.id === back[0])]?.focus({ preventScroll: true }); } else ($('sleepcards').querySelector(`[data-id=${back === 'word20' ? 'word' : back}]`) || $('sleepcards').querySelector('button')).focus({ preventScroll: true }); }
const run = p => { picked = p; near = ''; begin(); };
/* ---- an ache: how it is today, what the course holds, and its sources behind a button ---- */
const CARE = {
  neck: ['See a doctor before you exercise if the pain:', ['came after a fall or an accident', 'comes with numbness, weakness or tingling in an arm', 'comes with a fever, or with trouble walking or keeping your balance']],
  headache: ['Get medical help straight away if the headache:', ['is sudden and very severe', 'came after a knock to the head', 'comes with a fever, a stiff neck, confusion or weakness', 'comes with trouble seeing or speaking']],
  back: ['See a doctor before you exercise if:', ['the pain came after a fall or an accident', 'you have a fever, or feel unwell', 'the pain has been getting worse for several weeks'], 'Go to an emergency department now if you have numbness between your legs or around your bottom, new trouble with your bladder or bowels, or weakness or numbness in a leg.'],
  shoulder: ['See a doctor before you exercise if:', ['the pain came after a fall or an injury', 'the shoulder is hot, swollen or red', 'your arm or hand is numb, weak or tingling'], 'Shoulder or arm pain with a tight chest or breathlessness can be your heart. Call your emergency number.']
};
let asked = '';
function ask(id) { asked = id; sound.wake(); $('nowname').textContent = COURSES[id].name; $('now').showModal(); }
function care(id, head, first) { const [text, points, more] = CARE[id]; $('carehead').textContent = head; $('careintro').textContent = first; $('caretext').textContent = text; $('carelist').replaceChildren(...points.map(t => el('li', t))); $('caremore').textContent = more || ''; $('caremore').hidden = !more; $('care').showModal(); }
function show(id) {
  asked = id; const c = BOOK[id]; $('coursehead').textContent = c.name; $('coursenote').textContent = c.note || ''; $('coursenote').hidden = !c.note; const pair = c.pair || []; $('lens').hidden = !pair.length; $('lens').replaceChildren(...[0, 2].filter(i => pair[i]).map(i => { const b = el('button', pair[i + 1], { type: 'button', onclick: () => { if (pair[i] !== id) { show(pair[i]); $('lens').querySelector('[aria-pressed=true]').focus({ preventScroll: true }); } } }); b.setAttribute('aria-pressed', pair[i] === id); return b; })); $('coursetext').textContent = `${minutes(id)} minutes. You need: ${c.needs[0].toLowerCase()}${c.needs.slice(1)}`;
  $('courselist').replaceChildren(...c.blocks.map(b => { const li = el('li', ''); li.append(el('b', b.name), el('span', b.how)); return li; }));
  $('srclist').replaceChildren(...[...new Set(c.blocks.flatMap(b => b.src))].map(k => { const [org, page, url] = SOURCES[k], li = el('li', ''); li.append(el('a', `${org}, ${page[0].toLowerCase()}${page.slice(1)}`, { href: url, target: '_blank', rel: 'noopener' }), el('span', [...new Set(c.blocks.filter(b => b.src.includes(k)).map(b => b.name))].join(', '))); return li; }));
  sources(false); if (!$('course').open) $('course').showModal(); $('course').scrollTop = 0;
}
// Where the exercises come from stays folded away until someone asks for it.
function sources(on) { $('sources').hidden = !on; $('srcmore').textContent = on ? 'Hide sources' : 'Show sources'; $('srcmore').setAttribute('aria-expanded', on); if (on) $('srcmore').scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
$('srcmore').onclick = () => sources($('sources').hidden);
// Who made what is folded away in the same manner, under the sound levels.
$('creditsbtn').onclick = () => { const on = $('credits').hidden; $('credits').hidden = !on; $('creditsbtn').textContent = on ? 'Hide credits' : 'Show credits'; $('creditsbtn').setAttribute('aria-expanded', on); if (on) $('credits').scrollIntoView({ block: 'nearest' }); };
// After a course: better, same or worse. Worse twice in a row means it is time to see someone.
function felt(how) { const id = picked, worse = how === 'worse' ? +get('worse.' + id, 0) + 1 : 0; put('worse.' + id, worse); home(); list(1, false); lead(how === 'better' ? 'Good to hear. Come back in a day or two.' : how === 'same' ? 'That is normal at first. Give it a few weeks.' : STEPS[1][1]); if (worse) care(id, worse > 1 ? 'Time to see someone' : 'Take it easy today', worse > 1 ? 'It has felt worse twice in a row. Please see a doctor or a physiotherapist before you do this course again.' : 'Some soreness can happen at first. Rest today, and do less next time.'); }
/* ---- a session ---- */
function pick(p) { picked = p; sound.wake(); if (get('ready', '')) begin(); else $('before').showModal(); }
async function begin() {
  if (!asleep(picked)) put('ready', '1'); const raw = stepsOf(picked), w = guide(picked); near = ''; lift(); for (const id of ['home', 'sleep', 'ask', 'night']) $(id).hidden = true; page('play'); document.body.classList.toggle('dim', picked === 'company'); $('hold').textContent = picked === 'company' ? 'I feel sleepy' : 'Pause'; if (sayo) { const v = lit(picked); feet = w === 'sayo-stand'; lie = w === 'grace'; evening(v); document.body.classList.toggle('evening', v > 0); sound.scene(v ? 1 : 0, picked === 'company' ? 0 : v ? .6 : 1); } $('play').hidden = false; $('title').textContent = raw[0].title; $('words').classList.add('off'); $('ring').classList.add('off'); $('bar').firstElementChild.style.width = '0'; place(); awake(); go.token = {}; const mine = go.token;
  // On a slow connection the trainer can still be on the way. The session waits for the trainer, but not for ever for the voice.
  const slow = setTimeout(() => { if (mine === go.token) { $('words').textContent = 'One moment. Your trainer is on the way.'; $('words').classList.remove('off'); } }, 1200), voices = Promise.race([sound.voices(w, [...new Set(raw.map(s => s.say).filter(Boolean))]), new Promise(r => setTimeout(r, 12000))]);
  cast.now = {};
  try { await (sayo ? take(w) : room.trainer(w)); if (room.party && mine === go.token) { $('veil').classList.add('on'); await wait(460); land.leave(); body.base(sayo ? ease() : P.stand); place(); room.snap(); $('veil').classList.remove('on'); } } catch { clearTimeout(slow); if (mine === go.token) sorry(LOST); return; } clearTimeout(slow); await voices; if (mine !== go.token || document.body.dataset.page !== 'play') return;
  plan = raw.map(s => ({ ...s, len: len(s, w) })); let sum = 0; for (const s of plan) { s.at = sum; sum += s.len; } plan.total = sum; plan.who = w; if (!asleep(picked) || !Array.isArray(picked) && picked !== 'company') sound.bell(); quietAt = clock + 4; go(0);
}
function go(k) { body.start([...(k ? [] : [{ p: sayo ? ease() : P.stand, t: 2, len: 2.6, title: plan[0].title, n: 0, at: 0, lead: true, close: plan[0].close }]), ...plan.slice(k)], { step: said, done: finish }); }
// Going from standing to the mat, or from one side to the other: the picture goes dark for a moment, and comes back with the trainer in place.
function lift() { dipped = false; $('veil').classList.remove('on'); }
function said(s, i, cut, mat) { $('title').textContent = s.title; dusk(!!s.dim); const v = sayo ? feet || lie ? '' : 'seat' : mat ? 'mat' : s.close ? 'near' : ''; if (cut) { near = v; dipped = true; $('veil').classList.add('on'); } else if (near !== v) { near = v; if (!dipped) place(); } const w = $('words'); if (s.say) { w.textContent = s.say; w.classList.remove('off'); sound.say(plan.who, s.say); } else w.classList.add('off'); $('bar').firstElementChild.style.width = 100 * (s.at || 0) / plan.total + '%'; }
// While your eyes are closed the picture grows dark, slowly, and only the voice stays. A touch brings it back for a moment; a second touch pauses.
let dark = 0, seen_ = 0; function dusk(on) { if (on === !!dark) return; dark = on ? clock || .001 : 0; seen_ = 0; document.body.classList.toggle('dusk', on); document.body.classList.remove('peek'); }
const peek = () => { if (!dark || document.body.classList.contains('peek') || clock - dark < 3) return false; document.body.classList.add('peek'); seen_ = clock + 9; return true; };
function finish() { $('bar').firstElementChild.style.width = '100%'; $('words').classList.add('off'); if (picked === 'company') { home(); return; } if (SLEEP[picked]?.dark) { picked = null; $('play').hidden = true; dusk(false); body.stop(); sleepOk(); pages.rest(); return; } if (asleep(picked)) { near = feet || lie ? '' : 'seat'; ended(); return; } sound.bell(); near = ''; place(); const m = Math.max(1, Math.round(plan.total / 60)), course = typeof picked === 'string'; $('donetext').textContent = course ? `You finished in ${m} minutes. How does it feel now?` : picked.length > 1 ? `You finished all four poses in ${m} minutes.` : `You finished ${SESSIONS[picked[0]].name} in ${m} ${m > 1 ? 'minutes' : 'minute'}.`; for (const b of $('done').querySelectorAll('button')) b.hidden = course !== b.hasAttribute('data-felt'); setTimeout(() => { if (document.body.dataset.page === 'play' && !body.playing) $('done').showModal(); }, 1200); }
// After one of Sayo's sessions: a few quiet words, and no question about how well it went.
function ended() {
  const night = picked === 'wind' || picked === 'ease', small = Array.isArray(picked), i = small ? LESSONS.findIndex(l => l.id === picked[0]) : -1, next = small && LESSONS[i + 1]; $('restedhead').textContent = picked === 'wind' ? 'Good night' : small ? LESSONS[i].name : 'Well done'; $('restedtext').textContent = small ? '' : SLEEP[picked].end; $('restedtext').hidden = small; const src = $('restedsrc'); src.hidden = !small; if (small) src.replaceChildren('Source: ', ...LESSONS[i].src.flatMap((k, n) => [n ? ' and ' : '', el('a', SOURCES[k][0], { href: SOURCES[k][2], target: '_blank', rel: 'noopener' })]));
  $('restednext').hidden = !next; $('restednext').onclick = () => { $('rested').close(); run([next.id]); }; $('resteddark').hidden = !night; $('resteddark').onclick = () => { $('rested').close(); picked = null; sleepOk(); body.stop(); pages.rest(); }; $('restedback').onclick = () => { $('rested').close(); home(); }; body.react('praise'); setTimeout(() => { if (document.body.dataset.page === 'play' && !body.playing) { $('rested').showModal(); (night ? $('resteddark') : next ? $('restednext') : $('restedback')).focus(); } }, 700);
}
$('rested').addEventListener('cancel', () => home());
function pause() { if (picked === 'company') { home(); return; } if (peek()) return; if (paused || document.body.dataset.page !== 'play' || $('done').open) return; paused = true; sound.pause(true); const t = asleep(picked) ? 'part' : typeof picked === 'string' ? 'exercise' : 'pose', next = document.querySelector('#rest [data-do=next]'); next.hidden = !(body.step && body.step.n < parts(picked).length - 1); next.textContent = `Next ${t}`; document.querySelector('#rest [data-do=again]').textContent = `Start this ${t} again`; $('rest').showModal(); }
const carry = () => { paused = false; sound.pause(false); }, from = n => { const k = plan.findIndex(s => s.n === n); sound.hush(); carry(); go(Math.max(0, k)); };
document.addEventListener('click', e => { const d = e.target.closest('[data-do]')?.dataset.do; if (!d) return; const n = body.step?.n || 0, box = e.target.closest('dialog'); box.returnValue = d; box.close(); if (d === 'begin') begin(); if (d === 'show') show(asked); if (d === 'start') { picked = asked; begin(); } if (d === 'sharp') care(asked, 'Please get it checked first', 'This course is for aches you know, not for new, sharp or severe pain.'); if (d === 'felt') felt(e.target.closest('[data-felt]').dataset.felt); if (d === 'on') carry(); if (d === 'home') home(); if (d === 'next') from(n + 1); if (d === 'again') box.id === 'done' ? begin() : from(n); });
$('rest').addEventListener('cancel', () => carry()); $('done').addEventListener('cancel', () => home()); $('back').onclick = () => list(level - 1);
$('all').onclick = () => pick(ORDER);
// A coach can be tapped herself
const here_ = () => ready && open_() && !!room.party, bare = e => open_() && room.party && !e.target.closest('button, #hello, #first, dialog') && land.at(e); for (const n of ['view', 'home']) { $(n).addEventListener('click', e => { const w = bare(e); if (w) $('first').querySelector(`[data-who=${w}]`).click(); }); $(n).addEventListener('pointermove', e => { if (e.pointerType === 'mouse') $(n).style.cursor = bare(e) ? 'pointer' : ''; }); }
 $('hold').onclick = pause; $('view').onclick = $('play').onclick = e => { if (document.body.dataset.page === 'play' && picked !== 'company' && !e.target.closest('button')) pause(); };
for (const id of ['roombtn', 'roombtn2']) $(id).onclick = () => { sound.wake(); rooms(); $('place').showModal(); $('rooms').querySelector('[aria-pressed=true]')?.focus({ preventScroll: true }); };
for (const id of ['soundbtn', 'soundbtn2']) $(id).onclick = () => { sound.wake(); $('sound').showModal(); }; for (const k of ['voice', 'music', 'garden']) { const r = $('v-' + k); r.value = LEVELS[k]; r.oninput = () => sound.level(k, +r.value); }
const root = document.documentElement, canFull = root.requestFullscreen || root.webkitRequestFullscreen; $('full').hidden = !canFull || matchMedia('(display-mode: fullscreen), (display-mode: standalone)').matches; $('full').onclick = () => { sound.wake(); if (document.fullscreenElement || document.webkitFullscreenElement) (document.exitFullscreen || document.webkitExitFullscreen).call(document); else canFull.call(root)?.catch?.(() => {}); }; for (const n of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(n, () => $('full').textContent = document.fullscreenElement || document.webkitFullscreenElement ? 'Leave full screen' : 'Full screen');
/* ---- keys: arrows move, Enter chooses, Space or Escape pauses ---- */
addEventListener('keydown', e => {
  quietAt = clock + 4; const open = document.querySelector('dialog[open]'); if (document.body.dataset.page === 'play' && !open && [' ', 'Escape', 'Enter', 'MediaPlayPause'].includes(e.key)) { e.preventDefault(); pause(); return; }
  // The Back key of a remote, or Escape, goes one step back in the menu
  if (!open && ['Escape', 'GoBack', 'BrowserBack'].includes(e.key)) { const b = { home: 'back', sleep: 'sleepback', ask: 'askback' }[document.body.dataset.page]; if (b && !$(b).hidden && !e.repeat) { e.preventDefault(); $(b).click(); } return; }
  if (!/^Arrow/.test(e.key) || e.target.type === 'range' && /Left|Right/.test(e.key)) return; const all = [...(open || ['home', 'sleep', 'ask', 'night'].map($).find(x => !x.hidden) || $('home')).querySelectorAll('button, input, a[href]')].filter(b => b.offsetParent), now = document.activeElement; if (!all.length) return; e.preventDefault(); if (!all.includes(now)) { all[0].focus(); return; }
  const a = now.getBoundingClientRect(), x = a.x + a.width / 2, y = a.y + a.height / 2, [dx, dy] = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; let best = null, score = 1e9; for (const b of all) { if (b === now) continue; const r = b.getBoundingClientRect(), vx = r.x + r.width / 2 - x, vy = r.y + r.height / 2 - y, on = vx * dx + vy * dy, gap = (p, q, u, v) => Math.max(0, u - q, p - v), off = dx ? gap(a.top, a.bottom, r.top, r.bottom) : gap(a.left, a.right, r.left, r.right), mid = Math.abs(vx * dy) + Math.abs(vy * dx); if (on < 4) continue; const s = on + off * 4 + mid * .15 + (off > 0 ? 1e4 : 0); /* what lies straight ahead comes first */ if (s < score) { score = s; best = b; } } best?.focus();
});
for (const n of ['pointermove', 'pointerdown']) addEventListener(n, () => quietAt = clock + 4, { passive: true });
/* ---- the screen stays on during a session, and a hidden page waits ---- */
async function awake() { try { if (!wake && navigator.wakeLock) { wake = await navigator.wakeLock.request('screen'); wake.addEventListener('release', () => wake = null); } } catch { /* not allowed right now */ } } function sleepOk() { wake?.release().catch(() => {}); }
document.addEventListener('visibilitychange', () => { if (document.hidden) { if (picked !== 'company') pause(); } else if (document.body.dataset.page === 'play') awake(); }); addEventListener('resize', place);
/* ---- every frame ---- */
const ring = $('ring'), fill = ring.querySelector('.fill'), word = ring.querySelector('b'), small = ring.querySelector('small');
// What the circle shows: the breath, the seconds of a hold, or which repeat this is.
function gauge() {
  const r = body.ring, s = body.step; if (r) return { full: .42 + .58 * r.full, text: r.way === 'in' ? 'in' : 'out', note: '' }; if (!body.playing || !s) return null; const of = s.rep ? `${s.rep[0]} of ${s.rep[1]}` : '';
  if (s.hold > 90) { const left = Math.min(s.hold, body.left), n = Math.max(1, Math.ceil(left / 60)); return { full: .46 + .54 * left / s.hold, text: String(n), note: n > 1 ? 'minutes' : 'minute' }; }
  if (s.hold) { const left = Math.min(s.hold, body.left); return { full: .46 + .54 * left / s.hold, text: String(Math.max(1, Math.ceil(left))), note: s.quiet ? 'rest' : of }; }
  if (s.count) return { full: .72, text: String(Math.min(s.count[0], 1 + Math.floor((s.len - body.left) / s.count[1]))), note: `of ${s.count[0]}` }; if (s.rep) return { full: .72, text: String(s.rep[0]), note: `of ${s.rep[1]}` }; return null;
}
function frame(ms) {
  requestAnimationFrame(frame); const dt = Math.min(.25, (ms - last) / 1000 || 0); last = ms; tick(dt);
}
function tick(dt) {
  if (document.body.dataset.page === 'night') return; // the dark page draws nothing
  if (!paused) { clock += dt; if (room.party) land.tick(dt, after()); else if (room.who) body.tick(dt, room.who.fig, room.viewer(), sound.mouth(speaker()), sound.saying(speaker()), sayo ? 1 : after()); if (dipped && !body.dark) { place(); room.snap(); lift(); } } const g = gauge(); ring.classList.toggle('off', !g); if (g) { fill.style.transform = `scale(${g.full.toFixed(4)})`; if (word.textContent !== g.text) word.textContent = g.text; if (small.textContent !== g.note) small.textContent = g.note; }
  if (dark && seen_ && clock > seen_ && !paused) { seen_ = 0; document.body.classList.remove('peek'); }
  document.body.classList.toggle('idle', document.body.dataset.page === 'play' && clock > quietAt && !tall()); if (dark && !document.body.classList.contains('peek') && clock - dark > 46) return; /* all black: nothing to draw */ room.draw(dt, clock);
}
pages = sleepPages({ $, el, card, room, body, run, show, page, minutes, nod: k => body.go(ease(k)), stance, get feet() { return feet; }, get lie() { return lie; }, leave: () => mentor(false) });
// The page does not wait for the coaches, whose files are the largest: they sit down while you read. The title goes at any press, when the room is there, or after a second and a half.
menu(); list(0, false); if (!PLACES.some(p => p[0] === season)) season = 'autumn'; if (!PLACES.some(p => p[0] === nest)) nest = 'rest'; if (after()) { room.night(after(), true); sound.scene(1, 1); }
room.gather([]); place(); room.snap(); if (!/[?&]still/.test(location.search)) requestAnimationFrame(frame);
// The first to come sits down as soon as she is here. The others follow together, and the picture goes dark for a moment while they do.
let sat = 0; const arrive = async () => { if (!open_() || !room.party || ready) return; if (!sat) { sat = 1; land.sit(); place(); } };
const seen = room.season(season), came = land.come(arrive).then(async () => { if (open_() && room.party) { const quick = clock < 1.2 || land.crew.length === land.here.length; if (!quick) { $('veil').classList.add('on'); await wait(460); } if (open_() && room.party) land.sit(); lift(); } });
let leave; const pressed = new Promise(r => leave = r), press = e => { document.body.dataset.pressed = 1; leave(); if (partOf(nowIs()) !== 'night') sound.wake(); if (e.type === 'keydown' && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); e.stopImmediatePropagation(); } }; /* pressed before these scripts were here: that press still allows sound in most browsers */ if (document.body.dataset.pressed) { leave(); if (partOf(nowIs()) !== 'night') sound.wake(); } for (const n of ['keydown', 'pointerdown']) addEventListener(n, press, { capture: true, passive: false });
await Promise.race([pressed, seen, wait(1500)]); if (!$('loading').classList.contains('sorry')) { home(); room.snap(); }
// The press that took the title away must not also choose something in the menu, however long it is held.
const held = e => { e.preventDefault(); e.stopImmediatePropagation(); if (e.type === 'click') { if (partOf(nowIs()) !== 'night') sound.wake()?.then(() => land.greet(here_)); free(); } }, free = () => { for (const n of ['keydown', 'pointerdown', 'click']) { removeEventListener(n, press, true); removeEventListener(n, held, true); } }; if (document.body.dataset.pressed) { addEventListener('click', held, true); addEventListener('keyup', free, { once: true }); setTimeout(free, 700); } else free();
await Promise.all([seen, came]); ready = true; land.greet(here_); room.ahead(now_()); if (!open_()) cast(); 
globalThis.RETREAT = { room, body, pages, land, list, lead: k => { who = k; return room.trainer(k); }, mentor, stance, tick, go, begin, get plan() { return plan; }, pick: p => { picked = p; }, stepsOf, P };
