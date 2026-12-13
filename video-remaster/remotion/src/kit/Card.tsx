// Hero-plane objects with physical thickness: cards, polaroids, tags, pins, clothespins and string.
import React, {useMemo, useRef} from 'react';
import * as THREE from 'three';
import {useAnim, useProbe} from './clock';
import {tex} from './assets';
import {DEG, Vec, springAt, wobble} from './motion';

type V3 = [number, number, number];
export type Pose = {p: Vec; r?: Vec; s?: number};

const paperNormal = () => {
  const n = tex('paper_n.jpg', {linear: true, repeat: true});
  n.repeat.set(1.5, 1.5);
  return n;
};

/** Two-layer soft drop shadow behind a card: a tight contact shadow and a wide, offset ambient one. */
export const DropShadow: React.FC<{w: number; h: number; z: number; strength?: number; offset?: [number, number]}> = ({w, h, z, strength = 1, offset = [26, -34]}) => (
  <>
    <mesh position={[offset[0] * 0.35, offset[1] * 0.35, z - 6]} renderOrder={2}>
      <planeGeometry args={[(w / 0.625) * 1.02, (h / 0.625) * 1.02]} />
      <meshBasicMaterial map={tex('shadow_tight.png')} color="#000" transparent opacity={0.55 * strength} depthWrite={false} toneMapped={false} />
    </mesh>
    <mesh position={[offset[0], offset[1], z - 40]} renderOrder={2}>
      <planeGeometry args={[(w / 0.625) * 1.12, (h / 0.625) * 1.12]} />
      <meshBasicMaterial map={tex('shadow_soft.png')} color="#000" transparent opacity={0.42 * strength} depthWrite={false} toneMapped={false} />
    </mesh>
  </>
);

export type CardProps = {
  tex: string;
  w: number;
  h?: number;
  thick?: number;
  pose?: (t: number) => Pose;
  edge?: string;
  back?: string;
  rough?: number;
  gloss?: number;
  shadow?: number;
  alpha?: boolean;
  probe?: boolean;
  emissive?: number;
  /** Multiplies the printed face (darker paper under a hot key light). */
  tint?: string;
  children?: React.ReactNode;
  renderOrder?: number;
};

/** A printed card with real thickness: textured face, paper edges, paper back, and a drop shadow. */
export const Card: React.FC<CardProps> = ({tex: tname, w, h, thick = 6, pose, edge = '#d8cfbd', back = '#cfc6b4', rough = 0.78,
  gloss = 0, shadow = 1, alpha = false, probe = true, emissive = 0, tint = '#ffffff', children, renderOrder}) => {
  const g = useRef<THREE.Group>(null);
  const t0 = tex(tname);
  const img = t0.image as {width: number; height: number};
  const H = h ?? (w * img.height) / img.width;
  const mats = useMemo(() => {
    const nrm = paperNormal();
    const face = new THREE.MeshPhysicalMaterial({map: t0, color: tint, roughness: rough, normalMap: nrm, normalScale: new THREE.Vector2(0.35, 0.35),
      clearcoat: gloss, clearcoatRoughness: 0.25, envMapIntensity: 0.35, alphaTest: alpha ? 0.5 : 0,
      emissive: new THREE.Color(emissive > 0 ? '#ffffff' : '#000000'), emissiveMap: emissive > 0 ? t0 : null, emissiveIntensity: emissive});
    const ed = new THREE.MeshStandardMaterial({color: edge, roughness: 0.9});
    const bk = new THREE.MeshStandardMaterial({color: back, roughness: 0.95, normalMap: nrm, normalScale: new THREE.Vector2(0.4, 0.4)});
    return [ed, ed, ed, ed, face, bk];
  }, [tname, tint]);
  if (probe) useProbe(g);
  useAnim((t) => {
    if (!pose || !g.current) return;
    const q = pose(t);
    g.current.position.set(q.p[0], q.p[1], q.p[2]);
    const r = q.r ?? [0, 0, 0];
    g.current.rotation.set(r[0] * DEG, r[1] * DEG, r[2] * DEG);
    const s = q.s ?? 1;
    g.current.scale.set(s, s, s);
    g.current.visible = s > 0.001;
  });
  return (
    <group ref={g}>
      {alpha ? (
        <mesh castShadow receiveShadow renderOrder={renderOrder}>
          <planeGeometry args={[w, H]} />
          <primitive object={mats[4]} attach="material" />
        </mesh>
      ) : (
        <mesh castShadow receiveShadow material={mats} renderOrder={renderOrder}>
          <boxGeometry args={[w, H, thick]} />
        </mesh>
      )}
      {shadow > 0 && <DropShadow w={w} h={H} z={-thick / 2} strength={shadow} />}
      <group position={[0, 0, thick / 2]}>{children}</group>
    </group>
  );
};

