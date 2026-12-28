# Island Retreat

Gentle stretches for desk aches, and easy yoga, led by a trainer in a Japanese inn. It plays full screen on a TV or a phone, from the same address, with nothing to connect. Golf fitness comes later.
Sister to Island Resort.

| File | What it holds |
|---|---|
| `public/js/sessions.js` | What the trainer does and says, step by step. Start here to change a session |
| `public/js/courses.js` | The desk courses (neck, tension headache, lower back, shoulder), with the source of every exercise |
| `public/js/poses.js` | The body shapes, as plain numbers |
| `public/js/figure.js` | Turns a shape into the turn of every joint. Feet and hands are places to be, so planted feet stay planted |
| `public/js/player.js` | Moves from one shape to the next, in time with the breathing ring |
| `public/js/body.js` | Loads a trainer: skin, clothes, hair and joints |
| `public/js/room.js` | Draws the room, the garden and the trainer |
| `public/js/props.js` | The resistance band and the piece of wall |
| `public/js/sound.js` | The voice, the music and the garden, each with its own level |
| `public/js/app.js` | The menu, the buttons and the TV remote's keys |

The trainer works as a mirror: "your right" is the right-hand side of the screen. On the mat, seen from the side, right and left are the trainer's own.

## How the parts were made

Everything in `public/people`, `public/room` and `public/sound` comes from the scripts in `tools/`. They were run in Claude's workspace, so some paths in them point there.

- `tools/people`: the trainers, put together from people in the Microsoft Rocketbox library. `tex.py` unpacks the pictures, then `cast.py` picks the pieces, clothes, colours and smiles. See `tools/people/README.md`. `stamp.mjs` must run after any change in `public/people`, or browsers mix old files with new ones.
- `tools/room`: the room and garden are built in code and rendered with Blender, once for wide screens and once for tall ones, in summer and in autumn. `pack.py` turns the renders into web pictures.
- `tools/sound`: the voices (`voice.py`), the list of sentences (`lines.mjs`), a check that a speech recogniser hears every one correctly (`hear.py`), the small sound files and their lengths (`pack.py`), and the music, stream and bell (`music.py`).

After changing the words in `sessions.js` or `courses.js`, the changed sentences need recording again: `lines.mjs`, `voice.py`, `redo.py`, `hear.py`, then `pack.py`. Each sound file is named after its sentence.

`npm install`, then `npm run dev` to run it. `npm test` plays through the page with keys and taps. `node tests/strip.cjs out.jpg tree woman 4 480 270` plays a whole session quickly, saves pictures of it, and reports any jump.

## Credits and licences

- Trainers: built from the Microsoft Rocketbox avatar library, copyright 2020 Microsoft (MIT, see `public/people/LICENSE.txt`). Woman: Sports_Female_02, with legs and feet from Sports_Female_01, dyed as leggings. Man: Male_Adult_10, with a shirt and arms from Male_Adult_09 and feet from Sports_Male_01. Colours, faces and clothes changed
- Emi, the third trainer: made for this app, from a public domain (CC0) MakeHuman body. See `tools/emi/README.md`
- Instruments: VSCO 2 Community Edition by Versilian Studios (CC0). Voices: Kokoro 82M (Apache 2.0)
- Drawing: Three.js (MIT). Type: Shippori Mincho and Zen Kaku Gothic New (SIL Open Font License)

## The courses

- Every exercise names its source in `courses.js`, and the course page shows it behind a "Show sources" button. An exercise without a source does not go in.
- The mix, order and timings are our own. A physiotherapist should check them before the main address carries them.
- Golf fitness uses TPI and SuperSpeed exercises only, and stays off the public address until both have agreed in writing.

## Planned

- Lower back next, which needs floor exercises, then upper back, wrists, hips, winding down and general wellness
- Golf fitness
- A phone as the remote for the TV, family room links and a J Games Library card
