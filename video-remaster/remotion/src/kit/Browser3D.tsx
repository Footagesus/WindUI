// A 3D browser window: a thick dark shell, the captured page (glowing like a screen, scrollable),
// and editorial marks drawn onto the glass: multiply highlighter sweeps, underlines, hand-drawn ink
// circles and a spotlight dim. A real extruded cursor floats above the page and casts its shadow on it.
import React, {useMemo, useRef} from 'react';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {useAnim, useProbe} from './clock';
import {tex} from './assets';
import {DEG, Move, clamp, inOut, snap, springAt, track} from './motion';
import {DropShadow, Pose} from './Card';

type Rect = [number, number, number, number]; // page px: x, y, w, h

export type Mark =
  | {kind: 'hl'; rect: Rect; at: number; dur?: number; color?: string}
  | {kind: 'under'; rect: Rect; at: number; dur?: number; color?: string}
  | {kind: 'circle'; rect: Rect; at: number; dur?: number; color?: string; width?: number; seed?: number}
  | {kind: 'dim'; rect: Rect; at: number; dur?: number; amount?: number; out?: number}
  /** A rubber-stamp impression in page space (scrolls and clips with the page). rect = the unrotated impression box. */
  | {kind: 'ink'; rect: Rect; at: number; tex: string; angle?: number; color?: string};

