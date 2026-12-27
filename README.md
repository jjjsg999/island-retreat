# Island Retreat

Gentle yoga at home, led by a trainer in a Japanese inn. It plays full screen on a TV or a phone, from the same address, with nothing to connect. Light aerobics comes later.
Sister to Island Resort.

| File | What it holds |
|---|---|
| `public/js/sessions.js` | What the trainer does and says, step by step. Start here to change a session |
| `public/js/poses.js` | The body shapes, as plain numbers |
| `public/js/figure.js` | Turns a shape into the turn of every joint. Feet and hands are places to be, so planted feet stay planted |
| `public/js/player.js` | Moves from one shape to the next, in time with the breathing ring |
| `public/js/body.js` | Loads a trainer: skin, clothes, hair and joints |
| `public/js/room.js` | Draws the room, the garden and the trainer |
| `public/js/sound.js` | The voice, the music and the garden, each with its own level |
| `public/js/app.js` | The menu, the buttons and the TV remote's keys |

The trainer works as a mirror: "your right" is the right-hand side of the screen.

## How the parts were made

Everything in `public/people`, `public/room` and `public/sound` comes from the scripts in `tools/`. They were run in Claude's workspace, so some paths in them point there.

- `tools/people`: the trainers. `styles.py` has their colours, clothes and hair; `run.py` builds both.
- `tools/room`: the room and garden are built in code and rendered with Blender, once for wide screens and once for tall ones, in summer and in autumn. `pack.py` turns the renders into web pictures.
- `tools/sound`: the voices (`voice.py`), a check that a speech recogniser hears every sentence correctly (`hear.py`), and the music, stream and bell (`music.py`).

After changing the words in `sessions.js`, the changed sentences need recording again. Each sound file is named after its sentence.

`npm install`, then `npm run dev` to run it. `npm test` plays through the page with keys and taps. `node tests/strip.cjs out.jpg tree woman 4 480 270` plays a whole session quickly, saves pictures of it, and reports any jump.

## Credits and licences

- Bodies: MakeHuman and MPFB base mesh, shapes and joints (CC0)
- Instruments: VSCO 2 Community Edition by Versilian Studios (CC0). Voices: Kokoro 82M (Apache 2.0)
- Drawing: Three.js (MIT). Type: Shippori Mincho and Zen Kaku Gothic New (SIL Open Font License)

## Planned

- More poses, and two short routines
- Aerobics: jogging on the spot, hula hoop and step. The phone is not kept in a pocket
- A phone as the remote for the TV, family room links and a J Games Library card
