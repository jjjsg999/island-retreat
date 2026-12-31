// node tools/sound/lines.mjs lines.json : writes down every sentence that is spoken, by voice, with the name of its sound file. voice.py, redo.py, hear.py and pack.py read that list.
// night holds the sentences of the recordings that play in the dark. They get no file of their own in public: night.py puts them together.
import { LINES, slug } from '../../public/js/sessions.js';
import { LINES2, NIGHTLINES } from '../../public/js/sleep.js';
import { LINES3 } from '../../public/js/lying.js';
import { lineOf } from '../../public/js/welcome.js';
import fs from 'fs';
const named = l => { const n = new Map(); for (const x of l) { const k = slug(x); if (n.has(k)) throw new Error('Two sentences share a file name. Change one of them a little: ' + x); n.set(k, x); } return [...n]; };
const all = { woman: named([...LINES, ...lineOf('naomi')]), man: named(LINES), sayo: named([...LINES2, ...lineOf('sayo')]), grace: named([...LINES3, ...lineOf('grace')]), night: named(NIGHTLINES) };
fs.writeFileSync(process.argv[2] || 'lines.json', JSON.stringify(all)); console.log(Object.entries(all).map(([k, l]) => k + ' ' + l.length).join(', '));
