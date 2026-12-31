# The trainers: made from numbers

Hana, Emi and Ren are built here. Their faces, hair, eyes, skin, muscles and clothes are written in these files, so any of them can be changed by changing a number. All three are original characters and adults. Hana and Ren are drawn close to life, Emi like an animated figure. Hana was rebuilt in December 2026: her build is measured from photographs of a top swimmer, and her face keeps the free body's own nose, lips and eyelids. Emi still has the build that both women had before; she gets Hana's when the owner has approved it.

A fourth trainer, Naomi, was made from a finished figure that the owner supplied: see `guest/README.md`. Her face got its smile, and lips that part, from `alive.py`. Sayo (`seated`, `standing`) and Grace (`lying`, and `sitting` for the sofa) were made in the same way.

Only the starting body comes from elsewhere: the MakeHuman base mesh, its shape sliders and its joint weights, which are in the public domain (CC0). None of the MakeHuman or MPFB program code is used.

## Building one

`who` is `woman` (Hana), `emi` or `man` (Ren).

```
pip install bpy opencv-python-headless numpy scipy        # bpy is only used to work out soft shade
export WORK=/some/folder                                   # the default is work/, which git ignores
git clone --depth=1 https://github.com/makehumancommunity/mpfb2 $WORK/mpfb2
python tools/emi/make.py 1024 man                          # a quick try, under a minute
node tools/emi/look.cjs out.jpg man face,q,bust,full 4 600 700
python tools/emi/make.py 2048 man                          # full size, about a minute and a half. One at a time: each needs about 5 GB of memory
cp $WORK/emi/out/man* public/people/ && node tools/people/stamp.mjs
```

`look.cjs` draws the new build in the inn's light. A view can name a pose and how far the eyes are shut: `bust:turnL`, `eye:stand:1`. `PY` names the Python to use for joining pictures. `BARE=1` before `make.py` leaves the top off, to judge the shape of the back and chest; never copy such a build into the app.

**After a change to the build or the joints**, or to the arm or leg code in `public/js/figure.js`, build once, run `node tools/emi/arms.cjs man`, and build again. It writes down how the app turns the joints when an arm hangs, goes out, goes overhead or reaches forward, and when a leg folds. `make.py` uses that to correct the shoulders and hips in those places, and the app mixes the corrections as the limbs move (`arm` and `leg` in `public/js/body.js`). Without it raised arms leave pits at the shoulder.

## What to change

| To change | File | Look for |
| --- | --- | --- |
| Height, build, shoulders, waist, legs, size of the head | `who.py` | `SWIM` and `HANA`, `FIT` and `WOMAN` for Emi, `REN` for Ren |
| How level Hana's shoulders are | `who.py` | `settle` (turns the collarbones), `yoke` (the line from the neck to the shoulder), `tall` (the head back over the shoulders) |
| Hana's nose, lips, eyes, jaw and smile | `who.py` | the `head`, `eyes`, `nose`, `mouth`, `chin` and `expression` sliders in `SWIM`; `push` in her `face` |
| Collarbones and neck | `muscle.py` | `collar` |
| Muscles | `muscle.py` | the lists `THIGH`, `SHANK`, `UPPER`, `FORE`, and the trunk below them; `muscle` in `who.py` says how strong |
| Eye shape and size, nose, mouth, jaw, chin | `who.py` | `face` |
| Brows, lips, hairline, shaved chin | `who.py` | `look` (Hana and Ren) |
| Skin, blush, eye colour | `head.py` | `EM` and `iris` for Emi, `RN` for Ren, `HL`, `paint_life` and `iris_life` for Hana |
| Lashes | `lash.py`, `lash` in `who.py` | |
| Emi's hair, and both ponytails | `hair.py`, `hairset` in `who.py` | |
| Hana's hair: parting, swept sides, hairline | `hair_life.py`; `HAIR_L` in `head.py` | `PART`, `sweep` |
| Ren's hair | `hair_ren.py` | `tipy`, `part` |
| The training kit | `sport.py` | `COL`, `fields`, `waist`, `cuff`; the colour of the tights is `leg` in `who.py` |
| Shoes | `shoe.py` | `outline`, `make`, `paint` |

`sculpt.py`, `lib.py`, `rig.py`, `mh.py` and `base.py` are tools the others share. `rig.py` writes the `.body` file, whose form is described in `tools/people/README.md`.

## The kit

One design for everybody: a close, supportive top (cropped for the women, full length and tucked in for Ren), high opaque tights of the same length, white crew socks and plain white training shoes. No brand, no logo. The cloth is opaque: only large shapes show through it, as they would.

## Skin that lets light in

`soft=1` in `who.py` (Hana only, so far) marks the file, and `public/js/body.js` then lights the skin more softly: light goes a little way round the body, and the edge of a shadow is warm. The red channel of the two roughness pictures says where there is skin.

## Rules

- No game or film character, and nobody real. Photographs of athletes were used only to learn about proportions and the cut of sports clothes, never for a face. If a change makes a trainer look like a real person or a known character, change it back.
- They stay adults, and their clothes stay ordinary sportswear.
- Emi speaks with Hana's recordings (`VOICE` in `public/js/sound.js`).

## Checks

`tests/shapes.cjs`, `tests/strip.cjs` with each trainer, and `tests/live.cjs`.
