// S02: the domain tunnel. 39 kraft filing tags clipped to wires strung across a long, dark corridor.
// The camera flies the lane between them while a hanging sign rolls its counter up to 39, brakes and
// pushes on the three domains the narrator names, then red strings shoot from every tag to one
// polaroid at the far end: the same game.
import React, {useEffect, useMemo, useRef} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {Stage} from '../kit/Stage';
import {CameraRig} from '../kit/CameraRig';
import {Backdrop, LightLeak, Particles, curledPlane} from '../kit/Env';
import {Card, ClothesPin, PushPin} from '../kit/Card';
import {Counter3D} from '../kit/Counter3D';
import {useAnim, useProbe} from '../kit/clock';
import {tex} from '../kit/assets';
import {DEG, Move, Vec, clamp, expoOut, rng, track, wobble} from '../kit/motion';

// scene times (s). VO block o2 starts at VO_AT; word times from the narration's word alignment
export const S02_TIMES = {VO_AT: 0.2, reveal: 1.72, fly: 3.65, n39: 5.42, trig: 7.74, geo: 9.3, k12: 11.0, every: 13.75, push: 14.85, game: 15.84, whip: 17.2, end: 17.75};
const T = S02_TIMES;

// corridor (world units; px at z = 0)
const HALF_W = 1000;
const FLOOR = -560;
const CEIL = 620;
const Z_NEAR = 2600;
const Z_FAR = -9000;
const ROW_DZ = 560;
const ROWS = 11;
const SAG = 34;
const TAG_W = 360;
const TAG_H = (TAG_W * 320) / 720;
const wireY = (wy: number, x: number) => wy - SAG * (1 - (x / HALF_W) ** 2);

type TagDef = {idx: number; x: number; z: number; wy: number; yaw: number; seed: number; wall?: boolean; tilt?: number};
type RowDef = {z: number; up: number; low: number};

/** Rows 0-5, then a gap where the sign hangs, then rows 6-10. */
const rowZ = (row: number) => (row < 6 ? -row * ROW_DZ : -3820 - (row - 6) * ROW_DZ);

/** Named tags (domain index -> row, x): the camera stops on these. */
const NAMED: Record<number, [number, number]> = {30: [0, -250], 33: [7, -300], 34: [8, 320], 0: [9, -310]};

const ROW_DEFS: RowDef[] = [];
const TAGS: TagDef[] = (() => {
  const r = rng(202);
  const named = new Map<number, number[]>();
  for (const [idx, [row, x]] of Object.entries(NAMED)) named.set(row, [Number(idx), x]);
  const free = Array.from({length: 39}, (_, i) => i).filter((i) => !(i in NAMED));
  const out: TagDef[] = [];
  for (let row = 0; row < ROWS; row++) {
    const z = rowZ(row);
    const nm = named.get(row);
    // two wires per row: an upper one above the lane and a lower one below it (the camera flies between)
    const up = nm ? 150 : row === ROWS - 1 ? 112 : 112 + r() * 62;
    const low = -205 - r() * 45;
    ROW_DEFS.push({z, up, low});
    const s = nm ? Math.sign(nm[1]) : row % 2 === 0 ? -1 : 1;
    const xs = nm ? [nm[1], s * 760, -s * 540] : [s * 420, s * 790, -s * (520 + r() * 60)];
    // tiers: named tags ride the upper wire; otherwise at least one tag on each wire
    const tiers = nm ? [0, r() < 0.5 ? 0 : 1, 1] : (() => {
      const a = [r() < 0.5 ? 0 : 1, r() < 0.5 ? 0 : 1, 0];
      a[2] = a[0] === a[1] ? 1 - a[0] : r() < 0.5 ? 0 : 1;
      return a;
    })();
    xs.forEach((x, k) => {
      const idx = nm && k === 0 ? nm[0] : free.shift()!;
      // tags turn a little toward the lane so they read on approach
      out.push({idx, x, z, wy: tiers[k] === 0 ? up : low, yaw: -Math.sign(x) * (8 + r() * 14) + (r() - 0.5) * 6, seed: 700 + idx});
    });
  }
  // the last six are pinned flat to the walls near the end, so nothing crosses the final shot
  for (let k = 0; k < 6; k++) {
    const idx = free.shift()!;
    const side = k % 2 === 0 ? -1 : 1;
    out.push({idx, x: side * (HALF_W - 12), z: -6550 - Math.floor(k / 2) * 420 - r() * 60, wy: 40 + r() * 220, yaw: -side * 90,
      seed: 700 + idx, wall: true, tilt: (r() - 0.5) * 22});
  }
  return out;
})();