const VERT = `
varying vec2 vUv; varying vec3 vLocal;
void main() { vUv = uv; vLocal = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;

// every mark clips itself to the visible page window (uClip = local y range of the page in the mark's frame)
const CLIP = `uniform vec2 uClip; varying vec3 vLocal;`;
const CLIP_TEST = `if (vLocal.y < uClip.x || vLocal.y > uClip.y) discard;`;

const HL_FRAG = `
uniform sampler2D uStroke; uniform vec3 uColor; uniform float uProg; ${CLIP}
varying vec2 vUv;
void main() {
  ${CLIP_TEST}
  float s = texture2D(uStroke, vUv).r;
  float edge = uProg * 1.08 - 0.04;
  float rev = smoothstep(edge + 0.03, edge - 0.03, vUv.x);
  float a = s * rev;
  // multiply: dst * (1 - a + a * color)
  gl_FragColor = vec4(uColor * a, a);
}`;

const UNDER_FRAG = `
uniform sampler2D uStroke; uniform vec3 uColor; uniform float uProg; ${CLIP}
varying vec2 vUv;
void main() {
  ${CLIP_TEST}
  float s = texture2D(uStroke, vUv).r;
  float edge = uProg * 1.08 - 0.04;
  float a = s * smoothstep(edge + 0.03, edge - 0.03, vUv.x) * 0.95;
  gl_FragColor = vec4(uColor, a);
}`;

// hand-drawn ellipse: a slightly spiralling stroke that overshoots its start, drawn on over time
const CIRCLE_FRAG = `
uniform vec3 uColor; uniform float uProg; uniform vec2 uSize; uniform vec2 uRad; uniform float uWidth; uniform float uSeed;
uniform sampler2D uGrain; ${CLIP}
varying vec2 vUv;
const float TAU = 6.2831853;
void main() {
  ${CLIP_TEST}
  vec2 q = (vUv - 0.5) * uSize;          // px from the centre
  vec2 n = q / uRad;
  float th = atan(n.y, n.x);
  float rho = length(n);
  float th0 = 2.55 + uSeed;              // start at the upper left, like a right-handed pen
  float total = TAU * 1.12;
  float drawn = uProg * total;
  float a = 0.0;
  for (int k = 0; k < 2; k++) {
    float ph = mod(th0 - th, TAU) + TAU * float(k);  // clockwise from the start
    if (ph > drawn || ph > total) continue;
    float rk = 1.0 + 0.055 * (ph / TAU) + 0.018 * sin(3.0 * ph + uSeed * 7.0);
    float taper = 0.55 + 0.45 * sin(3.14159 * clamp(ph / total, 0.0, 1.0));
    float w = uWidth * taper;
    float d = abs(rho - rk) * min(uRad.x, uRad.y);
    a = max(a, smoothstep(w * 0.5 + 1.2, w * 0.5 - 1.2, d));
  }
  float g = texture2D(uGrain, vUv * uSize / 380.0).r;
  a *= 0.82 + 0.25 * g;
  gl_FragColor = vec4(uColor * (0.9 + 0.1 * g), clamp(a, 0.0, 1.0));
}`;

// stamp ink: wet and dense at contact, then it soaks in and the grain breaks it up. The quad stays page-aligned
// (so the window clip works); the impression is rotated inside it.
const INK_FRAG = `
uniform sampler2D uMap; uniform sampler2D uGrain; uniform float uAge; uniform vec3 uColor; uniform float uOpacity;
uniform vec2 uQuad; uniform vec2 uSize; uniform float uAng; ${CLIP}
varying vec2 vUv;
void main() {
  ${CLIP_TEST}
  vec2 p = (vUv - 0.5) * uQuad;
  float c = cos(-uAng), s = sin(-uAng);
  vec2 r = vec2(c * p.x - s * p.y, s * p.x + c * p.y);
  vec2 uv = r / uSize + 0.5;
  if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) discard;
  vec4 st = texture2D(uMap, uv);
  float g = texture2D(uGrain, uv * 3.0).r;
  float wet = exp(-uAge * 5.0);
  float a = st.a * mix(0.78 + 0.22 * g, 1.0, wet) * uOpacity;
  vec3 col = mix(uColor * (0.82 + 0.3 * g), uColor * 1.08, wet);
  if (a < 0.01) discard;
  gl_FragColor = vec4(col, a);
}`;

const DIM_FRAG = `
uniform vec4 uRect; uniform float uAmt; uniform vec2 uSize; ${CLIP}
varying vec2 vUv;
void main() {
  ${CLIP_TEST}
  vec2 p = vUv * uSize;                  // px from the bottom left of the visible page
  vec2 c = uRect.xy + uRect.zw * 0.5;
  vec2 d = abs(p - c) - uRect.zw * 0.5;
  float sd = length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - 14.0;
  float out_ = smoothstep(-6.0, 30.0, sd);
  gl_FragColor = vec4(0.0, 0.0, 0.0, uAmt * out_);
}`;

export type Browser3DProps = {
  id: string;
  w: number;
  /** Visible page height in page px. */
  viewH?: number;
  /** Page scroll in page px from the top: [start, moves]. */
  scroll?: [number, Move[]];
  pose?: (t: number) => Pose;
  marks?: Mark[];
  cursor?: {path: [number[], Move[]]; clicks?: number[]; show?: [number, number]};
  thick?: number;
  shadow?: number;
  glow?: number;
  /** Things that live on the browser (stamps, stickers): its local frame, the page surface at z = 0.4. */
  children?: React.ReactNode;
};

const PAGES: Record<string, {w: number; h: number}> = {};
export function pageSize(id: string) {
  if (!PAGES[id]) {
    const img = tex(`page_${id}.jpg`).image as {width: number; height: number};
    PAGES[id] = {w: img.width, h: img.height};
  }
  return PAGES[id];
}

/** Cursor arrow outline (px, y down), tip at the origin. */
const ARROW: [number, number][] = [[0, 0], [0, 22], [5.5, 17], [9.5, 26], [13, 24.5], [9, 15.5], [16, 15.5]];

export const Browser3D: React.FC<Browser3DProps> = ({id, w, viewH, scroll, pose, marks = [], cursor, thick = 26, shadow = 1, glow = 0.85, children}) => {
  const g = useRef<THREE.Group>(null);
  const page = pageSize(id);
  const k = w / page.w; // world units per page px
  const vH = viewH ?? Math.min(page.h, page.w * 0.625);
  const pageWH = vH * k;
  const chromeTex = tex(`chrome_${id}.jpg`);
  const cimg = chromeTex.image as {width: number; height: number};
  const chromeH = (w * cimg.height) / cimg.width;
  const border = Math.max(6, w * 0.006);
  const totalH = chromeH + pageWH;
  const yTop = totalH / 2 - chromeH; // local y of the page's top edge
  const S = useMemo(() => (scroll ? track(scroll[0], scroll[1]) : () => [0]), [scroll]);

  const pageTex = useMemo(() => {
    const t = tex(`page_${id}.jpg`, {clone: true});
    t.repeat.set(1, vH / page.h);
    t.offset.set(0, 1 - vH / page.h);
    return t;
  }, [id, vH]);
  const mats = useMemo(() => ({
    shell: new THREE.MeshPhysicalMaterial({color: '#141417', roughness: 0.42, metalness: 0.2, clearcoat: 0.5, clearcoatRoughness: 0.3, envMapIntensity: 0.8}),
    page: new THREE.MeshPhysicalMaterial({map: pageTex, emissive: new THREE.Color('#ffffff'), emissiveMap: pageTex, emissiveIntensity: glow,
      roughness: 0.35, clearcoat: 0.6, clearcoatRoughness: 0.12, envMapIntensity: 0.25, color: '#9a9a9a'}),
    chrome: new THREE.MeshPhysicalMaterial({map: chromeTex, emissive: new THREE.Color('#ffffff'), emissiveMap: chromeTex, emissiveIntensity: glow * 0.9,
      roughness: 0.4, clearcoat: 0.4, envMapIntensity: 0.2, color: '#8a8a8a'}),
  }), [pageTex, chromeTex, glow]);
  const shellGeo = useMemo(() => new RoundedBoxGeometry(w + border * 2, totalH + border * 2, thick, 4, Math.min(18, border * 2)), [w, totalH, thick]);

  // marks: one mesh each, in the page's scrolling frame
  const clip = useMemo(() => new THREE.Vector2(), []);
  const markObjs = useMemo(() => marks.map((m, i) => {
    const [x, y, mw, mh] = m.rect;
    let mat: THREE.ShaderMaterial;
    let geoW = mw * k, geoH = mh * k, cx = (x + mw / 2) * k, cy = (y + mh / 2) * k, z = 0.9 + i * 0.05;
    const common = {vertexShader: VERT, transparent: true, depthWrite: false};
    if (m.kind === 'hl') {
      geoW = (mw + 16) * k; geoH = mh * 1.25 * k;
      mat = new THREE.ShaderMaterial({...common, fragmentShader: HL_FRAG,
        uniforms: {uStroke: {value: tex('hl_stroke.png', {linear: true})}, uColor: {value: new THREE.Color(m.color ?? '#ffd83a')}, uProg: {value: 0}, uClip: {value: clip}},
        blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
        blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor});
    } else if (m.kind === 'under') {
      geoW = (mw + 20) * k; geoH = Math.max(10, mh * 0.32) * k; cy = (y + mh + mh * 0.08) * k;
      mat = new THREE.ShaderMaterial({...common, fragmentShader: UNDER_FRAG,
        uniforms: {uStroke: {value: tex('hl_stroke.png', {linear: true})}, uColor: {value: new THREE.Color(m.color ?? '#ffd23a')}, uProg: {value: 0}, uClip: {value: clip}}});
    } else if (m.kind === 'circle') {
      const pad = Math.max(18, mh * 0.35);
      const sw = mw + pad * 2 + 40, sh = mh + pad * 2 + 40;
      geoW = sw * k; geoH = sh * k;
      mat = new THREE.ShaderMaterial({...common, fragmentShader: CIRCLE_FRAG,
        uniforms: {uColor: {value: new THREE.Color(m.color ?? '#d8262a')}, uProg: {value: 0}, uSize: {value: new THREE.Vector2(sw, sh)},
          uRad: {value: new THREE.Vector2(mw / 2 + pad, mh / 2 + pad * 0.8)}, uWidth: {value: m.width ?? Math.max(7, mh * 0.09)},
          uSeed: {value: m.seed ?? i * 0.7}, uGrain: {value: tex('ink_grain.png', {linear: true, repeat: true})}, uClip: {value: clip}}});
    } else if (m.kind === 'ink') {
      const ang = ((m.angle ?? -8) * Math.PI) / 180;
      const iw = mw * k, ih = mh * k;
      geoW = Math.abs(iw * Math.cos(ang)) + Math.abs(ih * Math.sin(ang));
      geoH = Math.abs(iw * Math.sin(ang)) + Math.abs(ih * Math.cos(ang));
      z = 1.2 + i * 0.05;
      mat = new THREE.ShaderMaterial({...common, fragmentShader: INK_FRAG,
        uniforms: {uMap: {value: tex(m.tex)}, uGrain: {value: tex('ink_grain.png', {linear: true, repeat: true})}, uAge: {value: 0},
          uColor: {value: new THREE.Color(m.color ?? '#a3111a')}, uOpacity: {value: 0}, uQuad: {value: new THREE.Vector2(geoW, geoH)},
          uSize: {value: new THREE.Vector2(iw, ih)}, uAng: {value: ang}, uClip: {value: clip}}});
    } else {
      // dim covers the whole visible page; its rect is converted per frame (it scrolls)
      geoW = w; geoH = pageWH; cx = w / 2; z = 0.6;
      mat = new THREE.ShaderMaterial({...common, fragmentShader: DIM_FRAG,
        uniforms: {uRect: {value: new THREE.Vector4()}, uAmt: {value: 0}, uSize: {value: new THREE.Vector2(page.w, vH)}, uClip: {value: new THREE.Vector2(-1e6, 1e6)}}});
    }
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(geoW, geoH), mat);
    mesh.renderOrder = 5 + i;
    return {m, mesh, cx, cy, z, geoH};
  }), [marks, k]);

  // cursor: extruded arrow, floating above the page
  const cur = useMemo(() => {
    if (!cursor) return null;
    const s = 2.4 * k * (page.w / 1440) * 1.0;
    const shape = new THREE.Shape();
    ARROW.forEach(([x, y], i) => (i ? shape.lineTo(x * s, -y * s) : shape.moveTo(x * s, -y * s)));
    shape.closePath();
    const geo = new THREE.ExtrudeGeometry(shape, {depth: 5 * s, bevelEnabled: true, bevelThickness: 0.8 * s, bevelSize: 0.6 * s, bevelSegments: 2});
    const face = new THREE.MeshStandardMaterial({color: '#f4f2ee', roughness: 0.35, emissive: new THREE.Color('#ffffff'), emissiveIntensity: 0.35});
    const side = new THREE.MeshStandardMaterial({color: '#0d0d0f', roughness: 0.5});
    const mesh = new THREE.Mesh(geo, [face, side]);
    mesh.castShadow = true;
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.8, 1, 48), new THREE.MeshBasicMaterial({color: '#ffd23a', transparent: true, depthWrite: false}));
    ring.renderOrder = 30;
    return {mesh, ring, P: track(cursor.path[0], cursor.path[1]), s};
  }, [cursor, k]);

  useProbe(g);
  useAnim((t) => {
    const G = g.current;
    if (!G) return;
    if (pose) {
      const q = pose(t);
      G.position.set(q.p[0], q.p[1], q.p[2]);
      const r = q.r ?? [0, 0, 0];
      G.rotation.set(r[0] * DEG, r[1] * DEG, r[2] * DEG);
      const sc = q.s ?? 1;
      G.scale.setScalar(sc);
      G.visible = sc > 0.001;
    }
    const sc = clamp(S(t)[0], 0, Math.max(0, page.h - vH));
    pageTex.offset.set(0, 1 - (sc + vH) / page.h);
    // marks live in page space: local y = yTop - (py - scroll) * k
    clip.set(yTop - pageWH, yTop);
    for (const o of markObjs) {
      const m = o.m;
      const mat = o.mesh.material as THREE.ShaderMaterial;
      const tau = t - m.at;
      const dur = m.dur ?? (m.kind === 'circle' ? 0.7 : m.kind === 'dim' ? 0.5 : 0.45);
      if (m.kind === 'dim') {
        o.mesh.position.set(0, yTop - pageWH / 2, o.z);
        const [x, y, mw, mh] = m.rect;
        // rect in the dim plane's px frame (origin bottom left of the visible page)
        mat.uniforms.uRect.value.set(x, vH - (y - sc) - mh, mw, mh);
        let a = inOut(clamp(tau / dur)) * (m.amount ?? 0.6);
        if (m.out !== undefined) a *= 1 - inOut(clamp((t - m.out) / 0.4));
        mat.uniforms.uAmt.value = a;
        o.mesh.visible = a > 0.001;
        continue;
      }
      o.mesh.position.set(-w / 2 + o.cx, yTop - (o.cy - sc * k), o.z);
      if (m.kind === 'ink') {
        mat.uniforms.uAge.value = Math.max(0, tau);
        mat.uniforms.uOpacity.value = tau < 0 ? 0 : 1.0;
      } else {
        const prog = m.kind === 'circle' ? inOut(clamp(tau / dur)) : snap(clamp(tau / dur));
        mat.uniforms.uProg.value = prog;
      }
      // keep the clip in the mesh's own frame
      mat.uniforms.uClip.value = new THREE.Vector2(clip.x - o.mesh.position.y, clip.y - o.mesh.position.y);
      o.mesh.visible = tau > 0;
    }
    if (cur && cursor) {
      const [px, py] = cur.P(t);
      const show = cursor.show ?? [-1e9, 1e9];
      const vis = t >= show[0] && t <= show[1];
      let press = 1;
      let ringA = 0, ringR = 0;
      for (const c of cursor.clicks ?? []) {
        const d = t - c;
        if (d > -0.06 && d < 0.14) press = Math.min(press, 0.82);
        if (d > 0 && d < 0.5) {
          ringA = 1 - d / 0.5;
          ringR = (10 + d * 110) * k;
        }
      }
      const hover = 26 * press;
      cur.mesh.position.set(-w / 2 + px * k, yTop - (py - sc) * k, hover);
      cur.mesh.scale.setScalar(press);
      cur.mesh.visible = vis;
      cur.ring.position.set(-w / 2 + px * k, yTop - (py - sc) * k, 1.5);
      cur.ring.scale.setScalar(Math.max(0.001, ringR));
      (cur.ring.material as THREE.MeshBasicMaterial).opacity = ringA;
      cur.ring.visible = vis && ringA > 0;
    }
  });

  return (
    <group ref={g}>
      <DropShadow w={w + border * 2} h={totalH + border * 2} z={-thick / 2} strength={shadow} />
      <mesh geometry={shellGeo} material={mats.shell} position={[0, 0, -thick / 2]} castShadow receiveShadow />
      <mesh material={mats.chrome} position={[0, totalH / 2 - chromeH / 2, 0.4]} receiveShadow>
        <planeGeometry args={[w, chromeH]} />
      </mesh>
      <mesh material={mats.page} position={[0, yTop - pageWH / 2, 0.4]} receiveShadow>
        <planeGeometry args={[w, pageWH]} />
      </mesh>
      {markObjs.map((o, i) => <primitive key={i} object={o.mesh} />)}
      {cur && <primitive object={cur.mesh} />}
      {cur && <primitive object={cur.ring} />}
      {children}
    </group>
  );
};

export {springAt};
