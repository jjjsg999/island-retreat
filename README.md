# Island Retreat

Gentle stretches for desk aches, easy yoga and better nights, in a Japanese inn. On the first page the three coaches sit on a sofa. Whoever suits the time of day greets you and suggests one thing. Naomi leads the stretches, Sayo and Grace lead sleep and rest. It plays full screen on a TV or a phone, from the same address, with nothing to connect. Golf fitness comes later.
Sister to Island Resort.

| File | What it holds |
|---|---|
| `public/js/sessions.js` | What the trainer does and says, step by step. Start here to change a session |
| `public/js/courses.js` | The desk courses (neck, tension headache, lower back, shoulder), with the source of every exercise |
| `public/js/lying.js` | What Grace leads: four routines for lying down, during which the picture grows dark |
| `public/js/lips.js` | The shape of a speaking mouth at every moment of a sentence |
| `public/js/sleep.js` | The sleep pages: what Sayo says and does, the lessons, the questions, what she notices, and the scripts of the night recordings, each with its source |
| `public/js/sleepui.js` | How the sleep pages work: her menu, the questions, the notes and the dark page |
| `public/js/welcome.js` | Who greets at which time of day, what she says, and what she suggests |
| `public/js/landing.js` | How the first page works: the greeting, the three coaches, and their faces |
| `public/js/lounge.js` | The sofa, the rug and the tea table, and how each coach sits, down to the place of every hand |
| `public/js/poses.js` | The body shapes, as plain numbers |
| `public/js/figure.js` | Turns a shape into the turn of every joint. Feet and hands are places to be, so planted feet stay planted, and hands stay outside of the body |
| `public/js/player.js` | Moves from one shape to the next, in time with the breathing ring |
| `public/js/body.js` | Loads a trainer: skin, clothes, hair and joints |
| `public/js/room.js` | Draws the room, the garden and the trainer |
| `public/js/alive.js` | What makes the faces of Naomi, Sayo and Grace live: a calm and a warm face that take turns, looks, blinks, small movements of the head and neck, and brows and nods on the words that carry weight |
| `public/js/props.js` | The resistance band and the piece of wall |
| `public/js/sound.js` | The voice, the music and the garden, each with its own level |
| `public/js/app.js` | The menu, the buttons and the TV remote's keys |

The trainer works as a mirror: "your right" is the right-hand side of the screen. On the mat, seen from the side, right and left are the trainer's own.

## The first page

- The greeting follows the clock. Morning and day: Naomi. Evening: Sayo or Grace. Late at night: Grace, who suggests lying down. Her suggestion is one press away (**Yes**), and so is each of the three, on her button or on herself.
- The greeting is spoken only when a press has already allowed sound, once, and never at night.
- The light follows the clock too, until **By day** or **After dark** is chosen under Room. After dark a paper lantern stands beside the sofa and the page turns dark, and **I'm awake now** is on it as well.
- The page is there before the coaches, whose files are the largest: the one who greets sits down first.
- `?hour=21` at the end of the address shows the page as it is at that hour.

## The menu

- **Naomi** opens the courses for neck, tension headaches, lower back and shoulders, and a gentle stretch with four easy yoga poses. Naomi leads all of it.
- **Sayo** and **Grace** open the sleep pages, below.
- Arrow keys and Enter work everywhere. Escape, or the Back key of a remote, goes one step back.
- Hana, Ren and Emi are parked. Nothing shows them, and their files stay in `public/people`. A line put back in `TRAINERS` in `app.js` brings one back, and with two or more names the menu shows the choice of trainer again.

## The sleep pages

They open with Sayo or Grace. Sayo guides them. She has two figures, one that sits and one that stands, each with moves of its own, and a switch on her page changes between them. A third guide, Grace, lies on her front and leads what is done lying down: tensing and letting go, stretches in bed, a guided rest, and a silent meditation with one word. Their mouths move with the words. They are for a person who wakes in the night and cannot get back to sleep.

- **I'm awake now**: a black page with a few ember-coloured words, which go away by themselves. It shows no time and counts nothing. The recordings in `public/sound/night` go on playing when a phone is locked. After two tries, or for somebody who is wide awake, it offers to leave the bed: a very dim room, slow and open-ended, until "I feel sleepy" is pressed.
- Sitting: **Wind down** and **By day**. Standing: **Evening break**, the three-minute breaks of an evening study, and **Slow moves**, easy flowing moves in the manner of tai chi. Both sets mix movement, breathing and advice.
- **Small lessons**: one idea each, told sitting or standing.
- **What wakes me?**: seven questions once, then five each morning. The answers stay in the browser's own storage on that device and are never sent. Patterns are only shown when there are enough nights, always as a hint. Signs that a doctor should hear about always come first. It never names an illness as a finding, and it gives no score.
- It does not shorten anybody's time in bed (sleep restriction): that part of insomnia therapy needs a check first.

## How the parts were made

Everything in `public/people`, `public/room` and `public/sound` comes from the scripts in `tools/`. They were run in Claude's workspace, so some paths in them point there.