const tagCenter = (d: TagDef): [number, number, number] => [d.x, wireY(d.wy, d.x) - 8 - TAG_H / 2, d.z];
const tagByIdx = (i: number) => TAGS.find((d) => d.idx === i)!;
const C30 = tagCenter(tagByIdx(30));
const C33 = tagCenter(tagByIdx(33));
const C34 = tagCenter(tagByIdx(34));
const C0 = tagCenter(tagByIdx(0));
/** Camera spot in front of a named tag, offset toward the lane. */
const camFor = (c: number[], dist = 430): Vec => [c[0] * 0.5, c[1] - 22, c[2] + dist];

const SIGN = {pos: [0, 310, -3760] as [number, number, number], w: 520};
const SIGN_H = SIGN.w * 0.82;
const POL = {pos: [0, 250, -8300] as [number, number, number], w: 520};
const POL_H = POL.w * 1.2;
const POL_CLIP: [number, number, number] = [POL.pos[0], POL.pos[1] + POL_H / 2 - 22, POL.pos[2]];
const FLY_FROM = 1300;
const FLY_TO = -2860;

// the camera, defined once so the tags can feel its wake and the counter can count its progress
const CAM_POS: [Vec, Move[]] = [[-150, C30[1] + 10, 540], [
  {at: 0.0, to: [-178, C30[1] + 6, 468], ease: 'inout', dur: 1.7},
  {at: T.reveal, to: [40, -20, FLY_FROM], ease: 'spring', stiffness: 26, damping: 10},
  {at: T.fly, to: [0, -40, FLY_TO], ease: 'inout', dur: 1.95},
  {at: T.fly + 1.95, to: [-12, -58, FLY_TO - 100], ease: 'inout', dur: 2.0},
  {at: T.trig, to: camFor(C33), ease: 'snap', dur: 0.55},
  {at: T.trig + 0.55, to: camFor(C33, 380), ease: 'inout', dur: 1.0},
  {at: T.geo, to: camFor(C34), ease: 'snap', dur: 0.55},
  {at: T.geo + 0.55, to: camFor(C34, 380), ease: 'inout', dur: 1.0},
  {at: T.k12, to: camFor(C0), ease: 'snap', dur: 0.55},
  {at: T.k12 + 0.55, to: camFor(C0, 370), ease: 'inout', dur: 1.6},
  {at: T.every, to: [0, 230, -5300], ease: 'snap', dur: 0.75},
  {at: T.push, to: [0, 232, -7050], ease: 'spring', stiffness: 28, damping: 11},
  {at: T.push + 1.4, to: [8, 228, -7180], ease: 'inout', dur: 1.6},
]];
const CAM_LOOK: [Vec, Move[]] = [C30, [
  {at: T.reveal, to: [0, 40, -3000], ease: 'spring', stiffness: 26, damping: 10},
  {at: T.fly, to: [0, 150, SIGN.pos[2]], ease: 'inout', dur: 1.95},
  {at: T.fly + 1.6, to: [0, SIGN.pos[1] - 40, SIGN.pos[2]], ease: 'spring', stiffness: 40, damping: 12},
  {at: T.trig, to: C33, ease: 'snap', dur: 0.55},
  {at: T.geo, to: C34, ease: 'snap', dur: 0.55},
  {at: T.k12, to: C0, ease: 'snap', dur: 0.55},
  {at: T.every, to: [0, POL.pos[1], POL.pos[2]], ease: 'snap', dur: 0.75},
]];
const camAt = track(CAM_POS[0], CAM_POS[1]);

