// sleepui.js: the sleep pages: Sayo's menu, her small lessons, the questions with what she notices, and the dark page for the night.
// Everything somebody answers stays on this device, in the browser's own storage. Nothing is sent anywhere.
import { SLEEP, LESSONS, TALK, MORNING, REPLY, NOTICE, DOCTOR, WORDS, NIGHT, SRC2 } from './sleep.js';
import { GRACE } from './lying.js';
import { sound } from './sound.js';
const day = (d = new Date()) => { const e = new Date(d - 5 * 36e5); return `${e.getFullYear()}-${String(e.getMonth() + 1).padStart(2, '0')}-${String(e.getDate()).padStart(2, '0')}`; }; // a night belongs to the day before until five in the morning
export function sleepPages(app) {
  const { $, el, card, room, body, run, show, page, minutes, nod, stance, leave } = app;
  let mem = {}; const KEY = 'ir.sleep', read = () => { try { return JSON.parse(localStorage.getItem(KEY)) || mem; } catch { return mem; } }, write = o => { mem = o; try { localStorage.setItem(KEY, JSON.stringify(o)); } catch { /* private window: kept until the page closes */ } }, save = f => { const o = read(); f(o); write(o); return o; };
  const speak = key => { const l = WORDS[key] || key; sound.voices('sayo', [l]).then(() => sound.say('sayo', l)); };
  const button = (text, onclick, more = {}) => el('button', text, { onclick, ...more }), panels = ['home', 'sleep', 'ask', 'night'], only = id => { for (const p of panels) $(p).hidden = p !== id; $('play').hidden = true; };
  /* ---- her menu ---- */
  function open(focus = true) {
    page('sleep'); only('sleep'); quietNight(); document.body.classList.add('evening'); document.body.classList.remove('dim'); room.night(.82); sound.scene(1, .5); $('sleeplead').textContent = app.lie ? 'I am Grace. Lie down, and listen.' : 'I am Sayo. How can I help you?';
    const known = read().talk, c = card("I'm awake now", 'A dark screen and a quiet voice.', '', () => night()); c.className = 'dark'; c.lastChild.remove();
    // A set for each way of being: Sayo sits or stands, and Grace leads what you do lying down
    const move = id => card(SLEEP[id].short, SLEEP[id].good, `${minutes(id)} min`, () => show(id)), way = app.lie ? 'lie' : app.feet ? 'stand' : 'sit', set = { sit: ['wind', 'day'], stand: ['break', 'slow'], lie: ['tense', 'ease', 'drift', 'word'] }[way], two = el('div', '', { id: 'stance', role: 'group', ariaLabel: 'How would you like to be?' }); two.append(el('span', 'With me'), ...[['Sitting', 'sit'], ['Standing', 'stand'], ['Lying', 'lie']].map(([t, to]) => { const b = button(t, () => { if (to === way) return; stance(to); $('stance').querySelector('[aria-pressed=true]').focus({ preventScroll: true }); }); b.setAttribute('aria-pressed', to === way); return b; }));
    $('sleepcards').replaceChildren(c, two, ...set.map(id => { const b = move(id); b.dataset.id = id; return b; }), ...(app.lie ? [] : [card('What wakes me?', known ? 'How last night was, and what I notice.' : 'A few soft questions, and one thing to try.', known ? '1 min' : '2 min', () => known ? notes() : talk()), card('Small lessons', 'What science says, one idea at a time.', '1 min each', () => lessons())]));
    $('lessons').hidden = true; $('sleepcards').hidden = false; $('sleepback').onclick = leave; if (focus) c.focus({ preventScroll: true });
  }
  // The first time, she says who she is: once she can be seen, and looks at you. Not before, or one hears a voice in the dark and then sees a mouth that is half through.
  async function hello() {
    const w = app.lie ? 'grace' : 'sayo', key = app.lie ? 'metGrace' : 'met', line = app.lie ? GRACE.hello : WORDS.hello, calm = () => document.body.dataset.page === 'sleep' && !document.querySelector('dialog[open]') && !$('veil').classList.contains('on') && !!app.lie === (w === 'grace') && !read()[key];
    if (!calm()) return; await sound.voices(w, [line]); await new Promise(r => setTimeout(r, 700)); if (!calm()) return; save(o => o[key] = 1); sound.say(w, line);
  }
  function lessons() {
    $('sleeplead').textContent = 'One small idea at a time.'; const seen = read().seen || []; $('sleepcards').hidden = true; $('lessons').hidden = false;
    $('lessons').replaceChildren(...LESSONS.map(l => { const b = card(l.name, l.good, '', () => { save(o => o.seen = [...new Set([...(o.seen || []), l.id])]); run([l.id]); }); b.lastChild.remove(); if (seen.includes(l.id)) b.classList.add('seen'); return b; })); $('sleepback').onclick = () => open(); $('lessons').firstChild.focus({ preventScroll: true });
  }
  /* ---- questions, one on a page ---- */
  let quiz = null;
  function ask(list, done, start = {}) { quiz = { list, done, a: { ...start }, at: -1, was: [] }; page('ask'); only('ask'); step(1); }
  function step(way) {
    const q = quiz; if (way > 0) { if (q.at >= 0) q.was.push(q.at); do q.at++; while (q.list[q.at]?.unless?.(q.a)); } else { if (!q.was.length) { open(); return; } q.at = q.was.pop(); }
    const it = q.list[q.at]; if (!it) { q.done(q.a); return; } const asked = q.list.filter(x => !x.unless?.(q.a)), n = asked.indexOf(it);
    $('askhead').textContent = it.say; $('askmany').hidden = !it.many; $('dots').replaceChildren(...asked.map((_, i) => el('i', '', { className: i === n ? 'now' : i < n ? 'was' : '' }))); $('dots').setAttribute('aria-label', `Question ${n + 1} of ${asked.length}`);
    const picked = new Set(it.many ? q.a[it.id] || [] : []), next = $('asknext'); next.hidden = !it.many; const label = () => next.textContent = picked.size ? 'Next' : 'Skip'; label();
    $('opts').replaceChildren(...it.opts.map(([k, t]) => { const b = button(t, () => { if (!it.many) { q.a[it.id] = k; body.react('yes'); step(1); return; } if (picked.has(k)) picked.delete(k); else { if (k === 'nothing') picked.clear(); else picked.delete('nothing'); picked.add(k); } [...$('opts').children].forEach((x, i) => x.setAttribute('aria-pressed', picked.has(it.opts[i][0]))); label(); }); b.setAttribute('aria-pressed', it.many ? picked.has(k) : q.a[it.id] === k); return b; }));
    next.onclick = () => { q.a[it.id] = [...picked]; body.react(it.id === 'signs' && picked.size && !picked.has('nothing') ? 'care' : 'yes'); step(1); }; $('askback').onclick = () => step(-1); $('opts').firstChild.focus({ preventScroll: true }); body.shape && nod(n % 2); speak(it.say);
  }
  const talk = () => ask(TALK, a => { save(o => { o.talk = a; o.talkOn = day(); }); open(false); notes(true); });
  function morning() {
    const o = read(), pre = o.woke?.on === day() || o.woke?.on === day(Date.now() - 864e5) ? { woke: o.woke.list.filter(k => MORNING[1].opts.some(x => x[0] === k)) } : {};
    ask(MORNING, a => { const signs = o.woke?.list?.includes('gasp') ? ['gasp'] : []; save(o => { o.days = [...(o.days || []).filter(d => d.on !== day()), { on: day(), ...a, signs }].slice(-60); delete o.woke; }); open(false); notes(false, REPLY[a.feel]); body.react(+a.feel > 1 ? 'care' : 'praise'); speak(REPLY[a.feel]); }, pre);
  }
  /* ---- what she notices ---- */
  const has = (d, k, v) => (d[k] || []).includes(v), LABEL = Object.fromEntries([...TALK, ...MORNING].filter(q => q.many).flatMap(q => q.opts));
  function doctor(o) {
    const t = o.talk || {}, d = (o.days || []).slice(-14), s = t.signs || [], out = []; if (s.includes('doze') || d.filter(x => x.feel === '3').length > 2) out.push('doze'); if (s.includes('snore') || s.includes('gasp') || d.some(x => has(x, 'signs', 'gasp'))) out.push('breath'); if (s.includes('legs')) out.push('legs'); if (s.includes('twice') || d.length > 6 && d.filter(x => has(x, 'woke', 'toilet') && +x.times > 1).length > d.length / 2) out.push('twice'); if (t.since === 'long' && +t.nights > 1) out.push('long'); return out;
  }
  function patterns(o) { // only what was really answered, and only when there are enough nights to say it
    const d = (o.days || []).slice(-21); if (d.length < 3) return { few: 3 - d.length, lines: [] }; const lines = [], woke = {}; for (const x of d) for (const k of x.woke || []) if (k !== 'none') woke[k] = (woke[k] || 0) + 1; const hard = x => +x.again > 1, h = d.filter(hard).length;
    lines.push(h ? `Getting back to sleep was hard on ${h} of ${d.length} nights.` : `Getting back to sleep was not hard on any of these ${d.length} nights.`); const top = Object.entries(woke).sort((a, b) => b[1] - a[1])[0]; if (top) lines.push(`What woke you most was: ${LABEL[top[0]].toLowerCase()}, on ${top[1]} of ${d.length} nights.`);
    for (const k of ['cup', 'wine', 'nap', 'meal', 'stress', 'move', 'wind']) { const a = d.filter(x => has(x, 'day', k)), b = d.filter(x => !has(x, 'day', k)); if (a.length < 3 || b.length < 3) continue; const p = a.filter(hard).length / a.length, q = b.filter(hard).length / b.length; if (Math.abs(p - q) >= .34) lines.push(`${LABEL[k]}: hard on ${a.filter(hard).length} of ${a.length} nights. Without it, on ${b.filter(hard).length} of ${b.length}. This is a hint, not proof.`); }
    return { few: 0, lines };
  }
  function noticed(o) {
    const t = o.talk || {}, d = (o.days || []).slice(-14), many = k => d.filter(x => has(x, 'woke', k) || has(x, 'day', k)).length > Math.max(1, d.length / 3), all = Object.keys(NOTICE).filter(k => has(t, 'awake', k) || has(t, 'woke', k) || has(t, 'day', k) || many(k)), wakes = TALK[3].opts.map(x => x[0]);
    // one for the way back to sleep, one for what wakes, one for the day; then the rest
    const first = [all.find(k => ['inbed', 'try', 'worry', 'clock', 'phone'].includes(k)), all.find(k => wakes.includes(k)), all.find(k => !wakes.includes(k) && !['inbed', 'try', 'worry', 'clock', 'phone'].includes(k))].filter(Boolean); return [...first, ...all.filter(k => !first.includes(k))];
  }
  const GO = { night: ['Open the dark page', () => night()], wind: ['Wind down', () => show('wind')], day: ['By day', () => show('day')], company: ['See how', () => { run(['bed']); }] };
  function notes(aloud, reply) {
    const o = read(), box = $('notesbody'), see = doctor(o), all = noticed(o), pat = patterns(o), today = (o.days || []).some(d => d.on === day()), item = k => { const n = NOTICE[k], li = el('li', ''); li.append(el('p', n.text), el('p', n.tip, { className: 'tip' })); const g = GO[n.to] || LESSONS.some(l => l.id === n.to) && ['Hear more', () => run([n.to])]; if (g) li.append(button(g[0], () => { $('notes').close(); g[1](); })); return li; }; box.replaceChildren();
    if (reply) box.append(el('p', reply, { className: 'reply' })); if (!today && !aloud) box.append(button('Tell me about last night', () => { $('notes').close(); morning(); }, { className: 'go' }));
    if (see.length) { const s = el('section', '', { className: 'see' }); s.append(el('h3', 'For a doctor'), ...see.map(k => el('p', DOCTOR[k]))); box.append(s); }
    if (pat.lines.length) box.append(el('h3', 'Your nights so far'), ...pat.lines.map(l => el('p', l))); else if (o.days?.length) box.append(el('p', `${pat.few === 1 ? 'One more morning' : 'Two more mornings'}, and I can begin to see a pattern.`));
    if (all.length) { const ul = el('ul', ''), more = all.slice(3); ul.append(...all.slice(0, 3).map(item)); box.append(el('h3', 'What I notice'), ul); if (more.length) { const b = button(`Show ${more.length} more`, () => { ul.append(...more.map(item)); b.remove(); }); box.append(b); } box.append(el('p', WORDS.one)); }
    const row = el('div', '', { className: 'row' }), copy = button('Copy for a doctor', async () => { try { await navigator.clipboard.writeText(summary(o)); copy.textContent = 'Copied'; } catch { copy.textContent = 'Copying is not allowed here'; } }); let sure = 0; const wipe = button('Forget my answers', () => { if (!sure++) { wipe.textContent = 'Press again to forget everything'; return; } mem = {}; try { localStorage.removeItem(KEY); } catch { /* nothing was kept */ } save(x => { x.met = 1; x.metGrace = 1; }); $('notes').close(); open(); }); row.append(button('Ask me again', () => { $('notes').close(); talk(); }), copy, wipe); box.append(row);
    const src = [...new Set([...all.map(k => NOTICE[k].src), ...(see.includes('breath') || see.includes('legs') ? ['harvard2'] : []), ...(see.includes('twice') ? ['nocturia'] : []), ...(see.includes('long') ? ['aasm'] : [])].filter(Boolean))], list = el('ul', '', { hidden: true, className: 'srcs' }), t = button('Show sources', () => { list.hidden = !list.hidden; t.textContent = list.hidden ? 'Show sources' : 'Hide sources'; t.setAttribute('aria-expanded', !list.hidden); }, { className: 'plain' }); t.setAttribute('aria-expanded', false); list.append(...src.map(k => { const [org, name, url] = SRC2[k], li = el('li', ''); li.append(el('a', `${org}, ${name[0].toLowerCase()}${name.slice(1)}`, { href: url, target: '_blank', rel: 'noopener' })); return li; })); if (src.length) box.append(t, list);
    box.append(el('p', 'This is a gentle guide, not a diagnosis. If sadness or worry weighs on you most days, please tell a doctor, or someone you trust. Your answers stay on this device.', { className: 'fine' })); $('notes').showModal(); $('notes').scrollTop = 0;
    if (aloud) { const l = [WORDS.notice, ...(see.length ? [WORDS.doctor] : []), ...all.slice(0, 1).flatMap(k => [NOTICE[k].text, NOTICE[k].tip]), WORDS.one], mine = notes.n = (notes.n || 0) + 1; sound.voices('sayo', l).then(async () => { for (const x of l) { if (mine !== notes.n || !$('notes').open) return; sound.say('sayo', x); await new Promise(r => setTimeout(r, sound.length('sayo', x) * 1000 + 700)); } }); }
  }
  $('notes').addEventListener('close', () => { notes.n = (notes.n || 0) + 1; sound.hush(); });
  function summary(o) {
    const q = (list, a) => list.filter(x => a[x.id] !== undefined).map(x => `${x.say} ${x.many ? a[x.id].map(k => x.opts.find(y => y[0] === k)?.[1]).filter(Boolean).join(', ') || 'no answer' : x.opts.find(y => y[0] === a[x.id])?.[1]}`), d = (o.days || []).slice(-14);
    return ['My sleep, from my own answers', '', ...(o.talk ? [`Asked on ${o.talkOn}`, ...q(TALK, o.talk), ''] : []), ...(d.length ? ['Nights', ...d.map(x => `${x.on}: woke ${x.times === '3' ? '3 or more' : x.times} times${x.woke?.length ? ` (${x.woke.map(k => LABEL[k] || k).join(', ')})` : ''}. Back to sleep: ${MORNING[2].opts.find(y => y[0] === x.again)?.[1] || 'did not wake'}. Morning: ${MORNING[4].opts.find(y => y[0] === x.feel)?.[1]}.`)] : [])].join('\n');
  }
  /* ---- the dark page. Nothing bright, no time, no counting. A recording goes on when the phone is locked ---- */
  const hand = matchMedia('(pointer: coarse)').matches; let tape = null, hide = 0, tries = [], turn = 0; const lit = on => { $('night').classList.toggle('lit', on); clearTimeout(hide); if (on) hide = setTimeout(() => lit(false), tape && !tape.paused ? 9000 : 45000); };   // left alone, the page goes black by itself
  function quietNight() { if (tape) { const t = tape; tape = null; t.pause(); t.src = ''; } clearTimeout(hide); $('night').classList.remove('lit'); }
  function lines(head, small, opts) { $('nighthead').textContent = head; $('nightsmall').textContent = small; $('nightopts').replaceChildren(...opts.map(([t, f, c]) => button(t, e => { e.stopPropagation(); f(); }, { className: c || '' }))); lit(true); $('nightopts').firstChild?.focus({ preventScroll: true }); }
  function night(quiet) {
    page('night'); only('night'); document.querySelector('meta[name=theme-color]').content = '#000000'; document.body.classList.add('evening'); document.body.classList.remove('dim'); quietNight(); sound.wake(); sound.scene(1, 0); choose(); if (!quiet) { const l = [WORDS.dark, WORDS.how]; sound.voices('sayo', l).then(async () => { for (const x of l) { if (document.body.dataset.page !== 'night' || tape) return; sound.say('sayo', x); await new Promise(r => setTimeout(r, sound.length('sayo', x) * 1000 + 900)); } }); }
  }
  const late = () => tries.filter(t => Date.now() - t < 54e5).length > 1;
  function choose() {
    const l = [['Nearly asleep', () => play('soft')], ['My mind is busy', () => play(turn++ % 2 ? 'words' : 'walk')], ['My body is tense', () => play('scan')], ['Wide awake', up]]; if (late()) l.unshift(l.pop());
    lines(late() ? WORDS.still : 'How is it right now?', late() ? WORDS.leave : '', [...l, ['Note what woke me', note, 'small'], ['Close', () => open(), 'small']]);
  }
  function note() { const pick = [...TALK[3].opts.filter(x => x[0] !== 'none'), ['gasp', 'I was gasping for breath'], ['none', 'Nothing I know of']]; lines('What woke you?', '', pick.map(([k, t]) => [t, () => { save(o => { const w = o.woke?.on === day() ? o.woke : { on: day(), list: [] }; w.list = [...new Set([...w.list, k])]; o.woke = w; }); speak('saved'); choose(); $('nightsmall').textContent = WORDS.saved; }])); }
  function play(kind) {
    quietNight(); tries.push(Date.now()); sound.hush(); const file = kind === 'words' ? `words${1 + Math.floor(Math.random() * 3)}` : kind, n = NIGHT[kind]; tape = new Audio(`sound/night/${file}.mp3`); tape.preload = 'auto'; const mine = tape;
    try { if (navigator.mediaSession) { navigator.mediaSession.metadata = new MediaMetadata({ title: n.name, artist: 'Sayo', album: 'Island Retreat', artwork: [{ src: 'icon-512.png', sizes: '512x512', type: 'image/png' }] }); navigator.mediaSession.setActionHandler('play', () => tape?.play()); navigator.mediaSession.setActionHandler('pause', () => tape?.pause()); } } catch { /* not every browser has it */ }
    const src = tape.src, whole = () => fetch(src).then(r => { if (!r.ok) throw new Error(src); return r.blob(); }).then(b => { if (mine !== tape) return; tape.src = URL.createObjectURL(b); return tape.play(); });   // some phones only play a recording in pieces: if the server cannot send pieces, the whole of it is fetched first
    tape.play().catch(whole).then(() => mine === tape && sound.rest()).catch(() => { if (mine === tape) lines('The sound could not start.', 'Check the connection, then try again.', [['Try again', () => play(kind)], ['Back', choose, 'small']]); }); tape.onended = () => { if (mine === tape) { tape = null; lit(false); } };
    lines(n.name, hand ? 'Put the phone face down. You can lock it, and the voice will go on.' : 'The screen goes dark by itself. The voice grows quiet, and so does the water.', [['Something else', choose], ['Wide awake', up], ['Stop', () => { quietNight(); sound.scene(1, 0); choose(); }, 'small']]);
  }
  function up() { quietNight(); sound.wake(); run('company'); }
  // From the chair back to bed.
  function sleepy() { page('night'); only('night'); quietNight(); sound.wake(); sound.scene(1, 0); speak('sleepy'); lines(WORDS.sleepy, '', [['Soft landing', () => play('soft')], ['A walk I know', () => play('walk')], ['No sound', rest]]); }
  // Black, silent, and ready for a touch.
  function rest() { page('night'); only('night'); quietNight(); sound.rest(); lines('Good night.', hand ? 'Touch the screen if you wake. I will be here.' : 'Press any button if you wake. I will be here.', []); clearTimeout(hide); hide = setTimeout(() => lit(false), 7000); }
  $('night').addEventListener('click', () => { if ($('night').classList.contains('lit') && $('nightopts').firstChild) { if (tape) lit(true); return; } if (tape) lit(true); else night(true); });
  addEventListener('keydown', e => { if (document.body.dataset.page === 'night' && !($('night').classList.contains('lit') && $('nightopts').firstChild)) { e.preventDefault(); e.stopImmediatePropagation(); tape ? lit(true) : night(true); } else if (document.body.dataset.page === 'night') lit(true); }, true);
  return { open, hello, lessons, night, sleepy, rest, notes, ask, talk, morning, quietNight, get tape() { return tape; }, LESSONS };
}
