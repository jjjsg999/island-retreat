// node tools/sound/lines.mjs lines.json : writes down every sentence the trainers say, with the name of its sound file. voice.py and hear.py read that list.
import { LINES, slug } from '../../public/js/sessions.js';
import fs from 'fs';
const list = LINES.map(l => [slug(l), l]), names = new Set(list.map(l => l[0])); if (names.size < list.length) throw new Error('Two sentences share a file name. Change one of them a little.');
fs.writeFileSync(process.argv[2] || 'lines.json', JSON.stringify(list)); console.log(list.length, 'sentences');
