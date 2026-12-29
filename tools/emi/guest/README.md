# A finished figure as a trainer: Naomi

Naomi was made from a figure that the owner supplied on 29 December 2026: one closed surface of 153,000 points with three pictures, standing with her arms out, without a skeleton. The original file is not in this repository.

**The owner said on 30 December 2026 that she was made on the free plan of Modddif. Work made there is shared under a Creative Commons licence: see the credits in the main README. The credit in the app, under Sound, must stay.**

**Her shape is the owner's choice. Do not change it without asking.** What is hers: face, hair, neck, shoulders, arms, trunk and her top. What is ours, laid over her own legs: the tights, socks and shoes of the shared kit. Our hands are used too, because her own fingers are grown together. The strap behind her neck was not joined to the band of the top, so a panel was drawn between them.

## The steps

```
export WORK=/some/folder        # with mpfb2 in it, see ../README.md
python -I dump.py figure.blend  # shape and pictures. The file's own scripts stay off
python fit.py                   # our joints inside her
python wrap.py                  # our body close round hers
python repose.py                # her arms rest 20 degrees further out, so that the shoulder has less far to turn. Only the pose changes
python prep.py 2048             # her upper body with fewer points, laid flat again, with her pictures drawn on it
python make.py 2048             # the trainer. Then: node ../arms.cjs naomi, and make.py once more
cp $WORK/emi/out/naomi* ../../../public/people/ && node ../../people/stamp.mjs
```

Another figure needs its own numbers: the first guess of the joints in `fit.py`, the wrist (`WR`, `HD`), and in `make.py` the openings of the eyes (`EYE`), the armpit and the panel.

Blinking slides the skin above the eye down over the painted eye. The eyes do not turn by themselves.