/** When the camera crosses each row, and how hard its wake hits a tag at lateral offset x. */
const WAKE = (() => {
  const dt = 1 / 120;
  const s: number[][] = [];
  for (let t = 0; t <= T.end + 0.5; t += dt) s.push(camAt(t));
  return (z: number, x: number) => {
    for (let i = 1; i < s.length; i++) {
      const a = s[i - 1], b = s[i];
      if ((a[2] - z) * (b[2] - z) <= 0 && a[2] !== b[2]) {
        const speed = Math.abs(b[2] - a[2]) / dt;
        const amp = clamp(speed / 2600) * clamp(1.5 - Math.abs(b[0] - x) / 650);
        if (amp > 0.04) return {t: i * dt, amp};
      }
    }
    return null;
  };
})();

/** Flight progress 0..1 down the lane (drives the counter: one count per stretch of tags passed). */
const flight = (t: number) => (t < T.fly ? 0 : clamp((FLY_FROM - camAt(t)[2]) / (FLY_FROM - FLY_TO)));

const tagMats = new Map<number, THREE.MeshStandardMaterial>();
function tagMat(idx: number) {
  if (!tagMats.has(idx)) {
    tagMats.set(idx, new THREE.MeshStandardMaterial({map: tex(`tag_${String(idx).padStart(2, '0')}.png`), alphaTest: 0.5, side: THREE.DoubleSide,
      roughness: 0.84, normalMap: tex('paper_n.jpg', {linear: true}), normalScale: new THREE.Vector2(0.4, 0.4), color: '#c7bba6', envMapIntensity: 0.25}));
  }
  return tagMats.get(idx)!;
}

/** Local point of a wall tag's eyelet, where its pin (and its red string) goes. */
const EYELET: [number, number, number] = [-TAG_W / 2 + (70 / 720) * TAG_W, 0, 4];

/** World point where a tag's red string starts: the clothespin on the wire, or the pin in the wall. */
function anchorOf(d: TagDef): THREE.Vector3 {
  if (!d.wall) return new THREE.Vector3(d.x, wireY(d.wy, d.x) + 4, d.z);
  const o = new THREE.Object3D();
  o.position.set(d.x, d.wy, d.z);
  o.rotation.set(0, d.yaw * DEG, (d.tilt ?? 0) * DEG);
  o.updateMatrixWorld(true);
  return o.localToWorld(new THREE.Vector3(...EYELET));
}

const Tag: React.FC<{d: TagDef}> = ({d}) => {
  const g = useRef<THREE.Group>(null);
  const geo = useMemo(() => curledPlane(TAG_W, TAG_H, 0.7, 10), []);
  const w1 = useMemo(() => wobble(d.seed, 0.7), [d.seed]);
  const w2 = useMemo(() => wobble(d.seed + 50, 0.45), [d.seed]);
  const wake = useMemo(() => (d.wall ? null : WAKE(d.z, d.x)), [d.z, d.x, d.wall]);
  useProbe(g);
  useAnim((t) => {
    const G = g.current;
    if (!G || d.wall) return;
    // pendulum ring-down after the camera rushes past, on top of a slow idle sway
    let kick = 0;
    if (wake && t > wake.t) {
      const u = t - wake.t;
      kick = wake.amp * Math.exp(-2.2 * u) * Math.sin(u * 7.5);
    }
    G.rotation.set((w1(t) * 2.2 - kick * 18) * DEG, (d.yaw + w2(t) * 6 + kick * 7) * DEG, w1(t + 7) * 1.4 * DEG);
  });
  if (d.wall) {
    // pinned flat to the wall through its eyelet, a few units proud of the plaster
    return (
      <group position={[d.x, d.wy, d.z]} rotation={[0, d.yaw * DEG, (d.tilt ?? 0) * DEG]} ref={g}>
        <mesh geometry={geo} material={tagMat(d.idx)} position={[0, 0, 3]} castShadow receiveShadow />
        <PushPin pos={EYELET} scale={0.9} />
      </group>
    );
  }
  return (
    <group position={[d.x, wireY(d.wy, d.x), d.z]}>
      <group ref={g}>
        <ClothesPin />
        <mesh geometry={geo} material={tagMat(d.idx)} position={[0, -8 - TAG_H / 2, 0]} castShadow receiveShadow />
      </group>
    </group>
  );
};

