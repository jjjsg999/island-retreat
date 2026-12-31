// sound.js: the voice, the music and the garden, each with its own level. The music steps back while the trainer speaks.
import { slug } from './sessions.js';
import { LENGTHS } from './lengths.js';
import { track, shapeAt } from './lips.js';
const read = (k, d) => { try { const v = localStorage.getItem('ir.' + k); return v === null ? d : +v; } catch { return d; } }, keep = (k, v) => { try { localStorage.setItem('ir.' + k, v); } catch { /* private window */ } };
export const LEVELS = { voice: read('voice', 1), music: read('music', .7), garden: read('garden', .6) };
// Emi and Naomi speak with Hana's voice. Sayo has one voice, sitting or standing, and so has Grace, lying or sitting.
const VOICE = { emi: 'woman', naomi: 'woman', 'sayo-stand': 'sayo', 'grace-sit': 'grace' }, spoken = who => VOICE[who] || who;
// Whose mouth moves with the words.
const SPEAKS = ['woman', 'sayo', 'grace'];
// Whose whole face goes with the voice.
const LIVELY = ['woman', 'sayo', 'grace'];
const MUSIC = 128, GARDEN = 47, WATER = 64; let dark = 0, tune = 1, water = null, ac = null, bus = {}, clips = {}, now = null, loops = {}, duck = null, ready = null, lips = {}, beat = {}, talk = null;
const load = u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return r.arrayBuffer(); }).then(b => new Promise((y, n) => ac.decodeAudioData(b, y, n)));
const LEAD = { grace: .065 }, heard = () => ac.currentTime - talk.at - (ac.outputLatency || ac.baseLatency || 0) + (LEAD[talk.who] || .05);
export const sound = {
  // Must be called from a tap or a key press: browsers keep a page silent until then.
  wake() {
    try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch { /* only Safari has this; it lets the sound play while the phone is on silent */ }
    if (!ac) { ac = new (window.AudioContext || webkitAudioContext)(); const out = ac.createDynamicsCompressor(); out.threshold.value = -12; out.ratio.value = 3; out.connect(ac.destination); duck = ac.createGain(); for (const k of ['voice', 'music', 'garden', 'night']) { bus[k] = ac.createGain(); bus[k].gain.value = 0; bus[k].connect(k === 'music' ? duck : out); } duck.connect(out); this.level(); ready = Promise.all([['music', MUSIC], ['garden', GARDEN]].map(([k, len]) => load(`sound/${k}.mp3`).then(b => this.loop(k, b, len)).catch(() => {}))).then(() => load('sound/bell.mp3')).then(b => clips.bell = b).catch(() => {}); }
    if (ac.state !== 'running') ac.resume(); return ready;
  },
  // Has a press allowed the sound?
  get on() { return ac?.state === 'running'; },
  level(k, v) { if (k) { LEVELS[k] = v; keep(k, v); } if (ac) for (const [n, l, g, s] of [['voice', 'voice', 1.25, .25], ['music', 'music', .62 * tune, 1.2], ['garden', 'garden', .5 * (1 - dark), 1.2], ['night', 'garden', .62 * dark, 1.2]]) bus[n].gain.setTargetAtTime(LEVELS[l] ** 1.6 * g, ac.currentTime, s); },
  // After dark the birds are asleep: only the stream is left. music: how much of the tune stays, 0 to 1
  scene(night, music = 1) { dark = night; tune = music; if (!ac) return; this.level(); if (night && !water) water = load('sound/night.mp3').then(b => this.loop('night', b, WATER)).catch(() => water = null); if (ac.state !== 'running') ac.resume(); },
  // Everything quiet, and nothing left running: a night recording plays by itself, or the room is still.
  rest() { if (!ac) return; for (const n of ['music', 'garden', 'night']) bus[n].gain.setTargetAtTime(0, ac.currentTime, .5); this.hush(); setTimeout(() => { if (document.body.dataset.page === 'night') ac.suspend(); }, 2200); },
  // The recording is played again just as it ends. Its last notes already ring on at its start, so no join is heard.
  loop(k, b, len) { let at = ac.currentTime + .1; const next = () => { const s = ac.createBufferSource(), g = ac.createGain(), pad = Math.max(0, b.duration - len) / 2; s.buffer = b; s.connect(g).connect(bus[k]); g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(1, at + .03); g.gain.setValueAtTime(1, at + len); g.gain.linearRampToValueAtTime(0, at + len + .03); s.start(at, pad); s.stop(at + len + .05); at += len; loops[k] = setTimeout(next, Math.max(500, (at - ac.currentTime - 8) * 1000)); }; next(); },
  // Fetches the sentences, and with them how the mouth and the face go: nobody begins to speak before her lips can follow.
  async voices(who, lines) { if (!ac) return; const v = spoken(who); if (SPEAKS.includes(v)) lips[v] ||= fetch(`sound/${v}/lips.json`).then(r => r.json()).then(l => lips[v] = l)
      .catch(() => { delete lips[v]; }); if (LIVELY.includes(v)) beat[v] ||= fetch(`sound/${v}/beats.json`).then(r => r.json()).then(l => beat[v] = l).catch(() => { delete beat[v]; }); await Promise.all([lips[v], beat[v], ...lines.map(l => { const n = slug(l), k = spoken(who) + '/' + n; return clips[k] ? 0 : load(`sound/${k}.mp3`).then(b => clips[k] = b).catch(() => {}); })]); },
  length: (who, line) => clips[spoken(who) + '/' + slug(line)]?.duration || LENGTHS[spoken(who)]?.[slug(line)] || line.split(' ').length * .42 + .6,
  say(who, line) { this.hush(); const b = clips[spoken(who) + '/' + slug(line)]; if (!b || !ac) return; const s = ac.createBufferSource(); s.buffer = b; s.connect(bus.voice); s.start(); now = s; const t = ac.currentTime, code = lips[spoken(who)]?.[slug(line)]; talk = code ? { who: spoken(who), k: slug(line), code: beat[spoken(who)]?.[slug(line)], at: t + (b.duration - (LENGTHS[spoken(who)]?.[slug(line)] || b.duration) > .03 ? .046 : 0), track: track(code) } : null; // some browsers leave the short silence in that the sound file begins with
    duck.gain.cancelScheduledValues(t); duck.gain.setTargetAtTime(.42, t, .18); duck.gain.setTargetAtTime(1, t + b.duration + .1, .7); },
  // The shape of the speaker's mouth just now: open, wide and round, or nothing while nobody speaks. The ear hears a little later than the program plays.
  // who: only she may move her lips, and nobody else who happens to be in the picture. LEAD: lips shape a sound a moment before one hears it, and a face takes a moment to follow
  mouth: who => talk && ac && talk.who === spoken(who) ? shapeAt(talk.track, heard()) : null,
  // Which sentence is spoken, how far it is, and where its weight lies
  saying: who => { if (!talk || !ac || who && talk.who !== spoken(who)) return null; const t = heard(); return t < talk.track.length / 4 / 60 - .3 ? { k: talk.k, at: talk.at, t, code: talk.code } : null; },
  bell() { if (!ac || !clips.bell) return; const s = ac.createBufferSource(), g = ac.createGain(); g.gain.value = .8; s.buffer = clips.bell; s.connect(g).connect(bus.voice); s.start(); },
  hush() { if (now) { try { now.stop(); } catch { /* it had ended */ } now = null; talk = null; duck.gain.cancelScheduledValues(ac.currentTime); duck.gain.setTargetAtTime(1, ac.currentTime, .3); } },
  pause(on) { if (ac) on ? ac.suspend() : ac.resume(); }
};
