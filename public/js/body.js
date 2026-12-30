// body.js: loads a trainer and puts skin, clothes and hair on the joints.
// Every joint rests without a turn of its own, so a joint's turn is simply how far that part has turned since the resting pose.
import * as T from 'three';
const K = { float32: Float32Array, int8: Int8Array, uint8: Uint8Array, int16: Int16Array, uint16: Uint16Array, uint32: Uint32Array };
// Browsers keep the trainers' files for a while. This stamp changes with the files, so that an old one is never mixed with a new page. node tools/people/stamp.mjs writes it.
const STAMP = 'd9f82389';
// Turns a small square table of numbers round, so that table times result leaves everything as it is.
function solve(M) { const n = M.length; if (!n) return null; const A = M.map((r, i) => [...r, ...r.map((_, j) => +(i === j))]); for (let i = 0; i < n; i++) { let p = i; for (let k = i + 1; k < n; k++) if (Math.abs(A[k][i]) > Math.abs(A[p][i])) p = k; [A[i], A[p]] = [A[p], A[i]]; const d = A[i][i]; A[i] = A[i].map(v => v / d); for (let k = 0; k < n; k++) if (k !== i) { const f = A[k][i]; A[k] = A[k].map((v, j) => v - f * A[i][j]); } } return A.map(r => r.slice(n)); }
// The trainer's file is sent packed, at less than half its size, to every browser that can unpack it.
const file = async name => { const zip = 'DecompressionStream' in globalThis, r = await fetch(`people/${name}.body${zip ? 'z' : ''}?${STAMP}`); if (!r.ok) throw new Error(name); return (zip ? new Response(r.body.pipeThrough(new DecompressionStream('gzip'))) : r).arrayBuffer(); };
// Skin lets light in: it goes on a little way round the body, and red goes furthest, so edges of light and shadow are soft and warm. The red channel of the roughness picture says where there is skin.
const swap = (s, a, b) => { if (a.test ? !a.test(s) : !s.includes(a)) console.warn('skin: the library has changed:', a); return s.replace(a, b); }, soften = (m, eyes) => {
  m.onBeforeCompile = s => { const C = T.ShaderChunk; let f = s.fragmentShader;
    f = swap(f, '#include <common>', '#include <common>\nfloat skinny = 0.;\nvec3 bleed( const in float s ) { return mix( vec3( s ), pow( vec3( max( s, 1e-4 ) ), vec3( .55, .95, 1.1 ) ), skinny ); }');
    f = swap(f, '#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nskinny = smoothstep( .2, .8, texelRoughness.r );');
    f = swap(f, '#include <lights_physical_pars_fragment>', swap(C.lights_physical_pars_fragment, 'reflectedLight.directDiffuse += irradiance *', 'vec3 far = vec3( .42, .20, .13 ) * skinny; reflectedLight.directDiffuse += saturate( ( dot( geometryNormal, directLight.direction ) + far ) / ( 1. + far ) ) * directLight.color *'));
    f = swap(f, '#include <lights_fragment_begin>', swap(C.lights_fragment_begin, /directLight\.color \*= \( directLight\.visible && receiveShadow \) \? (getShadow\( directionalShadowMap.*\)) : 1\.0;/, 'directLight.color *= ( directLight.visible && receiveShadow ) ? bleed( $1 ) : vec3( 1. );'));
    s.fragmentShader = f; if (eyes) look(s, eyes); }; m.customProgramCacheKey = () => eyes ? 'skin eyes' : 'skin'; return m; };
