// The far and foreground planes, and the light rig.
import React, {useMemo, useRef} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {useAnim, useClock} from './clock';
import {tex} from './assets';
import {DEG, rng, wobble} from './motion';

type V3 = [number, number, number];

export type LightsProps = {
  keyLight?: {pos?: V3; target?: V3; color?: string; intensity?: number; angle?: number; penumbra?: number; radius?: number};
  rim?: {pos?: V3; color?: string; intensity?: number};
  fill?: {sky?: string; ground?: string; intensity?: number};
  extra?: React.ReactNode;
};

/** Warm key spot from the top left (soft VSM shadows), cool rim from behind, dim hemisphere fill. */
export const Lights: React.FC<LightsProps> = ({keyLight: k = {}, rim = {}, fill = {}}) => {
  const spot = useMemo(() => {
    const s = new THREE.SpotLight(k.color ?? '#ffd9a8', k.intensity ?? 9, 0, k.angle ?? 0.78, k.penumbra ?? 0.7, 0);
    s.castShadow = true;
    s.shadow.mapSize.set(2048, 2048);
    s.shadow.camera.near = 300;
    s.shadow.camera.far = 9000;
    s.shadow.radius = k.radius ?? 10;
    s.shadow.blurSamples = 16;
    s.shadow.bias = -0.0004;
    s.shadow.normalBias = 1.5;
    return s;
  }, []);
  const p = k.pos ?? [-1500, 1300, 2300];
  const tg = k.target ?? [0, -80, -200];
  spot.position.set(p[0], p[1], p[2]);
  spot.target.position.set(tg[0], tg[1], tg[2]);
  const rp = rim.pos ?? [1300, 1000, -1400];
  return (
    <>
      <primitive object={spot} />
      <primitive object={spot.target} />
      <directionalLight position={rp} color={rim.color ?? '#9cc4ff'} intensity={rim.intensity ?? 3.2} />
      <hemisphereLight args={[fill.sky ?? '#c4b29a', fill.ground ?? '#262a33', fill.intensity ?? 0.7]} />
    </>
  );
};

/** Far plane (z -800): textured grunge/paper canvas with a halftone grid, lit by the key, slow drift. */
export const Backdrop: React.FC<{kind: string; z?: number; w?: number; h?: number; drift?: [number, number]; normal?: number; tint?: number}> = (
  {kind, z = -800, w = 7400, h = 4160, drift = [0.0035, 0.0018], normal = 0.8, tint = 2.0},
) => {
  const map = useMemo(() => tex(`bg_${kind}.jpg`, {repeat: true}), [kind]);
  const nmap = useMemo(() => tex(`bg_${kind}_n.jpg`, {linear: true, repeat: true}), [kind]);
  useAnim((t) => {
    map.offset.set(drift[0] * t, drift[1] * t);
    nmap.offset.copy(map.offset);
  });
  return (
    <mesh position={[0, 0, z]} receiveShadow>
      <planeGeometry args={[w, h]} />
      <meshStandardMaterial map={map} normalMap={nmap} normalScale={new THREE.Vector2(normal, normal)} roughness={0.93} metalness={0} color={new THREE.Color(tint, tint, tint)} envMapIntensity={0.15} />
    </mesh>
  );
};

type Sprite = {p: THREE.Vector3; v: THREE.Vector3; size: number; color: THREE.Color; b: number; ph: number; w: (t: number) => number};

/**
 * Billboard particles. kind 'bokeh': big soft discs near the far plane. 'dust': specks in front of
 * the hero plane whose size and brightness follow the circle of confusion (they defocus as they near the lens).
 */
