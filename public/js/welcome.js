// welcome.js: what is said on the landing page. The three coaches sit together on the sofa. Whoever fits the time of day speaks first and suggests one thing; the other two are one tap away.
// who: the coach. say: her words, which are also spoken (tools/sound). go: the course or session that she suggests, or 'stretch' for the four easy poses.
export const COACHES = [['naomi', 'Naomi', 'Move and stretch', 'Neck, headaches, lower back, shoulders, yoga'], ['sayo', 'Sayo', 'Sleep and advice', 'Wind down, what wakes you, small lessons'], ['grace', 'Grace', 'Lie down and let go', 'Guided rest, stretches in bed, one quiet word']];
export const HELLO = {
  morning: [{ who: 'naomi', say: 'Good morning. Shall we loosen your neck?', go: 'neck' }, { who: 'naomi', say: 'Good morning. Shall we stretch a little?', go: 'stretch' }],
  day: [{ who: 'naomi', say: 'Good afternoon. Shall we ease your back?', go: 'back' }, { who: 'naomi', say: 'Good afternoon. Shall we loosen your shoulders?', go: 'shoulder' }],
  evening: [{ who: 'sayo', say: 'Good evening. Shall we wind down for tonight?', go: 'wind' }, { who: 'grace', say: 'Good evening. Shall we let go of the day?', go: 'tense' }],
  night: [{ who: 'grace', say: 'It is late. Lie down, and let me do the talking.', go: 'drift' }]
};
// Morning from five, afternoon from noon, evening from six, night from ten. Where there are two suggestions, they take turns from day to day.
export const partOf = d => (h => h < 5 || h > 21 ? 'night' : h < 12 ? 'morning' : h < 18 ? 'day' : 'evening')(d.getHours());
export const greeting = (d = new Date()) => { const l = HELLO[partOf(d)]; return l[Math.floor((d - d.getTimezoneOffset() * 6e4) / 864e5) % l.length]; };
// After dark the lamps are lit, and whoever lies awake finds the dark page at once.
export const lateIn = d => (h => h < 6 || h > 18)(d.getHours());
export const lineOf = who => Object.values(HELLO).flat().filter(h => h.who === who).map(h => h.say);