/** Red plastic push pin: glossy head, steel needle. Sits at the origin, pointing into -z. */
export const PushPin: React.FC<{color?: string; pos?: V3; scale?: number}> = ({color = '#c8231f', pos = [0, 0, 0], scale = 1}) => (
  <group position={pos} scale={scale} rotation={[0.25, -0.35, 0]}>
    <mesh castShadow position={[0, 0, 16]}>
      <sphereGeometry args={[11, 20, 14]} />
      <meshPhysicalMaterial color={color} roughness={0.25} clearcoat={1} clearcoatRoughness={0.1} />
    </mesh>
    <mesh castShadow position={[0, 0, 7]} rotation={[Math.PI / 2, 0, 0]}>
      <cylinderGeometry args={[6, 8, 10, 16]} />
      <meshPhysicalMaterial color={color} roughness={0.3} clearcoat={1} />
    </mesh>
    <mesh castShadow position={[0, 0, 0]} rotation={[Math.PI / 2, 0, 0]}>
      <cylinderGeometry args={[1.2, 0.6, 12, 8]} />
      <meshStandardMaterial color="#c9ccd2" metalness={1} roughness={0.25} />
    </mesh>
  </group>
);

/** Wooden clothespin, clipped over a line at its top. */
export const ClothesPin: React.FC<{pos?: V3}> = ({pos = [0, 0, 0]}) => (
  <group position={pos}>
    {[-4.5, 4.5].map((z) => (
      <mesh key={z} castShadow receiveShadow position={[0, -6, z]}>
        <boxGeometry args={[16, 74, 7]} />
        <meshStandardMaterial color="#b88a56" roughness={0.75} />
      </mesh>
    ))}
    <mesh castShadow position={[0, -4, 0]} rotation={[Math.PI / 2, 0, 0]}>
      <torusGeometry args={[6.5, 1.3, 8, 20]} />
      <meshStandardMaterial color="#aeb3ba" metalness={1} roughness={0.3} />
    </mesh>
  </group>
);

/** Sagging rope/string through a list of world points (catenary-ish), optionally drawn on progressively. */
export const Rope: React.FC<{
  points: (t: number) => Vec[];
  radius?: number;
  color?: string;
  sag?: number;
  draw?: (t: number) => number;
  rough?: number;
}> = ({points, radius = 2.2, color = '#b51c1c', sag = 0.06, draw, rough = 0.65}) => {
  const ref = useRef<THREE.Mesh>(null);
  const radial = 6;
  const tubular = 64;
  useAnim((t) => {
    const m = ref.current;
    if (!m) return;
    const ps = points(t);
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i < ps.length - 1; i++) {
      const a = new THREE.Vector3(...(ps[i] as V3));
      const b = new THREE.Vector3(...(ps[i + 1] as V3));
      const len = a.distanceTo(b);
      for (let k = 0; k <= 10; k++) {
        if (i > 0 && k === 0) continue;
        const u = k / 10;
        const p = a.clone().lerp(b, u);
        p.y -= Math.sin(Math.PI * u) * len * sag;
        pts.push(p);
      }
    }
    const curve = new THREE.CatmullRomCurve3(pts);
    const old = m.geometry;
    m.geometry = new THREE.TubeGeometry(curve, tubular, radius, radial, false);
    old.dispose();
    const d = draw ? Math.max(0, Math.min(1, draw(t))) : 1;
    m.geometry.setDrawRange(0, Math.floor(tubular * d) * radial * 6);
    m.visible = d > 0.001;
  }, 5);
  return (
    <mesh ref={ref} castShadow receiveShadow>
      <bufferGeometry />
      <meshStandardMaterial color={color} roughness={rough} />
    </mesh>
  );
};

/** A polaroid hanging from a clothespin: swings like a damped pendulum after it drops in, then sways. */
export const HangingPolaroid: React.FC<{
  name: string;
  at: V3;
  w?: number;
  enter?: number;
  tilt?: number;
  yaw?: number;
  seed?: number;
  onPins?: boolean;
  children?: React.ReactNode;
}> = ({name, at, w = 420, enter = -10, tilt = 0, yaw = 0, seed = 1, children}) => {
  const pivot = useRef<THREE.Group>(null);
  const sw = useMemo(() => wobble(seed, 0.8), [seed]);
  const H = w * 1.2;
  useProbe(pivot);
  useAnim((t) => {
    const g = pivot.current;
    if (!g) return;
    const tau = t - enter;
    // drops in from above on a spring, and the swing impulse rings down like a pendulum
    const yIn = tau < 0 ? 1600 : 1600 * (1 - springAt(tau, {stiffness: 140, damping: 15}));
    g.position.set(at[0], at[1] + yIn, at[2]);
    const swing = (tau < 0 ? 0 : 10 * Math.exp(-2.0 * tau) * Math.sin(tau * 5.1)) + 1.1 * sw(t) + tilt;
    g.rotation.set(sw(t + 4) * 1.2 * DEG, yaw * DEG + sw(t + 11) * 1.8 * DEG, swing * DEG);
    g.visible = tau > -0.05;
  });
  return (
    <group ref={pivot}>
      <ClothesPin pos={[0, 0, 6]} />
      <Card tex={`pol_${name}.jpg`} w={w} h={H} thick={5} pose={() => ({p: [0, -H / 2 + 22, 0]})} probe={false} gloss={0.25} shadow={1.6}>
        {children}
      </Card>
    </group>
  );
};