// Eyes that can turn. On the face they are only painted, so here the painted eye is taken away between the lids, and an eyeball is drawn there: the white, the iris, the shade of the upper lid and the light that shines in it.
// The lids stay with the skin, the eyeball stays where it is: when the skin comes down over it, she blinks. All places are in tenths of a millimetre, on her face held level. tools/emi/alive.py makes the three pictures from her own eyes.
const look = (s, e) => {
  Object.assign(s.uniforms, e.uniforms); let v = s.vertexShader, f = s.fragmentShader;
  v = swap(v, '#include <common>', '#include <common>\nvarying vec3 vLid; varying vec3 vBall;'); s.vertexShader = swap(v, '#include <morphtarget_vertex>', '#include <morphtarget_vertex>\nvLid = position; vBall = transformed;');
  f = swap(f, '#include <common>', `#include <common>
varying vec3 vLid; varying vec3 vBall; uniform sampler2D eLid, eWhite, eIris; uniform vec4 eAt; uniform vec2 eGaze; uniform float eShine, eShut; float eyeK = 0.; vec3 eyeGlow = vec3( 0. );
vec2 level( const in vec3 p ) { vec2 d = ( p.xy - eAt.xy ) * 1e4; return vec2( d.x * eAt.z - d.y * eAt.w, d.x * eAt.w + d.y * eAt.z ); }
vec2 strip( const in vec2 q ) { return vec2( ( q.x + 480. ) / 1024., ( q.y + 80. ) / 160. ); }`);
  f = swap(f, '#include <map_fragment>', `#include <map_fragment>
{ vec2 q = level( vLid ), b = level( vBall ), at = strip( q ); vec4 lid = texture2D( eLid, at ); bool in_ = at.x > 0. && at.x < 1. && at.y > 0. && at.y < 1. && vLid.z > .03; eyeK = in_ ? lid.r : 0.;
  vec3 c = b.x < 12. ? vec3( -326., 16., 64. ) : vec3( 349.5, 15., 63. ); const float R = 122.; vec2 p = ( b - c.xy ) / R; vec3 d = vec3( p, sqrt( max( .02, 1. - dot( p, p ) ) ) ); vec2 cg = cos( eGaze ), sg = sin( eGaze );
  d = vec3( d.x * cg.x - d.z * sg.x, d.y, d.x * sg.x + d.z * cg.x ); d = vec3( d.x, d.y * cg.y - d.z * sg.y, d.y * sg.y + d.z * cg.y ); vec2 i = d.xy * R / c.z; float r = length( i ); vec3 iris = texture2D( eIris, i / 2.6 + .5 ).rgb;
  vec3 col = mix( texture2D( eWhite, at ).rgb, iris * pow( lid.g, 2.2 ), smoothstep( 1.08, .94, r ) * step( 0., d.z ) ) * ( 1. - .9 * smoothstep( .55, .95, eShut ) ); diffuseColor.rgb = mix( diffuseColor.rgb, col, eyeK );
  float sh = texture2D( eLid, strip( b - vec2( sg.x, sg.y ) * R * .55 ) ).b; eyeGlow = vec3( 1., .93, .84 ) * sh * sh * eShine * ( 1. - smoothstep( .5, .9, eShut ) ) * eyeK * smoothstep( 1.1, .9, r ); }`);
  f = swap(f, '#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize( mix( normal, nonPerturbedNormal, eyeK ) );'); f = swap(f, 'skinny = smoothstep( .2, .8, texelRoughness.r );', 'skinny = smoothstep( .2, .8, texelRoughness.r ) * ( 1. - eyeK ); roughnessFactor = mix( roughnessFactor, .30, eyeK );');
  s.fragmentShader = swap(f, '#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += eyeGlow;');
};
// Sayo has two figures, one that sits and one that stands. Both have the same head, so they share its pictures. The one that stands has a picture more, for the cloth.
// Nagi has one picture for everything.
const MORE = { 'sayo-stand': { head: 'sayo', eyes: 'sayo', opacity: 'sayo', cloth: 'sayo-stand' }, nagi: { one: true } };
export const MOUTH = ['open', 'wide', 'round', 'shut'];
export async function loadBody(name) {
  const more = MORE[name] || {}, L = new T.TextureLoader(), get = async (f, colour) => { const t = await L.loadAsync(`people/${more[f.split('_')[0]] || name}-${f}.webp?${STAMP}`); if (colour) t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; return t; };
  const own = (f, colour) => more.one ? null : get(f, colour), [buf, bc, bn, br, hc, hn, hr, oc, cc, cn, cr] = await Promise.all([file(name), own('body_color', 1), own('body_normal'), own('body_rough'), get('head_color', 1), get('head_normal'), get('head_rough'), own('opacity_color', 1), ...(more.cloth ? [get('cloth_color', 1), get('cloth_normal'), get('cloth_rough')] : [])]);
  const n = new DataView(buf).getUint32(4, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n))), base = 8 + n, arr = ([o, c, t]) => new K[t](buf, base + o, c), bones = {}, rest = {}, parent = {}, list = [], parts = {};
  for (const [b, p, j] of head.bones) { const o = new T.Bone(); o.name = b; rest[b] = new T.Vector3(...j); parent[b] = p; bones[b] = o; list.push(o); if (p) { bones[p].add(o); o.position.copy(rest[b]).sub(rest[p]); } else o.position.copy(rest[b]); }
  const group = new T.Group(); group.add(bones.pelvis); group.updateMatrixWorld(true); const skel = new T.Skeleton(list);
  // One picture each for the body with its clothes, the head, and the fine hair.
  const made = (map, normalMap, roughnessMap, k, shine, eyes) => { const m = new T.MeshPhysicalMaterial({ map, normalMap, roughnessMap, roughness: 1, specularIntensity: head.soft ? shine : .45 }); m.normalScale.set(k, k); return head.soft ? soften(m, eyes) : m; };
  // Eyes of her own, for a face that has them: where they are, which way they look (right and up, in radians), and how much light shines in them
  let eyes = null; if (head.eyes) { const [eLid, eWhite, eIris] = await Promise.all([get('eyes_lids'), get('eyes_white', 1), get('eyes_iris', 1)]), a = head.eyes.roll * Math.PI / 180; for (const t of [eLid, eWhite, eIris]) t.wrapS = t.wrapT = T.ClampToEdgeWrapping; eyes = { roll: head.eyes.roll, at: new T.Vector3(...head.eyes.at, .10), gaze: new T.Vector2(), uniforms: { eLid: { value: eLid }, eWhite: { value: eWhite }, eIris: { value: eIris }, eAt: { value: new T.Vector4(...head.eyes.at, Math.cos(a), Math.sin(a)) }, eShine: { value: .9 }, eShut: { value: 0 } } }; eyes.uniforms.eGaze = { value: eyes.gaze }; }
  const hm = made(hc, hn, hr, .8, .36), mats = more.one ? { head: hm, body: hm } : { body: made(bc, bn, br, 1, .20), head: hm, ...(cc && { cloth: made(cc, cn, cr, .8, .36) }), opacity: new T.MeshPhysicalMaterial({ map: oc, roughness: head.soft ? .62 : .75, specularIntensity: head.soft ? .14 : .25, alphaTest: .4, alphaToCoverage: true, side: T.DoubleSide }) };
  if (head.parts.face) mats.face = eyes ? made(hc, hn, hr, .8, .36, eyes) : hm;
  // Lips, teeth and tongue, for those who speak: one small picture for all of them.
  if (head.parts.mouth) { const t = await L.loadAsync(`people/mouth.webp?${STAMP}`); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; mats.mouth = new T.MeshPhysicalMaterial({ map: t, roughness: .42, specularIntensity: .3, side: T.DoubleSide }); }
  for (const [k, d] of Object.entries(head.parts)) {
    // Places are stored as whole numbers of 1/25000 metre.
    const g = new T.BufferGeometry(), p = arr(d.pos), m = p.length / 4, q = new Float32Array(m * 3), at = (n, a, c, whole) => g.setAttribute(n, new T.BufferAttribute(a, c, whole)); for (let i = 0; i < m; i++) for (let j = 0; j < 3; j++) q[i * 3 + j] = p[i * 4 + j] / 25000 + (j === 1 ? 1 : 0);
    at('position', q, 3); at('normal', arr(d.nor), 4, true); at('uv', arr(d.uv), 2); at('skinIndex', arr(d.bi), 4); at('skinWeight', arr(d.bw), 4, true); g.setIndex(new T.BufferAttribute(arr(d.ix), 1));
    const names = ['blink', 'breath'].filter(x => d[x]); g.morphTargetsRelative = true; g.morphAttributes.position = names.map(x => { const a = arr(d[x]), f = new Float32Array(m * 3); for (let i = 0; i < m; i++) for (let j = 0; j < 3; j++) f[i * 3 + j] = a[i * 4 + j] / 32767 * .04; const t = new T.BufferAttribute(f, 3); t.name = x; return t; });
    // Shapes that keep the shoulders full when an arm hangs, goes out, goes overhead or reaches forward, and the hips when a leg folds. Each side has its own, since the two move apart from each other.
    for (const l of ['arm', 'leg']) if (d[l + 's']) { const ix = arr(d[l + 'sIx']), a = arr(d[l + 's']), c = a.length / ix.length; for (const s of ['L', 'R']) for (let j = 0; j < c / 3; j++) { const f = new Float32Array(m * 3); ix.forEach((v, i) => { if (q[v * 3] > 0 === (s === 'L')) for (let e = 0; e < 3; e++) f[v * 3 + e] = a[i * c + j * 3 + e] / 32767 * (d.far || .08); }); const t = new T.BufferAttribute(f, 3); t.name = l + s + j; names.push(t.name); g.morphAttributes.position.push(t); } }
    // The shapes of a mouth that speaks: open, wide, round and, for a face that smiles with its teeth showing, shut.
    if (d.mouth) { const ix = arr(d.mouthIx), a = arr(d.mouth), c = a.length / ix.length; MOUTH.slice(0, c / 3).forEach((x, j) => { const f = new Float32Array(m * 3); ix.forEach((v, i) => { for (let e = 0; e < 3; e++) f[v * 3 + e] = a[i * c + j * 3 + e] / 32767 * .08; }); const t = new T.BufferAttribute(f, 3); t.name = x; names.push(x); g.morphAttributes.position.push(t); }); }
    // The shapes of a face that can smile (head.faces), and how the skin turns with them.
    if (d.face) { const ix = arr(d.faceIx), a = arr(d.face), t = arr(d.faceN), c = a.length / ix.length, none = new T.BufferAttribute(new Float32Array(m * 3), 3), turn = names.map(() => none); head.faces.forEach((x, j) => { const f = new Float32Array(m * 3), n = new Float32Array(m * 3); ix.forEach((v, i) => { for (let e = 0; e < 3; e++) { f[v * 3 + e] = a[i * c + j * 3 + e] / 32767 * .04; n[v * 3 + e] = t[i * c + j * 3 + e] / 127; } }); names.push(x); g.morphAttributes.position.push(new T.BufferAttribute(f, 3)); turn.push(new T.BufferAttribute(n, 3)); }); g.morphAttributes.normal = turn; }
    const o = new T.SkinnedMesh(g, mats[k]); o.bind(skel, new T.Matrix4()); group.add(o); o.morphTargetDictionary = Object.fromEntries(names.map((x, i) => [x, i])); o.morphTargetInfluences = names.map(() => 0); o.frustumCulled = false; o.castShadow = o.receiveShadow = true; parts[k] = o;
  }
  // How thick this body is where it meets the mat: from the hip joint back to the seat, and the height of the hips above knees that stand on the mat.
  const deep = (part, y0, y1, x, way, from) => { const a = parts[part].geometry.attributes.position.array; let m = 0; for (let i = 0; i < a.length; i += 3) if (a[i + 1] > y0 && a[i + 1] < y1 && Math.abs(a[i]) < x) m = Math.max(m, (a[i + 2] - from) * way); return m; }, hip = rest.pelvis, knee = rest['lowerleg01.L'], thigh = rest['upperleg01.L'];
  const fit = head.seat ? {} : { back: deep('body', hip.y - .12, hip.y + .06, .16, -1, hip.z), kneel: deep('body', knee.y - .05, knee.y + .04, .2, 1, knee.z) * .9 + thigh.distanceTo(knee) - (thigh.z - hip.z) * -1 };
  const morph = (k, v) => { for (const o of Object.values(parts)) if (k in o.morphTargetDictionary) o.morphTargetInfluences[o.morphTargetDictionary[k]] = v; };
  // How much of each of those shapes a limb needs that points along d, seen from the chest or the hips, with x outwards. The shapes were made for the directions in armsAt and legsAt; the first of these is the resting pose, which needs none.
  const near = (a, b) => Math.exp(-((Math.acos(Math.min(1, Math.max(-1, a.x * b.x + a.y * b.y + a.z * b.z))) / .96) ** 2)), limb = l => { const dirs = (head[l + 'sAt'] || []).map(v => new T.Vector3(...v)), share = solve(dirs.map(a => dirs.map(b => near(a, b)))); return (s, d) => { if (!share) return; const f = dirs.map(v => near(v, d)); for (let j = 1; j < dirs.length; j++) { const w = f.reduce((t, x, i) => t + x * share[i][j], 0); morph(l + s + (j - 1), Math.abs(w) < .015 ? 0 : w); } }; }, arm = limb('arm'), leg = limb('leg');
  return { arm, leg, group, bones, rest, parent, parts, mats, morph, skel, skull: head.skull, seat: head.seat, roll: head.seat ? head.seat.roll : head.roll, tilt: head.tilt, high: head.high, fit, eyes, faces: head.faces };
}
