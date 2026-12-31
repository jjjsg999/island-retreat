// poses.js: the shapes the trainer moves through. Numbers left out keep their standing value (see STAND in figure.js).
// Shapes that several poses share.
const reach = (s, fr, t, n, f, e) => Object.fromEntries([[s + 'to', 1], [s + 'fr', fr], ...[['t', t], ['n', n], ['f', f], ['e', e]].flatMap(([k, v]) => ['x', 'y', 'z'].map((a, i) => [s + k + a, v[i]]))]);
const both = (...a) => ({ ...reach('L', 2, ...a), ...reach('R', 2, ...a) });
// Where the wall stands: which way the trainer turns to face it, and how far from the middle of the mat, in body heights.
export const WALL = { turn: 118, far: .35 };
const grip = { curl: 58, bf: 1 }, hinge = { face: 38, pp: 36, pz: -.075, py: -.030, cp: 3, hp: -20 }, atWall = { face: WALL.turn, wall: 1, Lz: .140, Rz: -.010, Lout: 4, Rout: 10, curl: 3 };
// Elbows by the sides, forearms turned out by so many degrees, with a band between the hands.
const outward = a => { const s = Math.sin(a * Math.PI / 180), c = Math.cos(a * Math.PI / 180), v = [[.106 + .183 * s - .013 * c, -.196, .016 + .183 * c + .013 * s], [-c, 0, s], [s, 0, c], [.04, -1, 0]]; return { curl: 58, bh: 1, ...reach('L', 0, ...v), ...reach('R', 0, ...v) }; };
// The whole body leans at the wall as one straight line, so many degrees from upright.
const lean = a => { const r = a * Math.PI / 180; return { face: WALL.turn, wall: 1, Lz: -.07, Rz: -.07, curl: 3, spread: 2, pp: a, pz: Math.sin(r) * .478 - .07, py: (Math.cos(r) - 1) * .478, hp: -a * .35, Lout: 4, Rout: 4, Lheel: a * .5, Rheel: a * .5, ...both([.132, .752, WALL.far], [0, 0, 1], [-.10, 1, 0], [.75, -.75, -.25]) }; };
/* ---- on the mat, seen from the side: the trainer faces the right of the screen, and the words mean the trainer's own right and left ---- */
const floor = (t, e = [.35, -.1, -1], f = [-.05, 0, 1]) => both(t, [0, -1, 0], f, e);
const four = { low: 1, kneel: 1, prop: 1, face: 90, pp: 90, pz: -.055, hp: -6, Lx: .055, Rx: -.055, Lz: -.315, Rz: -.315, Ly: -.034, Ry: -.034, Lkp: -50, Rkp: -50, Lfp: 156, Rfp: 156, Lout: 0, Rout: 0, curl: -2, ...floor([.088, .011, .262]) };
// Lying on the back, knees bent, feet flat.
const back = { low: 1, lie: 1, face: 90, pp: -92, pz: .02, cp: -3, hp: 3, Lx: .06, Rx: -.06, Lz: .275, Rz: .275, Lkp: 88, Rkp: 88, Lout: 2, Rout: 2, curl: 0, ...floor([.155, .009, .02], [.6, .4, -.2], [.05, 0, 1]) };
// A knee drawn in towards the chest: s is the leg. The hands hold the shin just below the knee.
const drawn = s => ({ [s + 'x']: s === 'L' ? .058 : -.058, [s + 'z']: .012, [s + 'y']: .160, [s + 'kp']: 126, [s + 'fp']: 40 }), shin = (h, leg, y, x, z = .0398, n = [.651, .023, -.759], cu = -14) => ({ ...reach(h, leg === 'L' ? 4 : 5, [x, y, z], n, [-1, .12, 0], [1, .2, -.5]), [h + 'cu']: cu });
// On one side, facing the room, propped on a forearm, with the knees bent behind. side is how far the hips are turned to that side.
const onSide = { low: 1, curl: 2, Lx: -.314, Rx: -.335, Lz: -.25, Rz: -.25, Ly: -.022, Ry: .044, Lkn: -44, Rkn: 44, Lkp: -14, Rkp: -18, Lout: -140, Rout: 140, Lfs: -90, Rfs: 90, ...reach('L', 2, [.112, .011, .178], [0, -1, 0], [-.62, 0, .78], [0, -1, -.35]), ...reach('R', 3, [.115, .030, .012], [-.868, .285, -.405], [0, -.62, .78], [1, .25, -.35]) };
const mat = {
  four, back, backArch: { ...back, pp: -85, cp: -13, hp: 6 }, backFlat: { ...back, pp: -106, cp: 13, hp: 1, hy: .006 },
  kneeL: { ...back, ...drawn('L'), ...shin('L', 'L', -.074, .026), ...shin('R', 'L', -.106, .004, .0369, [.450, .465, -.763], 18), curl: 34 }, kneeR: { ...back, ...drawn('R'), ...shin('R', 'R', -.074, .026), ...shin('L', 'R', -.106, .004, .0369, [.450, .465, -.763], 18), curl: 34 },
  knees: { ...back, pp: -98, cp: 4, ...drawn('L'), ...drawn('R'), ...shin('L', 'L', -.080, .018, .0378, [.654, .137, -.744]), ...shin('R', 'R', -.080, .018, .0378, [.654, .137, -.744]), curl: 34 },
  bridge: { ...back, pp: -113, cp: 0, hp: 22, hy: .088, pz: -.002 },
  cat: { ...four, pp: 46, cp: 62, hp: 34, prt: 12, pz: -.050 }, cow: { ...four, pp: 113, cp: -45, hp: -28, prt: -8, pz: -.060 },
  // the right arm reaches forward and the left leg back
  bird: { ...four, ...reach('R', 2, [.100, .292, .660], [-1, 0, 0], [0, 0, 1], [.6, -.6, 0]), Lz: -.56, Ly: .232, Lkp: -88, Lfp: 84, hp: -10 },
  child: { ...four, kneel: 0, prop: 0, hy: .138, pz: -.285, pp: 84, cp: 22, hp: 10, Lx: .07, Rx: -.07, Lkn: 12, Rkn: 12, Lkp: 6, Rkp: 6, ...floor([.090, .011, .326], [.7, .7, -.3]) },
  sideDown: { ...onSide, hy: .100, px: -.072, pside: 80, cside: -29, hside: -4, Lkp: -4, Rkp: -9 }, sideUp: { ...onSide, hy: .160, px: -.100, pside: 67, cside: 0, hside: 0 },
  // standing, hands on the back of the hips
  hipsHeld: { face: 48, ...both([.052, .030, -.0797], [.384, .525, .760], [-.45, -.88, 0], [1, .1, -.8]), Lfr: 3, Rfr: 3, curl: 0 }, backBend: { face: 48, ...both([.052, .030, -.0797], [.384, .525, .760], [-.45, -.88, 0], [1, .1, -.8]), Lfr: 3, Rfr: 3, curl: 0, pp: -7, cp: -27, hp: -9, pz: .030 }
};
// ---- the seated mentor: she sits on her heels and faces the room. Her hands rest on her thighs unless a shape says otherwise ----
// Where a hand rests on a body was measured on that body, so that palm and fingers lie on what is under them. tools/emi/rest.cjs works out new places, and tests/touch.cjs measures them.
const laid = (l, ln, r, rn, f = [-.22, -.16, 1], e = [1, .05, -.55]) => ({ ...reach('L', 3, l, ln, f, e), ...reach('R', 3, r, rn, f, e) }), lap = () => laid([.052, .0173, .1445], [-.098, -.832, -.546], [.052, .0155, .1448], [-.155, -.910, -.384]), sit = { low: 1, own: .15, curl: 10, ...lap() }, still = { ...sit, own: 0 };
const up = { Lto: 0, Rto: 0 }, meets = { ...up, Lup: 38, Rup: 38, Lfwd: 50, Rfwd: 50, Lbend: 105, Rbend: 105, meet: 1, mx: .0125, my: -.112, mz: .135, point: 78 };
// a hand on the floor beside her, and one on the chest or the belly
const beside = s => reach(s, 2, [.215, .014, -.045], [0, -1, 0], [.55, 0, .85], [1, .1, -.8]), chest = s => reach(s, 0, [.012, -.1215, .1038], [-.03, .08, -1], [-1, .12, .10], [.9, -.5, .2]), belly = (s, y = -.285, z = .098, n = [.20, .16, -.97]) => reach(s, 0, [.010, y, z], n, [-1, -.05, .06], [1, -.35, -.2]), low_ = [.15, -.18, -.97];
const seat = {
  sit, still, sitIn: { ...sit, cp: -4, hp: -2, shr: 3 }, sitOut: { ...sit, cp: 3, hp: 5 },
  handsIn: { ...still, own: .1, ...chest('R'), ...belly('L', -.252, .0965, low_), cp: -3, hp: 0, shr: 2, curl: 8 }, handsOut: { ...still, own: .1, ...chest('R'), ...belly('L', -.252, .1045, low_), cp: 3, hp: 5, curl: 8 },
  sitTiltL: { ...still, hside: 27, hyaw: 2 }, sitTurnL: { ...still, hyaw: 46, hp: 1 }, sitNape: { ...still, hp: 27, cp: 5 },
  shrug: { ...still, shr: 20, hp: 3, curl: 64 }, drop: { ...still, shr: -3, hp: 4, cp: 2 }, fists: { ...still, curl: 78 },
  sitSideL: { ...still, ...beside('L'), Rto: 0, Rup: 172, Rfwd: 4, Rbend: 30, Rpalm: 30, cside: 23, hside: 7, cp: -1 },
  sitTwistL: { ...still, cyaw: 30, hyaw: 24, ...reach('R', 3, [-.034, .0071, .178], [-.632, -.683, .367], [-.55, -.16, 1], [1, -.25, .5]), ...reach('L', 2, [.170, .014, -.150], [0, -1, 0], [.8, 0, -.5], [.8, .1, -1]) },
  sitFold: { ...still, ...laid([.050, -.0090, .2055], [-.02, -.90, .30], [.050, -.0125, .2062], [.10, -.95, 0]), cp: 30, hp: 18 }, sitOpen: { ...still, cp: -13, hp: -12, prt: -11, ...reach('L', 2, [.165, .014, -.165], [0, -1, 0], [.45, 0, -.9], [.7, .1, -1]), ...reach('R', 2, [.165, .014, -.165], [0, -1, 0], [.45, 0, -.9], [.7, .1, -1]) },
  sitReach: { ...still, ...up, Lup: 168, Rup: 168, Lfwd: 10, Rfwd: 10, Lbend: 12, Rbend: 12, cp: -3, hp: -4 }, sitWide: { ...still, ...up, Lup: 84, Rup: 84, Lfwd: 14, Rfwd: 14, Lbend: 14, Rbend: 14, curl: 7, cp: -4, hp: -3 },
  sitPalms: { ...still, ...meets }, sitBow: { ...still, ...meets, cp: 16, hp: 13 }
};
// ---- the same mentor on her feet. Bare feet, soft knees, small and slow ----
const rise = { own: 0 }, turned = { own: 0, face: 34 }, apart = { own: 0, Lx: .125, Rx: -.125, Lout: 14, Rout: 14 }, steady = { Lup: 24, Rup: 24, Lfwd: 6, Rfwd: 6, Lbend: 14, Rbend: 14 };
const onFeet = {
  // for the guide who lies on her front: awake, with her eyes closed, and a nod
  lies: { own: 1 }, liesShut: { own: 1, shut: 1 }, liesNod: { own: 1, hp: 4 },
  rise, riseOut: { ...rise, hp: 4, cp: 1 }, riseIn: { ...rise, cp: -3, hp: -2, shr: 2 }, level: { own: 0 },
  // breathing, one hand on the chest and one on the belly
  restIn: { own: 0, ...chest('R'), ...belly('L'), cp: -3, shr: 2, curl: 8 }, restOut: { own: 0, ...chest('R'), ...belly('L', -.285, .107), cp: 3, hp: 5, curl: 8 },
  // the arms float up to the height of the shoulders, and sink again while the knees give a little
  floatUp: { own: 0, Lup: 80, Rup: 80, Lfwd: 82, Rfwd: 82, Lbend: 20, Rbend: 20, Lpalm: -20, Rpalm: -20, curl: 16, cp: -2 }, sinkDown: { own: 0, py: -.040, pz: -.022, pp: 7, cp: 1, hp: 2, Lup: 34, Rup: 34, Lfwd: 72, Rfwd: 72, Lbend: 62, Rbend: 62, curl: 14 },
  // the weight goes from one foot to the other, and the hands go with it as if they held something light and round
  apart, swayL: { ...apart, px: .060, py: -.034, cyaw: 16, hyaw: 12, hp: 3, curl: 14, ...reach('L', 0, [.070, -.110, .190], [-.25, -.1, -1], [-1, .28, 0], [1, -.7, .1]), ...reach('R', 0, [-.010, -.275, .165], [0, .5, -1], [-1, 0, .2], [1, -.6, 0]) },
  openUp: { ...apart, Lup: 80, Rup: 80, Lfwd: 22, Rfwd: 22, Lbend: 22, Rbend: 22, curl: 9, cp: -5, hp: -4 }, gather: { ...apart, py: -.022, pp: 4, pz: -.010, Lup: 64, Rup: 64, Lfwd: 66, Rfwd: 66, Lbend: 74, Rbend: 74, curl: 15, cp: 5, hp: 7 },
  // over to one side with one arm long
  leanL: { own: 0, Lx: .070, Rx: -.070, Rup: 170, Rfwd: 6, Rbend: 24, Rpalm: 26, Lup: 27, Lfwd: 16, Lbend: 10, cside: 22, pside: -4, px: -.030, hside: 7 },
  // up on the toes; down as if to a chair; a knee up, and the same leg long behind
  standBy: turned, toesUp: { ...turned, ...steady, py: .034, Lheel: 27, Rheel: 27 }, sitDown: { ...turned, py: -.125, pz: -.082, pp: 30, cp: 4, hp: -18, Lup: 64, Rup: 64, Lfwd: 84, Rfwd: 84, Lbend: 12, Rbend: 12, curl: 10 },
  stepL: { ...turned, ...steady, face: 52, px: -.030, Lx: .050, Ly: .170, Lz: .112, Lfp: 12, Lkn: 4 }, reachL: { ...turned, ...steady, face: 52, px: -.032, Lx: .050, Ly: .034, Lz: -.205, Lfp: 44, pp: 9, cp: -3, hp: -2 }
};
export const P = {
  stand: {}, ...seat, ...onFeet,
  // ---- deep breathing: hands low at the belly, arms float up and out ----
  breatheOut: { Lup: 15, Rup: 15, Lfwd: 46, Rfwd: 46, Lbend: 58, Rbend: 58, Lel: 8, Rel: 8, Lpalm: -62, Rpalm: -62, curl: 10 },
  breatheIn: { Lup: 60, Rup: 60, Lfwd: 30, Rfwd: 30, Lbend: 26, Rbend: 26, Lpalm: -46, Rpalm: -46, curl: 7, spread: 3, cp: -3, hp: -4 },
  // ---- half moon ----
  armsOut: { Lup: 92, Rup: 92, Lfwd: 4, Rfwd: 4, Lbend: 5, Rbend: 5, curl: 6, Lpalm: -20, Rpalm: -20, Lx: .03, Rx: -.03 },
  overhead: { Lup: 172, Rup: 172, Lfwd: 8, Rfwd: 8, Lbend: 6, Rbend: 6, meet: 1, mx: .0125, my: .300, mz: .012, point: 90, Lx: .03, Rx: -.03, cp: -1 },
  moonL: { Lup: 172, Rup: 172, Lfwd: 8, Rfwd: 8, Lbend: 6, Rbend: 6, meet: 1, mx: .0125, my: .300, mz: .012, point: 90, Lx: .03, Rx: -.03, px: -.040, pside: -5, cside: 28, hside: 4 },
  moonR: { Lup: 172, Rup: 172, Lfwd: 8, Rfwd: 8, Lbend: 6, Rbend: 6, meet: 1, mx: .0125, my: .300, mz: .012, point: 90, Lx: .03, Rx: -.03, px: .040, pside: 5, cside: -28, hside: -4 },
  // ---- warrior two: wide feet, one knee bends, arms level ----
  wide: { Lx: .255, Rx: -.255, Lout: 14, Rout: 14, Lup: 90, Rup: 90, Lfwd: 0, Rfwd: 0, Lbend: 4, Rbend: 4, curl: 5 },
  wideL: { Lx: .27, Rx: -.27, Lout: 86, Rout: 6, Lz: -.012, Rz: .012, Lup: 90, Rup: 90, Lfwd: 0, Rfwd: 0, Lbend: 4, Rbend: 4, curl: 5, hyaw: 68, pyaw: 8 },
  warriorL: { Lx: .27, Rx: -.27, Lout: 88, Rout: 4, Lz: -.012, Rz: .012, px: .102, py: -.105, pyaw: 14, cyaw: -10, Lup: 90, Rup: 90, Lfwd: 0, Rfwd: 0, Lbend: 4, Rbend: 4, curl: 4, hyaw: 72 },
  // ---- tree: the foot rests on the calf, never on the knee ----
  shift: { px: -.052, pside: 0, Lheel: 24, Lout: 26, Lx: .045, Rx: -.045, Rout: 4, Lup: 26, Rup: 26, Lbend: 12, Rbend: 12 },
  treeLow: { px: -.050, Lperch: 1, at: .60, Rx: -.045, Rout: 4, Lx: .045, Lup: 48, Rup: 48, Lbend: 14, Rbend: 14, Lfwd: 12, Rfwd: 12, curl: 8 },
  treePalms: { px: -.050, Lperch: 1, at: .60, Rx: -.045, Rout: 4, Lx: .045, Lup: 38, Rup: 38, Lfwd: 50, Rfwd: 50, Lbend: 105, Rbend: 105, meet: 1, mx: .0125, my: -.112, mz: .128, point: 78 },
  treeHigh: { px: -.050, Lperch: 1, at: .60, Rx: -.045, Rout: 4, Lx: .045, Lup: 172, Rup: 172, Lfwd: 8, Rfwd: 8, Lbend: 14, Rbend: 14, meet: 1, mx: .0125, my: .292, mz: .014, point: 90 },
  palms: { Lup: 38, Rup: 38, Lfwd: 50, Rfwd: 50, Lbend: 105, Rbend: 105, meet: 1, mx: .0125, my: -.112, mz: .128, point: 78 },
  bow: { Lup: 38, Rup: 38, Lfwd: 50, Rfwd: 50, Lbend: 105, Rbend: 105, meet: 1, mx: .0125, my: -.112, mz: .128, point: 78, pp: 9, cp: 12, hp: 13, pz: -.02 },
  // ---- desk courses ----
  turnL: { hyaw: 56, hp: 1 }, tiltL: { hside: 31, hyaw: 2 }, tuck: { tuck: 1, hp: 3 },
  // one hand on the head: reach(side, frame, place, palm faces, fingers point, elbow points)
  sideL: { hside: 30, hp: 2, ...reach('L', 1, [-.040, .078, .006], [.90, -.44, 0], [-.44, -.90, .08], [1, .42, .10]), Rup: 14, Rbend: 6 },
  napeL: { hp: 34, cp: 3, ...reach('L', 1, [.000, .094, -.040], [0, -.62, .78], [-.90, .34, .26], [1, .10, .42]) },
  holdFront: { ...reach('L', 1, [.002, .064, .070], [0, -.20, -1], [-1, .16, .02], [.80, -.60, .35]) },
  holdBack: { ...reach('L', 1, [.006, .080, -.056], [0, -.40, .92], [-.92, .36, .15], [1, .04, .16]) },
  holdSide: { ...reach('L', 1, [.053, .052, .006], [-1, -.05, 0], [-.10, 1, -.12], [1, -.42, .10]) },
  chest: { Lup: 40, Rup: 40, Lfwd: -26, Rfwd: -26, Lbend: 5, Rbend: 5, Lpalm: 30, Rpalm: 30, prt: -13, cp: -6, hp: -5, curl: 6 },
  // ---- band or bottles ----
  raiseLow: { ...grip, Lup: 12, Rup: 12, Lfwd: 24, Rfwd: 24, Lbend: 8, Rbend: 8 }, raiseHigh: { ...grip, Lup: 86, Rup: 86, Lfwd: 22, Rfwd: 22, Lbend: 12, Rbend: 12 },
  rowLow: { ...grip, ...hinge, Lup: 40, Rup: 40, Lfwd: 86, Rfwd: 86, Lbend: 8, Rbend: 8, prt: 5 }, rowHigh: { ...grip, ...hinge, Lup: 13, Rup: 13, Lfwd: 78, Rfwd: 78, Lbend: 104, Rbend: 104, prt: -11 },
  turnIn: outward(-6), turnOut: { ...outward(50), prt: -9, cp: -1 },
  // ---- stretches and wall work for the shoulders ----
  crossL: { Lup: 86, Lfwd: 128, Lbend: 8, prt: 2, curl: 8, ...reach('R', 0, [-.036, -.050, .137], [0, -.05, -1], [-.80, .60, 0], [.62, -.78, .25]) },
  slideLow: { ...atWall, pz: .077, ...both([.092, .800, WALL.far - .023], [-1, 0, .1], [0, 1, .10], [.28, -1, -.05]) }, slideHigh: { ...atWall, pz: .110, py: -.004, pp: 2, hp: -7, ...both([.112, 1.045, WALL.far - .023], [-1, 0, .1], [.06, 1, .10], [.45, -1, .05]) },
  ...mat,
  half: { face: 59 }, faceWall: { face: WALL.turn, wall: 1 }, pushOut: lean(10.5), pushIn: { ...lean(23.5), prt: -6 }, pushReach: { ...lean(8.5), prt: 17, cp: 7, hp: 3 }
};
// The same pose for the other side of the body.
export const mirror = p => { const o = {}; for (const [k, v] of Object.entries(p)) { if (/^[LR]/.test(k)) o[(k[0] === 'L' ? 'R' : 'L') + k.slice(1)] = k.slice(1) === 'x' ? -v : k.slice(1) === 'fr' && v > 3.5 ? 9 - v : v; else o[k] = ['px', 'pyaw', 'pside', 'cyaw', 'cside', 'hyaw', 'hside', 'face'].includes(k) ? -v : v; } return o; };
for (const [a, b] of [['stepL', 'stepR'], ['reachL', 'reachR']]) P[b] = { ...mirror(P[a]), face: P[a].face }; // the other leg, seen from the same side
// Shoulder rolls and arm circles go round without stopping: f gives the shape after so many seconds.
export const roll = (way, per = 4) => t => { const a = t / per * 2 * Math.PI * way; return { shr: 9 - 9 * Math.cos(a), prt: 12 * Math.sin(a) * -1 }; };
export const circle = (way, per = 3.4) => t => { const a = t / per * 2 * Math.PI * way, u = 88 + 17 * Math.cos(a), f = 4 + 17 * Math.sin(a); return { Lup: u, Rup: u, Lfwd: f, Rfwd: f, Lbend: 5, Rbend: 5, curl: 6 }; };
