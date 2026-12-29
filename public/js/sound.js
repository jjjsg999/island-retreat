// sound.js: the voice, the music and the garden, each with its own level. The music steps back while the trainer speaks.
import { slug } from './sessions.js';
import { LENGTHS } from './lengths.js';
const read = (k, d) => { try { const v = localStorage.getItem('ir.' + k); return v === null ? d : +v; } catch { return d; } }, keep = (k, v) => { try { localStorage.setItem('ir.' + k, v); } catch { /* private window */ } };
export const LEVELS = { voice: read('voice', 1), music: read('music', .7), garden: read('garden', .6) };
// Emi and Naomi speak with Hana's voice.
const VOICE = { emi: 'woman', naomi: 'woman' }, spoken = who => VOICE[who] || who;
const MUSIC = 128, GARDEN = 47; let ac = null, bus = {}, clips = {}, now = null, loops = {}, duck = null, ready = null;
const load = u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return r.arrayBuffer(); }).then(b => new Promise((y, n) => ac.decodeAudioData(b, y, n)));
export const sound = {
  // Must be called from a tap or a key press: browsers keep a page silent until then.
  wake() {
    try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch { /* only Safari has this; it lets the sound play while the phone is on silent */ }
    if (!ac) { ac = new (window.AudioContext || webkitAudioContext)(); const out = ac.createDynamicsCompressor(); out.threshold.value = -12; out.ratio.value = 3; out.connect(ac.destination); duck = ac.createGain(); for (const k of ['voice', 'music', 'garden']) { bus[k] = ac.createGain(); bus[k].gain.value = 0; bus[k].connect(k === 'music' ? duck : out); } duck.connect(out); this.level(); ready = Promise.all([['music', MUSIC], ['garden', GARDEN]].map(([k, len]) => load(`sound/${k}.mp3`).then(b => this.loop(k, b, len)).catch(() => {}))).then(() => load('sound/bell.mp3')).then(b => clips.bell = b).catch(() => {}); }
    if (ac.state !== 'running') ac.resume(); return ready;
  },
  level(k, v) { if (k) { LEVELS[k] = v; keep(k, v); } if (ac) for (const [n, g] of Object.entries({ voice: 1.25, music: .62, garden: .5 })) bus[n].gain.setTargetAtTime(LEVELS[n] ** 1.6 * g, ac.currentTime, .25); },
  // The recording is played again just as it ends. Its last notes already ring on at its start, so no join is heard.
  loop(k, b, len) { let at = ac.currentTime + .1; const next = () => { const s = ac.createBufferSource(), g = ac.createGain(), pad = Math.max(0, b.duration - len) / 2; s.buffer = b; s.connect(g).connect(bus[k]); g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(1, at + .03); g.gain.setValueAtTime(1, at + len); g.gain.linearRampToValueAtTime(0, at + len + .03); s.start(at, pad); s.stop(at + len + .05); at += len; loops[k] = setTimeout(next, Math.max(500, (at - ac.currentTime - 8) * 1000)); }; next(); },
  async voices(who, lines) { if (!ac) return; await Promise.all(lines.map(l => { const n = slug(l), k = spoken(who) + '/' + n; return clips[k] ? 0 : load(`sound/${k}.mp3`).then(b => clips[k] = b).catch(() => {}); })); },
  length: (who, line) => clips[spoken(who) + '/' + slug(line)]?.duration || LENGTHS[spoken(who)]?.[slug(line)] || line.split(' ').length * .42 + .6,
  say(who, line) { this.hush(); const b = clips[spoken(who) + '/' + slug(line)]; if (!b || !ac) return; const s = ac.createBufferSource(); s.buffer = b; s.connect(bus.voice); s.start(); now = s; const t = ac.currentTime; duck.gain.cancelScheduledValues(t); duck.gain.setTargetAtTime(.42, t, .18); duck.gain.setTargetAtTime(1, t + b.duration + .1, .7); },
  bell() { if (!ac || !clips.bell) return; const s = ac.createBufferSource(), g = ac.createGain(); g.gain.value = .8; s.buffer = clips.bell; s.connect(g).connect(bus.voice); s.start(); },
  hush() { if (now) { try { now.stop(); } catch { /* it had ended */ } now = null; duck.gain.cancelScheduledValues(ac.currentTime); duck.gain.setTargetAtTime(1, ac.currentTime, .3); } },
  pause(on) { if (ac) on ? ac.suspend() : ac.resume(); }
};