const wireMat = new THREE.MeshStandardMaterial({color: '#2b2724', roughness: 0.55, metalness: 0.6});
const Wire: React.FC<{z: number; wy: number}> = ({z, wy}) => {
  const geo = useMemo(() => {
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 20; i++) {
      const x = -HALF_W + (i * 2 * HALF_W) / 20;
      pts.push(new THREE.Vector3(x, wireY(wy, x), z));
    }
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, 1.7, 5, false);
  }, [z, wy]);
  return (
    <>
      <mesh geometry={geo} material={wireMat} castShadow receiveShadow />
      {[-1, 1].map((s) => (
        // steel eye plates where the wire meets each wall
        <mesh key={s} position={[s * (HALF_W - 5), wy, z]} rotation={[0, 0, Math.PI / 2]} material={wireMat} castShadow>
          <cylinderGeometry args={[14, 14, 10, 14]} />
        </mesh>
      ))}
    </>
  );
};

const Corridor: React.FC = () => {
  const L = Z_NEAR - Z_FAR;
  const zc = (Z_NEAR + Z_FAR) / 2;
  const H = CEIL - FLOOR;
  const yc = (CEIL + FLOOR) / 2;
  const m = useMemo(() => {
    const wall = tex('bg_grunge.jpg', {clone: true, repeat: true});
    const wallN = tex('bg_grunge_n.jpg', {clone: true, repeat: true, linear: true});
    wall.repeat.set(L / 2300, H / 1300);
    wallN.repeat.copy(wall.repeat);
    const floor = tex('bg_plaster.jpg', {clone: true, repeat: true});
    const floorN = tex('bg_plaster_n.jpg', {clone: true, repeat: true, linear: true});
    floor.repeat.set((2 * HALF_W) / 2300, L / 2300);
    floorN.repeat.copy(floor.repeat);
    return {
      wall: new THREE.MeshStandardMaterial({map: wall, normalMap: wallN, normalScale: new THREE.Vector2(0.9, 0.9), color: '#c2b8aa', roughness: 0.93, envMapIntensity: 0.1}),
      floor: new THREE.MeshStandardMaterial({map: floor, normalMap: floorN, normalScale: new THREE.Vector2(0.8, 0.8), color: '#6f685f', roughness: 0.9, envMapIntensity: 0.1}),
      ceil: new THREE.MeshStandardMaterial({color: '#141214', roughness: 0.95}),
    };
  }, []);
  return (
    <>
      <mesh position={[-HALF_W, yc, zc]} rotation={[0, Math.PI / 2, 0]} material={m.wall} receiveShadow>
        <planeGeometry args={[L, H]} />
      </mesh>
      <mesh position={[HALF_W, yc, zc]} rotation={[0, -Math.PI / 2, 0]} material={m.wall} receiveShadow>
        <planeGeometry args={[L, H]} />
      </mesh>
      <mesh position={[0, FLOOR, zc]} rotation={[-Math.PI / 2, 0, 0]} material={m.floor} receiveShadow>
        <planeGeometry args={[2 * HALF_W, L]} />
      </mesh>
      <mesh position={[0, CEIL, zc]} rotation={[Math.PI / 2, 0, 0]} material={m.ceil} receiveShadow>
        <planeGeometry args={[2 * HALF_W, L]} />
      </mesh>
    </>
  );
};

/** Code printouts and maths worksheets pinned along both walls (the mid plane), drifting out of focus as we pass. */
const WALL_PROPS: {tex: string; w: number; side: -1 | 1; y: number; z: number; tilt: number}[] = [
  {tex: 'worksheet_0.jpg', w: 380, side: 1, y: 10, z: -700, tilt: 3},
  {tex: 'code_domains.jpg', w: 720, side: -1, y: 110, z: -1350, tilt: -2},
  {tex: 'code_domains.jpg', w: 680, side: 1, y: 60, z: -2600, tilt: 2.5},
  {tex: 'worksheet_1.jpg', w: 380, side: -1, y: -20, z: -3250, tilt: -4},
  {tex: 'worksheet_2.jpg', w: 380, side: 1, y: 30, z: -4700, tilt: 3.5},
  {tex: 'code_domains.jpg', w: 720, side: -1, y: 90, z: -5300, tilt: -1.5},
  {tex: 'worksheet_0.jpg', w: 380, side: 1, y: -10, z: -5950, tilt: -3},
  {tex: 'code_domains.jpg', w: 640, side: -1, y: 70, z: -7950, tilt: 2},
];

