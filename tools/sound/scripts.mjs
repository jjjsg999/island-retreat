// node tools/sound/scripts.mjs scripts.json : the order and the pauses of each night recording, for night.py. The drifting pictures come in three orders, so that no night is quite the same.
import { NIGHT } from '../../public/js/sleep.js';
import { slug } from '../../public/js/sessions.js';
import fs from 'fs';
const out = {}; let s = 11; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
for (const [k, n] of Object.entries(NIGHT)) {
  if (!n.list) { out[k] = { tail: n.tail, lines: n.lines.map(([l, g]) => [slug(l), g]) }; continue; }
  for (const v of [1, 2, 3]) { const l = n.list.map(w => [rnd(), w]).sort((a, b) => a[0] - b[0]).slice(0, n.times).map(([, w], i) => [slug(w), n.gap + i * .16]); out[k + v] = { tail: n.tail, lines: [...n.lines.map(([l, g]) => [slug(l), g]), ...l, [slug(n.end), 0]] }; }
}
fs.writeFileSync(process.argv[2] || 'scripts.json', JSON.stringify(out)); console.log(Object.keys(out).join(' '));
