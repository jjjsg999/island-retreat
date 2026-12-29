# Trainers: how they are made, and how to change one

The trainers in the app today (Hana, Emi and Ren) are made in another way, described in `tools/emi/README.md`. This page is how the first Hana and Ren were put together, from people in the Microsoft Rocketbox library (MIT, see `LICENSE.txt` beside this file). They are still on the branch `yoga`. The page also describes the `.body` file, which every trainer uses. A trainer is one `.body` file and seven pictures in `public/people`. Poses, courses, voices and the room know nothing about who the trainer is, so a trainer can be swapped without touching them.

## Setting up

```
pip install bpy opencv-python-headless numpy scipy        # bpy is Blender as a Python module; 5.3 was used
export WORK=/some/folder                                   # downloads and drafts go here; the default is work/, which git ignores
git clone --depth=1 --filter=blob:none --no-checkout https://github.com/microsoft/Microsoft-Rocketbox $WORK/rocketbox
cd $WORK/rocketbox && printf '%s\n' '/Assets/Avatars/Adults/Female_Adult_11/' '/LICENSE.md' | git sparse-checkout set --no-cone --stdin && git checkout
```

Add one line for each person wanted: about 80 MB each. The present pair needs `Professions/Sports_Female_01`, `Professions/Sports_Female_02`, `Professions/Sports_Male_01`, `Adults/Male_Adult_09` and `Adults/Male_Adult_10`. Never run `git ls-tree -l` in that clone, because it downloads the whole library to learn the sizes.

`library-women.jpg` and `library-men.jpg` show the faces to choose from.

## Building one

1. `python tools/people/tex.py` unpacks the pictures into `$WORK/tex`.
2. `python tools/people/isl.py Adults/Female_Adult_11` lists a person's pieces: where each lies in the picture (`uv`), where on the body (`xyz`, metres), and which joints move it.
3. Change `CAST` in `cast.py`: whose head, top, legs and feet, the height, the smile, the skin tone. The four women and three men tried so far share one skeleton each, to the millimetre, and one picture layout, so pieces from different people fit together. Do not mix a woman's and a man's pieces.
   - Parts of `cast.py` belong to the present picks: the ponytail (`tail`), the shirt colours, the leggings, and the shirt print, trouser stripe and forearm drawing it paints out. A new pick needs its own version of these.
   - The person who gives the head must have an `_opacity` material. A few, such as the swimmers, have none.
4. `python tools/people/cast.py woman` writes `$WORK/out/woman*`, and `$WORK/woman-tex.jpg` to look at the pictures.
5. `python tools/people/fit.py $WORK/out/woman.body woman` prints the `FIT` numbers for the new head. Put them into `cast.py` and build again. Without this, hands float above the head or sink into it.
6. Copy the files to `public/people`, then run `node tools/people/stamp.mjs`. Without the stamp, browsers mix old files with new ones and the page can fail to load.

Built from these sources, the output matches `public/people` on the branch `yoga` byte for byte.

## What the app expects

`name.body`: the letters `BODY`, the length of the heading (uint32), a JSON heading padded with spaces to a multiple of 4, then the numbers.

- `bones`: `[name, parent, [x, y, z]]` in metres. The trainer stands upright, faces +z, own left is +x, soles at y = 0. No joint has a turn of its own at rest: only its place matters. The solver in `public/js/figure.js` works out the rest pose, so arms may rest at any angle, palms facing down or in.
- Joints: `pelvis`, `spine05` to `spine01`, `neck01` to `neck03`, `head`, and for `.L` and `.R`: `clavicle`, `shoulder01`, `upperarm01`, `upperarm02`, `lowerarm01`, `lowerarm02`, `wrist`, `finger1-1` to `finger5-3` (1 is the thumb), `upperleg01`, `upperleg02`, `lowerleg01`, `lowerleg02`, `foot`, `toes`, `eye`. `tail` is optional: a ponytail that swings.
- `parts`: `body` (skin and clothes), `head`, `opacity` (hair strands and lashes). Each list is `[byte offset, count, type]`: `pos` int16 x4 (metres = value / 25000, y + 1), `nor` int8 x4, `uv` float32 x2, `bi` and `bw` uint8 x4 (joints and weights), `ix` uint16 (so at most 65,535 points a part), `blink` and `breath` int16 x4 (value / 32767 x 0.04 m).
- Optional, in `body`: `arms` and `legs`, corrections of the shape for places of the arm or the leg. `armsIx` (uint16) says which points move, `arms` (int16, value / 32767 x 0.08 m) how far, x y z for each place in turn. `armsAt` and `legsAt` in the heading give the direction of the limb for each place, the resting one first. `tools/emi/arms.cjs` and `make.py` make them.
- `skull` and `tilt`: the hand fit. See step 5. `high`: 1 for a ponytail tied high on the head, which then never passes through the head or neck.

Pictures: `name-body_color`, `name-head_color` (2048), `name-body_normal`, `name-head_normal` (1024), `name-body_rough`, `name-head_rough` (512), `name-opacity_color` (1024, with alpha), all `.webp`.

## A .blend or .fbx from somewhere else

No converter exists yet. The shortest way is to bring the new model to the form that `piece()` in `cast.py` reads, and to keep the rest:

- Rename its joints to the Rocketbox names (`Pelvis`, `Spine`, `Spine1`, `Spine2`, `Neck`, `Head`, `LEye`, `REye`, and for `L ` and `R `: `Clavicle`, `UpperArm`, `Forearm`, `Hand`, `Finger0` to `Finger42`, `Thigh`, `Calf`, `Foot`, `Toe0`). Twist joints: add their weights to the joint they belong to.
- Three materials whose names end in `_body`, `_head` and `_opacity`. Bake procedural materials to pictures first. Turn particle hair into strips.
- Face shapes named `AK_09_EyeBlinkLeft`, `AK_10_EyeBlinkRight`, `AK_44_MouthSmileLeft` and `AK_45_MouthSmileRight`, if the model has any.
- Each face is split into four once while building, to round the outline. Above about 15,000 faces, leave that step out.
- Open files from others with scripts switched off, and check the licence first.

## Looking at the result

- `node tests/shapes.cjs out.jpg woman near 4 stand,sideL,holdBack,palms` draws named shapes in the real room, at `near`, `far` or `mat` view.
- `node tests/strip.cjs out.jpg back woman 22 480 270` plays a whole course, saves pictures and reports jumps. The list at the end must be empty.
- `node tests/live.cjs` plays through the app. It also checks the stamp. `node tests/entry.cjs` checks the title page and slow or lost connections.
- `PY` names the Python to use for joining pictures, if `python3` has no OpenCV.

Shapes that find faults fastest: `stand`, `turnL`, `sideL`, `napeL`, `holdFront`, `holdBack`, `holdSide`, `palms`, `overhead`, `warriorL`, `treePalms`, `crossL`, `rowHigh`, `four`, `cat`, `cow`, `bird`, `back`, `knees`, `bridge`, `child`, `sideUp`.

## More than two trainers

`TRAINERS` in `public/js/app.js` lists them. The id (`woman`, `man`) names both the body files and the voice folder in `public/sound`, so a trainer without recordings of their own borrows a voice: `VOICE` in `public/js/sound.js`.
