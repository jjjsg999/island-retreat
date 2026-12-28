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
export const P = {
  stand: {},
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
  half: { face: 59 }, faceWall: { face: WALL.turn, wall: 1 }, pushOut: lean(10.5), pushIn: { ...lean(23.5), prt: -6 }, pushReach: { ...lean(8.5), prt: 17, cp: 7, hp: 3 }
};
// The same pose for the other side of the body.
export const mirror = p => { const o = {}; for (const [k, v] of Object.entries(p)) { if (/^[LR]/.test(k)) o[(k[0] === 'L' ? 'R' : 'L') + k.slice(1)] = k.slice(1) === 'x' ? -v : v; else o[k] = ['px', 'pyaw', 'pside', 'cyaw', 'cside', 'hyaw', 'hside', 'face'].includes(k) ? -v : v; } return o; };
// Shoulder rolls and arm circles go round without stopping: f gives the shape after so many seconds.
export const roll = (way, per = 4) => t => { const a = t / per * 2 * Math.PI * way; return { shr: 9 - 9 * Math.cos(a), prt: 12 * Math.sin(a) * -1 }; };
export const circle = (way, per = 3.4) => t => { const a = t / per * 2 * Math.PI * way, u = 88 + 17 * Math.cos(a), f = 4 + 17 * Math.sin(a); return { Lup: u, Rup: u, Lfwd: f, Rfwd: f, Lbend: 5, Rbend: 5, curl: 6 }; };
