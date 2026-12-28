// body.js: loads a trainer and puts skin, clothes and hair on the joints.
// Every joint rests without a turn of its own, so a joint's turn is simply how far that part has turned since the resting pose.
import * as T from 'three';
const K = { float32: Float32Array, int8: Int8Array, uint8: Uint8Array, int16: Int16Array, uint16: Uint16Array, uint32: Uint32Array };
// Browsers keep the trainers' files for a while. This stamp changes with the files, so that an old one is never mixed with a new page. node tools/people/stamp.mjs writes it.
const STAMP = 'a239a0e5';
export async function loadBody(name) {
  const L = new T.TextureLoader(), get = async (f, colour) => { const t = await L.loadAsync(`people/${name}-${f}.webp?${STAMP}`); if (colour) t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; return t; };
  const [buf, bc, bn, br, hc, hn, hr, oc] = await Promise.all([fetch(`people/${name}.body?${STAMP}`).then(r => r.arrayBuffer()), get('body_color', 1), get('body_normal'), get('body_rough'), get('head_color', 1), get('head_normal'), get('head_rough'), get('opacity_color', 1)]);
  const n = new DataView(buf).getUint32(4, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n))), base = 8 + n, arr = ([o, c, t]) => new K[t](buf, base + o, c), bones = {}, rest = {}, parent = {}, list = [], parts = {};
  for (const [b, p, j] of head.bones) { const o = new T.Bone(); o.name = b; rest[b] = new T.Vector3(...j); parent[b] = p; bones[b] = o; list.push(o); if (p) { bones[p].add(o); o.position.copy(rest[b]).sub(rest[p]); } else o.position.copy(rest[b]); }
  const group = new T.Group(); group.add(bones.pelvis); group.updateMatrixWorld(true); const skel = new T.Skeleton(list);
  // One picture each for the body with its clothes, the head, and the fine hair.
  const made = (map, normalMap, roughnessMap, k) => { const m = new T.MeshPhysicalMaterial({ map, normalMap, roughnessMap, roughness: 1, specularIntensity: .45 }); m.normalScale.set(k, k); return m; };
  const mats = { body: made(bc, bn, br, 1), head: made(hc, hn, hr, .8), opacity: new T.MeshPhysicalMaterial({ map: oc, roughness: .75, specularIntensity: .25, alphaTest: .4, alphaToCoverage: true, side: T.DoubleSide }) };
  for (const [k, d] of Object.entries(head.parts)) {
    // Places are stored as whole numbers of 1/25000 metre.
    const g = new T.BufferGeometry(), p = arr(d.pos), m = p.length / 4, q = new Float32Array(m * 3), at = (n, a, c, whole) => g.setAttribute(n, new T.BufferAttribute(a, c, whole)); for (let i = 0; i < m; i++) for (let j = 0; j < 3; j++) q[i * 3 + j] = p[i * 4 + j] / 25000 + (j === 1 ? 1 : 0);
    at('position', q, 3); at('normal', arr(d.nor), 4, true); at('uv', arr(d.uv), 2); at('skinIndex', arr(d.bi), 4); at('skinWeight', arr(d.bw), 4, true); g.setIndex(new T.BufferAttribute(arr(d.ix), 1));
    const names = ['blink', 'breath'].filter(x => d[x]); g.morphTargetsRelative = true; g.morphAttributes.position = names.map(x => { const a = arr(d[x]), f = new Float32Array(m * 3); for (let i = 0; i < m; i++) for (let j = 0; j < 3; j++) f[i * 3 + j] = a[i * 4 + j] / 32767 * .04; const t = new T.BufferAttribute(f, 3); t.name = x; return t; });
    const o = new T.SkinnedMesh(g, mats[k]); o.bind(skel, new T.Matrix4()); group.add(o); o.morphTargetDictionary = Object.fromEntries(names.map((x, i) => [x, i])); o.morphTargetInfluences = names.map(() => 0); o.frustumCulled = false; o.castShadow = o.receiveShadow = true; parts[k] = o;
  }
  // How thick this body is where it meets the mat: from the hip joint back to the seat, and the height of the hips above knees that stand on the mat.
  const deep = (part, y0, y1, x, way, from) => { const a = parts[part].geometry.attributes.position.array; let m = 0; for (let i = 0; i < a.length; i += 3) if (a[i + 1] > y0 && a[i + 1] < y1 && Math.abs(a[i]) < x) m = Math.max(m, (a[i + 2] - from) * way); return m; }, hip = rest.pelvis, knee = rest['lowerleg01.L'], thigh = rest['upperleg01.L'];
  const fit = { back: deep('body', hip.y - .12, hip.y + .06, .16, -1, hip.z), kneel: deep('body', knee.y - .05, knee.y + .04, .2, 1, knee.z) * .9 + thigh.distanceTo(knee) - (thigh.z - hip.z) * -1 };
  const morph = (k, v) => { for (const o of Object.values(parts)) if (k in o.morphTargetDictionary) o.morphTargetInfluences[o.morphTargetDictionary[k]] = v; };
  return { group, bones, rest, parent, parts, mats, morph, skel, skull: head.skull, tilt: head.tilt, high: head.high, fit };
}
