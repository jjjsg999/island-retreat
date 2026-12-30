# A finished figure lying on her front, as a guide for lying down: Grace

Grace was made from a figure that the owner supplied on 30 December 2026: one closed surface of 119,000 triangles with two pictures, lying on her front, propped on her elbows, one hand on her cheek, her feet crossed in the air. The original file is not in this repository.

**She was made with Modddif on its free plan, and not from a photograph of a real person (the owner, 30 December 2026). Work made there is shared under a Creative Commons licence: see the credits in the main README. The credit in the app, under Sound, must stay.**

**Nothing of her shape, her clothes, her picture or her position is changed, and nothing may be without the owner's yes.** She keeps every triangle. Three joints and a few shapes were added:

- `head`: the head goes a few degrees each way, and the hand it rests on goes with it. The elbow stays.
- `shin`: both lower legs sway a little, together, since the ankles are crossed.
- breath (the back and the sides of the ribs), blinking, and a mouth that speaks. Her lower lip parts from the teeth exactly where they meet. The teeth are her own and stay where they are. Four shapes: open, wide, round, and shut, which brings the lips together for m, b and p. The chin rests on her hand, so it goes only half of the way.

She was supplied with a wide smile. The owner asked that it is not on her face all the time, and that smile, speech and eyes go together, so `../calm.py` (used by `../alive.py`) adds a face at rest. Two shapes lead there and back: `close` brings her lips together over her own teeth, still smiling, and `calm` lets the corners of the mouth, the cheeks and the lower lids sink. The folds of the smile, which are painted in her picture, are smoothed in a second small picture (`grace-eyes_calm.webp`) that comes in as she rests. Her eyes are drawn as Sayo's are: they turn, and rest on whoever looks at her. With all of it at nothing she is exactly as supplied. The app never uses them in full: lips held closed looked tense, so at rest she has about three quarters of `close` and half of `calm`, which leaves her lips lightly parted (`lying()` in `public/js/figure.js`).

She does not show the moves that she leads. She talks, and the listener's eyes are closed most of the time.

```
mkdir -p $WORK/lie && cd $WORK/lie     # a.glb, the owner's file, goes here
python -I …/lying/dump.py
python …/lying/make.py                 # add the word pics to paint the pictures again
python …/alive.py from to grace        # from: a folder with grace.body and grace-head_color.webp from the step before, to: where the finished ones go
cp to/grace.body to/grace-eyes_* …/public/people/ && node …/tools/people/stamp.mjs
node tests/face.cjs out.jpg grace .82 lies 0,-.84,2,lead '[{"face":{"smile":0}},{"face":{"smile":1.45}}]' 1280x720
WHO=grace node tests/seated.cjs out.jpg 1280 720 1 0,-.84,2 2 lies,liesShut
node tests/talk.cjs out.jpg grace 1280 720 1 0,-.7,2 lies 560,360,200,200
```

The outlines of her lips, eyes and hand in `make.py` were measured on this one figure. The tatami, the futon and the quilt under her knees are drawn by `bed()` in `public/js/props.js`.
