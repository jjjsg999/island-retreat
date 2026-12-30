# A finished figure lying on her front, as a guide for lying down: Nagi

Nagi was made from a figure that the owner supplied on 30 December 2026: one closed surface of 119,000 triangles with two pictures, lying on her front, propped on her elbows, one hand on her cheek, her feet crossed in the air. The original file is not in this repository.

**She was made with Modddif on its free plan, and not from a photograph of a real person (the owner, 30 December 2026). Work made there is shared under a Creative Commons licence: see the credits in the main README. The credit in the app, under Sound, must stay.**

**Nothing of her shape, her clothes, her picture or her position is changed, and nothing may be without the owner's yes.** She keeps every triangle. Three joints and a few shapes were added:

- `head`: the head goes a few degrees each way, and the hand it rests on goes with it. The elbow stays.
- `shin`: both lower legs sway a little, together, since the ankles are crossed.
- breath (the back and the sides of the ribs), blinking, and a mouth that speaks. Her lower lip parts from the teeth exactly where they meet. The teeth are her own and stay where they are. Four shapes: open, wide, round, and shut, which brings the lips together for m, b and p. The chin rests on her hand, so it goes only half of the way.

She does not show the moves that she leads. She talks, and the listener's eyes are closed most of the time.

```
mkdir -p $WORK/lie && cd $WORK/lie     # a.glb, the owner's file, goes here
python -I …/lying/dump.py
python …/lying/make.py                 # add the word pics to paint the pictures again
cp $WORK/emi/out/nagi* …/public/people/ && node …/tools/people/stamp.mjs
WHO=nagi node tests/seated.cjs out.jpg 1280 720 1 0,-.84,2 2 lies,liesShut
node tests/talk.cjs out.jpg nagi 1280 720 1 0,-.7,2 lies 560,360,200,200
```

The outlines of her lips, eyes and hand in `make.py` were measured on this one figure. The tatami, the futon and the quilt under her knees are drawn by `bed()` in `public/js/props.js`.
