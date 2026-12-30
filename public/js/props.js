// props.js: the resistance band and the piece of wall that some exercises need.
import * as T from 'three';
import { WALL } from './poses.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), clamp = v => Math.max(0, Math.min(1, v));
export function props() {
  // the band: a flat strip along a line of points, always turned towards the room
  const N = 40, WIDE = .017, geo = new T.BufferGeometry(), pos = new Float32Array(N * 6), nor = new Float32Array(N * 6), ix = []; for (let i = 0; i < N - 1; i++) ix.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
  geo.setAttribute('position', new T.BufferAttribute(pos, 3)); geo.setAttribute('normal', new T.BufferAttribute(nor, 3)); geo.setIndex(ix);
  const strip = new T.Mesh(geo, new T.MeshStandardMaterial({ color: 0xd4573a, roughness: .62, side: T.DoubleSide, transparent: true })); strip.frustumCulled = false; strip.castShadow = true;
  function lay(points) {
    const seg = [0]; for (let i = 1; i < points.length; i++) seg.push(seg[i - 1] + points[i].distanceTo(points[i - 1])); const L = seg.at(-1), at = []; let k = 0;
    for (let i = 0; i < N; i++) { const d = L * i / (N - 1); while (k < seg.length - 2 && seg[k + 1] < d) k++; at.push(points[k].clone().lerp(points[k + 1], clamp((d - seg[k]) / Math.max(1e-6, seg[k + 1] - seg[k])))); }
    for (let i = 0; i < N; i++) { const t = at[Math.min(N - 1, i + 1)].clone().sub(at[Math.max(0, i - 1)]).normalize(), flat = Math.abs(t.y) < .35 && at[i].y < .05, w = flat ? V(0, 0, 1) : V(-t.y, t.x, 0).normalize(), n = flat ? V(0, 1, 0) : V(0, 0, 1); for (const [j, s] of [[0, 1], [1, -1]]) { const o = (i * 2 + j) * 3; pos[o] = at[i].x + w.x * WIDE * s; pos[o + 1] = at[i].y + w.y * WIDE * s; pos[o + 2] = at[i].z + w.z * WIDE * s; nor[o] = n.x; nor[o + 1] = n.y; nor[o + 2] = n.z; } }
    geo.attributes.position.needsUpdate = geo.attributes.normal.needsUpdate = true;
  }
  // the wall: clay plaster between two cedar posts, like the ones in the room
  const wall = new T.Group(), mud = new T.MeshStandardMaterial({ map: plaster(), roughness: .95, transparent: true }), wood = new T.MeshStandardMaterial({ color: 0x7a4a2a, roughness: .6, transparent: true }), box = (w, h, d, x, y, z, m) => { const o = new T.Mesh(new T.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.receiveShadow = true; o.castShadow = true; wall.add(o); };
  box(1.0, 2.02, .06, 0, 1.03, .030, mud); for (const x of [-.55, .55]) box(.10, 2.10, .10, x, 1.05, .035, wood); box(1.2, .07, .10, 0, .035, .035, wood); box(1.2, .07, .10, 0, 2.085, .035, wood);
  const all = new T.Group(); all.add(strip, wall);
  return {
    all,
    set(info, tall) {
      const o = info.o, P = info.P, H = info.H, b = Math.max(o.bf, o.bh); strip.visible = b > .02; wall.visible = o.wall > .02;
      if (strip.visible) {
        const a = info.palm.L, c = info.palm.R; strip.material.opacity = clamp(b * 1.6 - .3); const tail = (p, s) => [p.clone().add(V(s * .014, -.085, .012)), p.clone().add(V(s * .006, -.03, .006)), p.clone()];
        if (o.bf >= o.bh) { const f = s => { const q = P['foot.' + s].clone().lerp(P['toes.' + s], .45), out = P['foot.' + s].clone().sub(P['foot.' + (s === 'L' ? 'R' : 'L')]).setY(0).normalize(); return [q.clone().addScaledVector(out, .052).setY(.012), q.clone().addScaledVector(out, -.03).setY(.004)]; }, l = f('L'), r = f('R'), by = (p, q, s) => { const near = clamp(1.25 - Math.hypot(p.x - q.x, p.z - q.z) / .22), out = P['foot.' + s].clone().sub(P['foot.' + (s === 'L' ? 'R' : 'L')]).setY(0).normalize(); return p.clone().lerp(q, .5).addScaledVector(out, .085 * near); }; lay([a.clone(), by(a, l[0], 'L'), l[0], l[1], r[1], r[0], by(c, r[0], 'R'), c.clone()]); }
        else { const m = a.clone().lerp(c, .5), sag = Math.max(0, .34 - a.distanceTo(c)) * .22; m.y -= sag; lay([...tail(a, 1), m, ...tail(c, -1).reverse()]); }
      }
      if (wall.visible) { const t = WALL.turn * Math.PI / 180, d = WALL.far * H + .004; wall.position.set(Math.sin(t) * d, 0, Math.cos(t) * d); wall.rotation.y = t; const k = clamp(o.wall * 1.5 - .4); mud.opacity = wood.opacity = k; mud.transparent = wood.transparent = k < .995; wall.traverse(m => { m.castShadow = k > .6; }); }
    }
  };
}
// Cherry petals that come down on the terrace: a few at a time, turning, each on a path of its own. Where they are follows from the time alone.
export function petals(n = 64) {
  const s = new T.Shape(); s.moveTo(0, 0); s.bezierCurveTo(.5, .25, .55, .8, .12, 1); s.lineTo(0, .88); s.lineTo(-.12, 1); s.bezierCurveTo(-.55, .8, -.5, .25, 0, 0); const g = new T.ShapeGeometry(s, 5), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, .35 * (p.getX(i) ** 2 + (p.getY(i) - .5) ** 2)); g.translate(0, -.5, 0); g.scale(.032, .032, .032); g.computeVertexNormals();
  const o = new T.InstancedMesh(g, new T.MeshStandardMaterial({ color: 0xf9d3da, emissive: 0xf4b9c6, emissiveIntensity: .3, roughness: .7, side: T.DoubleSide }), n), m = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), at = V(), one = V(1, 1, 1), r = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); }; o.frustumCulled = false;
  o.drift = t => { for (let i = 0; i < n; i++) { const speed = .15 + r(i, 1) * .13, long = 3.6 / speed + 5, w = (t + r(i, 2) * long) / long, turn = Math.floor(w), a = (w - turn) * long, id = i + turn * 57, y = 3.6 - a * speed, down = Math.max(0, y), k = Math.min(a, 3.6 / speed), sway = r(id, 3) * 6.3, rest = y > 0 ? 1 : 0; at.set((r(id, 4) - .46) * 8.6 - k * .035 + Math.sin(k * .9 + sway) * .16, .012 + down, .3 + r(id, 5) * 4.4 + Math.cos(k * .7 + sway) * .12); e.set(rest ? k * (1.1 + r(id, 6)) + sway : -Math.PI / 2, rest ? k * .8 + sway : 0, sway + (rest ? Math.sin(k * 1.3) : 0)); one.setScalar(y > 0 ? Math.min(1, a) : Math.max(0, 1 + y / speed / 5)); m.compose(at, q.setFromEuler(e), one); o.setMatrixAt(i, m); } o.instanceMatrix.needsUpdate = true; };
  return o;
}
// Where one lies: two tatami mats, a futon of plain cotton on them, and a quilt folded at its foot, on which the knees rest.
export function bed({ turn, high }) {
  const g = new T.Group(); let s = 11; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647, page = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; return t; };
  const weave = (base, dots) => page(256, 256, x => { x.fillStyle = base; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 256; i += 2) for (const h of [0, 1]) { x.fillStyle = `rgba(${rnd() > .5 ? '255,255,255' : '60,40,30'},${.02 + rnd() * .035})`; x.fillRect(h ? i : 0, h ? 0 : i, h ? 1 : 256, h ? 256 : 1); } if (dots) { x.fillStyle = dots; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { x.beginPath(); x.arc(32 + i * 64 + (j % 2) * 32, 32 + j * 64, 3, 0, 7); x.fill(); } } });
  // a soft block: rounded edges, and a top that is not quite even
  const soft = (w, h, d, r, map, rep, lump, seed = 0) => { const o = new T.BoxGeometry(w, h, d, 60, 8, 90), p = o.attributes.position, n = o.attributes.normal, uv = o.attributes.uv, hold = (v, m) => Math.max(-m, Math.min(m, v)); for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const side = Math.abs(n.getX(i)) > .5, c = V(hold(x, w / 2 - r), hold(y, h / 2 - r * .8), hold(z, d / 2 - r)), v = V(x - c.x, (y - c.y) / .8, z - c.z), l = v.length(); uv.setXY(i, (x + (side ? y : 0)) * rep, (z - (side ? 0 : y)) * rep); if (l > r) v.multiplyScalar(r / l); x = c.x + v.x; y = c.y + v.y * .8; z = c.z + v.z; const a = x * 9 + seed, b = z * 8 - seed; if (y > 0) y += lump * (Math.sin(a + b * .4) * Math.sin(b - a * .3) + .5 * Math.sin(a * 2.3 - b * 1.9) + .35 * Math.sin(b * 4.1 + a)); else { x += lump * .6 * Math.sin(b * 2.2); z += lump * .6 * Math.sin(a * 2.4); } p.setXYZ(i, x, y, z); } o.computeVertexNormals(); const m = new T.Mesh(o, new T.MeshStandardMaterial({ map, roughness: .93 })); m.castShadow = m.receiveShadow = true; return m; };
  const straw = page(512, 1024, x => { x.fillStyle = '#b9a873'; x.fillRect(0, 0, 512, 1024); for (let i = 0; i < 1024; i += 2) { x.fillStyle = `rgba(${rnd() > .5 ? '226,212,160' : '92,80,42'},${.06 + rnd() * .16})`; x.fillRect(0, i, 512, 1); } for (let i = 0; i < 512; i += 16) { x.fillStyle = 'rgba(84,72,38,.10)'; x.fillRect(i, 0, 1.5, 1024); } x.fillStyle = 'rgba(60,50,24,.55)'; x.fillRect(509, 0, 3, 1024); x.fillStyle = '#2d3a33'; x.fillRect(0, 0, 28, 1024); }), other = straw.clone(); other.repeat.x = -1; other.offset.x = 1;   // the dark borders are on the outer sides
  for (const i of [-1, 1]) { const m = new T.Mesh(new T.BoxGeometry(1.06, .03, 2.02), new T.MeshStandardMaterial({ map: i < 0 ? straw : other, roughness: .85 })); m.position.set(i * .531, .015, -.24); m.receiveShadow = m.castShadow = true; g.add(m); }
  const top = new T.Group(), cotton = weave('#e6dccb'), blue = weave('#566479', 'rgba(233,224,209,.65)'), mat = soft(1.0, high, 1.80, .030, cotton, 5, .0030); mat.position.set(0, high / 2, -.26); top.add(mat);
  for (const [y, z, w, d, k] of [[.022, -.50, .97, .50, 1], [.062, -.53, .94, .43, 4]]) { const q = soft(w, .046, d, .021, blue, 4, .0045, k); q.position.set(-.02, high + y, z); q.rotation.y = .02 * (k - 2); top.add(q); } top.position.y = .03; top.rotation.y = turn; g.add(top); return g;
}
function plaster() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#c2a375'; g.fillRect(0, 0, 256, 256); let s = 7; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  for (let i = 0; i < 2600; i++) { const v = rnd(); g.fillStyle = v > .5 ? `rgba(236,214,170,${.05 + rnd() * .12})` : `rgba(112,82,48,${.04 + rnd() * .10})`; g.fillRect(rnd() * 256, rnd() * 256, 1 + rnd() * 2.2, 1 + rnd() * 1.4); } for (let i = 0; i < 90; i++) { g.strokeStyle = `rgba(110,80,40,${.10 + rnd() * .16})`; g.lineWidth = .7; const x = rnd() * 256, y = rnd() * 256, a = rnd() * 6.3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * 7, y + Math.sin(a) * 7); g.stroke(); }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(1, 2); return t;
}
