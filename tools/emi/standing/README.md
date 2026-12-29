# Sayo on her feet

The owner asked on 29 December 2026 for two figures of Sayo: the seated one stays as it is, and a standing one wears **the same shirt with plain shorts under it, in the colour of the shirt. The shirt must not be longer than it is.** What is written about the supplied figure and its licence in `../seated/README.md` holds here too.

What is hers: head, hair, collar, sleeves and shirt down to the waist, point for point the same as the seated figure, with the same pictures. What is ours:

- **The rest of the shirt.** Sitting, it lay crumpled in her lap. `length.py` measures it along the cloth, all the way round, and `drape.py` lets a shirt of that length hang over the hips. Only its crooked edge is evened out: from the waist line to the edge it is 23.3 cm on average, and 23.6 cm on the seated figure. In front it ends about where the legs begin, so about 6 cm of the shorts can be seen below it, and behind 1 to 2 cm. Its colours, its front edge and its buttons are taken from her own cloth.
- **The shorts**: plain, opaque and a little loose, ending 4 to 5 cm below the crotch, with one line of stitches. They cover her in every move, also when an arm or a knee goes up.
- **Legs and feet**: our own body, with the lengths of her seated figure and the girth of her thighs and calves, in the colour of her skin.

Do not change her shape or her clothes without the owner's yes. She stands. She does not lie down, kneel or go on all fours: the shirt has not been worked out for that.

## The steps

```
cd $WORK/sayo && mkdir -p st        # after every step of ../seated, which leaves its files here (h1.npz comes from its make.py)
python …/standing/length.py         # the length of the shirt
python …/standing/parts.py          # her upper body, the legs, the shorts
python …/standing/drape.py          # the shirt hangs
python …/standing/make.py           # the figure, still without shapes for moving legs
node ../arms.cjs sayo-stand         # how the app turns her legs a little forward, far forward, and apart
python …/standing/drape.py legs     # the shirt over the legs in these three places
python …/standing/make.py           # the figure
cp $WORK/emi/out/sayo-stand* …/public/people/ && node …/tools/people/stamp.mjs
STAND=1 node tests/seated.cjs out.jpg 960 540 1 0,0,1.45 3 rise,sitDown,stepL,openUp
```

`tail.py` holds small tools, and `cloth.py` paints the shirt and the shorts. Her head needs no pictures of its own: `body.js` takes those of `sayo`.