- `tools/emi`: Naomi, Sayo and Grace, from figures that the owner supplied, each in a folder of its own (`guest`, `seated`, `standing`, `lying`, and `sitting` for Grace on the sofa), and the three parked trainers, Hana, Emi and Ren, built in code from a public domain body. See `tools/emi/README.md`. `tools/people` holds the earlier way, from a library of ready-made people, and `stamp.mjs`, which must run after any change in `public/people`, or browsers mix old files with new ones.
- `tools/room`: the room and garden are built in code and rendered with Blender, once for wide screens and once for tall ones, in summer and in autumn. `pack.py` turns the renders into web pictures. The two other places are whole pictures, one by day and one after dark, for wide and for tall screens: the cherry terrace (`terrace.py`) and the resting room (`rest.py`), an old tree behind a heavy cedar frame. `python render_place.py terrace wide day 1200 40 wide-day.png` draws one (the same with `mask` at the end says where the wind may stir), and `pack_places.py` turns them into web pictures. What Grace leads is seen from beside her futon, close to her and level with her eyes: `near.py` holds that camera, `near` at the end of `render_place.py` or `render_room.py` draws a place from there, a little out of focus, and `pack_near.py` makes the web pictures (`near-…`). `NEAR` in `public/js/room.js` has the same numbers. The owner's photographs showed the mood, the shape of the tree and the frame; no photograph, name or furniture of a real hotel is used.
- `tools/sound`: the voices (`voice.py`), the list of sentences (`lines.mjs`), a check that a speech recogniser hears every one correctly (`hear.py`), the small sound files and their lengths (`pack.py`), which words carry weight and in what mood a sentence is said, for the whole face (`beats.py`), which sound is spoken when, for the mouths (`lips.py`), who speaks how (`voices.py`), and the music, stream and bell (`music.py`).

After changing the words in `welcome.js`, `sessions.js`, `courses.js`, `sleep.js` or `lying.js`, the changed sentences need recording again: `lines.mjs`, `voice.py`, `redo.py`, `hear.py`, `pack.py`, then `lips.py` for the voices whose mouths move (woman, which is Naomi's, sayo, grace), and `beats.py` for the ones whose whole face goes with the voice (the same three). For the night recordings also `scripts.mjs`, then `night.py`. Each sound file is named after its sentence.

`npm install`, then `npm run dev` to run it. `npm test` plays through the page with keys and taps, `node tests/landing.cjs` does so for the first page, `node tests/touch.cjs` plays all sessions and measures that no hand sinks into a body, `node tests/hands.cjs` measures that every hand on the sofa lies on what it touches, neither in it nor above it (`FIT=1` works out new numbers for `lounge.js`), `node tests/sleep.cjs` does the same for the sleep pages, `node tests/lying.cjs` for what Grace leads, `node tests/rooms.cjs` for choosing a room, and `node tests/lively.cjs` for the faces of Sayo and Grace while the voice plays. `node tests/alive.mjs` checks without a picture that she blinks as often as people do and never jumps. `node tests/clip.cjs` makes a short film of somebody speaking, and `node tests/places.cjs folder rest sayo .82 sit` shows one of the rooms with somebody in it. `node tests/strip.cjs out.jpg tree naomi 4 480 270` plays a whole session quickly, saves pictures of it, and reports any jump.

## Credits and licences

- Sayo and Grace were made from figures supplied by the owner, made with [Modddif](https://modddif.com/) on its free plan. Work made there is shared under a Creative Commons licence that also allows commercial use ([Modddif's words](https://docs.modddif.com/account/subscription/), read on 30 December 2026; the page does not say which of the Creative Commons licences it is). We changed the figure. The credit is in the app, under Sound. See `tools/emi/seated/README.md`, and `tools/emi/standing/README.md` for the figure that stands
- Naomi was made from a figure supplied by the owner, also made on Modddif's free plan. The same licence and the same credit hold for her. We changed the figure. See `tools/emi/guest/README.md`
- Parked trainers: Hana, Emi and Ren were made for this app, from a public domain (CC0) MakeHuman body. See `tools/emi/README.md`. `tools/people` works with the Microsoft Rocketbox avatar library, copyright 2020 Microsoft (MIT, see `tools/people/LICENSE.txt`); none of it is in the app now
- Instruments: VSCO 2 Community Edition by Versilian Studios (CC0). Voices: Kokoro 82M (Apache 2.0)
- Drawing: Three.js (MIT). Type: Shippori Mincho and Zen Kaku Gothic New (SIL Open Font License)

## The courses

- Every exercise names its source in `courses.js`, and the course page shows it behind a "Show sources" button. An exercise without a source does not go in.
- The mix, order and timings are our own. No physiotherapist has checked them yet.
- Golf fitness uses TPI and SuperSpeed exercises only, and stays off the public address until both have agreed in writing.

## Planned

- Upper back, wrists, hips, winding down and general wellness
- Golf fitness
- A phone as the remote for the TV, family room links and a J Games Library card