export const Particles: React.FC<{
  kind: 'bokeh' | 'dust';
  count?: number;
  box?: [V3, V3];
  colors?: string[];
  size?: [number, number];
  bright?: [number, number];
  seed?: number;
  speed?: number;
}> = ({kind, count = kind === 'dust' ? 140 : 36, box, colors, size, bright, seed = 1, speed = 1}) => {
  const {camera} = useThree();
  const clock = useClock();
  const r = useMemo(() => rng(seed * 101 + (kind === 'dust' ? 7 : 3)), [seed, kind]);
  const B: [V3, V3] = box ?? (kind === 'dust' ? [[-1500, -900, 120], [1500, 900, 900]] : [[-3000, -1700, -760], [3000, 1700, -560]]);
  const S = size ?? (kind === 'dust' ? [2.5, 7] : [70, 260]);
  const BR = bright ?? (kind === 'dust' ? [0.35, 1.0] : [0.05, 0.22]);
  const cols = colors ?? (kind === 'dust' ? ['#ffe2b8', '#fff4e0'] : ['#ffb766', '#ff9d4d', '#7fd3ff', '#ffd08a']);
  const sprites = useMemo<Sprite[]>(() => Array.from({length: count}, (_, i) => ({
    p: new THREE.Vector3(B[0][0] + r() * (B[1][0] - B[0][0]), B[0][1] + r() * (B[1][1] - B[0][1]), B[0][2] + r() * (B[1][2] - B[0][2])),
    v: new THREE.Vector3((r() - 0.5) * 14, (r() - 0.35) * 9, (r() - 0.5) * 6).multiplyScalar(speed * (kind === 'dust' ? 1 : 0.6)),
    size: S[0] + Math.pow(r(), 2) * (S[1] - S[0]),
    color: new THREE.Color(cols[Math.floor(r() * cols.length)]),
    b: BR[0] + r() * (BR[1] - BR[0]),
    ph: r() * 10,
    w: wobble(seed * 1000 + i, kind === 'dust' ? 2.2 : 0.6),
  })), [count]);
  const mesh = useMemo(() => {
    const m = new THREE.InstancedMesh(
      new THREE.PlaneGeometry(1, 1),
      new THREE.MeshBasicMaterial({map: tex(kind === 'dust' ? 'dust.png' : 'bokeh.png'), transparent: true, depthWrite: false,
        blending: THREE.AdditiveBlending, toneMapped: true, fog: false}),
      count,
    );
    m.frustumCulled = false;
    m.renderOrder = kind === 'dust' ? 50 : 1;
    return m;
  }, [count, kind]);
  const M = useMemo(() => new THREE.Matrix4(), []);
  const pos = useMemo(() => new THREE.Vector3(), []);
  const scl = useMemo(() => new THREE.Vector3(), []);
  const col = useMemo(() => new THREE.Color(), []);
  useAnim((t) => {
    const fd = camera.position.distanceTo(clock.focus);
    sprites.forEach((s, i) => {
      pos.set(s.p.x + s.v.x * t + s.w(t) * 18, s.p.y + s.v.y * t + s.w(t + 40) * 14, s.p.z + s.v.z * t);
      // wrap inside the box so the field never empties
      const span = (a: number, lo: number, hi: number) => lo + ((((a - lo) % (hi - lo)) + (hi - lo)) % (hi - lo));
      pos.x = span(pos.x, B[0][0], B[1][0]);
      pos.y = span(pos.y, B[0][1], B[1][1]);
      let sz = s.size;
      let br = s.b * (0.75 + 0.25 * Math.sin(t * 0.7 + s.ph));
      if (kind === 'dust') {
        const d = Math.max(1, camera.position.distanceTo(pos));
        const coc = Math.abs(1 - fd / d);
        const grow = 1 + 26 * coc;
        sz = s.size * grow;
        br = br / Math.pow(grow, 1.25);
        if (d < 60) br = 0;
      }
      scl.set(sz, sz, sz);
      M.compose(pos, camera.quaternion, scl);
      mesh.setMatrixAt(i, M);
      col.copy(s.color).multiplyScalar(br);
      mesh.setColorAt(i, col);
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  }, 15);
  return <primitive object={mesh} />;
};

/** Warm light leak washing across the lens (camera-attached, additive). */
export const LightLeak: React.FC<{strength?: number; seed?: number; color?: string}> = ({strength = 0.55, seed = 3, color = '#ffffff'}) => {
  const {camera} = useThree();
  const ref = useRef<THREE.Mesh>(null);
  const w1 = useMemo(() => wobble(seed, 0.5), [seed]);
  const w2 = useMemo(() => wobble(seed + 9, 0.35), [seed]);
  const v = useMemo(() => new THREE.Vector3(), []);
  useAnim((t) => {
    const m = ref.current;
    if (!m) return;
    const cam = camera as THREE.PerspectiveCamera;
    const d = 300;
    const hh = d * Math.tan((cam.fov * DEG) / 2);
    v.set((0.55 + 0.5 * w1(t)) * hh * 1.78, (0.35 + 0.4 * w2(t)) * hh, -d);
    m.position.copy(cam.localToWorld(v));
    m.quaternion.copy(cam.quaternion);
    m.rotateZ(-0.5 + 0.3 * w2(t + 7));
    m.scale.set(hh * 3.2, hh * 1.6, 1);
    (m.material as THREE.MeshBasicMaterial).opacity = strength * (0.55 + 0.45 * w1(t + 21));
  }, 16);
  return (
    <mesh ref={ref} renderOrder={60} frustumCulled={false}>
      <planeGeometry args={[1, 1]} />
      <meshBasicMaterial map={tex('leak.png')} color={color} transparent depthWrite={false} depthTest={false} blending={THREE.AdditiveBlending} />
    </mesh>
  );
};

/** Paper sheet geometry with a gentle curl, so props aren't perfectly flat. */
export function curledPlane(w: number, h: number, curl = 0.0, seg = 12) {
  const g = new THREE.PlaneGeometry(w, h, seg, Math.max(2, Math.round(seg * h / w)));
  const p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i) / (w / 2);
    const y = p.getY(i) / (h / 2);
    p.setZ(i, curl * (x * x * 0.6 + 0.4 * y * y) * Math.min(w, h) * 0.08);
  }
  g.computeVertexNormals();
  return g;
}

