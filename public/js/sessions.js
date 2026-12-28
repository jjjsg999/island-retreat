// sessions.js: what the trainer does and says, step by step.
// A step: p = the shape to move to, t = seconds to get there, say = what is said as it starts, b = 'in' or 'out' for the breathing ring, d = shortest time the step lasts, pause = quiet time after the words.
// The trainer works as a mirror: "your right" is the right-hand side of the screen, which is the trainer's own left.
import { P, mirror } from './poses.js';
import { COURSES } from './courses.js';
const IN = 4.2, OUT = 5.4, M = n => mirror(P[n]);
const inn = (say, x = {}) => ({ b: 'in', t: IN, d: IN, say, ...x }), out = (say, x = {}) => ({ b: 'out', t: OUT, d: OUT, say, ...x });
// Quiet breaths in a held shape. Each pair is what is said on the way in and on the way out.
const breaths = (p, list) => list.flatMap(([a, b]) => [inn(a, { p }), out(b, { p })]);
export const SESSIONS = {
  breathing: {
    name: 'Deep Breathing', kind: 'Calm', good: 'Settles your breath and softens your shoulders.', steps: [
      { p: P.stand, t: 2, say: "Let's begin with deep breathing. Stand tall, with your feet hip width apart.", pause: .8 },
      { p: P.stand, t: 2, say: 'Let your shoulders soften, and your arms rest by your sides.', pause: 1 },
      { p: P.stand, t: 2, say: 'Watch the circle. As it grows, breathe in through your nose, and let your arms float up. As it closes, breathe out slowly.', pause: 1 },
      inn('Breathe in.', { p: P.breatheIn }), out('And breathe out.', { p: P.breatheOut }),
      inn('Breathe in.', { p: P.breatheIn }), out('And breathe out.', { p: P.breatheOut }),
      inn('Feel your belly rise.', { p: P.breatheIn }), out('And let it fall.', { p: P.breatheOut }),
      inn('', { p: P.breatheIn }), out('Let your jaw relax.', { p: P.breatheOut }),
      inn('', { p: P.breatheIn }), out('If your thoughts wander, just come back to the circle.', { p: P.breatheOut }),
      inn('', { p: P.breatheIn }), out('', { p: P.breatheOut }),
      inn('One last breath in.', { p: P.breatheIn }), out('And let it all go.', { p: P.breatheOut }),
      { p: P.stand, t: 3, say: 'Rest your arms. Notice how you feel. Well done.', pause: 1.5 }]
  },
  halfmoon: {
    name: 'Half Moon', kind: 'Stretch', good: 'A long, easy stretch for both sides of your body.', steps: [
      { p: P.stand, t: 2, say: 'This is the half moon. It stretches the whole side of your body.', pause: .8 },
      { p: { ...P.stand, Lx: .03, Rx: -.03 }, t: 2.4, say: 'Bring your feet close together, and stand tall.', pause: .8 },
      inn('Breathe in, and sweep your arms out.', { p: P.armsOut }), { p: P.overhead, t: 3.4, say: 'Reach up, and bring your palms together above your head.', pause: .8 },
      { p: P.overhead, t: 1, say: 'If that feels too much, keep your hands apart.', pause: .8 },
      out('Breathe out, and lean gently to your right.', { p: P.moonL }),
      { p: P.moonL, t: 1, say: 'Keep your hips still, and your chest facing forwards.', pause: .6 },
      ...breaths(P.moonL, [['Breathe in.', 'Feel the stretch along your left side.'], ['', 'Both feet stay heavy on the floor.'], ['', '']]),
      inn('Breathe in, and come back to the centre.', { p: P.overhead }), out('Breathe out, and lean over to your left.', { p: P.moonR }),
      ...breaths(P.moonR, [['Breathe in.', 'Feel the stretch along your right side.'], ['', 'Let your neck be easy.'], ['', '']]),
      inn('Breathe in, back to the centre.', { p: P.overhead }), out('And breathe out, as you lower your arms.', { p: P.armsOut, t: 3 }),
      { p: P.stand, t: 3, say: 'Lovely. Notice how tall you feel.', pause: 1.5 }]
  },
  warrior: {
    name: 'Warrior', kind: 'Strength', good: 'Strong legs, open chest, steady mind.', steps: [
      { p: P.stand, t: 2, say: 'This is the warrior. It makes your legs strong and your mind steady.', pause: .8 },
      { p: P.wide, t: 3.2, say: 'Step your feet wide apart, and stretch your arms out at shoulder height.', pause: .8 },
      { p: P.wideL, t: 2.6, say: 'Turn your right foot out to the side, and your left foot in a little.', pause: .8 },
      out('Breathe out, and bend your right knee, until it is over your ankle.', { p: P.warriorL }),
      { p: P.warriorL, t: 1, say: 'Your knee points the same way as your toes. Look out over your right hand.', pause: .6 },
      ...breaths(P.warriorL, [['Breathe in.', 'Keep your back leg long and strong.'], ['', 'Let your shoulders drop.'], ['', 'If your legs are tired, bend a little less.'], ['', '']]),
      inn('Breathe in, and straighten your leg.', { p: P.wideL }), { p: P.wide, t: 2.6, say: 'Turn your feet to the front. Now the other side.', pause: .4 },
      { p: M('wideL'), t: 2.6, say: 'Turn your left foot out, and your right foot in a little.', pause: .6 },
      out('Breathe out, and bend your left knee.', { p: M('warriorL') }), { p: M('warriorL'), t: 1, say: 'Look out over your left hand.', pause: .6 },
      ...breaths(M('warriorL'), [['Breathe in.', 'Press both feet into the floor.'], ['', 'Reach through your fingertips.'], ['', 'You are doing well.'], ['', '']]),
      inn('Breathe in, and straighten your leg.', { p: M('wideL') }), { p: P.wide, t: 2.4 }, { p: P.stand, t: 3.4, say: 'Step your feet together, and rest your arms. Strong work.', pause: 1.5 }]
  },
  tree: {
    name: 'Tree', kind: 'Balance', good: 'Gentle balance, one leg at a time.', steps: [
      { p: P.stand, t: 2, say: 'This is the tree. Stand near a wall or a chair, in case you need it.', pause: .8 },
      { p: P.stand, t: 2, say: 'Find one still point in front of you, and rest your eyes there.', pause: .8 },
      { p: P.shift, t: 3, say: 'Shift your weight onto your left leg, and lift your right heel.', pause: .6 },
      { p: P.treeLow, t: 3.6, say: 'Slide your right foot up, and rest it against your calf. Never against your knee.', pause: .6 },
      { p: P.treeLow, t: 1, say: 'If you wobble, keep your toes on the floor. That is just as good.', pause: .6 },
      { p: P.treePalms, t: 3.2, say: 'Bring your palms together in front of your chest.', pause: .6 },
      ...breaths(P.treePalms, [['Breathe in.', 'Stand tall through your left leg.'], ['', '']]),
      inn('If you feel steady, reach your arms up, like branches.', { p: P.treeHigh, t: 4 }), out('', { p: P.treeHigh }), ...breaths(P.treeHigh, [['', 'Trees sway, and so can you.'], ['', '']]),
      { p: P.treePalms, t: 3.4, say: 'Bring your palms back to your chest.', pause: .4 }, { p: P.stand, t: 3.6, say: 'And lower your foot. Now the other side.', pause: .6 },
      { p: M('shift'), t: 3, say: 'Shift onto your right leg, and lift your left heel.', pause: .6 }, { p: M('treeLow'), t: 3.6, say: 'Slide your left foot up to your calf.', pause: .6 }, { p: M('treePalms'), t: 3.2, say: 'Palms together.', pause: .4 },
      ...breaths(M('treePalms'), [['Breathe in.', 'Stand tall through your right leg.'], ['', '']]),
      inn('And if you like, reach your arms up.', { p: M('treeHigh'), t: 4 }), out('', { p: M('treeHigh') }), ...breaths(M('treeHigh'), [['', 'Keep your eyes on your still point.'], ['', '']]),
      { p: M('treePalms'), t: 3.4, say: 'Bring your palms back to your chest.', pause: .4 }, { p: P.stand, t: 3.6, say: 'And lower your foot. Beautifully done.', pause: 1.5 }]
  }
};
export const ORDER = ['breathing', 'halfmoon', 'warrior', 'tree'];
export const CLOSE = [{ p: P.palms, t: 3, say: 'Bring your palms together. Thank you for practising with me.', pause: .3 }, { p: P.bow, t: 2.2, d: 3 }, { p: P.palms, t: 2.2 }, { p: P.stand, t: 2.6, d: 3 }];
// One name for each sentence, used for the sound files too.
export const slug = s => s.toLowerCase().replace(/[^a-z ]/g, '').trim().split(/ +/).slice(0, 9).join('-') + '-' + s.length;
export const LINES = [...new Set([...Object.values(SESSIONS).flatMap(s => s.steps), ...CLOSE, ...Object.values(COURSES).flatMap(c => c.blocks.flatMap(b => b.steps))].map(s => s.say).filter(Boolean))];
