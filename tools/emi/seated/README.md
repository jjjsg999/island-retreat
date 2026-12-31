# A finished, seated figure as a mentor: Sayo

Sayo was made from a figure that the owner supplied on 29 December 2026: one closed surface of 100,000 triangles with two pictures, sitting on her heels, without a skeleton. The original file is not in this repository.

**The file carries the name of the tool Modddif. The owner has said that she was not made from a photograph of a real person. She was made on the free plan (the owner, 30 December 2026). Work made there is shared under a Creative Commons licence: see the credits in the main README. The credit in the app, under Sound, must stay.**

**Her shape and her clothes are the owner's choice. Do not change either without asking.** What is hers: everything that can be seen, except the forearms and hands. What is ours: the joints, and the forearms and hands in her sleeves, in the colour of her own skin. Nothing is under her shirt, and her legs do not move: this figure only does what can be done sitting. For moves on her feet there is a second figure, in shorts: see `../standing`. Lying down or going on all fours would need more, and that is for the owner to decide first.

## The steps

```
export WORK=/some/folder            # with mpfb2 in it, see ../README.md
mkdir -p $WORK/sayo && cd $WORK/sayo # the steps leave their files here
python -I …/seated/dump.py figure.glb
python …/seated/split.py            # the sleeves had grown together with the shirt: they are cut free, and the holes are closed
python …/seated/body.py             # our own body with its joints where hers are
python …/seated/prep.py             # fewer points, and which joint moves which point
python …/seated/bake.py 3072        # a new flat layout, with her own colours and fine relief
python …/seated/make.py             # the mentor. Then: node ../arms.cjs sayo, and make.py once more
cp $WORK/emi/out/sayo* …/public/people/ && node …/tools/people/stamp.mjs
node tests/seated.cjs out.jpg 960 540 1 0,-.92,1.86 3 sit,sitTiltL,sitSideL
```

`cuff.py` holds the middle of her arms at some heights, for `split.py`. The numbers in `body.py` (`HER`) and the outlines of the eyes in `make.py` (`EY`) were measured on this one figure. Her head was tilted by 16.5 degrees in the file. The app holds it upright (`roll`), and `own` in a shape says how much of that tilt she keeps.

`../alive.py` comes last, for both figures (after `../standing/make.py` too): `python …/alive.py folder …/public/people`, with the finished `sayo.body`, `sayo-stand.body` and `sayo-head_color.webp` in the folder. It moves none of her points. It mends fine gaps round her eyes, gives her eyelids that close along the true edges of her eyes, adds the shapes smile, cheek, browL, browR and tender, and takes her own eyes apart into three small pictures (the lids with their shade and shine, the white, the iris), so that `body.js` can turn them. At rest she looks as she was supplied. `node tests/face.cjs` shows any expression close up.

`sleeves.py` comes at the very end, for both figures: `python …/seated/sleeves.py from to`, with `sayo.body`, `sayo-stand.body`, `sayo-head_color.webp` and `sayo-head_normal.webp` from the steps before in `from`. In the figure as supplied, sleeve and shirt are one surface from the elbow up to the shoulder, so an arm that went out pulled the side of the shirt along like a wing. The surface is cut along the deep crease between the two, up to the armpit, and closed again under the arm, each side for itself. After that:

- the sleeve goes with the arm and the shirt with the body, and the top of the shoulder rises evenly from the collar outwards when she shrugs;
- the crease lies smooth when an arm goes away from the body, as cloth does;
- the shade that was painted into the crease is gone from her picture. The new sheets under the arms take their colour from the cloth round them (`col`).

At rest she looks as she was supplied: the new sheets are hidden between arm and body. `node tools/emi/look.cjs out.jpg sayo c0:shrug,w0:sitWide,wb:sitWide,u0:sitReach 2 900 760` shows the shoulders and the sleeves from all sides.

`speak.py` gives both of her figures a mouth that can speak (`../mouth.py`): the lips are parted exactly along the line where they meet, so her face at rest is the same as before. Behind them are the inside of the lips, teeth and a tongue. `node tests/talk.cjs` shows the shapes close up.
