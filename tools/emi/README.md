# Emi: a trainer made from numbers

Hana and Ren are put together from a library of ready-made people. Emi is not: her face, hair, eyes, skin and clothes are written in these files, so any of them can be changed by changing a number. She is an original character, an adult athlete in an anime-influenced style.

Only her starting body comes from elsewhere: the MakeHuman base mesh, its shape sliders and its joint weights, which are in the public domain (CC0). None of the MakeHuman or MPFB program code is used.

## Building her

```
pip install bpy opencv-python-headless numpy scipy        # bpy is only used to work out soft shade
export WORK=/some/folder                                   # the default is work/, which git ignores
git clone --depth=1 https://github.com/makehumancommunity/mpfb2 $WORK/mpfb2
python tools/emi/make.py 1024                              # a quick try, under a minute
node tools/emi/look.cjs out.jpg emi face,q,bust,full 4 600 700
python tools/emi/make.py                                   # full size, about two and a half minutes
cp $WORK/emi/out/emi* public/people/ && node tools/people/stamp.mjs
```

`look.cjs` draws the new build in the inn's light. A view can name a pose and how far the eyes are shut: `bust:turnL`, `eye:stand:1`. `PY` names the Python to use for joining pictures.

## What to change

| To change | File | Look for |
| --- | --- | --- |
| Height, build, shoulders, legs | `who.py` | the sliders |
| Eye shape and size, nose, mouth, jaw, chin | `face.py` | `UP`, `LOW`, `EYE`, `want`, `hgt` |
| Skin, blush, lips, brows, eye colour | `head.py` | `EM`, `iris` |
| Lashes | `lash.py` | |
| Hair colour, fringe, temple locks, ponytail | `hair.py` | `ROOT`, `MID`, `TIP`, `R`, `L_` |
| Clothes: colours, neckline, hem, waist | `outfit.py` | `COL`, `fields` |
| Size of the head, overall height | `make.py` | `HS`, `SC` |

`sculpt.py`, `lib.py`, `rig.py`, `mh.py` and `base.py` are tools the others share. `rig.py` writes the `.body` file, whose form is described in `tools/people/README.md`.

## Rules for her

- No game or film character, and nobody real. If a change makes her look like one, change it back.
- She stays an adult, and her clothes stay ordinary sportswear.
- She speaks with Hana's recordings (`VOICE` in `public/js/sound.js`).

## Checks

The same as for the others: `tests/shapes.cjs`, `tests/strip.cjs` with `emi` as the trainer, and `tests/live.cjs`.