const WallProps: React.FC = () => (
  <>
    {WALL_PROPS.map((p, i) => (
      <Card key={i} tex={p.tex} w={p.w} thick={4} shadow={0} probe={false} tint="#b0a89a"
        pose={() => ({p: [p.side * (HALF_W - 24), p.y, p.z], r: [0, -p.side * 90, p.tilt]})} />
    ))}
  </>
);

/** The hanging sign: two cords to the ceiling, a mechanical counter that counts the lane as we fly it. */
const Sign: React.FC = () => {
  const w1 = useMemo(() => wobble(901, 0.5), []);
  const value = (t: number) => 39 * clamp(flight(t) * 1.015);
  const pose = (t: number) => ({p: SIGN.pos, r: [w1(t) * 1.4, w1(t + 3) * 3.2, w1(t + 9) * 0.8]});
  const cordLen = CEIL - (SIGN.pos[1] + SIGN_H / 2 - 12);
  return (
    <Card tex="card_sign39.jpg" w={SIGN.w} thick={8} pose={pose} shadow={0} tint="#b9b1a2" gloss={0.1}>
      <Counter3D value={value} digits={2} size={106} pos={[0, -64, 0.5]} />
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * (SIGN.w / 2 - 34), SIGN_H / 2 - 12 + cordLen / 2, -4]} castShadow>
          <cylinderGeometry args={[1.6, 1.6, cordLen, 6]} />
          <meshStandardMaterial color="#3a3430" roughness={0.8} />
        </mesh>
      ))}
    </Card>
  );
};

/** The same game: one polaroid at the end of the lane, clipped to a cord from the ceiling. */
const EndPolaroid: React.FC = () => {
  const w1 = useMemo(() => wobble(77, 0.4), []);
  const cordLen = CEIL - POL_CLIP[1];
  return (
    <>
      <mesh position={[POL_CLIP[0], POL_CLIP[1] + cordLen / 2, POL_CLIP[2]]} castShadow>
        <cylinderGeometry args={[1.6, 1.6, cordLen, 6]} />
        <meshStandardMaterial color="#3a3430" roughness={0.8} />
      </mesh>
      <group position={POL_CLIP}>
        <ClothesPin />
      </group>
      <Card tex="pol_same.jpg" w={POL.w} h={POL_H} thick={5} gloss={0.25} shadow={0} tint="#d8d2c6"
        pose={(t) => ({p: [POL.pos[0], POL.pos[1], POL.pos[2]], r: [w1(t) * 1.2, w1(t + 4) * 2.4, w1(t + 8) * 0.8]})} />
    </>
  );
};

const strMat = new THREE.MeshStandardMaterial({color: '#b51c1c', roughness: 0.6, emissive: new THREE.Color('#3c0606'), emissiveIntensity: 1});
/** Red strings from every tag's clip to the polaroid's clip, shot out one after another. */
const Strings: React.FC = () => {
  const SEG = 90;
  const RAD = 6;
  const items = useMemo(() => {
    const end = new THREE.Vector3(...POL_CLIP);
    // nearest the camera fire first, so the burst runs away from the lens
    const order = [...TAGS].sort((a, b) => b.z - a.z || a.x - b.x);
    return order.map((d, i) => {
      const a = anchorOf(d);
      const len = a.distanceTo(end);
      const pts: THREE.Vector3[] = [];
      for (let k = 0; k <= 12; k++) {
        const u = k / 12;
        const p = a.clone().lerp(end, u);
        p.y -= Math.sin(Math.PI * u) * len * 0.012;
        pts.push(p);
      }
      const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), SEG, 2.3, RAD, false);
      geo.setDrawRange(0, 0);
      return {geo, at: T.every + 0.05 + i * 0.016};
    });
  }, []);
  const meshes = useRef<(THREE.Mesh | null)[]>([]);
  useAnim((t) => {
    items.forEach((it, i) => {
      const u = expoOut(clamp((t - it.at) / 0.6));
      it.geo.setDrawRange(0, Math.floor(u * SEG) * RAD * 6);
      const m = meshes.current[i];
      if (m) m.visible = u > 0;
    });
  });
  return (
    <>
      {items.map((it, i) => (
        <mesh key={i} ref={(el) => { meshes.current[i] = el; }} geometry={it.geo} material={strMat} castShadow frustumCulled={false} />
      ))}
    </>
  );
};

