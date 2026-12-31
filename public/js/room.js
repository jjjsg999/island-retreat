// room.js: draws the inn, the garden outside, and the trainer standing in it.
// The room is one still picture for wide screens and one for tall ones, painted from the very spot where the camera stands. The garden is a second picture, further away. The trainer is live.
// The cherry terrace and the resting room are whole pictures, one by day and one after dark (OWN). Their fourth channel says where leaves and blossom may stir.
import * as T from 'three';
import { loadBody } from './body.js';
import { figure, lying, STAND } from './figure.js';
import { props, bed, petals } from './props.js';
import { P } from './poses.js';
import { lounge, SEATS } from './lounge.js';
const VIEWS = { wide: { z: 7, tx: Math.tan(19.5 * Math.PI / 180) * 2.2, ty: Math.tan(19.5 * Math.PI / 180) }, tall: { z: 8.4, tx: Math.tan(10.75 * Math.PI / 180), ty: Math.tan(10.75 * Math.PI / 180) * 21 / 9 } }, EYE = 1.15, MAT = 2.9;
// Where the guide lies who is on her front: on a futon, a little turned, so that her face looks at you.
const OWN = { terrace: { sun: 0xfff0d4, sun2: 0xdfe9ff, stir: 1.7, shine: .05, day: { rim: 3.6, rim2: 1.2, key: 1.35, front: 1.15, hemi: .22, env: .62 }, night: { rim: .26, front: .66 } }, rest: { sun: 0xf0ffd8, sun2: 0xf6ffe0, stir: 1.1, shine: .03, day: { rim: 2.9, rim2: 1.2, key: 1.05, front: 1.35, hemi: .34, env: .8 }, night: { rim: .12 } } };
// Beside the futon: for the guide who lies there, the camera comes close and down to the height of her eyes, right in front of her face. From there the room has a picture of its own (near-), out of focus as a lens would see it.
// eye: where the camera is. tx, ty, cy: half the width and height of that picture and how far its middle is above the eyes, as slopes. Then what is seen of it, half its height (on a phone half its width) and where its middle is: while she leads, and beside the menu
const NEAR = { wide: { eye: [.072, .497, 4.75], tx: .616, ty: .28, cy: -.04, lead: [.178, 0, .011], menu: [.200, -.40, .010] }, tall: { eye: [.068, .470, 4.75], tx: .1886, ty: .44, cy: -.135, lead: [.128, 0, .017], menu: [.158, 0, -.150] } };
const LIES = { at: [0, .082, .05], turn: .15, high: .066 };
export function makeRoom(canvas) {
  const gl = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); gl.toneMapping = T.AgXToneMapping; gl.toneMappingExposure = 1.42; gl.shadowMap.enabled = true; gl.shadowMap.type = T.VSMShadowMap; gl.autoClear = false; gl.setClearColor(0x1c130d); const mat = [new T.Plane(new T.Vector3(0, 1, 0), -.0078)]; // a body that presses into the mat is cut off at its surface
  const back = new T.Scene(), sc = new T.Scene(), cam = new T.PerspectiveCamera(), loader = new T.TextureLoader(), pics = {}, bodies = {}; let season = 'summer', kind = '', who = null, W = 1, H = 1, shiftX = 0, shiftY = 0, eye = new T.Vector3(), up = new T.Vector3(0, 1, 0), zoom = 1, close = 0, want = [0, 0, 1, 0], part = null, lit = null; const framing = () => NEAR[wantKind()][want[4] || 'lead'];
  const pic = u => pics[u] ||= loader.loadAsync(u).then(t => { t.colorSpace = T.NoColorSpace; t.generateMipmaps = false; t.minFilter = T.LinearFilter; return t; });
  // the garden, stirred by a light wind, with the room's picture over it
  const u = { garden: { value: null }, room: { value: null }, time: { value: 0 }, view: { value: new T.Vector4() }, scale: { value: new T.Vector2(1, 1) }, fade: { value: 0 }, dim: { value: 0 }, night: { value: 0 }, eve: { value: null }, own: { value: 0 }, lamp: { value: new T.Vector2() }, soft: { value: null }, view2: { value: new T.Vector4() }, low: { value: 0 } };
  const plate = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, toneMapped: false, vertexShader: 'varying vec2 p; void main(){ p = position.xy; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: `
    uniform sampler2D garden, room, eve, soft; uniform vec4 view2; uniform float low; uniform vec2 scale; uniform float time, fade, dim, night, own; uniform vec2 lamp; uniform vec4 view; varying vec2 p;
    vec3 beside() { vec2 b = view2.xy + p * view2.zw; float m = clamp(texture2D(soft, b * .5 + .5).a * 2. - 1., 0., 1.); b.x += (sin(b.y * 4. + time * .7 + b.x * 3.) * .0030 + sin(b.x * 9. + time * 1.3) * .0012) * m; b.y += (sin(b.x * 6. - time * .9 + b.y * 3.) * .0032 + sin(b.y * 11. + time * 1.5) * .0012) * m; return texture2D(soft, b * .5 + .5).rgb * mix(1., .60, smoothstep(.83, 1., night)) * mix(1., .55, dim); }
    // view: centre and half-size of what is seen, as a share of the picture
    void main() {
      if (low > .999) { gl_FragColor = vec4(beside() * fade, 1.); return; }
      vec2 q = view.xy + p * view.zw; vec4 r = texture2D(room, q * .5 + .5);
      if (own > .001) { // a place with a picture of its own for the day and one for the night
        float m = clamp(r.a * 2. - 1., 0., 1.) * own; vec2 b = q; b.x += (sin(q.y * 5. + time * .8 + q.x * 3.) * .0013 + sin(q.x * 17. + time * 1.6) * .0006) * m; b.y += (sin(q.x * 9. - time * 1. + q.y * 3.) * .0015 + sin(q.y * 21. + time * 1.9) * .0006) * m;
        vec3 c = mix(texture2D(room, b * .5 + .5).rgb, texture2D(eve, b * .5 + .5).rgb, smoothstep(0., .8, night)) * mix(1., .60, smoothstep(.83, 1., night)); c *= mix(1., .55, dim); if (low > .001) c = mix(c, beside(), low); gl_FragColor = vec4(c * fade, 1.); return; }
      vec2 g = q * scale; vec2 a = g; float high = smoothstep(-.35, .7, g.y);
      a.x += (sin(g.y * 9. + time * .9 + g.x * 5.) * .0016 + sin(g.x * 23. + time * 1.7) * .0008) * high; a.y += (sin(g.x * 13. - time * 1.1 + g.y * 4.) * .0014 + sin(g.y * 31. + time * 2.1) * .0006) * high;
      vec3 out_ = texture2D(garden, clamp(a, -1., 1.) * .5 + .5).rgb; vec3 c = mix(out_, r.rgb, r.a);
      if (night > .001) { // after dark: a paper lantern lights the room, and the garden is blue
        vec2 l = (q - lamp) * vec2(1.15, .95); float glow = exp(-dot(l, l) * 1.9), wide = exp(-dot(l, l) * .55); vec3 wood = mix(r.rgb, vec3(dot(r.rgb, vec3(.3, .55, .15))) * vec3(1.12, 1., .84), .42), in_ = pow(wood, vec3(1.12)) * (vec3(.070, .062, .078) + vec3(.92, .60, .33) * glow * .80 + vec3(.40, .26, .16) * wide * .55);
        vec3 far = pow(out_, vec3(1.35)) * vec3(.055, .095, .19); c = mix(c, mix(far, in_, r.a), night); }
      c *= mix(1., .55, dim); if (low > .001) c = mix(c, beside(), low); gl_FragColor = vec4(c * fade, 1.); }` })); plate.frustumCulled = false; back.add(plate); const noCam = new T.Camera();
  // light: soft daylight from the window behind, warm light from the room in front
  const rim = new T.DirectionalLight(0xf2ffe2, 3.0); rim.position.set(-1.1, 3.4, -3.2); const rim2 = new T.DirectionalLight(0xfff0d2, 1.2); rim2.position.set(2.4, 2.2, -2.0); const key = new T.DirectionalLight(0xffecd6, 1.5); key.position.set(-1.5, 5.2, 2.6 + MAT); const front = new T.DirectionalLight(0xffe6cf, 1.9); front.position.set(-2.6, 2.3, 3.4); sc.add(front); const hemi = new T.HemisphereLight(0xfff1df, 0x8a5636, .45); sc.add(rim, rim2, key, hemi);
  for (const [l, r] of [[key, 1], [rim, 1]]) { l.target.position.set(0, .8, MAT); sc.add(l.target); if (l === rim) l.position.z += MAT; l.castShadow = true; l.shadow.mapSize.set(768, 768); l.shadow.normalBias = .02; l.shadow.bias = -.0003; l.shadow.radius = 9; l.shadow.blurSamples = 14; Object.assign(l.shadow.camera, { left: -1.5, right: 1.5, top: 1.9, bottom: -1.6, near: .5, far: 12 }); }
  const ground = new T.Mesh(new T.PlaneGeometry(6, 5), new T.ShadowMaterial({ opacity: .30, color: 0x1a0d06 })); ground.rotation.x = -Math.PI / 2; ground.position.set(0, .0085, MAT); ground.receiveShadow = true; sc.add(ground);
  // the lantern: a small floor lamp of paper and cedar, lit in the evening
  const lantern = new T.Group(), paper = new T.MeshBasicMaterial({ color: 0xffc98a, toneMapped: false, transparent: true }), cedar = new T.MeshStandardMaterial({ color: 0x3a2114, roughness: .7 }), lampLight = new T.PointLight(0xffa35c, 0, 5, 1.5); {
    const c = document.createElement('canvas'); c.width = 64; c.height = 128; const g = c.getContext('2d'), k = g.createRadialGradient(32, 74, 4, 32, 70, 74); k.addColorStop(0, '#fff3d6'); k.addColorStop(.45, '#ffcf8f'); k.addColorStop(1, '#c9792f'); g.fillStyle = k; g.fillRect(0, 0, 64, 128); paper.map = new T.CanvasTexture(c); paper.map.colorSpace = T.SRGBColorSpace; paper.color.set(0xffffff);
    const box = (w, h, d, x, y, z, m) => { const o = new T.Mesh(new T.BoxGeometry(w, h, d), m); o.position.set(x, y, z); lantern.add(o); }; box(.19, .30, .19, 0, .20, 0, paper); for (const x of [-1, 1]) for (const z of [-1, 1]) box(.014, .37, .014, x * .098, .185, z * .098, cedar); for (const y of [.052, .20, .352]) for (const z of [-1, 1]) { box(.20, .011, .009, 0, y, z * .098, cedar); box(.009, .011, .20, z * .098, y, 0, cedar); } box(.012, .30, .006, 0, .20, .097, cedar);
    lampLight.position.set(0, .26, .16); lantern.add(lampLight); lantern.position.set(.66, .008, MAT - .16); lantern.rotation.y = -.42; lantern.visible = false; sc.add(lantern); }
  let night = 0, dusk = 0, aim = 0; const DAY = { rim: 3, rim2: 1.2, key: 1.5, front: 1.9, hemi: .45, env: 1 }, EVE = { rim: .20, rim2: .08, key: .26, front: .74, hemi: .13, env: .12 }, warm = [new T.Color(0xf2ffe2), new T.Color(0x8fa9e6), new T.Color(0xffe6cf), new T.Color(0xffb57a)], sunny = new T.Color(0xf2ffe2);
  let DAYS = DAY, NIGHT = EVE, fall = null;
  function evening(k) { const m = n => DAYS[n] + (NIGHT[n] - DAYS[n]) * k; rim.intensity = m('rim'); rim2.intensity = m('rim2'); const g = party ? .83 : 1; /* the wall of the sofa gives light back */ key.intensity = m('key') * g; front.intensity = m('front') * g; hemi.intensity = m('hemi'); sc.environmentIntensity = m('env'); rim.color.copy(sunny).lerp(warm[1], k); front.color.copy(warm[2]).lerp(warm[3], k); lampLight.intensity = 2.3 * k; paper.opacity = Math.min(1, k * 1.6); lantern.visible = k > .02; u.night.value = k; if (fall) fall.material.emissiveIntensity = .32 * (1 - k); }
  const lampAt = new T.Vector3(); function findLamp() { lampAt.set(lantern.position.x, .22, lantern.position.z).applyMatrix4(cam.matrixWorldInverse).applyMatrix4(cam.projectionMatrix); const v = u.view.value; u.lamp.value.set(v.x + lampAt.x * v.z, v.y + lampAt.y * v.w); }
  // a soft darkness right under each foot
  const spot = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(0,0,0,.62)'); r.addColorStop(.45, 'rgba(0,0,0,.30)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new T.CanvasTexture(c); })(), feet = ['L', 'R'].map(s => { const m = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map: spot, transparent: true, depthWrite: false, toneMapped: false })); m.rotation.x = -Math.PI / 2; m.renderOrder = 1; sc.add(m); return m; });
  // the polished floor gives back a faint picture of the trainer
  const rt = new T.WebGLRenderTarget(8, 8, { samples: 0 }), fu = { map: { value: rt.texture }, px: { value: new T.Vector2() }, gloss: { value: .30 } }, shine = new T.Mesh(new T.PlaneGeometry(5, 3.4), new T.ShaderMaterial({ uniforms: fu, transparent: true, depthWrite: false, toneMapped: false, vertexShader: 'varying vec3 w; void main(){ vec4 q = modelMatrix * vec4(position, 1.); w = q.xyz; gl_Position = projectionMatrix * viewMatrix * q; }', fragmentShader: `
    uniform sampler2D map; uniform vec2 px; uniform float gloss; varying vec3 w; void main(){ vec2 s = gl_FragCoord.xy / px; float d = clamp((w.z - ${(MAT + .36).toFixed(2)}) / 2.6, 0., 1.), b = .0015 + d * .011; vec4 c = vec4(0.); for (int i = -3; i <= 3; i++) for (int j = -1; j <= 1; j++) c += texture2D(map, s + vec2(float(j) * b * .5, float(i) * b)); c /= 21.; gl_FragColor = vec4(c.rgb / max(c.a, .001), c.a * gloss * (1. - d * .55)); }` })); shine.rotation.x = -Math.PI / 2; shine.position.set(0, .002, MAT + .362 + 1.7); sc.add(shine);
  const things = props(); fall = petals(); fall.visible = false; sc.add(fall);
  async function light(s) { const b = await fetch(`room/env-${s}.bin`).then(r => r.arrayBuffer()), f = new Float32Array(b), n = 64, m = 32, d = new Float32Array(n * m * 4); for (let i = 0; i < n * m; i++) { d[i * 4] = f[i * 3]; d[i * 4 + 1] = f[i * 3 + 1]; d[i * 4 + 2] = f[i * 3 + 2]; d[i * 4 + 3] = 1; } const t = new T.DataTexture(d, n, m, T.RGBAFormat, T.FloatType); t.mapping = T.EquirectangularReflectionMapping; t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true; const p = new T.PMREMGenerator(gl), e = p.fromEquirectangular(t).texture; sc.environment = e; if (s !== season) return; const a = s === 'autumn', o = OWN[s]; sunny.set(o ? o.sun : a ? 0xffe0b0 : 0xf2ffe2); rim2.color.set(o ? o.sun2 : a ? 0xffd090 : 0xfff0d2); DAYS = o ? o.day : DAY; NIGHT = o ? { ...EVE, ...o.night } : EVE; fu.gloss.value = o ? o.shine : .30; fall.visible = s === 'terrace'; evening(dusk); }
  const wantKind = () => W / H >= 1 ? 'wide' : 'tall';
  // Of a place with pictures of its own, only the one for this time of day is loaded, and the other when the light changes.
  const hour = v => v > .4 ? 'night' : 'day'; let has = '';
  async function lightTo(v, now) { // the light changes when the picture for it is here
    const s = season, k = wantKind(); if (OWN[s] && kind === k && has === `${s} ${k}`) { const t = await pic(`room/${s}-${k}-${hour(v)}.webp`).catch(() => null); if (night !== v || season !== s || kind !== k) return; if (t) (hour(v) === 'night' ? u.eve : u.room).value = t; } aim = v; if (now) evening(dusk = v);
  }
  // the picture that is seen from beside the futon. Without it, the room's own picture is moved to fit
  let besides = ''; async function beside() { const s = season, k = wantKind(), f = `${s}-${k}`; if (besides === f) return; besides = f; const t = await pic(`room/near-${f}.webp`).catch(() => null); if (besides === f) { u.soft.value = t; frame(); } }
  async function dress(s, k) {
    if (want[3]) beside();
    if (OWN[s]) { const h = hour(night), t = await pic(`room/${s}-${k}-${h}.webp`); if (s !== season || k !== wantKind()) return; u.room.value = u.eve.value = t; u.own.value = OWN[s].stir; has = `${s} ${k}`; kind = k; frame(); if (hour(night) !== h) lightTo(night, true); else { aim = night; evening(dusk = night); } return; }
    has = ''; const [g, r] = await Promise.all([pic(`room/garden-${s}.webp`), pic(`room/${k}-${s}.webp`)]); if (s !== season || k !== wantKind()) return; u.garden.value = g; u.room.value = r; u.own.value = 0; kind = k; frame(); }
  function frame() {
    const v = VIEWS[kind]; if (!v) return; arrange(); part ||= [...framing()]; const a = W / H, s = (kind === 'wide' ? Math.min(1, v.tx / v.ty / a) : Math.min(1, a / (v.tx / v.ty))) / zoom, ty = kind === 'wide' ? v.ty * s : v.tx * s / a, tx = ty * a;
    let cx = Math.max(tx - v.tx, Math.min(v.tx - tx, shiftX * tx)), cy = Math.max(ty - v.ty, Math.min(v.ty - ty, shiftY * ty)), X = tx, Y = ty; const n = .1; cam.position.set(0, EYE, v.z);
    if (close > .0005) { // on the way to her side, or there
      const N = NEAR[kind], half = kind === 'wide' ? part[0] * Math.min(1, N.tx / N.ty / a) : part[0] * Math.min(1, a / (N.tx / N.ty)) / a, ny = Math.min(half, N.ty), nx = ny * a, mix = (p, q) => p + (q - p) * close; cam.position.set(mix(0, N.eye[0]), mix(EYE, N.eye[1]), mix(v.z, N.eye[2])); Y = Math.exp(mix(Math.log(ty), Math.log(ny))); X = Y * a;
      cx = mix(cx, Math.max(nx - N.tx, Math.min(N.tx - nx, part[1] * nx))); cy = mix(cy, Math.max(N.cy + ny - N.ty, Math.min(N.cy + N.ty - ny, part[2])));
      const e = cam.position, g = e.z / N.eye[2]; u.view2.value.set(((e.x - N.eye[0]) / N.eye[2] + cx * g) / N.tx, ((e.y - N.eye[1]) / N.eye[2] + cy * g - N.cy) / N.ty, X * g / N.tx, Y * g / N.ty);
    }
    const t = Math.max(0, Math.min(1, (close - .5) / .45)); u.low.value = u.soft.value ? t * t * (3 - 2 * t) : 0;
    cam.projectionMatrix.makePerspective((cx - X) * n, (cx + X) * n, (cy + Y) * n, (cy - Y) * n, n, 40); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    // from another place, the picture is moved as its window wall would move
    const e = cam.position, g = e.z / v.z; u.view.value.set((e.x / v.z + cx * g) / v.tx, ((e.y - EYE) / v.z + cy * g) / v.ty, X * g / v.tx, Y * g / v.ty); const far = v.z + 4, gh = Math.tan(.21) * 11; u.scale.value.set(v.tx * far / (gh * 2000 / 930), v.ty * far / gh);
  }
  // A slow television, or an old phone, gets a slightly coarser picture before it gets a jerky one. Counted over 48 pictures at a time, so that one pause while something loads changes nothing
  let fine = 1, late = 0, seen = 0; const steady = dt => { if (dt > .046) late++; if (++seen < 48) return; if (late > 38 && fine > .6 && !navigator.webdriver) { fine *= .84; size(); } late = seen = 0; };
  function size() { W = innerWidth; H = innerHeight; const small = Math.min(W, H) < 600, r = Math.min(devicePixelRatio || 1, small ? 2 : 1.75, 3000 / Math.max(W, H)); gl.setPixelRatio(Math.max(1, r) * fine); gl.setSize(W, H, false); const d = gl.getDrawingBufferSize(new T.Vector2()); fu.px.value.copy(d); rt.setSize(Math.round(d.x / 3), Math.round(d.y / 3)); if (wantKind() !== kind) dress(season, wantKind()); else frame(); }
  addEventListener('resize', size);
  // Once loaded, a trainer is kept. If the connection drops halfway, the next request tries again.
  const load = name => bodies[name] ||= loadBody(name).then(async b => { b.fig = b.seat?.lies ? lying(b) : figure(b); if (b.seat?.lies) b.fig.set(STAND); else if (b.seat) b.fig.set({ ...STAND, ...P.sit }); else b.fig.learn(P.four); b.group.position.set(0, .007, MAT); if (b.seat?.lies) { const inner = new T.Group(); inner.add(...b.group.children); inner.position.set(...LIES.at); inner.rotation.y = LIES.turn; b.group.add(inner, bed(LIES)); b.inner = inner; } await lit; try { await gl.compileAsync(b.group, cam, sc); } catch { /* then it is made ready at the first drawing */ } b.group.visible = false; sc.add(b.group); return b; }).catch(e => { delete bodies[name]; throw e; });
  async function trainer(name) { const b = await load(name); if (trainer.want !== name) return b; if (who && who !== b) who.group.visible = false; who = b; b.group.visible = !party; b.group.add(things.all); return b; }
  // ---- the lounge: several people at once, on the sofa. Whoever is there already is shown, the others when they have come ----
  let party = null, sofa = null, beat = 0; const PLACE = { wide: { x: .62, z: 2.02 }, tall: { x: 0, z: 1.75 } }, seat = c => { const p = PLACE[kind] || PLACE.wide, s = SEATS[c.name], g = c.b.group; g.position.set(p.x + s.x, .009, p.z + s.z); g.rotation.y = s.turn * Math.PI / 180; g.scale.setScalar(1); }, arrange = () => { if (!party) return; const p = PLACE[kind] || PLACE.wide; sofa.place(p.x, p.z, kind === 'wide'); lantern.position.set(...(kind === 'wide' ? [p.x - 1.26, .008, p.z + .34] : [.74, .008, p.z + .92])); party.forEach(seat); };
  function wideShade(on) { for (const l of [key, rim]) { Object.assign(l.shadow.camera, on ? { left: -2.6, right: 2.6, top: 2.3, bottom: -2.2 } : { left: -1.5, right: 1.5, top: 1.9, bottom: -1.6 }); l.shadow.mapSize.setScalar(on ? 1024 : 768); l.shadow.map?.dispose(); l.shadow.map = null; l.shadow.camera.updateProjectionMatrix(); } gl.shadowMap.autoUpdate = !on; gl.shadowMap.needsUpdate = true; }
  function gather(names) { // names: who sits there now, or nothing: then the one trainer has the room again
    if (!names) { if (!party) return; party.forEach(c => { const g = c.b.group; g.visible = false; g.position.set(0, .007, MAT); g.rotation.y = 0; }); party = null; sofa.group.visible = false; lantern.position.set(.66, .008, MAT - .16); wideShade(false); feet.forEach(m => m.visible = true); evening(dusk); if (who) who.group.visible = true; return; }
    if (!sofa) { sofa = lounge(spot); sc.add(sofa.group); } if (!party) { wideShade(true); if (who) who.group.visible = false; feet.forEach(m => m.visible = false); shine.visible = false; sofa.group.visible = true; }
    party = names.map(name => ({ name, b: bodies[name].ready })); party.forEach(c => c.b.group.visible = true); arrange(); evening(dusk); beat = 0; return party;
  }
  size();
  return {
    // The lounge. bring: fetches a figure. gather: puts those who are named on the sofa, with nobody named the sofa goes. viewerOf: where the person who watches is, seen from one of them
    bring: n => load(n).then(b => (bodies[n].ready = b, b)), gather, get party() { return party; }, viewerOf(c) { const g = c.b.group; return new T.Vector3().copy(cam.position).sub(g.position).applyAxisAngle(up, -g.rotation.y); },
    // whom a tap at (x, y) meets, as shares of the screen from -1 to 1
    meets(x, y) { if (!party) return null; cam.updateMatrixWorld(); const ray = new T.Raycaster(); ray.setFromCamera(new T.Vector2(x, y), cam); let best = null, far = 1e9; const at = new T.Vector3(), box = new T.Box3(); for (const c of party) { const p = c.b.group.position; box.min.set(p.x - .25, 0, p.z - .30); box.max.set(p.x + .25, 1.38, p.z + .55); if (ray.ray.intersectBox(box, at)) { const d = at.distanceTo(cam.position) + Math.abs(at.x - p.x); if (d < far) { far = d; best = c.name; } } } return best; },
    gl, scene: sc, cam, uniforms: u, bodies,
    async season(s) { season = s; await Promise.all([dress(s, wantKind()), lit = light(s)]); }, ahead(n) { load(n).catch(() => {}); }, trainer(n) { trainer.want = n; return trainer(n); }, get who() { return who; },
    // where the trainer stands on the screen: sideways and up-and-down shares of half the screen, and how close
    // where the person who watches is, seen from the trainer
    viewer() { if (!who) return null; eye.copy(cam.position).sub(who.group.position).divideScalar(who.group.scale.x); return who.inner ? eye.sub(who.inner.position).applyAxisAngle(up, -who.inner.rotation.y) : eye; },
    look(x, y, z = 1, near = '') { want = [x, y, z, near ? 1 : 0, near || want[4]]; if (near) beside(); }, snap() { [shiftX, shiftY, zoom, close] = want; part = [...framing()]; frame(); }, dim(v) { u.dim.value = v; }, night(v, now) { night = v; if (OWN[season]) lightTo(v, now); else { aim = v; if (now) evening(dusk = v); } },
    draw(dt, time) {
      steady(dt);
      u.time.value = time; u.fade.value = Math.min(1, u.fade.value + (kind ? dt * .9 : 0)); const k = 1 - Math.exp(-dt * 2.6), d = [want[0] - shiftX, want[1] - shiftY, want[2] - zoom, want[3] - close, ...framing().map((x, i) => x - part[i])]; if (d.reduce((a, x) => a + Math.abs(x), 0) > .0005) { shiftX += d[0] * k; shiftY += d[1] * k; zoom += d[2] * k; close += d[3] * k; for (let i = 0; i < 3; i++) part[i] += d[4 + i] * (close < .02 ? 1 : k); frame(); }
      if (Math.abs(aim - dusk) > .002) evening(dusk += (aim - dusk) * (1 - Math.exp(-dt * 1.4))); if (dusk > .001) { cam.updateMatrixWorld(); findLamp(); }
      if (fall.visible) fall.drift(time); gl.setRenderTarget(null); gl.clear(); if (!kind) return; gl.render(back, noCam); gl.clearDepth();
      if (party) { if (beat++ % 3 === 0) gl.shadowMap.needsUpdate = true; sofa.feet(party); gl.clippingPlanes = []; } // nobody walks about: the shadows follow at a third of the pace
      else if (who) {
        things.set(who.fig.info); const J = who.fig.info.P, k = kind === 'tall' ? .94 : 1; who.group.scale.setScalar(k); /* a touch smaller on a phone, so that wide arms fit */ shine.visible = !who.seat?.lies; if (who.seat?.lies) feet.forEach(m => m.material.opacity = 0); else ['L', 'R'].forEach((s, i) => { const a = J['foot.' + s], t = J['toes.' + s], m = feet[i], h = Math.max(0, Math.min(a.y, t.y) - .06); m.position.set((a.x + t.x) / 2 * k, .0095, (a.z + t.z) / 2 * k + MAT); m.rotation.z = Math.atan2(t.x - a.x, t.z - a.z); m.scale.set(.20 + h * .6, .36 + h * .6, 1); m.material.opacity = Math.max(0, 1 - h * 5) * .9; if (who.seat) { m.position.set(0, .0095, MAT + (i ? -.16 : .15) * k); m.rotation.z = 0; m.scale.set(.62, .66, 1); m.material.opacity = .8; } });
        // first the trainer upside down, for the floor
        const hide = [ground, shine, ...feet, ...(fall.visible ? [fall] : [])]; hide.forEach(o => o.visible = false); who.group.scale.y = -k; who.group.position.y = -.007; gl.clippingPlanes = []; gl.setRenderTarget(rt); gl.setClearColor(0, 0); gl.clear(); gl.shadowMap.autoUpdate = false; gl.render(sc, cam); gl.shadowMap.autoUpdate = true; gl.setRenderTarget(null); gl.setClearColor(0x1c130d, 1); who.group.scale.y = k; who.group.position.y = .007; hide.forEach(o => o.visible = o !== shine || !who.seat?.lies); gl.clippingPlanes = who.fig.info.o.low ? mat : [];
      }
      gl.render(sc, cam);
    }
  };
}
