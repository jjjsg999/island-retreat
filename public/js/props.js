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
function plaster() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#c2a375'; g.fillRect(0, 0, 256, 256); let s = 7; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  for (let i = 0; i < 2600; i++) { const v = rnd(); g.fillStyle = v > .5 ? `rgba(236,214,170,${.05 + rnd() * .12})` : `rgba(112,82,48,${.04 + rnd() * .10})`; g.fillRect(rnd() * 256, rnd() * 256, 1 + rnd() * 2.2, 1 + rnd() * 1.4); } for (let i = 0; i < 90; i++) { g.strokeStyle = `rgba(110,80,40,${.10 + rnd() * .16})`; g.lineWidth = .7; const x = rnd() * 256, y = rnd() * 256, a = rnd() * 6.3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * 7, y + Math.sin(a) * 7); g.stroke(); }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(1, 2); return t;
}