/** Warm key that travels with the camera, like a hand lamp: tags throw shadows onto the walls ahead. */
const KeyFollow: React.FC = () => {
  const {camera} = useThree();
  const spot = useMemo(() => {
    const s = new THREE.SpotLight('#ffd6a0', 6.6, 0, 0.74, 0.85, 0);
    s.castShadow = true;
    s.shadow.mapSize.set(2048, 2048);
    s.shadow.camera.near = 80;
    s.shadow.camera.far = 7000;
    s.shadow.radius = 9;
    s.shadow.blurSamples = 16;
    s.shadow.bias = -0.0004;
    s.shadow.normalBias = 1.5;
    return s;
  }, []);
  const fwd = useMemo(() => new THREE.Vector3(), []);
  useAnim(() => {
    camera.getWorldDirection(fwd);
    spot.position.set(camera.position.x - 230, camera.position.y + 330, camera.position.z + 280);
    spot.target.position.set(camera.position.x + fwd.x * 1500, camera.position.y + fwd.y * 1500 - 160, camera.position.z + fwd.z * 1500);
    spot.target.updateMatrixWorld();
  }, 12);
  return (
    <>
      <primitive object={spot} />
      <primitive object={spot.target} />
    </>
  );
};

/** Bare bulbs on cords down the lane: warm pools with real falloff. */
const BULBS: [number, number, number][] = [[0, 450, -1500], [0, 455, -4900], [0, 470, -7450]];
const Bulbs: React.FC = () => {
  const w = useMemo(() => wobble(55, 0.6), []);
  const refs = useRef<(THREE.Group | null)[]>([]);
  useAnim((t) => {
    refs.current.forEach((g, i) => {
      if (g) g.rotation.set(w(t + i * 3) * 2 * DEG, 0, w(t + i * 3 + 9) * 2 * DEG);
    });
  });
  return (
    <>
      {BULBS.map((b, i) => (
        <group key={i} position={[b[0], CEIL, b[2]]} ref={(el) => { refs.current[i] = el; }}>
          <mesh position={[0, -(CEIL - b[1]) / 2, 0]}>
            <cylinderGeometry args={[1.4, 1.4, CEIL - b[1], 6]} />
            <meshStandardMaterial color="#1c1a18" roughness={0.8} />
          </mesh>
          <mesh position={[0, -(CEIL - b[1]) + 6, 0]}>
            <cylinderGeometry args={[9, 11, 22, 14]} />
            <meshStandardMaterial color="#26221e" metalness={0.7} roughness={0.4} />
          </mesh>
          <mesh position={[0, -(CEIL - b[1]) - 16, 0]}>
            <sphereGeometry args={[17, 20, 16]} />
            <meshBasicMaterial color={new THREE.Color(6.5, 4.2, 2.2)} toneMapped />
          </mesh>
          <pointLight position={[0, -(CEIL - b[1]) - 30, 0]} color="#ffb06a" intensity={2600} distance={2900} decay={1} />
        </group>
      ))}
    </>
  );
};

/** A soft top light on the end polaroid (no shadow map: the travelling key gives it its shadow). */
const PolSpot: React.FC = () => {
  const spot = useMemo(() => {
    const s = new THREE.SpotLight('#ffe2bd', 5, 0, 0.5, 0.75, 0);
    s.position.set(0, 560, POL.pos[2] + 650);
    s.target.position.set(POL.pos[0], POL.pos[1], POL.pos[2]);
    s.target.updateMatrixWorld();
    return s;
  }, []);
  return (
    <>
      <primitive object={spot} />
      <primitive object={spot.target} />
    </>
  );
};

