// room.js: draws the inn, the garden outside, and the trainer standing in it.
// The room is one still picture for wide screens and one for tall ones, painted from the very spot where the camera stands. The garden is a second picture, further away. The trainer is live.
import * as T from 'three';
import { loadBody } from './body.js';
import { figure } from './figure.js';
import { props } from './props.js';
import { P } from './poses.js';
const VIEWS = { wide: { z: 7, tx: Math.tan(19.5 * Math.PI / 180) * 2.2, ty: Math.tan(19.5 * Math.PI / 180) }, tall: { z: 8.4, tx: Math.tan(10.75 * Math.PI / 180), ty: Math.tan(10.75 * Math.PI / 180) * 21 / 9 } }, EYE = 1.15, MAT = 2.9;
export function makeRoom(canvas) {
  const gl = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); gl.toneMapping = T.AgXToneMapping; gl.toneMappingExposure = 1.42; gl.shadowMap.enabled = true; gl.shadowMap.type = T.VSMShadowMap; gl.autoClear = false; gl.setClearColor(0x1c130d); const mat = [new T.Plane(new T.Vector3(0, 1, 0), -.0078)]; // a body that presses into the mat is cut off at its surface
  const back = new T.Scene(), sc = new T.Scene(), cam = new T.PerspectiveCamera(), loader = new T.TextureLoader(), pics = {}, bodies = {}; let season = 'summer', kind = '', who = null, W = 1, H = 1, shiftX = 0, shiftY = 0, zoom = 1, want = [0, 0, 1], lit = null;
  const pic = u => pics[u] ||= loader.loadAsync(u).then(t => { t.colorSpace = T.NoColorSpace; t.generateMipmaps = false; t.minFilter = T.LinearFilter; return t; });
  // the garden, stirred by a light wind, with the room's picture over it
  const u = { garden: { value: null }, room: { value: null }, time: { value: 0 }, view: { value: new T.Vector4() }, scale: { value: new T.Vector2(1, 1) }, fade: { value: 0 }, dim: { value: 0 } };
  const plate = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, toneMapped: false, vertexShader: 'varying vec2 p; void main(){ p = position.xy; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: `
    uniform sampler2D garden, room; uniform vec2 scale; uniform float time, fade, dim; uniform vec4 view; varying vec2 p; // view: centre and half-size of what is seen, as a share of the picture
    void main() {
      vec2 q = view.xy + p * view.zw; vec4 r = texture2D(room, q * .5 + .5);
      vec2 g = q * scale; vec2 a = g; float high = smoothstep(-.35, .7, g.y);
      a.x += (sin(g.y * 9. + time * .9 + g.x * 5.) * .0016 + sin(g.x * 23. + time * 1.7) * .0008) * high; a.y += (sin(g.x * 13. - time * 1.1 + g.y * 4.) * .0014 + sin(g.y * 31. + time * 2.1) * .0006) * high;
      vec3 out_ = texture2D(garden, clamp(a, -1., 1.) * .5 + .5).rgb; vec3 c = mix(out_, r.rgb, r.a);
      c *= mix(1., .55, dim); gl_FragColor = vec4(c * fade, 1.); }` })); plate.frustumCulled = false; back.add(plate); const noCam = new T.Camera();
  // light: soft daylight from the window behind, warm light from the room in front
  const rim = new T.DirectionalLight(0xf2ffe2, 3.0); rim.position.set(-1.1, 3.4, -3.2); const rim2 = new T.DirectionalLight(0xfff0d2, 1.2); rim2.position.set(2.4, 2.2, -2.0); const key = new T.DirectionalLight(0xffecd6, 1.5); key.position.set(-1.5, 5.2, 2.6 + MAT); const front = new T.DirectionalLight(0xffe6cf, 1.9); front.position.set(-2.6, 2.3, 3.4); sc.add(front); const hemi = new T.HemisphereLight(0xfff1df, 0x8a5636, .45); sc.add(rim, rim2, key, hemi);
  for (const [l, r] of [[key, 1], [rim, 1]]) { l.target.position.set(0, .8, MAT); sc.add(l.target); if (l === rim) l.position.z += MAT; l.castShadow = true; l.shadow.mapSize.set(768, 768); l.shadow.normalBias = .02; l.shadow.bias = -.0003; l.shadow.radius = 9; l.shadow.blurSamples = 14; Object.assign(l.shadow.camera, { left: -1.5, right: 1.5, top: 1.9, bottom: -1.6, near: .5, far: 12 }); }
  const ground = new T.Mesh(new T.PlaneGeometry(6, 5), new T.ShadowMaterial({ opacity: .30, color: 0x1a0d06 })); ground.rotation.x = -Math.PI / 2; ground.position.set(0, .0085, MAT); ground.receiveShadow = true; sc.add(ground);
  // a soft darkness right under each foot
  const spot = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(0,0,0,.62)'); r.addColorStop(.45, 'rgba(0,0,0,.30)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new T.CanvasTexture(c); })(), feet = ['L', 'R'].map(s => { const m = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map: spot, transparent: true, depthWrite: false, toneMapped: false })); m.rotation.x = -Math.PI / 2; m.renderOrder = 1; sc.add(m); return m; });
  // the polished floor gives back a faint picture of the trainer
  const rt = new T.WebGLRenderTarget(8, 8, { samples: 0 }), fu = { map: { value: rt.texture }, px: { value: new T.Vector2() } }, shine = new T.Mesh(new T.PlaneGeometry(5, 3.4), new T.ShaderMaterial({ uniforms: fu, transparent: true, depthWrite: false, toneMapped: false, vertexShader: 'varying vec3 w; void main(){ vec4 q = modelMatrix * vec4(position, 1.); w = q.xyz; gl_Position = projectionMatrix * viewMatrix * q; }', fragmentShader: `
    uniform sampler2D map; uniform vec2 px; varying vec3 w; void main(){ vec2 s = gl_FragCoord.xy / px; float d = clamp((w.z - ${(MAT + .36).toFixed(2)}) / 2.6, 0., 1.), b = .0015 + d * .011; vec4 c = vec4(0.); for (int i = -3; i <= 3; i++) for (int j = -1; j <= 1; j++) c += texture2D(map, s + vec2(float(j) * b * .5, float(i) * b)); c /= 21.; gl_FragColor = vec4(c.rgb / max(c.a, .001), c.a * .30 * (1. - d * .55)); }` })); shine.rotation.x = -Math.PI / 2; shine.position.set(0, .002, MAT + .362 + 1.7); sc.add(shine);
  const things = props();
  async function light(s) { const b = await fetch(`room/env-${s}.bin`).then(r => r.arrayBuffer()), f = new Float32Array(b), n = 64, m = 32, d = new Float32Array(n * m * 4); for (let i = 0; i < n * m; i++) { d[i * 4] = f[i * 3]; d[i * 4 + 1] = f[i * 3 + 1]; d[i * 4 + 2] = f[i * 3 + 2]; d[i * 4 + 3] = 1; } const t = new T.DataTexture(d, n, m, T.RGBAFormat, T.FloatType); t.mapping = T.EquirectangularReflectionMapping; t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true; const p = new T.PMREMGenerator(gl), e = p.fromEquirectangular(t).texture; sc.environment = e; sc.environmentIntensity = 1.0; const a = s === 'autumn'; rim.color.set(a ? 0xffe0b0 : 0xf2ffe2); rim2.color.set(a ? 0xffd090 : 0xfff0d2); }
  const wantKind = () => W / H >= 1 ? 'wide' : 'tall';
  async function dress(s, k) { const [g, r] = await Promise.all([pic(`room/garden-${s}.webp`), pic(`room/${k}-${s}.webp`)]); if (s !== season || k !== wantKind()) return; u.garden.value = g; u.room.value = r; kind = k; frame(); }
  function frame() {
    const v = VIEWS[kind]; if (!v) return; const a = W / H, s = (kind === 'wide' ? Math.min(1, v.tx / v.ty / a) : Math.min(1, a / (v.tx / v.ty))) / zoom, ty = kind === 'wide' ? v.ty * s : v.tx * s / a, tx = ty * a;
    const cx = Math.max(tx - v.tx, Math.min(v.tx - tx, shiftX * tx)), cy = Math.max(ty - v.ty, Math.min(v.ty - ty, shiftY * ty)), n = .1; cam.position.set(0, EYE, v.z); cam.projectionMatrix.makePerspective((cx - tx) * n, (cx + tx) * n, (cy + ty) * n, (cy - ty) * n, n, 40); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    u.view.value.set(cx / v.tx, cy / v.ty, tx / v.tx, ty / v.ty); const far = v.z + 4, gh = Math.tan(.21) * 11; u.scale.value.set(v.tx * far / (gh * 2000 / 930), v.ty * far / gh);
  }
  function size() { W = innerWidth; H = innerHeight; const small = Math.min(W, H) < 600, r = Math.min(devicePixelRatio || 1, small ? 2 : 1.75, 3000 / Math.max(W, H)); gl.setPixelRatio(Math.max(1, r)); gl.setSize(W, H, false); const d = gl.getDrawingBufferSize(new T.Vector2()); fu.px.value.copy(d); rt.setSize(Math.round(d.x / 3), Math.round(d.y / 3)); if (wantKind() !== kind) dress(season, wantKind()); else frame(); }
  addEventListener('resize', size);
  // Once loaded, a trainer is kept. If the connection drops halfway, the next request tries again.
  const load = name => bodies[name] ||= loadBody(name).then(async b => { b.fig = figure(b); b.fig.learn(P.four); b.group.position.set(0, .007, MAT); await lit; try { await gl.compileAsync(b.group, cam, sc); } catch { /* then it is made ready at the first drawing */ } b.group.visible = false; sc.add(b.group); return b; }).catch(e => { delete bodies[name]; throw e; });
  async function trainer(name) { const b = await load(name); if (trainer.want !== name) return b; if (who && who !== b) who.group.visible = false; who = b; b.group.visible = true; b.group.add(things.all); return b; }
  size();
  return {
    gl, scene: sc, cam, uniforms: u, bodies,
    async season(s) { season = s; await Promise.all([dress(s, wantKind()), lit = light(s)]); }, ahead(n) { load(n).catch(() => {}); }, trainer(n) { trainer.want = n; return trainer(n); }, get who() { return who; },
    // where the trainer stands on the screen: sideways and up-and-down shares of half the screen, and how close
    look(x, y, z = 1) { want = [x, y, z]; }, snap() { [shiftX, shiftY, zoom] = want; frame(); }, dim(v) { u.dim.value = v; },
    draw(dt, time) {
      u.time.value = time; u.fade.value = Math.min(1, u.fade.value + (kind ? dt * .9 : 0)); const k = 1 - Math.exp(-dt * 2.6), d = [want[0] - shiftX, want[1] - shiftY, want[2] - zoom]; if (Math.abs(d[0]) + Math.abs(d[1]) + Math.abs(d[2]) > .0005) { shiftX += d[0] * k; shiftY += d[1] * k; zoom += d[2] * k; frame(); }
      gl.setRenderTarget(null); gl.clear(); if (!kind) return; gl.render(back, noCam); gl.clearDepth();
      if (who) {
        things.set(who.fig.info); const J = who.fig.info.P, k = kind === 'tall' ? .94 : 1; who.group.scale.setScalar(k); /* a touch smaller on a phone, so that wide arms fit */ ['L', 'R'].forEach((s, i) => { const a = J['foot.' + s], t = J['toes.' + s], m = feet[i], h = Math.max(0, Math.min(a.y, t.y) - .06); m.position.set((a.x + t.x) / 2 * k, .0095, (a.z + t.z) / 2 * k + MAT); m.rotation.z = Math.atan2(t.x - a.x, t.z - a.z); m.scale.set(.20 + h * .6, .36 + h * .6, 1); m.material.opacity = Math.max(0, 1 - h * 5) * .9; });
        // first the trainer upside down, for the floor
        const hide = [ground, shine, ...feet]; hide.forEach(o => o.visible = false); who.group.scale.y = -k; who.group.position.y = -.007; gl.clippingPlanes = []; gl.setRenderTarget(rt); gl.setClearColor(0, 0); gl.clear(); gl.shadowMap.autoUpdate = false; gl.render(sc, cam); gl.shadowMap.autoUpdate = true; gl.setRenderTarget(null); gl.setClearColor(0x1c130d, 1); who.group.scale.y = k; who.group.position.y = .007; hide.forEach(o => o.visible = true); gl.clippingPlanes = who.fig.info.o.low ? mat : [];
      }
      gl.render(sc, cam);
    }
  };
}
