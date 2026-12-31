# Grace sitting up, for the sofa on the first page

Grace was supplied lying on her front (`../lying/README.md`), as one closed surface. She cannot be sat up, so this folder makes a second figure, `grace-sit`. Her lying figure stays exactly as it is.

- **Her head is her own.** `turned.py` takes it from the finished lying figure, with all that her face can do: blink, speak, rest and smile. It turns the head to look straight ahead, takes away the hand that she rested on, and fills that part of her jaw, her neck and the loose strand from the other side of her own face, in a mirror. The pictures of her head and her eyes are the ones of the lying figure, so nothing is loaded twice.
- **Her body is new**, in her own measures: `body.py`, from the public domain MakeHuman body. `join.py` puts the head on it, with a neck that goes over from one colour to the other.
- **Her clothes are made again** from how they look on her: the camisole, the shorts with the gathered waist and two small bows, and the thin chain with a pearl (`clothes.py`, painted by `cloth.py`). `LEG` says how far down the legs of the shorts reach. They reach a little further than on the lying figure, because cloth looks shorter on a lap that one sees from the front. They lie close to the thigh, or one looks into them.
- `make.py` puts it all together, with the corrections of shoulders and hips that `../arms.cjs` works out.

**Nothing of her shape, her clothes, her face or her place on the sofa changes without the owner's yes.** Like the lying figure, she was made from work done with Modddif on its free plan: the credit in the app, under Sound, must stay.

```
export WORK=/some/folder PY=python      # PY: a Python with bpy, xatlas, numpy, scipy and OpenCV
sh tools/emi/sitting/all.sh             # about six minutes, into $WORK/emi/out
cp $WORK/emi/out/grace-sit.body $WORK/emi/out/grace-sit-body_*.webp $WORK/emi/out/grace-sit-cloth_*.webp public/people/
node tools/people/stamp.mjs
node tests/hands.cjs                    # her hand must still lie on her leg. FIT=1 works out new numbers
```

How she sits, and where her hands are, is in `public/js/lounge.js`.
