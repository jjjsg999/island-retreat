// node tools/people/stamp.mjs : run it after any change in public/people. It packs each .body file into a .bodyz beside it, and writes a stamp made from the files into body.js.
import fs from 'fs'; import { createHash } from 'crypto'; import { gzipSync } from 'zlib';
const dir = new URL('../../public/people/', import.meta.url), js = new URL('../../public/js/body.js', import.meta.url), h = createHash('sha1');
for (const f of fs.readdirSync(dir).filter(f => /\.(body|webp)$/.test(f)).sort()) h.update(f).update(fs.readFileSync(new URL(f, dir)));
const stamp = h.digest('hex').slice(0, 8), s = fs.readFileSync(js, 'utf8'), now = s.match(/STAMP = '(\w*)'/)[1];
if (process.argv[2] === '--check') { console.log(now === stamp ? 'same' : 'old'); } else { for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.body'))) fs.writeFileSync(new URL(f + 'z', dir), gzipSync(fs.readFileSync(new URL(f, dir)), { level: 9 })); fs.writeFileSync(js, s.replace(/STAMP = '\w*'/, `STAMP = '${stamp}'`)); console.log(stamp); }
