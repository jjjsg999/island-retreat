// lips.js: the shape of the mouth at every moment of a sentence. sound/<voice>/lips.json (made by tools/sound/lips.py) says which sound is spoken when.
// For each kind of sound: how far the jaw is open, how wide the lips are drawn, how round they are, and how far they cover the teeth of somebody who smiles.
const SHAPE = { _: [0, 0, 0, .0], M: [0, .05, .05, 1], F: [.12, .15, 0, .62], T: [.24, .20, 0, .18], S: [.15, .32, 0, .12], H: [.28, .10, 0, .15], L: [.36, .14, 0, .05], C: [.22, 0, .55, .45], R: [.27, 0, .42, .4], K: [.32, .08, 0, .12], W: [.14, 0, .92, .75], J: [.22, .45, 0, .15], a: [.92, .12, 0, 0], x: [.86, .32, 0, 0], u: [.56, .04, 0, .1], e: [.62, .34, 0, 0], y: [.42, .38, 0, .08], i: [.36, .62, 0, .05], o: [.68, 0, .52, .3], q: [.42, 0, .58, .5], w: [.32, 0, .82, .65], r: [.44, 0, .30, .35] };
const RATE = 60, SOFT = .033; // pictures a second, and how gently one sound runs into the next
export function track(code) {
  const seg = []; let t = 0; for (let i = 0; i < code.length; i += 2) { const d = parseInt(code[i + 1], 36) / 40; seg.push({ l: code[i], t, d }); t += d; }
  // Between two words the mouth stays half as it was; only in a real pause does it close.
  seg.forEach((s, i) => { const a = SHAPE[seg[i - 1]?.l] || SHAPE._, b = SHAPE[seg[i + 1]?.l] || SHAPE._; s.v = s.l === ' ' ? s.d < .16 ? a.map((v, k) => (v + b[k]) * .36) : SHAPE._ : SHAPE[s.l] || SHAPE._; });
  const n = Math.ceil((t + .3) * RATE), out = new Float32Array(n * 4), R = Math.ceil(3 * SOFT * RATE), g = Array.from({ length: 2 * R + 1 }, (_, i) => Math.exp(-(((i - R) / RATE / SOFT) ** 2) / 2)), sum = g.reduce((a, b) => a + b); let j = 0; const raw = Array.from({ length: n }, (_, i) => { const at = i / RATE; while (seg[j] && seg[j].t + seg[j].d <= at) j++; return seg[j]?.v || SHAPE._; });
  for (let i = 0; i < n; i++) for (let k = 0; k < 4; k++) { let v = 0; for (let q = -R; q <= R; q++) v += (raw[i + q]?.[k] || 0) * g[q + R]; out[i * 4 + k] = v / sum; }
  // For m, b and p the lips really meet.
  for (const s of seg) if (s.l === 'M') { const c = s.t + s.d / 2, h = Math.max(.022, s.d / 2 - .012); for (let i = Math.max(0, Math.floor((c - h - .07) * RATE)); i < Math.min(n, (c + h + .07) * RATE); i++) { const far = Math.max(0, Math.abs(i / RATE - c) - h) / .06, open = far >= 1 ? 1 : far * far * (3 - 2 * far); out[i * 4] *= open; out[i * 4 + 1] *= .4 + .6 * open; out[i * 4 + 3] = Math.max(out[i * 4 + 3], 1 - open); } }
  return out;
}
export function shapeAt(track, t) { const x = t * RATE, i = Math.floor(x), f = x - i, n = track.length / 4; if (i < 0 || i >= n - 1) return null; return [0, 1, 2, 3].map(k => track[i * 4 + k] * (1 - f) + track[i * 4 + 4 + k] * f); }