export type Prop = {tex: string; w: number; pos: V3; rot?: V3; curl?: number; alpha?: boolean; floatAmp?: number; tint?: string};

/** Mid-ground props (about z -400): torn prints, worksheets, code panels. Float, cast shadows on the far plane. */
export const MidProps: React.FC<{props: Prop[]; seed?: number}> = ({props, seed = 5}) => {
  const refs = useRef<(THREE.Mesh | null)[]>([]);
  const ws = useMemo(() => props.map((_, i) => [wobble(seed * 31 + i, 0.5), wobble(seed * 57 + i, 0.4)]), [props.length]);
  const items = useMemo(() => props.map((p) => {
    const t = tex(p.tex);
    const img = t.image as {width: number; height: number};
    const h = (p.w * img.height) / img.width;
    return {g: curledPlane(p.w, h, p.curl ?? 0.4), h};
  }), [props]);
  const nrm = useMemo(() => {
    const n = tex('paper_n.jpg', {linear: true, repeat: true});
    n.repeat.set(2, 2);
    return n;
  }, []);
  useAnim((t) => {
    props.forEach((p, i) => {
      const m = refs.current[i];
      if (!m) return;
      const amp = p.floatAmp ?? 1;
      const r = p.rot ?? [0, 0, 0];
      m.position.set(p.pos[0] + ws[i][0](t) * 10 * amp, p.pos[1] + ws[i][1](t) * 14 * amp, p.pos[2]);
      m.rotation.set((r[0] + ws[i][1](t + 3) * 1.2 * amp) * DEG, (r[1] + ws[i][0](t + 5) * 1.6 * amp) * DEG, (r[2] + ws[i][0](t + 9) * 0.8 * amp) * DEG);
    });
  });
  return (
    <>
      {props.map((p, i) => (
        <mesh key={i} ref={(el) => { refs.current[i] = el; }} geometry={items[i].g} castShadow receiveShadow position={p.pos}>
          <meshStandardMaterial map={tex(p.tex)} normalMap={nrm} normalScale={new THREE.Vector2(0.5, 0.5)} roughness={0.88}
            side={THREE.DoubleSide} alphaTest={p.alpha ? 0.5 : 0} transparent={false} color={p.tint ?? '#9a9590'} envMapIntensity={0.2} />
        </mesh>
      ))}
    </>
  );
};
