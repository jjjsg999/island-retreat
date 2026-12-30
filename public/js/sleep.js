// sleep.js: everything Sayo says and does on the sleep pages: the evening, the day, the hour out of bed, the small lessons, the questions, and the scripts of the night voice.
// Steps are as in sessions.js and courses.js. Every part names where it comes from. The same sources, with notes, are in the owner's sheet "Island Retreat exercise sources". Change both together.
// She guides and encourages. She never gives a score and never says what illness somebody has.
import { P, mirror, roll } from './poses.js';
import { LIE } from './lying.js';
const M = n => mirror(P[n]), IN = 4.2, OUT = 5.6;
const inn = (say, x = {}) => ({ b: 'in', t: IN, d: IN, say, p: P.handsIn, ...x }), out = (say, x = {}) => ({ b: 'out', t: OUT, d: OUT, say, p: P.handsOut, ...x }), say = (text, p = P.sit, x = {}) => ({ p, t: 2.2, say: text, pause: .9, ...x });
const breaths = (list, x = {}) => list.flatMap(([a, b]) => [inn(a, x), out(b, x)]);
const stay = (p, s, text, x = {}) => ({ p, t: 2.8, d: s + 2.8, hold: s, say: text, ...x }), back = (p = P.still) => ({ p, t: 2.6, d: 2.8, say: '' });
// both sides, n times each, s seconds: words for each turn, right side first
const sides = (name, s, n, words, t = 2.4) => Array.from({ length: n }, (_, i) => [[P[name], words[i * 2]], [M(name), words[i * 2 + 1]]].flatMap(([p, w]) => [{ p, t, d: t + s, hold: s, say: w || '', rep: [i + 1, n] }, { p: P.still, t, d: t + .3, say: '', rep: [i + 1, n] }])).flat();
const thanks = text => ({ p: P.sitPalms, t: 2.8, say: text, pause: .6 }), bow = [{ p: P.sitBow, t: 2.6, d: 3.6 }, { p: P.sitPalms, t: 2.6 }, { p: P.sit, t: 2.8, d: 3.2 }], shut = { ...P.sit, shut: 1, hp: 3 };
export const SRC2 = {
  walker: ['The Matt Walker Podcast, episode 25', 'Optimising your sleep', 'https://themattwalkerpodcast.buzzsprout.com/1821163/10897112-25-optimising-your-sleep'],
  walker2: ['Matthew Walker', 'Improving sleep quality', 'https://www.masterclass.com/articles/matthew-walker-on-improving-sleep-quality'],
  aasm: ['American Academy of Sleep Medicine', 'Treatment guideline, 2021', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC7853203'],
  parts: ['Review of 241 trials, 2024', 'Which parts of insomnia therapy help', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10794978'],
  list: ['Bedtime writing study, 2018', 'To-do lists and falling asleep', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC5758411'],
  bath: ['Review of 17 studies, 2019', 'Warm shower or bath before bed', 'https://pubmed.ncbi.nlm.nih.gov/31102877/'],
  clock: ['Clock-watching study, 2023', 'Time monitoring and insomnia', 'https://www.psychiatrist.com/pcc/use-of-sleep-aids-in-insomnia-the-role-of-time-monitoring-behavior/'],
  bmj: ['BMJ Group, 2025', 'Exercise for insomnia', 'https://bmjgroup.com/yoga-tai-chi-walking-and-jogging-may-be-best-forms-of-exercise-for-insomnia/'],
  cardiff: ['Cardiff and Vale University Health Board', 'Insomnia', 'https://cavuhb.nhs.wales/files/lung-function-and-sleep-apnoea-department/insomnia/'],
  good: ['Shropshire, Telford and Wrekin NHS', 'The good sleep guide', 'https://www.shropshiretelfordandwrekin.nhs.uk/wp-content/uploads/The-Good-Sleep-Guide.pdf'],
  normal: ['WebMD', 'Is waking up at night normal?', 'https://www.webmd.com/sleep-disorders/insomnia-awakening-help'],
  relax: ["Cambridge University Hospitals NHS", 'Relaxation', 'https://cuh.nhs.uk/patient-information/relaxation-'],
  pmr: ['Oxford Health NHS', 'Progressive muscle relaxation', 'https://oxfordhealth.nhs.uk/camhs/self-care/sleep/relaxation/progressive-muscle-relaxation/'],
  yoga: ['Harvard Health', 'Yoga for better sleep', 'https://www.health.harvard.edu/blog/yoga-for-better-sleep-20151204961'],
  sitting: ['NHS', 'Sitting exercises', 'https://www.nhs.uk/live-well/exercise/sitting-exercises/'],
  flex: ['NHS', 'Flexibility exercises', 'https://www.nhs.uk/live-well/exercise/flexibility-exercises/'],
  breath: ['NHS', 'Breathing exercises for stress', 'https://nhs.uk/mental-health/self-help/guides-tools-and-activities/breathing-exercises-for-stress'],
  break: ['Evening activity study, 2024', 'Three-minute breaks before bed', 'https://doi.org/10.1136/bmjsem-2023-001774'],
  taichi: ['Tai chi trial in Hong Kong, 2025', 'Tai chi for long-term insomnia', 'https://www.bmj.com/content/391/bmj-2025-084320'],
  picture: ['Imagery study, 2002', 'Picturing a scene at bedtime', 'https://manuscript.isc.ac/Inventory/10/569473.htm'],
  shuffle: ['Radio New Zealand', 'What is known about cognitive shuffling', 'https://www.rnz.co.nz/life/wellbeing/cognitive-shuffling-a-mental-trick-to-help-you-quiet-racing-thoughts-and-fall-asleep'],
  pmr3: ['Review of 31 trials, 2026', 'Progressive muscle relaxation and sleep', 'https://www.sciencedirect.com/science/article/pii/S0022399926000474'],
  hss: ['Hospital for Special Surgery, New York', 'Stretches before bed', 'https://www.hss.edu/health-library/move-better/stretches-before-bed'],
  nidra: ['Review of yoga nidra, 2025', 'Yoga nidra and sleep', 'https://journals.sagepub.com/doi/10.1177/27683605251390728'],
  nidra2: ['Yoga nidra trial, 2021', 'Yoga nidra and long-term insomnia', 'https://nmji.in/yoga-nidra-practice-shows-improvement-in-sleep-in-patients-with-chronic-insomnia-a-randomized-controlled-trial/'],
  dalio: ['CNBC, 2021', 'How Ray Dalio meditates', 'https://www.cnbc.com/2021/12/18/billionaire-ray-dalio-how-transcendental-meditation-helps-me-succeed.html'],
  dalio2: ['Ray Dalio, Principles', 'On meditation', 'https://www.principles.com/principles/e25fd729-9772-48e0-8768-973bf3207ded/'],
  medit: ['Review of 18 trials, 2019', 'Mindfulness meditation and sleep', 'https://pubmed.ncbi.nlm.nih.gov/30575050/']
};
export const SLEEP = {
  ...LIE, // Grace's four, for lying down
  /* ---- before bed ---- */
  wind: {
    name: 'Wind down for tonight', short: 'Wind down', good: 'Calm the evening before bed.', needs: 'A pen, some paper, and a cushion or a chair.', evening: 1, end: 'Go to bed when you feel sleepy. Sleep well.',
    blocks: [
      { name: 'Settle', how: 'a moment', src: ['walker'], steps: [
        say('Good evening. You can put the day down now.'), say('Sit on a cushion or a chair, any way that feels easy.'), say('Falling asleep is a slow landing. This is where we start to come down.')] },
      { name: 'Tomorrow, on paper', how: '5 minutes', src: ['list'], steps: [
        say('First, take your pen and paper.'), say('Write down what you have to do tomorrow, and in the next few days. Small, exact steps work best.'),
        stay(P.sit, 300, 'Take five minutes. I will wait here with you.', { quiet: true }),
        say('That is enough. It is on the paper now, so you do not have to hold it.', P.sitOut)] },
      { name: 'Slow breathing', how: '6 breaths', src: ['breath'], steps: [
        say('Rest one hand on your chest, and one on your belly.', P.handsOut, { t: 3 }), ...breaths([['Breathe in, gently.', 'And let it go, slowly.'], ['Let your belly rise.', 'And let it fall.'], ['', 'No need to breathe deeply. Easy is enough.'], ['', ''], ['', 'Let your jaw be loose.'], ['', '']]),
        say('Lower your hands, and let your breath find its own pace.', P.still, { t: 3 })] },
      { name: 'Soft shoulders', how: '3 times, 5 seconds', src: ['pmr'], steps: [
        { p: P.shrug, t: 1.8, d: 6.8, hold: 5, say: 'Lift your shoulders towards your ears, and make soft fists.', rep: [1, 3] }, { p: P.drop, t: 1.2, d: 7, say: 'And let everything drop. Notice how different that feels.', rep: [1, 3] },
        { p: P.shrug, t: 1.8, d: 6.8, hold: 5, say: 'Again. Lift, and hold.', rep: [2, 3] }, { p: P.drop, t: 1.2, d: 7, say: 'And let go.', rep: [2, 3] },
        { p: P.shrug, t: 1.8, d: 6.8, hold: 5, say: 'One last time.', rep: [3, 3] }, { p: P.drop, t: 1.2, d: 8, say: 'And let go completely.', rep: [3, 3] }] },
      { name: 'Neck, side to side', how: '3 each side, 5 seconds', src: ['flex'], steps: [
        ...sides('sitTiltL', 5, 3, ['Let your right ear sink towards your right shoulder.', 'And to the left.', 'Right again. Let your left shoulder be heavy.', 'And left.', 'Once more to the right.', 'And to the left.'])] },
      { name: 'Side stretch', how: '10 seconds each side', src: ['flex'], steps: [
        { p: P.sitSideL, t: 3.4, d: 13.4, hold: 10, say: 'Put your right hand on the floor or on your chair. Reach your left arm up, and lean to your right.' }, { p: P.still, t: 3, d: 3.4, say: 'And come back.' },
        { p: M('sitSideL'), t: 3.4, d: 13.4, hold: 10, say: 'Now the other side. Left hand down, right arm up.' }, { p: P.still, t: 3, d: 3.4, say: '' }] },
      { name: 'Gentle twist', how: '10 seconds each side', src: ['sitting'], steps: [
        { p: P.sitTwistL, t: 3.2, d: 13.2, hold: 10, say: 'Turn your chest slowly to your right. Only as far as it goes by itself.' }, { p: P.still, t: 3, d: 3.4, say: 'And back to the middle.' }, { p: M('sitTwistL'), t: 3.2, d: 13.2, hold: 10, say: 'And to your left.' }, { p: P.still, t: 3, d: 3.4, say: '' }] },
      { name: 'Fold forward', how: '25 seconds', src: ['yoga'], steps: [
        stay(P.sitFold, 25, 'Let your back round, and your head hang. There is nothing to hold up.', { t: 3.6 }), say('Slowly come up again, your head last.', P.still, { t: 3.8 })] },
      { name: 'Rest', how: '1 minute', src: ['relax'], steps: [
        say('Close your eyes, if you like.', shut, { t: 3 }), { p: shut, t: 2, d: 14, say: 'Let your feet be heavy. Let your legs be heavy.' }, { p: shut, t: 2, d: 14, say: 'Let your belly be soft, and your hands be still.' }, { p: shut, t: 2, d: 16, say: 'Let your face be smooth, and your tongue rest.' }, { p: shut, t: 2, d: 18, say: 'You do not have to sleep yet. You only have to rest.' }] },
      { name: 'Before you go', how: 'three small things', src: ['walker', 'aasm', 'bath'], steps: [
        say('Three small things for tonight.'), say('Go to bed when you feel sleepy, and not only because it is late.'), say('Turn the clock away, and put the phone face down.'), say('And if you wake in the night, that is all right. I will be here, in the dark.'),
        thanks('Good night. You have done enough for today.'), ...bow] }
    ]
  },
  /* ---- by day ---- */
  day: {
    name: 'A day that helps the night', short: 'By day', good: 'Light, easy movement and small habits.', needs: 'A seat by a window, if you have one.', end: 'A good day helps the night. See you this evening.',
    blocks: [
      { name: 'Morning light', how: 'aim for 30 minutes a day', src: ['walker2'], steps: [
        say('Hello. A good night begins in the day.'), say('Daylight, and most of all morning light, tells your body when night should come.'), say('So sit by a window for this, or go outside with me. Try for about thirty minutes of daylight today.', P.sitWide, { t: 3 }), back()] },
      { name: 'Reach up', how: '5 times', src: ['sitting'], steps: [
        ...[['Breathe in, and reach up.', 'Breathe out, and float your arms down.'], ['And up.', 'And down.'], ['Reach a little taller.', ''], ['', ''], ['Last one.', 'And let your arms rest.']].flatMap(([a, b], i) => [{ p: P.sitReach, b: 'in', t: 3.6, d: 3.8, say: a, rep: [i + 1, 5] }, { p: i === 4 ? P.still : P.sitWide, b: 'out', t: 4, d: 4.2, say: b, rep: [i + 1, 5] }])] },
      { name: 'Shoulder rolls', how: '5 back, 5 forwards', src: ['warm'], steps: [
        { p: P.still, t: .8, d: 20, f: roll(1), count: [5, 4], say: 'Roll your shoulders back, in slow circles.' }, { p: P.still, t: .8, d: 20, f: roll(-1), count: [5, 4], say: 'And now forwards.' }] },
      { name: 'Open your chest', how: '3 times, 5 seconds', src: ['sitting'], steps: [
        ...[1, 2, 3].flatMap(i => [{ p: P.sitOpen, t: 2.4, d: 7.4, hold: 5, say: ['Hands behind you. Lift your chest, and look up a little.', 'Again. Feel the front of your shoulders open.', 'And once more.'][i - 1], rep: [i, 3] }, { p: P.still, t: 2.4, d: 3, say: '', rep: [i, 3] }])] },
      { name: 'Turn', how: '3 each side, 5 seconds', src: ['sitting'], steps: sides('sitTwistL', 5, 3, ['Turn to your right, and look that way.', 'And to your left.', 'Right again.', 'And left.', 'One last turn to the right.', 'And to the left.'], 2.8) },
      { name: 'Side bends', how: '3 each side, 5 seconds', src: ['flex'], steps: sides('sitSideL', 5, 3, ['Reach up and over to your right.', 'And over to your left.', 'Right again. Both hips stay down.', 'And left.', 'Once more to the right.', 'And to the left.'], 2.9) },
      { name: 'Today, for tonight', how: 'pick one', src: ['bmj', 'walker', 'walker2'], steps: [
        say('Now, a few small things that help. Pick one for today.', P.sit), say('A walk counts. So does easy yoga, or tai chi. For people with insomnia, moving often seems to help sleep.', P.sit), say('Keep coffee for the morning, and stop at around noon.', P.sit), say('And get up at the same time tomorrow, even after a poor night.', P.sit)] },
      { name: 'After a bad night', how: 'do nothing special', src: ['walker', 'cardiff'], steps: [
        say('If last night was hard, I am sorry. Here is the kindest plan.', P.sitOut), say('Do nothing special. No sleeping late, no long nap, no extra coffee, and no early night.', P.sit), say('It feels wrong, but it saves your sleepiness for tonight.', P.sit), thanks('You are doing better than you think.'), ...bow] }
    ]
  },
  /* ---- on her feet: the same Sayo in shorts, with moves of her own ---- */
  break: {
    name: 'Evening break', short: 'Evening break', good: 'Three easy moves, between two programmes.', needs: 'A little space, and a chair or a wall close by.', stand: 1, light: 'evening', end: 'Come back in half an hour, if you like.',
    blocks: [
      { name: 'Up you get', how: 'a moment', src: ['break'], steps: [
        say('Let us get up for three minutes.', P.standBy, { t: 2.4 }), say('Three easy moves, twenty seconds each, and three times round.', P.standBy), say('Keep a chair or a wall close by, for your balance.', P.standBy)] },
      ...[1, 2, 3].map(n => ({ name: ['First round', 'Second round', 'Last round'][n - 1], how: ['chair, toes and knees', '20 seconds each', 'once more'][n - 1], src: ['break'], steps: [
        ...Array.from({ length: 5 }, (_, i) => [{ p: P.sitDown, t: 1.9, d: 2, rep: [i + 1, 5], say: i ? '' : ['Go down, as if to sit on a chair, and stand up again.', 'Down again, as if to a chair.', 'One last time to the chair.'][n - 1] }, { p: P.standBy, t: 1.9, d: 2, rep: [i + 1, 5], say: '' }]).flat(),
        ...Array.from({ length: 6 }, (_, i) => [{ p: P.toesUp, t: 1.4, d: 1.7, rep: [i + 1, 6], say: i ? '' : ['Now up on your toes, and slowly down.', 'Up on your toes.', 'And your toes once more.'][n - 1] }, { p: P.standBy, t: 1.5, d: 1.6, rep: [i + 1, 6], say: '' }]).flat(),
        ...[['stepL', 'reachL', ['Your right knee up, and then the same leg long behind you.', 'Right knee up, and long behind.', 'Right knee up, for the last time.'][n - 1]], ['stepR', 'reachR', 'And now your left leg.']].flatMap(([a, b, w]) => Array.from({ length: 3 }, (_, i) => [{ p: P[a], t: 1.6, d: 1.7, rep: [i + 1, 3], say: i ? '' : w }, { p: P[b], t: 1.6, d: 1.7, rep: [i + 1, 3], say: '' }]).flat())] })),
      { name: 'And sit again', how: 'until the next break', src: ['break'], steps: [
        say('That is all. Shake out your legs, and sit down again.', P.rise, { t: 2.8 }), say('In a small study, healthy adults got up like this every half hour of the evening. That night they slept almost half an hour longer.', P.rise), say('It is easy to do while you watch television.', P.riseOut)] }
    ]
  },
  slow: {
    name: 'Slow moves', short: 'Slow moves', good: 'Easy and flowing, by day or in the evening.', needs: 'A little space, and bare feet or flat shoes.', stand: 1, light: 'clock', end: 'Take the slowness with you.',
    blocks: [
      { name: 'Arrive', how: 'a moment', src: ['taichi'], steps: [
        say('Stand with your feet under your hips, and let your knees be soft.', P.rise), say('We will move slowly, like people in a park in the early morning.', P.riseOut), say('Nothing has to be deep, or strong. Small is fine.', P.rise)] },
      { name: 'Rise and sink', how: '6 breaths', src: ['taichi'], steps: [
        ...[['Breathe in, and let your arms float up.', 'Breathe out, and sink a little.'], ['Up, as if the air were water.', 'And down. Your knees give only a little.'], ['', 'Let your shoulders stay low.'], ['', ''], ['', 'Let the breath lead, and the arms follow.'], ['', '']].flatMap(([a, b], i) => [inn(a, { p: P.floatUp, rep: [i + 1, 6] }), out(b, { p: P.sinkDown, rep: [i + 1, 6] })]), { p: P.level, t: 2.8, d: 3, say: '' }] },
      { name: 'From foot to foot', how: '5 each side', src: ['taichi'], steps: [
        { p: P.apart, t: 2.8, d: 3, say: 'Step your feet a little apart.' }, ...Array.from({ length: 5 }, (_, i) => [{ p: P.swayL, t: 3.7, d: 3.9, rep: [i + 1, 5], say: ['Let your weight go over to your right foot.', 'Your hands go with it, as if they carried something light.', '', 'Your head stays at one height.', ''][i] }, { p: M('swayL'), t: 3.7, d: 3.9, rep: [i + 1, 5], say: ['And over to your left.', '', 'Like water in a bowl.', '', ''][i] }]).flat(), { p: P.apart, t: 2.8, d: 3, say: '' }] },
      { name: 'Open and close', how: '5 breaths', src: ['taichi'], steps: [
        ...[['Breathe in, and open your arms.', 'Breathe out, and bring them round again.'], ['Open, like a window.', 'And close, without a sound.'], ['', ''], ['', 'There is no hurry at all.'], ['', '']].flatMap(([a, b], i) => [inn(a, { p: P.openUp, rep: [i + 1, 5] }), out(b, { p: P.gather, rep: [i + 1, 5] })]), { p: P.level, t: 3, d: 3.2, say: 'And bring your feet together again.' }] },
      { name: 'Shoulder rolls', how: '5 back, 5 forwards', src: ['warm'], steps: [
        { p: P.level, t: .8, d: 20, f: roll(1), count: [5, 4], say: 'Roll your shoulders back, in slow circles.' }, { p: P.level, t: .8, d: 20, f: roll(-1), count: [5, 4], say: 'And now forwards.' }] },
      { name: 'Side stretch', how: '10 seconds each side', src: ['flex'], steps: [
        { p: P.leanL, t: 3.4, d: 13.4, hold: 10, say: 'Reach your left arm up, and lean over to your right.' }, { p: P.level, t: 3.2, d: 3.6, say: 'And come back.' }, { p: M('leanL'), t: 3.4, d: 13.4, hold: 10, say: 'Now your right arm, and over to your left.' }, { p: P.level, t: 3.2, d: 3.6, say: '' }] },
      { name: 'Quiet standing', how: '5 breaths', src: ['breath'], steps: [
        say('Rest one hand on your chest, and one on your belly.', P.restOut, { t: 3.2 }), ...[['', 'Let the breath out slowly.'], ['', ''], ['', 'Feel the floor under both feet.'], ['', ''], ['', '']].flatMap(([a, b]) => [inn(a, { p: P.restIn }), out(b, { p: P.restOut })])] },
      { name: 'Before you go', how: 'a word about tai chi', src: ['taichi', 'bmj'], steps: [
        say('In a trial in Hong Kong, people over fifty with insomnia learned tai chi for three months, an hour at a time, twice a week.', P.rise, { t: 3 }), say('They slept better, and a year later it still helped.', P.riseOut), say('This is only a small taste of it. If you like it, look for a class near you.', P.rise), { p: P.palms, t: 2.8, say: 'Thank you for moving with me.', pause: .6 }, { p: P.bow, t: 2.6, d: 3.6 }, { p: P.palms, t: 2.6 }, { p: P.rise, t: 2.8, d: 3.2 }] }
    ]
  },
  /* ---- out of bed in the night: very dim, very slow, and as long as it is needed ---- */
  company: {
    name: 'Out of bed for a while', short: 'Out of bed', good: 'Quiet company in dim light.', needs: 'A soft seat, low light, and a blanket.', night: 1, end: 'Go gently back to bed.',
    blocks: [
      { name: 'Quiet company', how: 'as long as you like', src: ['aasm', 'cardiff', 'good'], steps: [
        say('You did well to get up. That is often the hardest part.'), say('Keep the light low, and sit somewhere soft.'), say('We are only keeping each other company. There is nothing to get right.', P.sit, { pause: 5 }),
        say('One hand on your chest, and one on your belly.', P.handsOut, { t: 3.4 }), ...breaths([['', 'Let the breath out slowly.'], ['', ''], ['', ''], ['', 'Just like that.'], ['', '']]), say('And rest your hands.', P.still, { t: 3.4, pause: 3 }),
        { p: P.sitTiltL, t: 4, d: 14, say: 'Let your head be heavy, to one side.' }, { p: P.still, t: 4, d: 6, say: '' }, { p: M('sitTiltL'), t: 4, d: 14, say: 'And to the other side.' }, { p: P.still, t: 4, d: 8, say: '' },
        { p: P.shrug, t: 2.4, d: 7, say: 'Lift your shoulders.' }, { p: P.drop, t: 1.6, d: 12, say: 'And let them fall.' }, { p: P.sitFold, t: 5, d: 26, say: 'Fold forward, and let your back be round.' }, { p: P.sit, t: 5, d: 10, say: 'And slowly come up.' },
        say('A thought in the middle of the night is only a thought. It can wait for the morning.', P.sit, { pause: 22 }), say('Most people manage the next day better than they expect.', P.sit, { pause: 26 }), say('When your eyes feel heavy, go back to bed. Until then, stay here with me.', P.sit, { pause: 45 }),
        { p: shut, t: 3, d: 90, say: 'Listen to the water for a while.' }, { p: P.sit, t: 3, d: 70, say: '' }, say('Still here. No hurry at all.', P.sit, { pause: 80 }), { p: shut, t: 3, d: 120, say: '' }, say('If you feel sleepy now, that is the moment. Go gently.', P.sit, { pause: 100 }), { p: shut, t: 3, d: 240, say: '' }] }
    ]
  }
};
/* ---- small lessons: one idea each, with where it comes from ---- */
const lesson = (id, name, good, src, lines) => ({ id, name, good, kind: 'Lesson', src, steps: [...lines.map((l, i) => say(l, i % 3 === 1 ? P.sitOut : P.sit, { pause: 1.3 })), { p: P.sit, t: 2, d: 2.4, say: '' }] });
export const LESSONS = [
  lesson('normal', 'Waking up is normal', 'Everyone does it, every night.', ['normal'], ['Almost everyone wakes in the night, usually several times.', 'Sleep comes in rounds, and between two rounds we come close to the surface.', 'Most of the time we turn over, and forget it by the morning.', 'So waking is not a mistake. What matters is how gently you treat it.']),
  lesson('clock', 'Leave the clock alone', 'Why the time makes it worse.', ['clock', 'walker'], ['When you check the time at night, your mind starts to count.', 'How long have I been awake? How much is left? Counting is work, and work wakes you up.', 'In a study of nearly five thousand people at a sleep clinic, clock-watching went together with worse insomnia.', 'So turn the clock to the wall. Not knowing the time is a small kindness.']),
  lesson('bed', 'Let the bed mean sleep', 'What to do when you lie awake.', ['aasm', 'parts', 'walker'], ['If you lie awake in bed for a long time, the bed slowly learns to mean being awake.', 'You can teach it again. If you are wide awake for around twenty minutes, get up. Just guess the time.', 'Sit somewhere dim, and do something quiet. Go back when you feel sleepy.', 'It is dull, and it takes a few weeks. It is also one of the parts of insomnia therapy that seems to help the most.']),
  lesson('nothing', 'After a bad night, do nothing', 'The hardest easy advice.', ['walker'], ['This one comes from Matthew Walker, who studies sleep. After a bad night, do nothing.', 'Do not sleep late. Do not nap, or drink more coffee, or go to bed early.', 'All of those borrow from the next night.', 'Keep your day as it was, and let the tiredness work for you this evening.']),
  lesson('same', 'One time to get up', 'The anchor for the whole day.', ['walker', 'aasm'], ['If you change only one thing, change this. Get up at the same time every day.', 'Weekends too, and after a bad night as well.', 'Your body clock likes a steady morning, and the evening then falls into place.']),
  lesson('landing', 'Sleep is a landing', 'Give the evening a slope.', ['walker', 'walker2'], ['We like to think that sleep is a switch. It is more like a landing.', 'So give yourself time to come down. Dim the lights in the last hour, and do the same few quiet things each night.', 'A book, soft music, or a stretch with me. What it is matters less than doing it every evening.']),
  lesson('paper', 'Put tomorrow on paper', 'Five minutes with a pen.', ['list'], ['A busy mind at night is often a mind that is afraid to forget.', 'In a small study, people spent five minutes before bed writing down what they had to do next.', 'They fell asleep about nine minutes sooner than people who wrote about what they had already done.', 'The more exact the list was, the better. So write the small steps, and close the book.']),
  lesson('bath', 'Warm bath, cool room', 'Why warm water makes you sleepy.', ['bath', 'walker'], ['Your body needs to cool down a little to fall asleep.', 'A warm bath helps, because it brings the warmth to your skin, and then the warmth leaves.', 'Ten minutes, an hour or two before bed, is enough. Then keep the bedroom cool and dark.']),
  lesson('light', 'Bright days, dark evenings', 'Two signals your body understands.', ['walker2', 'walker'], ['Your body reads light like a clock.', 'Go out in the morning, even when it is grey. About thirty minutes of daylight is a good aim.', 'In the evening do the opposite. Fewer lamps, lower lamps, and smaller screens.']),
  lesson('move', 'Move by day', 'What twenty-two trials found.', ['bmj'], ['Researchers put together twenty-two trials of people with insomnia.', 'Yoga, tai chi, walking and jogging all looked helpful. The yoga groups slept longer, and woke less.', 'The programmes ran for weeks, so be patient. Choose the one that you enjoy, and do it often.']),
  lesson('cup', 'Coffee and wine', 'When to stop.', ['walker'], ['Coffee stays in the body for many hours. Matthew Walker suggests stopping at around noon.', 'Alcohol can make you drowsy, but it does not give you good sleep. He suggests leaving it out in the evening.', 'You do not have to be perfect. Try it for two weeks, and see what your nights say.']),
  lesson('try', 'Do not try to sleep', 'Rest is enough.', ['parts', 'picture'], ['Sleep is like a shy cat. If you chase it, it runs away.', 'So do not count sheep, and do not push your thoughts out. Both tend to keep the mind busy.', 'Picture a place you like, or a walk that you know, and look at the small things.', 'You are not trying to sleep. You are only resting, and that is good for you too.'])
];
/* ---- the questions. many: more than one answer is fine ---- */
const WOKE = [['noise', 'A noise'], ['toilet', 'The toilet'], ['temp', 'Too hot or too cold'], ['dream', 'A dream or a worry'], ['ache', 'An ache'], ['someone', 'Someone else'], ['none', 'Nothing I know of']];
export const TALK = [
  { id: 'hard', say: 'Which part of the night is the hardest?', opts: [['fall', 'Falling asleep'], ['stay', 'Getting back to sleep'], ['early', 'Waking too early'], ['mix', 'A bit of everything']] },
  { id: 'nights', say: 'How many nights a week is it like that?', opts: [['1', 'One or two'], ['3', 'Three or four'], ['5', 'Five or more']] },
  { id: 'since', say: 'And how long has it been going on?', opts: [['new', 'Less than a month'], ['some', 'One to three months'], ['long', 'Longer than that']] },
  { id: 'woke', say: 'What tends to wake you?', many: 1, opts: WOKE },
  { id: 'awake', say: 'When you are awake, what do you usually do?', many: 1, opts: [['clock', 'Check the time'], ['phone', 'Look at my phone'], ['try', 'Try hard to sleep'], ['worry', 'Think about tomorrow'], ['inbed', 'Stay in bed for a long time'], ['up', 'Get up for a while']] },
  { id: 'day', say: 'Which of these are part of your day?', many: 1, opts: [['cup', 'Coffee or tea after lunch'], ['wine', 'Alcohol in the evening'], ['nap', 'Long or late naps'], ['meal', 'A big, late dinner'], ['screen', 'Screens in bed'], ['light', 'Not much daylight'], ['move', 'Not much movement'], ['nothing', 'None of these']] },
  { id: 'signs', say: 'One last question. Does any of this sound like you?', many: 1, opts: [['snore', 'Loud snoring'], ['gasp', 'Waking up gasping or choking'], ['legs', 'Legs that will not rest'], ['doze', 'Nodding off by day, or at the wheel'], ['twice', 'The toilet twice a night or more'], ['nothing', 'None of these']] }
];
export const MORNING = [
  { id: 'times', say: 'Good morning. How many times did you wake?', opts: [['0', 'Not at all'], ['1', 'Once'], ['2', 'Twice'], ['3', 'Three times or more']] },
  { id: 'woke', say: 'What woke you?', many: 1, unless: a => a.times === '0', opts: WOKE },
  { id: 'again', say: 'How was getting back to sleep?', unless: a => a.times === '0', opts: [['0', 'Easy'], ['1', 'It took a while'], ['2', 'It took very long'], ['3', 'I stayed awake']] },
  { id: 'day', say: 'Was any of this part of yesterday?', many: 1, opts: [['cup', 'Coffee or tea after lunch'], ['wine', 'Alcohol in the evening'], ['nap', 'A long or late nap'], ['meal', 'A big, late dinner'], ['stress', 'A stressful day'], ['move', 'Exercise or a long walk'], ['wind', 'Winding down before bed'], ['nothing', 'None of these']] },
  { id: 'feel', say: 'And how do you feel this morning?', opts: [['0', 'Rested'], ['1', 'All right'], ['2', 'Tired'], ['3', 'So sleepy I could nod off']] }
];
export const REPLY = { 0: 'How lovely. Whatever you did, keep it.', 1: 'All right is good enough. Have a gentle day.', 2: 'Thank you for telling me. Do nothing special today. The same bedtime, and no long nap.', 3: 'Please be kind to yourself today. And do not drive while you feel this sleepy.' };
/* ---- what she notices in the answers. text: what it may mean, tip: one thing to try, to: the page that helps. The first ones have the best evidence ---- */
export const NOTICE = {
  inbed: { text: 'You stay in bed for a long time while you are awake. Slowly, the bed learns to mean being awake.', tip: 'When you are wide awake, get up for a while, and go back when you feel sleepy.', to: 'company', src: 'aasm' },
  try: { text: 'You try hard to sleep. That is very human, and it is also what keeps sleep away.', tip: 'Trade trying for resting. Take a walk that you know, in your mind.', to: 'night', src: 'picture' },
  worry: { text: 'Your mind uses the quiet of the night to plan.', tip: 'Give it five minutes with pen and paper in the evening instead.', to: 'wind', src: 'list' },
  clock: { text: 'You check the time. It makes the mind count, and counting wakes you up.', tip: 'Turn the clock to the wall, and leave the time alone until morning.', to: 'clock', src: 'clock' },
  phone: { text: 'Your phone brings light, and other people, into the middle of your night.', tip: 'Use only the dark page here, and put the phone face down.', to: 'night', src: 'cardiff' },
  noise: { text: 'Sudden sounds reach you while you sleep.', tip: 'Try earplugs, or a soft and steady sound that covers them.', src: 'msd' },
  toilet: { text: 'Your bladder is one of the things that wakes you.', tip: 'Drink more of your water by day, and less in the last two hours before bed.', src: 'walker2' },
  temp: { text: 'Your room may be too warm or too cold for you.', tip: 'Keep the room cool, with a layer that you can push away.', src: 'walker' },
  dream: { text: 'Dreams or worries wake you, and then the mind is already running.', tip: 'Put tomorrow on paper before bed, so that less of it follows you.', to: 'wind', src: 'list' },
  ache: { text: 'Your body wakes you.', tip: 'Try the course for your neck, back or shoulders by day. And ask a doctor about pain that keeps waking you.', src: 'webmd' },
  someone: { text: 'Somebody else’s night becomes your night too.', tip: 'If you can, take turns. And rest without guilt when it is not yours.' },
  none: { text: 'Nothing clear wakes you, and that is very common. Short wakings are part of normal sleep.', tip: 'Work on the way back to sleep, and not on the waking.', to: 'normal', src: 'normal' },
  cup: { text: 'Coffee or tea after lunch can still be at work when you go to bed.', tip: 'Try stopping at around noon for two weeks.', to: 'cup', src: 'walker' },
  wine: { text: 'Alcohol makes you drowsy, but the sleep it brings is not good sleep.', tip: 'Try some evenings without it, and compare the nights.', to: 'cup', src: 'walker' },
  nap: { text: 'Long or late naps use up some of tonight’s sleepiness.', tip: 'Leave naps out for two weeks, above all after one o’clock.', src: 'walker' },
  screen: { text: 'Screens in bed keep the evening bright and busy.', tip: 'Let the last hour be dim. The wind-down can take the place of the screen.', to: 'wind', src: 'cardiff' },
  light: { text: 'Your days may be too dark for your body clock.', tip: 'Go outside in the morning, for about thirty minutes if you can.', to: 'day', src: 'walker2' },
  move: { text: 'Your days are mostly still. People with insomnia seem to sleep better when they move often.', tip: 'Walk, or do easy yoga, most days of the week.', to: 'day', src: 'bmj' },
  meal: { text: 'A big, late dinner keeps your body busy at night.', tip: 'Eat a little earlier, or a little lighter.', src: 'walker2' }
};
SRC2.msd = ['MSD Manual', 'Sleep hygiene', 'https://www.msdmanuals.com/professional/multimedia/table/sleep-hygiene']; SRC2.webmd = ['WebMD', 'Why do I keep waking up at night?', 'https://www.webmd.com/sleep-disorders/features/surprising-sleep-wreckers']; SRC2.nocturia = ['Sleep Foundation', 'Nocturia', 'https://sleepfoundation.org/sleep-disorders-problems/nocturia']; SRC2.harvard2 = ['Harvard Health', 'The big sleep problems', 'https://www.harvardhealth.org/healthy-aging-and-longevity/the-big-sleep-problems'];
// Things that a doctor should hear about. Said calmly, and always first.
export const DOCTOR = {
  doze: 'Nodding off by day, or at the wheel, needs a doctor soon. Please do not drive while you are sleepy.',
  breath: 'Loud snoring, or waking up gasping, can be a sign of sleep apnoea. It is common, and it can be treated. Please ask a doctor.',
  legs: 'Legs that will not rest at night can often be helped. Ask a doctor. Sometimes the cause is as simple as low iron.',
  twice: 'Going to the toilet twice a night or more is worth telling a doctor about.',
  long: 'You have had this on three nights a week or more, for over three months. Doctors call that long-term insomnia, and there is a good treatment for it without pills. It is called CBT-I. Ask a doctor about it.'
};
// What Sayo says between the pages.
export const WORDS = {
  hello: 'Hello. I am Sayo. I will keep you company, by day and by night.', talk: 'I would like to know your nights a little better. There are seven short questions, and no wrong answers.', notice: 'Thank you. Here is what I notice.', one: 'Choose one thing, and give it two weeks. Small is fine.', saved: 'I have made a note of it. You can let it go now.',
  dark: 'Hello. It is all right to be awake.', how: 'How is it right now?', still: 'Still awake? That is all right.', leave: 'If you feel wide awake, it can help to leave the bed for a little while.', sleepy: 'Good. Go gently back to bed.', doctor: 'There is something here that a doctor should hear about.'
};
/* ---- the night voice: scripts for the recordings that play in the dark. Each line, and the quiet after it in seconds ---- */
export const NIGHT = {
  soft: { name: 'Soft landing', tail: 240, lines: [['You are nearly there. There is nothing left to do.', 7], ['Let your head be heavy on the pillow.', 9], ['Let your shoulders be heavy.', 9], ['Let your hands be still.', 11], ['Let the bed hold all of you.', 13], ['Your breath can come and go by itself.', 15], ['You do not have to sleep. Resting is enough.', 19], ['If a thought comes, let it drift past, like a leaf on the water.', 23], ['And come back to the sound of the stream.', 28], ['Heavy, and warm.', 34], ['Only resting.', 42], ['I will be quiet now. The water will stay with you for a while.', 0]] },
  walk: { name: 'A walk you know', tail: 300, lines: [['Let us leave the day where it is, and take a walk that you know well.', 5], ['Choose an easy one. The way to a park you like, or a street from long ago.', 10], ['You are at your own front door. Notice the handle, and the light outside.', 12], ['Step out, and close the door behind you. There is no hurry at all.', 12], ['Which way do you turn?', 14], ['Look at the ground as you walk. Is it smooth, or rough? Dry, or a little wet?', 16], ['What is on your left? Look at it slowly.', 18], ['And what is on your right?', 18], ['Feel the air on your face. Is it cool, or warm?', 19], ['Keep walking, at an easy pace.', 23], ['There is a colour that you had forgotten. Notice where it is.', 25], ['If your mind goes somewhere else, that is fine. Go back to the last thing that you saw, and walk on from there.', 27], ['Somewhere near, there is a place to sit. Take your time getting there.', 32], ['What do you see from here?', 38], ['Walk on, if you like. Or stay.', 46], ['I will leave you to your walk.', 0]] },
  scan: { name: 'Letting the body rest', tail: 270, lines: [['Your body has carried you all day. Now the bed can carry it.', 6], ['We will go slowly from your feet to your face. There is nothing to tighten, and nothing to do well.', 7], ['Notice your feet. Let them fall a little to the sides.', 13], ['Let your calves sink.', 12], ['And your knees. They have nothing to hold now.', 13], ['Let your thighs be heavy, and warm.', 14], ['Let your hips spread into the bed.', 14], ['Your lower back can be soft. Let the bed come up to meet it.', 16], ['Let your belly be loose, and let the breath move it.', 17], ['Your chest rises, and falls, by itself.', 17], ['Let your hands open. Every finger can rest.', 16], ['Let your arms be long, and heavy.', 16], ['Let your shoulders slide away from your ears.', 18], ['Your neck is held. You can let go of your head.', 19], ['Unlock your jaw. Let there be a little space between your teeth.', 20], ['Let your tongue rest.', 20], ['Your eyes are heavy, and still.', 23], ['And your forehead is smooth.', 27], ['All of you, resting.', 38], ['Stay here. I will be quiet now.', 0]] },
  words: { name: 'Drifting pictures', tail: 240, lines: [['I will give you some simple things to picture, one at a time.', 4], ['See each one for a moment, and then let it go. They do not belong together, and there is nothing to remember.', 6]], end: 'You can keep the last picture. I will be quiet now.', gap: 9.5, times: 40,
    list: ['A wooden spoon.', 'A kite in the wind.', 'A small cloud.', 'A teapot.', 'A ladder.', 'A ripe pear.', 'A bright blue door.', 'A white feather.', 'A lighthouse.', 'A folded blanket.', 'A river stone.', 'An umbrella.', 'A lemon.', 'A paper boat.', 'A bicycle.', 'A candle.', 'An old map.', 'A sleeping cat.', 'A bowl of rice.', 'A hammock.', 'A wooden bridge.', 'A shirt button.', 'A sunflower.', 'A loaf of bread.', 'A little wooden canoe.', 'A seashell.', 'A straw hat.', 'A garden gate.', 'A piano.', 'A pine cone.', 'A red scarf.', 'A kettle on the stove.', 'A wheelbarrow full of leaves.', 'A cup of tea.', 'A garden swing.', 'A goldfish.', 'A warm pair of socks.', 'An orange.', 'A haystack.', 'A rowing boat.', 'A slow train.', 'A mitten.', 'A pumpkin.', 'A stepping stone.', 'A snail on a wall.', 'A basket.', 'A blackboard.', 'A plum tree.'] }
};
const spoken = o => o.flatMap(b => b.steps.map(s => s.say)).filter(Boolean);
// Every sentence that needs a small sound file of its own, and every sentence of the night recordings.
export const LINES2 = [...new Set([...Object.values(SLEEP).filter(s => !s.lie).flatMap(s => spoken(s.blocks)), ...spoken(LESSONS), ...[...TALK, ...MORNING].map(q => q.say), ...Object.values(REPLY), ...Object.values(NOTICE).flatMap(n => [n.text, n.tip]), ...Object.values(DOCTOR), ...Object.values(WORDS)])];
export const NIGHTLINES = [...new Set(Object.values(NIGHT).flatMap(n => [...n.lines.map(l => l[0]), ...(n.list || []), ...(n.end ? [n.end] : [])]))];
