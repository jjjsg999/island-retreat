// app.js: the menu, the sessions, and everything the buttons and the TV remote's keys do.
import { makeRoom } from './room.js';
import { player } from './player.js';
import { sound, LEVELS } from './sound.js';
import { SESSIONS, ORDER, CLOSE } from './sessions.js';
import { COURSES, SRC } from './courses.js';
import { P } from './poses.js';
const $ = i => document.getElementById(i), get = (k, d) => { try { return localStorage.getItem('ir.' + k) || d; } catch { return d; } }, put = (k, v) => { try { localStorage.setItem('ir.' + k, v); } catch { /* private window */ } };
const TRAINERS = [['woman', 'Hana'], ['man', 'Ren'], ['emi', 'Emi'], ['naomi', 'Naomi']], GARDENS = [['summer', 'Summer'], ['autumn', 'Autumn']], page = p => document.body.dataset.page = p, tall = () => innerWidth < innerHeight;
let who = get('who', 'woman'), season = get('season', 'summer'), plan = [], picked = null, paused = false, last = 0, clock = 0, wake = null, quietAt = 0; if (!TRAINERS.some(t => t[0] === who)) who = 'woman'; if (!GARDENS.some(g => g[0] === season)) season = 'summer';
// A browser that cannot draw 3D, or a connection that drops, gets a plain sentence instead of an endless wait.
const LOST = 'The room could not be loaded. Check your connection, then open this page again.', sorry = t => { $('loading').firstElementChild.textContent = t; $('loading').classList.add('sorry'); $('home').hidden = $('play').hidden = true; page('load'); }; let ready = false; for (const n of ['error', 'unhandledrejection']) addEventListener(n, () => { if (!ready && !$('loading').classList.contains('sorry')) sorry(LOST); });
{ const c = document.createElement('canvas'); if (!c.getContext('webgl2')) { sorry('This browser cannot draw the room. Please open this page in Chrome, Edge or Safari.'); throw new Error('no 3D'); } }
const room = makeRoom($('view')), body = player();
/* ---- how long things take ---- */
// What was picked is the name of a course, or a list of poses. Both come apart into parts, one after the other.
const parts = p => typeof p === 'string' ? COURSES[p].blocks : p.map(id => SESSIONS[id]), GAP = .35, len = (s, w) => { const v = s.say ? sound.length(w, s.say) + GAP + (s.pause || 0) : 0; return Math.max(s.t || 0, s.d || 0, v); };
const stepsOf = p => { const l = parts(p); return l.flatMap((b, n) => b.steps.map(s => ({ ...s, title: b.name, n }))).concat(typeof p !== 'string' && l.length > 1 ? CLOSE.map(s => ({ ...s, title: l.at(-1).name, n: l.length - 1 })) : []); }, minutes = p => Math.max(1, Math.round(stepsOf(p).reduce((a, s) => a + len(s, who), 0) / 60));
/* ---- the menu ---- */
const el = (tag, text, more = {}) => Object.assign(document.createElement(tag), { textContent: text, ...more });
const card = (name, text, foot, onclick) => { const b = el('button', '', { onclick }); b.append(el('b', name), el('small', text), el('i', foot)); return b; };
const LEAD = 'What would you like today?', lead = t => $('lead').textContent = t;
function menu() {
  $('goals').replaceChildren(...Object.entries(COURSES).map(([id, c]) => card(c.short, c.good, `${minutes(id)} min`, () => ask(id))), card('A gentle stretch', 'Four easy yoga poses, one at a time or together.', `${minutes(ORDER)} min for all`, () => list(true)));
  $('poses').replaceChildren(...ORDER.map(id => { const s = SESSIONS[id]; return card(s.name, s.good, `${s.kind}, ${minutes([id])} min`, () => pick([id])); })); $('allmin').textContent = `${minutes(ORDER)} min`;
  const row = (f, list, now, set) => { const l = $(f).firstElementChild; $(f).replaceChildren(l, ...list.map(([k, t]) => { const b = document.createElement('button'); b.textContent = t; b.setAttribute('aria-pressed', k === now()); b.onclick = () => { set(k); $(f).querySelectorAll('button').forEach((x, i) => x.setAttribute('aria-pressed', list[i][0] === k)); }; return b; })); };
  $('season').hidden = GARDENS.length < 2;
  row('who', TRAINERS, () => who, k => { who = k; put('who', k); room.trainer(k); }); row('season', GARDENS, () => season, k => { season = k; put('season', k); room.season(k); });
}
// The first page asks what the visit is for. The four poses are one step further in.
function list(on, focus = true) { $('goals').hidden = $('soon').hidden = on; $('poses').hidden = $('all').hidden = $('back').hidden = !on; lead(on ? 'Choose a pose, or take all four.' : LEAD); if (focus) (on ? $('poses') : $('goals')).querySelector('button').focus({ preventScroll: true }); }
let near = '', dipped = false; const place = () => { const home = document.body.dataset.page !== 'play'; document.body.dataset.view = home ? '' : near; room.look(...(home ? tall() ? [0, -.36, 1] : [-.34, 0, 1] : near === 'mat' ? tall() ? [0, -.55, 1.04] : [0, -1, Math.max(1, 1.95 * Math.min(1, innerWidth / innerHeight / 1.66))] : near ? tall() ? [0, .10, 1.8] : [0, .64, 2.15] : tall() ? [0, -.10, 1] : [0, 0, 1])); };
function home() { near = ''; lift(); page('home'); $('home').hidden = false; $('play').hidden = true; paused = false; sound.pause(false); sound.hush(); body.stop(); place(); sleepOk(); }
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
  const c = COURSES[id]; $('coursehead').textContent = c.name; $('coursetext').textContent = `${minutes(id)} minutes. You need: ${c.needs[0].toLowerCase()}${c.needs.slice(1)}`;
  $('courselist').replaceChildren(...c.blocks.map(b => { const li = el('li', ''); li.append(el('b', b.name), el('span', b.how)); return li; }));
  $('srclist').replaceChildren(...[...new Set(c.blocks.flatMap(b => b.src))].map(k => { const [org, page, url] = SRC[k], li = el('li', ''); li.append(el('a', `${org}, ${page[0].toLowerCase()}${page.slice(1)}`, { href: url, target: '_blank', rel: 'noopener' }), el('span', [...new Set(c.blocks.filter(b => b.src.includes(k)).map(b => b.name))].join(', '))); return li; }));
  sources(false); $('course').showModal(); $('course').scrollTop = 0;
}
// Where the exercises come from stays folded away until someone asks for it.
function sources(on) { $('sources').hidden = !on; $('srcmore').textContent = on ? 'Hide sources' : 'Show sources'; $('srcmore').setAttribute('aria-expanded', on); if (on) $('srcmore').scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
$('srcmore').onclick = () => sources($('sources').hidden);
// After a course: better, same or worse. Worse twice in a row means it is time to see someone.
function felt(how) { const id = picked, worse = how === 'worse' ? +get('worse.' + id, 0) + 1 : 0; put('worse.' + id, worse); home(); list(false, false); lead(how === 'better' ? 'Good to hear. Come back in a day or two.' : how === 'same' ? 'That is normal at first. Give it a few weeks.' : LEAD); if (worse) care(id, worse > 1 ? 'Time to see someone' : 'Take it easy today', worse > 1 ? 'It has felt worse twice in a row. Please see a doctor or a physiotherapist before you do this course again.' : 'Some soreness can happen at first. Rest today, and do less next time.'); }
/* ---- a session ---- */
function pick(p) { picked = p; sound.wake(); if (get('ready', '')) begin(); else $('before').showModal(); }
async function begin() {
  put('ready', '1'); const raw = stepsOf(picked), w = who; near = ''; lift(); $('home').hidden = true; page('play'); $('play').hidden = false; $('title').textContent = raw[0].title; $('words').classList.add('off'); $('ring').classList.add('off'); $('bar').firstElementChild.style.width = '0'; place(); awake(); go.token = {}; const mine = go.token;
  // On a slow connection the trainer can still be on the way. The session waits for the trainer, but not for ever for the voice.
  const slow = setTimeout(() => { if (mine === go.token) { $('words').textContent = 'One moment. Your trainer is on the way.'; $('words').classList.remove('off'); } }, 1200), voices = Promise.race([sound.voices(w, [...new Set(raw.map(s => s.say).filter(Boolean))]), new Promise(r => setTimeout(r, 12000))]);
  try { await room.trainer(w); } catch { clearTimeout(slow); if (mine === go.token) sorry(LOST); return; } clearTimeout(slow); await voices; if (mine !== go.token || document.body.dataset.page !== 'play') return;
  plan = raw.map(s => ({ ...s, len: len(s, w) })); let sum = 0; for (const s of plan) { s.at = sum; sum += s.len; } plan.total = sum; plan.who = w; sound.bell(); quietAt = clock + 4; go(0);
}
function go(k) { body.start([...(k ? [] : [{ p: P.stand, t: 2, len: 2.6, title: plan[0].title, n: 0, at: 0, lead: true, close: plan[0].close }]), ...plan.slice(k)], { step: said, done: finish }); }
// Going from standing to the mat, or from one side to the other: the picture goes dark for a moment, and comes back with the trainer in place.
function lift() { dipped = false; $('veil').classList.remove('on'); }
function said(s, i, cut, mat) { $('title').textContent = s.title; const v = mat ? 'mat' : s.close ? 'near' : ''; if (cut) { near = v; dipped = true; $('veil').classList.add('on'); } else if (near !== v) { near = v; if (!dipped) place(); } const w = $('words'); if (s.say) { w.textContent = s.say; w.classList.remove('off'); sound.say(plan.who, s.say); } else w.classList.add('off'); $('bar').firstElementChild.style.width = 100 * (s.at || 0) / plan.total + '%'; }
function finish() { $('bar').firstElementChild.style.width = '100%'; $('words').classList.add('off'); sound.bell(); near = ''; place(); const m = Math.max(1, Math.round(plan.total / 60)), course = typeof picked === 'string'; $('donetext').textContent = course ? `You finished in ${m} minutes. How does it feel now?` : picked.length > 1 ? `You finished all four poses in ${m} minutes.` : `You finished ${SESSIONS[picked[0]].name} in ${m} ${m > 1 ? 'minutes' : 'minute'}.`; for (const b of $('done').querySelectorAll('button')) b.hidden = course !== b.hasAttribute('data-felt'); setTimeout(() => { if (document.body.dataset.page === 'play' && !body.playing) $('done').showModal(); }, 1200); }
function pause() { if (paused || document.body.dataset.page !== 'play' || $('done').open) return; paused = true; sound.pause(true); const t = typeof picked === 'string' ? 'exercise' : 'pose', next = document.querySelector('#rest [data-do=next]'); next.hidden = !(body.step && body.step.n < parts(picked).length - 1); next.textContent = `Next ${t}`; document.querySelector('#rest [data-do=again]').textContent = `Start this ${t} again`; $('rest').showModal(); }
const carry = () => { paused = false; sound.pause(false); }, from = n => { const k = plan.findIndex(s => s.n === n); sound.hush(); carry(); go(Math.max(0, k)); };
document.addEventListener('click', e => { const d = e.target.closest('[data-do]')?.dataset.do; if (!d) return; const n = body.step?.n || 0, box = e.target.closest('dialog'); box.returnValue = d; box.close(); if (d === 'begin') begin(); if (d === 'show') show(asked); if (d === 'start') { picked = asked; begin(); } if (d === 'sharp') care(asked, 'Please get it checked first', 'This course is for aches you know, not for new, sharp or severe pain.'); if (d === 'felt') felt(e.target.closest('[data-felt]').dataset.felt); if (d === 'on') carry(); if (d === 'home') home(); if (d === 'next') from(n + 1); if (d === 'again') box.id === 'done' ? begin() : from(n); });
$('rest').addEventListener('cancel', () => carry()); $('done').addEventListener('cancel', () => home()); $('back').onclick = () => list(false);
$('all').onclick = () => pick(ORDER); $('hold').onclick = pause; $('view').onclick = $('play').onclick = e => { if (document.body.dataset.page === 'play' && !e.target.closest('button')) pause(); };
$('soundbtn').onclick = () => { sound.wake(); $('sound').showModal(); }; for (const k of ['voice', 'music', 'garden']) { const r = $('v-' + k); r.value = LEVELS[k]; r.oninput = () => sound.level(k, +r.value); }
const root = document.documentElement, canFull = root.requestFullscreen || root.webkitRequestFullscreen; $('full').hidden = !canFull || matchMedia('(display-mode: fullscreen), (display-mode: standalone)').matches; $('full').onclick = () => { sound.wake(); if (document.fullscreenElement || document.webkitFullscreenElement) (document.exitFullscreen || document.webkitExitFullscreen).call(document); else canFull.call(root)?.catch?.(() => {}); }; for (const n of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(n, () => $('full').textContent = document.fullscreenElement || document.webkitFullscreenElement ? 'Leave full screen' : 'Full screen');
/* ---- keys: arrows move, Enter chooses, Space or Escape pauses ---- */
addEventListener('keydown', e => {
  quietAt = clock + 4; const open = document.querySelector('dialog[open]'); if (document.body.dataset.page === 'play' && !open && [' ', 'Escape', 'Enter', 'MediaPlayPause'].includes(e.key)) { e.preventDefault(); pause(); return; }
  if (!/^Arrow/.test(e.key) || e.target.type === 'range' && /Left|Right/.test(e.key)) return; const all = [...(open || $('home')).querySelectorAll('button, input, a[href]')].filter(b => b.offsetParent), now = document.activeElement; if (!all.length) return; e.preventDefault(); if (!all.includes(now)) { all[0].focus(); return; }
  const a = now.getBoundingClientRect(), x = a.x + a.width / 2, y = a.y + a.height / 2, [dx, dy] = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; let best = null, score = 1e9; for (const b of all) { if (b === now) continue; const r = b.getBoundingClientRect(), vx = r.x + r.width / 2 - x, vy = r.y + r.height / 2 - y, on = vx * dx + vy * dy, gap = (p, q, u, v) => Math.max(0, u - q, p - v), off = dx ? gap(a.top, a.bottom, r.top, r.bottom) : gap(a.left, a.right, r.left, r.right), mid = Math.abs(vx * dy) + Math.abs(vy * dx); if (on < 4) continue; const s = on + off * 4 + mid * .15; if (s < score) { score = s; best = b; } } best?.focus();
});
for (const n of ['pointermove', 'pointerdown']) addEventListener(n, () => quietAt = clock + 4, { passive: true });
/* ---- the screen stays on during a session, and a hidden page waits ---- */
async function awake() { try { if (!wake && navigator.wakeLock) { wake = await navigator.wakeLock.request('screen'); wake.addEventListener('release', () => wake = null); } } catch { /* not allowed right now */ } } function sleepOk() { wake?.release().catch(() => {}); }
document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); else if (document.body.dataset.page === 'play') awake(); }); addEventListener('resize', place);
/* ---- every frame ---- */
const ring = $('ring'), fill = ring.querySelector('.fill'), word = ring.querySelector('b'), small = ring.querySelector('small');
// What the circle shows: the breath, the seconds of a hold, or which repeat this is.
function gauge() {
  const r = body.ring, s = body.step; if (r) return { full: .42 + .58 * r.full, text: r.way === 'in' ? 'in' : 'out', note: '' }; if (!body.playing || !s) return null; const of = s.rep ? `${s.rep[0]} of ${s.rep[1]}` : '';
  if (s.hold) { const left = Math.min(s.hold, body.left); return { full: .46 + .54 * left / s.hold, text: String(Math.max(1, Math.ceil(left))), note: s.quiet ? 'rest' : of }; }
  if (s.count) return { full: .72, text: String(Math.min(s.count[0], 1 + Math.floor((s.len - body.left) / s.count[1]))), note: `of ${s.count[0]}` }; if (s.rep) return { full: .72, text: String(s.rep[0]), note: `of ${s.rep[1]}` }; return null;
}
function frame(ms) {
  requestAnimationFrame(frame); const dt = Math.min(.25, (ms - last) / 1000 || 0); last = ms; tick(dt);
}
function tick(dt) {
  if (!paused) { clock += dt; if (room.who) body.tick(dt, room.who.fig, [0, 0]); if (dipped && !body.dark) { place(); room.snap(); lift(); } } const g = gauge(); ring.classList.toggle('off', !g); if (g) { fill.style.transform = `scale(${g.full.toFixed(4)})`; if (word.textContent !== g.text) word.textContent = g.text; if (small.textContent !== g.note) small.textContent = g.note; }
  document.body.classList.toggle('idle', document.body.dataset.page === 'play' && clock > quietAt && !tall()); room.draw(dt, clock);
}
// The menu does not wait for the trainer, whose files are the largest: the trainer walks in while you choose. The title goes at any press, when the room is there, or after a second and a half.
menu(); list(false, false); place(); room.snap(); if (!/[?&]still/.test(location.search)) requestAnimationFrame(frame);
const seen = room.season(season), came = room.trainer(who); let leave; const pressed = new Promise(r => leave = r), press = e => { document.body.dataset.pressed = 1; leave(); if (e.type === 'keydown' && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); e.stopImmediatePropagation(); } }; if (document.body.dataset.pressed) leave(); for (const n of ['keydown', 'pointerdown']) addEventListener(n, press, { capture: true, passive: false });
await Promise.race([pressed, seen, new Promise(r => setTimeout(r, 1500))]); if (!$('loading').classList.contains('sorry')) { home(); room.snap(); }
// The press that took the title away must not also choose something in the menu, however long it is held.
const held = e => { e.preventDefault(); e.stopImmediatePropagation(); if (e.type === 'click') free(); }, free = () => { for (const n of ['keydown', 'pointerdown', 'click']) { removeEventListener(n, press, true); removeEventListener(n, held, true); } }; if (document.body.dataset.pressed) { addEventListener('click', held, true); addEventListener('keyup', free, { once: true }); setTimeout(free, 700); } else free();
await Promise.all([seen, came]); ready = true; room.ahead(who === 'woman' ? 'man' : 'woman');
globalThis.RETREAT = { room, body, tick, go, begin, get plan() { return plan; }, pick: p => { picked = p; }, stepsOf, P };
