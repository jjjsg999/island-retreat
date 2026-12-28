// courses.js: the desk courses, exercise by exercise. Each exercise names where it comes from, and the app shows that before the course starts.
// Steps are as in sessions.js, with a few more: rep = [this one, how many], hold = seconds to count down, close = the camera comes nearer, f = a movement that goes round without stopping.
// The same sources, with amounts and notes, are in the owner's sheet "Island Retreat exercise sources". Change both together.
import { P, mirror, roll, circle } from './poses.js';
const M = n => mirror(P[n]), IN = 4.2, OUT = 5.4;
const inn = (say, x = {}) => ({ b: 'in', t: IN, d: IN, say, ...x }), out = (say, x = {}) => ({ b: 'out', t: OUT, d: OUT, say, ...x }), say = (text, p, x = {}) => ({ p, t: 1.6, say: text, pause: .5, ...x });
const breathe = list => list.flatMap(([a, b]) => [inn(a, { p: P.breatheIn }), out(b, { p: P.breatheOut })]);
// A held shape: go there, count the seconds down, and come back.
const hold = (p, s, text, back, x = {}) => { const t = p.Lto || p.Rto ? 2.6 : 1.7; return [{ p, t, d: s + t, hold: s, say: text, ...x }, { p: back, t: t + .1, d: t + .3, say: '', ...x, rep: undefined }]; };
// A set of repeats: from a to b and back again. cues: { which one: [words on the way there, words on the way back] }
const set = (n, a, b, cues = {}, x = {}) => Array.from({ length: n }, (_, i) => i + 1).flatMap(i => [{ p: b, t: 1.6, d: 2, say: cues[i]?.[0] || '', rep: [i, n], ...x }, { p: a, t: 2.1, d: 2.5, say: cues[i]?.[1] || '', rep: [i, n], ...x }]);
const rest = (text, p, s = 13) => ({ p, t: 2, d: s, hold: s, quiet: true, say: text });
export const SRC = {
  breath: ['NHS', 'Breathing exercises for stress', 'https://nhs.uk/mental-health/self-help/guides-tools-and-activities/breathing-exercises-for-stress'],
  warm: ['NHS', 'How to warm up', 'https://www.nhs.uk/Livewell/fitness/Pages/how-to-warm-up.aspx'],
  kings: ["King's College Hospital NHS", 'Neck pain', 'https://www.kch.nhs.uk/wp-content/uploads/2023/01/pl-951.1-neck-pain.pdf'],
  essex: ['Essex Partnership NHS', 'Neck pain', 'https://eput.nhs.uk/wp-content/uploads/2025/03/neck-pain.pdf'],
  leeds: ['Leeds Community Healthcare NHS', 'Neck exercises', 'https://leedscommunityhealthcare.nhs.uk/?p=17469'],
  wigan: ['Wrightington, Wigan and Leigh NHS', 'Mechanical neck pain', 'https://www.wwl.nhs.uk/pdfreader/accessiblePDF/cnv-wwl-68c110af53c122.32325944'],
  berks: ['Berkshire Healthcare NHS', 'Neck pain', 'https://www.berkshirehealthcare.nhs.uk/media/lobiivr4/bh1165o-neck-pain-v1-feb-2026.pdf'],
  aaos: ['American Academy of Orthopaedic Surgeons', 'Shoulder programme', 'https://www.orthoinfo.org/recovery/rotator-cuff-and-shoulder-conditioning-program'],
  tubes: ['Elastic tube study, 2020', 'Office workers with neck and shoulder pain', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC7110779'],
  hse: ['Irish health service', 'Sitting exercises', 'https://www.hse.ie/living-well/exercise/exercise-at-home/sitting-exercises/'],
  elht: ['East Lancashire Hospitals NHS', 'Shoulder pain', 'https://elht.nhs.uk/application/files/1917/3763/8686/RCRP_PDF.pdf'],
  north: ['Northern Health and Social Care Trust', 'Shoulder booklet', 'https://www.northerntrust.hscni.net/wp-content/uploads/2023/05/Shoulder-advice-and-exercise-booklet-NHSCT.pdf']
};
const near = { close: 1 }, side = { face: 64 }, sideTuck = { ...P.tuck, face: 64 }, quarter = { face: 38 }, ready = { ...P.rowLow, pp: 0, pz: 0, py: 0, cp: 0, hp: 0, Lup: 10, Rup: 10 };
/* ---- exercises that more than one course uses ---- */
const turns = first => ({ name: 'Neck turns', how: '3 each side, 5 seconds', src: ['kings'], steps: [
  say(first, P.stand, near),
  ...hold(P.turnL, 5, 'Turn your head to your right, as if to look over your shoulder.', P.stand, { ...near, rep: [1, 3] }), ...hold(M('turnL'), 5, 'And to your left.', P.stand, { ...near, rep: [1, 3] }),
  ...hold(P.turnL, 5, 'To your right. Keep your chin level.', P.stand, { ...near, rep: [2, 3] }), ...hold(M('turnL'), 5, 'And to your left.', P.stand, { ...near, rep: [2, 3] }),
  ...hold(P.turnL, 5, 'To your right, once more.', P.stand, { ...near, rep: [3, 3] }), ...hold(M('turnL'), 5, 'And to your left.', P.stand, { ...near, rep: [3, 3] })] });
const nape = { name: 'Back-of-neck stretch', how: '20 seconds', src: ['wigan'], steps: [
  say('Let your chin sink towards your chest.', { hp: 26, cp: 2 }, { ...near, t: 2.4 }), ...hold(P.napeL, 20, 'Rest one hand on the back of your head. Just the weight of your hand. Do not pull.', { hp: 20 }, near), say('Lower your hand, and slowly lift your head.', P.stand, near)] };
const row = (n, link) => ({ name: 'Row', how: `2 sets of ${n}`, src: ['aaos', 'tubes'], needs: 1, steps: [
  ...link, say('Stand on the middle of your band, and hold one end in each hand. Or hold a bottle in each hand.', { ...P.raiseLow }, { t: 2.4, pause: 2.5 }),
  say("I'll turn a little, so that you can see.", { ...ready }, { t: 2.2 }), say('Bend your knees softly, and lean forward from your hips, with a long, flat back.', P.rowLow, { t: 2.6 }),
  ...set(n, P.rowLow, P.rowHigh, { 1: ['Draw your elbows back.', 'And slowly lower.'], 2: ['Squeeze your shoulder blades together.', ''], 4: ['Keep your neck long.', ''], [n - 3]: ['Breathe out as you pull.', ''], [n - 1]: ['Two more.', ''], [n]: ['Last one.', 'And lower.'] }),
  rest('Stand up, and rest for a moment.', ready), say('Second set. Lean forward again.', P.rowLow, { t: 2.4 }),
  ...set(n, P.rowLow, P.rowHigh, { 1: ['Elbows back.', 'And lower.'], 3: ['Keep your shoulders away from your ears.', ''], 6: ['Slow and smooth.', ''], [n - 1]: ['Two more.', ''], [n]: ['Last one.', 'And lower.'] }),
  say('Stand up tall. Good work.', ready, { t: 2.4 })] });
const raise = n => ({ name: 'Arm raises', how: `2 sets of ${n}`, src: ['tubes'], needs: 1, steps: [
  say('Now face the front. Same band, or the same bottles.', P.raiseLow, { t: 2.2 }), say('Lift your arms out to the sides, a little in front of you, no higher than your shoulders.', P.raiseLow),
  ...set(n, P.raiseLow, P.raiseHigh, { 1: ['And lift.', 'Slowly lower.'], 2: ['Lift.', ''], 4: ['Keep your shoulders low.', ''], 6: ['Elbows soft.', ''], [n - 1]: ['Two more.', ''], [n]: ['Last one.', 'And lower.'] }),
  rest('Rest your arms. If it feels heavy, stand on less of the band, or put the bottles down.', P.raiseLow, 14), say('Second set.', P.raiseLow),
  ...set(n, P.raiseLow, P.raiseHigh, { 1: ['And lift.', 'Slowly lower.'], 3: ['Breathe out as you lift.', ''], 6: ['You are doing well.', ''], [n - 1]: ['Two more.', ''], [n]: ['Last one.', 'And lower.'] }),
  say('Put your band or bottles down.', P.stand, { t: 2.4, pause: 2 })] });
const rolls = (first, x = {}) => ({ name: 'Shoulder rolls', how: '5 back, 5 forwards', src: ['warm'], steps: [
  say(first, P.stand), { p: P.stand, t: .5, d: 20, f: roll(1), count: [5, 4], say: 'Roll your shoulders back, in big, slow circles.', ...x }, { p: P.stand, t: .5, d: 20, f: roll(-1), count: [5, 4], say: 'And now forwards.', ...x }] });
const thanks = text => ({ p: P.palms, t: 3, say: text, pause: .3 }), bow = [{ p: P.bow, t: 2.2, d: 3 }, { p: P.palms, t: 2.2 }, { p: P.stand, t: 2.6, d: 3 }];
/* ---- the courses ---- */
export const COURSES = {
  neck: {
    name: 'Neck pain and stiffness', short: 'My neck', good: 'Easy stretches, then light strength.', needs: 'One light resistance band, or two small bottles of water.',
    blocks: [
      { name: 'Slow breathing', how: '4 breaths', src: ['breath'], steps: [
        say('Welcome. This course is for a stiff, sore neck.', P.stand, { pause: .8 }), say('Move slowly, and only as far as feels comfortable. Stop if you feel dizzy, or if pain runs down your arm.', P.stand, { pause: .8 }),
        say('Stand or sit, whichever you like. Let your shoulders drop, and follow the circle.', P.stand, { pause: .6 }), ...breathe([['Breathe in.', 'And breathe out.'], ['', 'Let your jaw soften.'], ['', 'Let your shoulders get heavy.'], ['', '']])] },
      turns('Now some easy neck turns.'),
      { name: 'Side tilts', how: '3 each side, 5 seconds', src: ['kings'], steps: [
        say('Next, side to side.', P.stand, near), ...hold(P.tiltL, 5, 'Let your right ear sink towards your right shoulder.', P.stand, { ...near, rep: [1, 3] }), ...hold(M('tiltL'), 5, 'And your left ear, to the left.', P.stand, { ...near, rep: [1, 3] }),
        ...hold(P.tiltL, 5, 'To your right. Keep your shoulders low.', P.stand, { ...near, rep: [2, 3] }), ...hold(M('tiltL'), 5, 'And to your left.', P.stand, { ...near, rep: [2, 3] }), ...hold(P.tiltL, 5, 'Last time, to your right.', P.stand, { ...near, rep: [3, 3] }), ...hold(M('tiltL'), 5, 'And to your left.', P.stand, { ...near, rep: [3, 3] })] },
      { name: 'Chin tucks', how: '8 holds of 5 seconds', src: ['essex', 'leeds'], steps: [
        say('Now chin tucks, for the small muscles deep in your neck.', side, { ...near, t: 2.2 }), say('Glide your whole head straight back, as if to make a double chin. Keep your eyes level.', side, near),
        ...hold(sideTuck, 5, 'Glide back, and hold.', side, { ...near, rep: [1, 8] }), ...hold(sideTuck, 5, 'Back again. It is a small movement.', side, { ...near, rep: [2, 8] }), ...hold(sideTuck, 5, 'And back.', side, { ...near, rep: [3, 8] }), ...hold(sideTuck, 5, 'Feel the back of your neck grow long.', side, { ...near, rep: [4, 8] }),
        ...hold(sideTuck, 5, 'And back.', side, { ...near, rep: [5, 8] }), ...hold(sideTuck, 5, 'Keep breathing.', side, { ...near, rep: [6, 8] }), ...hold(sideTuck, 5, 'Two more.', side, { ...near, rep: [7, 8] }), ...hold(sideTuck, 5, 'Last one.', side, { ...near, rep: [8, 8] }), say('Good. Turn back to the front.', P.stand, { ...near, t: 2.2 })] },
      { name: 'Side neck stretch', how: '2 of 20 seconds each side', src: ['leeds'], steps: [
        say('Now a longer stretch for the side of your neck.', P.stand, near), ...hold(P.sideL, 20, 'Tilt to your right, and rest your right hand on your head. Let it be heavy, and do not pull.', P.stand, { ...near, rep: [1, 2] }), ...hold(M('sideL'), 20, 'Other side. Tilt to your left, with your left hand on your head.', P.stand, { ...near, rep: [1, 2] }),
        ...hold(P.sideL, 20, 'And again, to your right. Breathe into the stretch.', P.stand, { ...near, rep: [2, 2] }), ...hold(M('sideL'), 20, 'Last one, to your left.', P.stand, { ...near, rep: [2, 2] })] },
      nape, row(12, [say('Now some light strength work. In studies of office workers, it eased neck pain.', P.stand), say('Pick up your band, or your two bottles. Take your time.', P.stand, { pause: 6 })]), raise(12),
      { name: 'Chest opener', how: '3 of 8 seconds', src: ['hse'], steps: [
        say('One last stretch, for the front of your chest.', P.stand), ...hold(P.chest, 8, 'Open your arms, turn your palms forward, and lift your chest.', P.stand, { rep: [1, 3] }), ...hold(P.chest, 8, 'And open again.', P.stand, { rep: [2, 3] }), ...hold(P.chest, 8, 'Last one. Smile, if you like.', P.stand, { rep: [3, 3] })] },
      { name: 'Slow breathing', how: '2 breaths', src: ['breath'], steps: [...breathe([['Breathe in.', 'And breathe out.'], ['One last breath in.', 'And let it all go.']]), thanks('Well done. Three times a week is a good rhythm. Thank you for practising with me.'), ...bow] }]
  },
  headache: {
    name: 'Tension headache', short: 'Tension headaches', good: 'For the days between them. Calms and strengthens.', needs: 'One light resistance band, or two small bottles of water.',
    blocks: [
      { name: 'Slow breathing', how: '5 breaths', src: ['breath'], steps: [
        say('Welcome. This course is for the days between headaches.', P.stand, { pause: .8 }), say('If your head hurts badly now, rest, and come back another day. Stop if you feel dizzy or unwell.', P.stand, { pause: .8 }),
        say('Stand or sit, whichever you like. Rest your eyes on the garden, and follow the circle.', P.stand, { pause: .6 }), ...breathe([['Breathe in.', 'And breathe out.'], ['', 'Let your teeth come apart.'], ['', 'Smooth your forehead.'], ['', 'Let your shoulders get heavy.'], ['', '']])] },
      rolls('Now loosen your shoulders.'), turns('Next, some easy neck turns.'),
      { name: 'Gentle chin nods', how: '10 holds of 5 seconds', src: ['essex', 'leeds'], steps: [
        say('Now gentle chin nods. They train the small muscles deep in your neck.', side, { ...near, t: 2.2 }), say('Glide your head back a little, as if to make a double chin. Use hardly any effort.', side, near),
        ...hold(sideTuck, 5, 'Glide back, and hold.', side, { ...near, rep: [1, 10] }), ...hold(sideTuck, 5, 'Back again. It is a small movement.', side, { ...near, rep: [2, 10] }), ...hold(sideTuck, 5, 'And back.', side, { ...near, rep: [3, 10] }), ...hold(sideTuck, 5, 'Feel the back of your neck grow long.', side, { ...near, rep: [4, 10] }), ...hold(sideTuck, 5, 'And back.', side, { ...near, rep: [5, 10] }),
        ...hold(sideTuck, 5, 'Halfway there.', side, { ...near, rep: [6, 10] }), ...hold(sideTuck, 5, 'And back.', side, { ...near, rep: [7, 10] }), ...hold(sideTuck, 5, 'Keep breathing.', side, { ...near, rep: [8, 10] }), ...hold(sideTuck, 5, 'Two more.', side, { ...near, rep: [9, 10] }), ...hold(sideTuck, 5, 'Last one.', side, { ...near, rep: [10, 10] }), say('Good. Turn back to the front.', P.stand, { ...near, t: 2.2 })] },
      { name: 'Neck holds', how: '2 of 6 seconds, 4 ways', src: ['essex'], steps: [
        say('Now press your head into your hand, without letting it move. Press lightly, about a third of your strength.', P.stand, near),
        ...hold(P.holdFront, 6, 'Hand on your forehead. Press forward, and hold.', P.stand, { ...near, rep: [1, 2] }), ...hold(P.holdFront, 6, 'And again. Keep breathing.', P.stand, { ...near, rep: [2, 2] }),
        ...hold(P.holdBack, 6, 'Hand on the back of your head. Press back, and hold.', P.stand, { ...near, rep: [1, 2] }), ...hold(P.holdBack, 6, 'And again.', P.stand, { ...near, rep: [2, 2] }),
        ...hold(P.holdSide, 6, 'Right hand on the side of your head. Press to your right.', P.stand, { ...near, rep: [1, 2] }), ...hold(P.holdSide, 6, 'And again.', P.stand, { ...near, rep: [2, 2] }),
        ...hold(M('holdSide'), 6, 'Left hand. Press to your left.', P.stand, { ...near, rep: [1, 2] }), ...hold(M('holdSide'), 6, 'Last one.', P.stand, { ...near, rep: [2, 2] })] },
      row(10, [say('Now some light strength work for your shoulders.', P.stand), say('Pick up your band, or your two bottles. Take your time.', P.stand, { pause: 6 })]), raise(10), nape,
      { name: 'Slow breathing', how: '2 breaths', src: ['breath'], steps: [...breathe([['Breathe in.', 'And breathe out.'], ['One last breath in.', 'And let it all go.']]), thanks('Well done. Two or three times a week is plenty. Thank you for practising with me.'), ...bow] }]
  },
  shoulder: {
    name: 'Shoulder pain', short: 'My shoulders', good: 'Looser first, then stronger.', needs: 'A clear piece of wall, and one light resistance band or two small bottles of water.',
    blocks: [
      rolls('Welcome. This course is for sore, stiff shoulders. A little discomfort is fine. Stop if you feel sharp pain.'),
      { name: 'Arm circles', how: '5 each way', src: ['berks'], steps: [say('Lift your arms out to the sides.', { Lup: 90, Rup: 90, Lfwd: 4, Rfwd: 4, Lbend: 5, Rbend: 5, curl: 6 }, { t: 2.2 }), { p: { Lup: 90, Rup: 90, Lfwd: 4, Rfwd: 4, Lbend: 5, Rbend: 5, curl: 6 }, t: .5, d: 17, f: circle(1), count: [5, 3.4], say: 'Draw circles with your hands.' }, { p: { Lup: 90, Rup: 90, Lfwd: 4, Rfwd: 4, Lbend: 5, Rbend: 5, curl: 6 }, t: .5, d: 17, f: circle(-1), count: [5, 3.4], say: 'And the other way.' }, say('Lower your arms.', P.stand, { t: 2 })] },
      { name: 'Wall slides', how: '2 sets of 10', src: ['elht'], needs: 2, steps: [
        say('Now find your wall, and stand facing it, about a forearm away.', P.half, { t: 2.2 }), { p: P.faceWall, t: 2.2, d: 5, say: '' }, say('Rest the edges of your hands on the wall at shoulder height, with your thumbs towards you.', P.slideLow, { t: 2.2 }),
        ...set(10, P.slideLow, P.slideHigh, { 1: ['Press gently, and slide your hands up.', 'And back down.'], 2: ['Slide up.', ''], 4: ['Only as high as feels good.', ''], 7: ['Keep a light pressure on the wall.', ''], 9: ['Two more.', ''], 10: ['Last one.', 'And down.'] }),
        rest('Rest your arms for a moment.', P.faceWall), say('Second set. Hands on the wall.', P.slideLow, { t: 2 }), ...set(10, P.slideLow, P.slideHigh, { 1: ['Slide up.', 'And down.'], 4: ['Let your body follow your hands.', ''], 7: ['Slow and smooth.', ''], 9: ['Two more.', ''], 10: ['Last one.', 'And down.'] })] },
      { name: 'Wall push-ups', how: '2 sets of 10', src: ['elht'], needs: 2, steps: [
        say('Take a small step back, and put your hands flat on the wall, a little wider than your shoulders.', P.pushOut, { t: 2.6 }),
        ...set(10, P.pushOut, P.pushIn, { 1: ['Lean in slowly.', 'And push away.'], 2: ['Keep your body in one long line.', ''], 5: ['Elbows below your shoulders.', ''], 9: ['Two more.', ''], 10: ['Last one.', 'And push away.'] }),
        rest('Rest your arms for a moment.', P.faceWall), say('Second set. This time, push a little further at the end, so your upper back rounds.', P.pushOut, { t: 2.4 }),
        ...Array.from({ length: 10 }, (_, i) => i + 1).flatMap(i => [{ p: P.pushIn, t: 1.6, d: 2, rep: [i, 10], say: { 1: 'Lean in.', 9: 'Two more.', 10: 'Last one.' }[i] || '' }, { p: P.pushReach, t: 2.1, d: 2.7, rep: [i, 10], say: { 1: 'Push away, and reach.', 3: 'And reach.' }[i] || '' }]),
        say('Good. Step away from the wall, and turn to the front.', { ...P.half, wall: 0 }, { t: 2.2 }), { p: P.stand, t: 2.2, d: 2.4, say: '' }] },
      { name: 'Band turns', how: '2 sets of 12', src: ['north', 'aaos'], needs: 1, steps: [
        say('Pick up your band, and hold it with both hands. If you have bottles, leave them for now, and do this one with empty hands.', P.turnIn, { t: 2.4, pause: 3 }), say('Tuck your elbows into your sides, and bend them to a right angle.', P.turnIn),
        ...set(12, P.turnIn, P.turnOut, { 1: ['Turn your hands apart.', 'And slowly back.'], 2: ['Elbows stay close.', ''], 5: ['Squeeze your shoulder blades.', ''], 8: ['Keep your wrists straight.', ''], 11: ['Two more.', ''], 12: ['Last one.', 'And back.'] }),
        rest('Rest for a moment.', P.turnIn), say('Second set.', P.turnIn), ...set(12, P.turnIn, P.turnOut, { 1: ['Hands apart.', 'And back.'], 4: ['Slow and smooth.', ''], 7: ['Breathe out as you open.', ''], 11: ['Two more.', ''], 12: ['Last one.', 'And back.'] })] },
      row(12, []),
      { name: 'Cross-body stretch', how: '2 of 30 seconds each side', src: ['aaos'], steps: [
        say('Put your band or bottles down. Now a long stretch for the back of your shoulders.', P.stand, { t: 2.4, pause: 1.5 }),
        ...hold(P.crossL, 30, 'Bring your right arm across your chest, and hold it just above the elbow with your left hand.', P.stand, { rep: [1, 2] }), ...hold(M('crossL'), 30, 'Now your left arm across, and hold it with your right hand.', P.stand, { rep: [1, 2] }),
        ...hold(P.crossL, 30, 'Right arm again. Keep your shoulder low.', P.stand, { rep: [2, 2] }), ...hold(M('crossL'), 30, 'And your left arm, for the last time.', P.stand, { rep: [2, 2] })] },
      { name: 'Slow breathing', how: '2 breaths', src: ['breath'], steps: [...breathe([['Breathe in.', 'And breathe out.'], ['One last breath in.', 'And let it all go.']]), thanks('Well done. Three times a week is a good rhythm. Thank you for practising with me.'), ...bow] }]
  }
};