const Atmosphere: React.FC = () => {
  const {scene} = useThree();
  useEffect(() => {
    const prev = scene.fog;
    scene.fog = new THREE.FogExp2('#05060a', 0.00019);
    return () => {
      scene.fog = prev;
    };
  }, [scene]);
  return null;
};

const Scene: React.FC = () => (
  <>
    <Atmosphere />
    <KeyFollow />
    <hemisphereLight args={['#7d8aa3', '#16120e', 0.32]} />
    <Bulbs />
    <pointLight position={[0, 80, -8250]} color="#5fb8ff" intensity={3200} distance={3200} decay={1} />
    <PolSpot />
    <Corridor />
    <Backdrop kind="blue" z={Z_FAR} w={2 * HALF_W + 40} h={CEIL - FLOOR + 80} tint={2.4} />
    <WallProps />
    {ROW_DEFS.flatMap((d, row) => [<Wire key={`u${row}`} z={d.z} wy={d.up} />, <Wire key={`l${row}`} z={d.z} wy={d.low} />])}
    {TAGS.map((d) => <Tag key={d.idx} d={d} />)}
    <Sign />
    <EndPolaroid />
    <Strings />
    <Particles kind="bokeh" seed={31} count={26} box={[[-950, -480, Z_FAR + 60], [950, 560, Z_FAR + 160]]} colors={['#7fd3ff', '#5aa0ff', '#ffd08a']} />
    <Particles kind="dust" seed={32} count={900} box={[[-950, -520, Z_FAR + 200], [950, 600, Z_NEAR - 200]]} />
    <LightLeak strength={0.06} color="#ffb070" seed={12} />
    <CameraRig
      pos={CAM_POS}
      look={CAM_LOOK}
      fov={[35, [{at: T.fly, to: 43, ease: 'inout', dur: 1.0}, {at: T.fly + 1.0, to: 35, ease: 'inout', dur: 0.95}]]}
      pan={[[-70, 0], [{at: 0, to: [0, 0], ease: 'whip', dur: 0.5}, {at: T.whip, to: [74, -4], ease: 'expoIn', dur: 0.5}]]}
      roll={[-6, [{at: 0, to: 0, ease: 'whip', dur: 0.5}, {at: T.fly, to: 3, ease: 'inout', dur: 1.0}, {at: T.fly + 1.0, to: 0, ease: 'inout', dur: 0.95},
        {at: T.whip, to: 7, ease: 'expoIn', dur: 0.5}]]}
      shakes={[{at: T.n39 + 0.05, amp: 0.25}, {at: T.trig + 0.4, amp: 0.16}, {at: T.geo + 0.4, amp: 0.16}, {at: T.k12 + 0.4, amp: 0.16}, {at: T.game, amp: 0.55}]}
      flashes={[{at: T.game, amp: 0.5, dur: 0.09}]}
    />
  </>
);

const PRE = {
  tex: [
    ...Array.from({length: 39}, (_, i) => `tag_${String(i).padStart(2, '0')}.png`),
    'bg_grunge.jpg', ['bg_grunge_n.jpg', {linear: true}], 'bg_plaster.jpg', ['bg_plaster_n.jpg', {linear: true}], 'bg_blue.jpg', ['bg_blue_n.jpg', {linear: true}],
    ['paper_n.jpg', {linear: true}], 'code_domains.jpg', 'worksheet_0.jpg', 'worksheet_1.jpg', 'worksheet_2.jpg', 'card_sign39.jpg', 'pol_same.jpg',
    'digits.jpg', 'dust.png', 'bokeh.png', 'leak.png', 'shadow_soft.png', 'shadow_tight.png',
  ] as any,
};

export const S02_FRAMES = Math.round(T.end * 30);

export const S02Tags: React.FC<{dof?: boolean}> = ({dof = true}) => (
  <Stage preload={PRE} focusRange={460} post={{bokeh: 5, dof, exposure: 1.1}}>
    <Scene />
  </Stage>
);
