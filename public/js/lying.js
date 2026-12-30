// lying.js: what Grace says on the sleep pages: four routines for lying down, led by her voice. Your eyes are closed for most of them, so the picture grows dark (dim) and only the voice stays.
// Steps are as in sleep.js, and every part names where it comes from, in SRC2. The same sources, with notes, are in the owner's sheet "Island Retreat exercise sources". Change both together.
import { P } from './poses.js';
const say = (text, pause = 1, p = P.lies, x = {}) => ({ p, t: 2.4, say: text, pause, ...x }), low = (text, pause = 2) => say(text, pause, P.liesShut), hold = (text, s, x = {}) => ({ p: P.lies, t: 2.4, hold: s, say: text, pause: s, ...x });
// Tighten, and let go, twice: four sentences.
const twice = ([a, b, c, d], first = 15, second = 17) => [say(a, 5, P.liesShut), low(b, first), say(c, 5, P.liesShut), low(d, second)];
const HAND = ['The thumb.', 'The first finger.', 'The middle finger.', 'The ring finger.', 'The little finger.', 'The palm.', 'The wrist.', 'The elbow.', 'The shoulder.'], LEG = ['The knee.', 'The ankle.', 'The sole of your foot.', 'The big toe.', 'And all the other toes.'], names = l => l.map(t => low(t, 2.2));
const word = quiet => ({
  name: 'One quiet word', short: 'One quiet word', good: 'A silent meditation, 10 or 20 minutes.', needs: 'A quiet place, and something to lean your back against.', lie: 1, light: 'clock', end: 'Come back to it, most days.',
  note: 'Ray Dalio describes a meditation like this: a quiet seat, closed eyes, and one word repeated in silence, for twenty minutes, in the morning and before dinner. He learned it as Transcendental Meditation, which has its own teachers. This is a simple version, and not that course. It is not made for the last minutes before sleep, so try it earlier in the evening first.',
  blocks: [
    { name: 'Settle', how: 'a moment', src: ['dalio'], steps: [
      say('This is a quiet kind of meditation. You say one word in silence, again and again.'), say('Sit up for it, with your back resting against something. Or lie down, if you only want to rest.'), say('Choose a short, soft word. Om, or one, or any sound you like.', 4), say('Close your eyes, and be quiet for a moment.', 14, P.liesShut)] },
    { name: 'The word', how: `${Math.round(quiet / 60) + 1} minutes`, src: ['dalio', 'dalio2', 'medit'], dim: 1, steps: [
      low('Now begin to say your word, in silence, and slowly.', 12), low('Let it be as quiet as a thought. It does not have to keep time with your breath.', 16), low('Other thoughts will come. That is no mistake. When you notice them, go gently back to the word.', 5), low('The rest of the time is yours. I will tell you when it is over.', 2), { p: P.liesShut, t: 2, d: quiet, say: '' }] },
    { name: 'Coming back', how: '1 minute', src: ['dalio'], steps: [
      low('Let the word go now. Keep your eyes closed a little longer.', 34), low('Move your fingers, and your toes.', 8), say('And when you are ready, open your eyes.', 5), say('That was your quiet time. What matters is to come back to it, most days.', 2)] }]
});
export const LIE = {
  tense: {
    name: 'Tense and let go', short: 'Tense and let go', good: 'Loosen your body, part by part.', needs: 'Your bed.', lie: 1, dark: 1, end: '',
    blocks: [
      { name: 'Settle', how: 'a moment', src: ['pmr', 'pmr3'], steps: [
        say('Hello. Lie down on your back, and let the bed hold you.'), say('We will tighten one part of you at a time, and then let it go.'), say('Only about half as hard as you can. If a part is sore, or begins to cramp, leave it out.'), say('You can close your eyes now. The picture will grow dark by itself.', 3)] },
      { name: 'Three breaths', how: '3 breaths', src: ['pmr'], dim: 1, steps: [low('First, three slow breaths.', 20)] },
      { name: 'Feet', how: 'twice, 5 seconds', src: ['pmr'], dim: 1, steps: twice(['Your feet. Curl your toes, and hold.', 'And let go.', 'Once more. Curl your toes, and hold.', 'And let your feet be soft.']) },
      { name: 'Legs', how: 'twice, 5 seconds', src: ['pmr'], dim: 1, steps: twice(['Your legs. Make them long and firm, and hold.', 'And let them drop.', 'Again. Long, and firm.', 'And let them be heavy.']) },
      { name: 'Belly', how: 'twice, 5 seconds', src: ['pmr'], dim: 1, steps: twice(['Your belly. Tighten it, as if you were about to sit up.', 'And let it be soft.', 'Once more. Tighten your belly.', 'And soft again.']) },
      { name: 'Hands and arms', how: 'twice, 5 seconds', src: ['pmr'], dim: 1, steps: twice(['Your hands and your arms. Make two fists, and squeeze.', 'And open them.', 'Again. Two fists.', 'And let your fingers rest.']) },
      { name: 'Shoulders', how: 'twice, 5 seconds', src: ['pmr'], dim: 1, steps: twice(['Your shoulders. Lift them up towards your ears.', 'And let them slide down.', 'Once more. Lift them, and hold.', 'And let them sink into the bed.']) },
      { name: 'Jaw', how: 'twice, 5 seconds', src: ['pmr'], dim: 1, steps: twice(['Your jaw. Press your teeth together, but gently.', 'And let go. Leave a little space between them.', 'Again, gently.', 'And let your jaw hang loose.']) },
      { name: 'Eyes', how: 'twice, 5 seconds', src: ['pmr'], dim: 1, steps: twice(['Your eyes. Squeeze them shut.', 'And let them rest, still closed.', 'One last time. Squeeze your eyes.', 'And let your whole face be smooth.']) },
      { name: 'Rest', how: '2 minutes', src: ['pmr'], dim: 1, steps: [low('Now three easy breaths.', 22), low('Is there a part of you that is still holding on? You can let it go too.', 24), low('There is nothing left to do.', 24), low('Stay as you are. I will be quiet now. Good night.', 6)] }]
  },
  ease: {
    name: 'Stretches in bed', short: 'Stretches in bed', good: 'Easy stretches, lying down.', needs: 'Your bed, and a scarf or a towel if you like.', lie: 1, evening: 1, end: 'Your body has put the day down. Go to sleep when you feel sleepy.',
    blocks: [
      { name: 'Settle', how: 'a moment', src: ['hss'], steps: [
        say('These are easy stretches that you can do in bed. A good time is about half an hour before you want to sleep.'), say('Lie on your back. Stretch until you feel it, and never into pain.'), say('I will stay just as I am, and tell you each move.')] },
      { name: 'Knee to chest', how: '30 seconds, twice each side', src: ['hss'], steps: [
        hold('Bring your right knee up. Hold it from behind with both hands, and draw it towards your chest.', 30, { rep: [1, 2] }), say('And let it down.', 1), hold('Now your left knee. If your lower back complains, bend the other leg.', 30, { rep: [1, 2] }), say('And let it down again.', 1),
        hold('Your right knee, once more.', 30, { rep: [2, 2] }), hold('And your left knee, once more.', 30, { rep: [2, 2] }), say('Let both legs be long.', 5)] },
      { name: 'Back of the leg', how: '30 seconds, twice each side', src: ['hss'], steps: [
        say('Now the back of your legs. A scarf or a towel around your foot makes this easier.'), hold('Lift your right leg, as straight as it likes to go, and hold it behind the calf.', 30, { rep: [1, 2] }), say('Lower it slowly.', 1), hold('Now your left leg. Straight matters more than high.', 30, { rep: [1, 2] }), say('And lower it slowly.', 1),
        hold('Your right leg again.', 30, { rep: [2, 2] }), hold('And your left leg again.', 30, { rep: [2, 2] }), say('And let it come down. Rest for a moment.', 6)] },
      { name: 'Open and close', how: '10 seconds, 3 times each side', src: ['hss'], steps: [
        say('Roll on to your left side. Bend your knees, and put your palms together in front of you.', 4), hold('Open your top arm across to the other side, and let your head follow it.', 10, { rep: [1, 3] }), say('And close it again.', 1.5), hold('Open.', 10, { rep: [2, 3] }), say('And close.', 1.5), hold('Open, one more time.', 10, { rep: [3, 3] }),
        say('And close. Now roll on to your right side, and put your palms together.', 5), hold('Open your top arm, and let your head follow.', 10, { rep: [1, 3] }), say('And close it.', 1.5), hold('Open again.', 10, { rep: [2, 3] }), say('And close again.', 1.5), hold('And the last one. Open.', 10, { rep: [3, 3] }), say('And close. That was the last one.', 2)] },
      { name: 'Rest', how: '1 minute', src: ['hss'], steps: [
        say('Roll on to your back. Let your arms and your legs be long.', 10), say('Three slow breaths.', 20, P.liesShut), say('Your body has put the day down.', 3)] }]
  },
  drift: {
    name: 'Guided rest', short: 'Guided rest', good: 'Follow the voice, and drift.', needs: 'Your bed, and a pillow under your knees if you like.', lie: 1, dark: 1, end: '',
    blocks: [
      { name: 'Settle', how: 'a moment', src: ['nidra', 'nidra2'], steps: [
        say('Hello. Lie on your back, with your arms a little away from you, and your palms up.'), say('There is nothing to do now but listen. If you fall asleep, that is good.'), say('Close your eyes. The picture will grow dark by itself.', 4)] },
      { name: 'Listen', how: '1 minute', src: ['nidra'], dim: 1, steps: [low('Listen for a sound that is far away.', 11), low('Now for a sound that is near.', 11), low('And now for your own breath.', 15), low('Think of one short, kind wish for yourself. Say it in silence, three times.', 20)] },
      { name: 'Round the body', how: '4 minutes', src: ['nidra'], dim: 1, steps: [
        low('I will name a part of you. Bring your attention there, and then move on with me.', 3), low('Your right hand.', 2.5), ...names(HAND), low('The right side of your chest.', 2.5), low('Your right hip.', 2.2), ...names(LEG), low('Now your left hand.', 2.5), ...names(HAND), low('The left side of your chest.', 2.5), low('Your left hip.', 2.2), ...names(LEG),
        ...['Your lower back.', 'The place between your shoulder blades.', 'The back of your neck.', 'The top of your head.', 'Your forehead.', 'Your eyes.', 'Your cheeks.', 'Your lips.', 'Your throat.', 'Your heart.', 'Your belly.'].map(t => low(t, 2.8)), low('The whole of your right side.', 5), low('The whole of your left side.', 5), low('And all of you, together.', 16)] },
      { name: 'Count the breath', how: '2 minutes', src: ['nidra'], dim: 1, steps: [low('Notice your breath, as it comes and goes.', 11), low('Count backwards with it, from twenty to one. Breathe in, twenty. Breathe out, nineteen.', 3), low('If you lose count, begin again at twenty. It does not matter at all.', 80)] },
      { name: 'Heavy and light', how: '2 minutes', src: ['nidra'], dim: 1, steps: [low('Let the counting go.', 7), low('Feel your body become heavy, as if it sinks into the bed.', 19), low('And now light, as if it could float.', 19), low('Feel the warmth of the bed under you.', 17), low('And the cool air, as you breathe in.', 17)] },
      { name: 'A still lake', how: '2 minutes', src: ['nidra'], dim: 1, steps: [low('See a still lake, early in the evening.', 14), low('The water is flat, and the sky lies in it.', 14), low('A small boat rests at the edge. You are lying in it.', 15), low('It moves a little, with your breath.', 24), low('Say your wish once more, in silence.', 15), low('You can stay here for as long as you like.', 9), low('I will be quiet now. Sleep well.', 6)] }]
  },
  word: { ...word(420), pair: ['word', '10 minutes', 'word20', '20 minutes'] }, word20: { ...word(1020), pair: ['word', '10 minutes', 'word20', '20 minutes'] }
};
export const GRACE = { hello: 'Hello. I am Grace. Make yourself comfortable, and let me do the talking.' };
export const LINES3 = [...new Set([...Object.values(LIE).flatMap(s => s.blocks.flatMap(b => b.steps.map(x => x.say))), ...Object.values(GRACE)].filter(Boolean))];
