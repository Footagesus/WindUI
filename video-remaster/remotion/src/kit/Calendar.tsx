// A wall calendar on twin-loop wire binding, hung on a line by its wire hanger. The sheets are real
// paper in a slightly uneven stack on a chipboard back. Tearing a sheet rips it along the perforation
// under the binding: the stub stays in the wire, the sheet peels up and curls toward the lens, lets go,
// and tumbles away with flutter. The pad jolts and swings on its hanger with every rip.
import React, {useMemo, useRef} from 'react';
import * as THREE from 'three';
import {useAnim, useProbe} from './clock';
import {tex} from './assets';
import {DEG, rng, wobble} from './motion';
import {DropShadow} from './Card';

type V3 = [number, number, number];

/** Sheet layout as fractions of the sheet width/height (matches calendar_page in tools/bloxd_tex.py). */
export const CAL_LAYOUT = {aspect: 1.24, perf: 57 / 1240, holeY: 26 / 1240, holeX0: 0.045, holeDX: 0.07, holes: 14};
const L = CAL_LAYOUT;
const PITCH = 0.9; // sheet spacing in the stack
const SHEET = 0.45; // sheet thickness
const BOARD = 7; // chipboard back
const HANG = 86; // hanger ring above the top of the sheets
const PEEL = 0.12; // seconds from first lift to the rip

/** Where on the pad (pad-local, origin = top centre of the sheets, front = +z) a sheet's printed pixel lands. */
export function calendarPoint(w: number, n: number, u: number, v: number): V3 {
  const H = w * L.aspect;
  return [-w / 2 + u * w, -v * H, n * PITCH + SHEET];
}
/** Offset from the hanger ring (the pivot) to the pad's local origin. */
export const calendarOrigin = (n: number): V3 => [0, -HANG, -((n * PITCH - BOARD) / 2)];

/** The bent shape of a sheet hanging from its top edge: angle th0 at the top, curvature k, twist across the width. */
function bendSheet(rest: Float32Array, out: THREE.BufferAttribute, w: number, th0: number, k: number, twA: number, twK: number) {
  for (let i = 0; i < out.count; i++) {
    const x = rest[i * 2], s = -rest[i * 2 + 1];
    const xn = x / (w / 2);
    const th = th0 * (1 + twA * xn);
    const kk = k * (1 + twK * xn);
    let Y: number, Z: number;
    if (Math.abs(kk) < 1e-7) {
      Y = -s * Math.cos(th);
      Z = s * Math.sin(th);
    } else {
      Y = -(Math.sin(th + kk * s) - Math.sin(th)) / kk;
      Z = (Math.cos(th) - Math.cos(th + kk * s)) / kk;
    }
    out.setXYZ(i, x, Y, Z);
  }
  out.needsUpdate = true;
}

type Leaf = {
  t0: number;
  sd: number;
  v: V3;
  om: V3;
  f1: number;
  f2: number;
  twA: number;
  twK: number;
  jit: [number, number];
  geo: THREE.PlaneGeometry;
  rest: Float32Array;
  centroid: THREE.Vector3;
};

export const TearCalendar: React.FC<{
  /** Texture names, top sheet first; the last one is never torn. */
  pages: string[];
  w: number;
  /** When each sheet (except the last) starts to tear, seconds. */
  tears: number[];
  /** World position of the hanger ring. */
  pivot: V3;
  seed?: number;
}> = ({pages, w, tears, pivot, seed = 7}) => {
  const n = pages.length;
  const H = w * L.aspect;
  const hs = H * L.perf; // stub (stays in the binding)
  const hb = H - hs; // body (tears off)
  const zMid = (n * PITCH - BOARD) / 2;
  const outer = useRef<THREE.Group>(null);
  const flyG = useRef<(THREE.Group | null)[]>([]);
  const flyM = useRef<(THREE.Group | null)[]>([]);
  const bodies = useRef<(THREE.Mesh | null)[]>([]);

  const mats = useMemo(() => {
    const nrm = tex('paper_n.jpg', {linear: true, repeat: true});
    nrm.repeat.set(2.5, 2.5 * L.aspect);
    const edge = new THREE.MeshStandardMaterial({color: '#e6dfcc', roughness: 0.92});
    const back = new THREE.MeshStandardMaterial({color: '#e2dac8', roughness: 0.93, normalMap: nrm, normalScale: new THREE.Vector2(0.45, 0.45), side: THREE.BackSide});
    const backFront = back.clone();
    backFront.side = THREE.FrontSide;
    const sheets = pages.map((name) => {
      const mk = (rep: number, off: number) => {
        const m = tex(name, {clone: true});
        m.repeat.set(1, rep);
        m.offset.set(0, off);
        return new THREE.MeshStandardMaterial({map: m, color: '#d9d3c7', roughness: 0.86, normalMap: nrm, normalScale: new THREE.Vector2(0.3, 0.3), envMapIntensity: 0.3});
      };
      return {stub: mk(hs / H, 1 - hs / H), body: mk(hb / H, 0)};
    });
    const boardN = tex('paper_n.jpg', {linear: true, repeat: true});
    boardN.repeat.set(4, 5);
    const board = new THREE.MeshStandardMaterial({color: '#867e72', roughness: 0.95, normalMap: boardN, normalScale: new THREE.Vector2(1.1, 1.1)});
    const wire = new THREE.MeshStandardMaterial({color: '#c5c8ce', metalness: 1, roughness: 0.26, envMapIntensity: 1.1});
    return {edge, back, backFront, sheets, board, wire};
  }, [pages.join(','), w]);

  // per-sheet tear parameters and the bendable sheet geometry
  const leaves = useMemo<Leaf[]>(() => {
    const r = rng(seed * 977 + 5);
    return pages.slice(0, n - 1).map((_, i) => {
      const sd = (i % 2 === 0 ? 1 : -1) * (r() < 0.2 ? -1 : 1);
      const geo = new THREE.PlaneGeometry(w, hb, 14, 18);
      geo.translate(0, -hb / 2, 0);
      const p = geo.attributes.position as THREE.BufferAttribute;
      const rest = new Float32Array(p.count * 2);
      for (let k = 0; k < p.count; k++) {
        rest[k * 2] = p.getX(k);
        rest[k * 2 + 1] = p.getY(k);
      }
      const leaf: Leaf = {
        t0: tears[i] ?? 1e9, sd,
        // thrown mostly sideways and up, so sheets clear the frame instead of covering the lens
        v: [sd * (1700 + 800 * r()), 650 + 500 * r(), 380 + 420 * r()],
        om: [-(2.4 + 2.6 * r()), sd * (0.7 + 1.5 * r()), sd * (1.1 + 2.2 * r())],
        f1: 6 + 4 * r(), f2: 9 + 5 * r(), twA: 0.5 * sd, twK: 0.45 * sd,
        jit: [(r() - 0.5) * 2.6, (r() - 0.5) * 0.26],
        geo, rest, centroid: new THREE.Vector3(),
      };
      // the sheet's shape at the moment it lets go; it tumbles about that shape's centre
      bendSheet(rest, p, w, 0.45, 1.45 / hb, leaf.twA, leaf.twK);
      geo.computeBoundingBox();
      geo.boundingBox!.getCenter(leaf.centroid);
      return leaf;
    });
  }, [pages.join(','), w, tears.join(','), seed]);

  // stack geometry: sheet i (0 = top) sits at z = (n - 1 - i) * PITCH above the board
  const zOf = (i: number) => SHEET / 2 + (n - 1 - i) * PITCH + 0.05;
  const jitOf = (i: number): [number, number] => (i < n - 1 ? leaves[i].jit : [0, 0]);

  // binding: twin wire loops through each hole, over the top edge
  const binding = useMemo(() => {
    const holeY = -H * L.holeY;
    const half = (n * PITCH + BOARD) / 2 + 1.5;
    const topClear = H * L.holeY;
    // smallest loop that clears the stack's faces at the top edge: R^2 - (R - topClear)^2 >= half^2
    const R = Math.max(16, (half * half + topClear * topClear) / (2 * topClear) + 2);
    const loop = new THREE.TorusGeometry(R, 1.15, 8, 40);
    const items: {pos: V3}[] = [];
    for (let k = 0; k < L.holes; k++) {
      const x = -w / 2 + (L.holeX0 + L.holeDX * k) * w;
      for (const dx of [-3.6, 3.6]) items.push({pos: [x + dx, holeY + R, zMid]});
    }
    // hanger: a narrow wire V from the spine up to a ring that hooks over the line
    const pts = [[-13, holeY + 2 * R - 3], [-9, HANG * 0.45], [-3, HANG - 10], [0, HANG - 8.5], [3, HANG - 10], [9, HANG * 0.45], [13, holeY + 2 * R - 3]]
      .map(([x, y]) => new THREE.Vector3(x, y, zMid));
    const hanger = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 1.5, 8, false);
    const ring = new THREE.TorusGeometry(7.5, 1.5, 8, 28);
    return {loop, items, hanger, ring, R};
  }, [w, H, n]);

  const sway = useMemo(() => [wobble(seed * 11 + 1, 0.45), wobble(seed * 11 + 2, 0.4), wobble(seed * 11 + 3, 0.35)], [seed]);

  useAnim((t) => {
    const G = outer.current;
    if (G) {
      // the pad swings on its ring; each rip yanks it toward the lens and to the side of the pull
      let rz = 0.35 * sway[0](t), rx = 0.22 * sway[1](t), ry = 0.3 * sway[2](t);
      for (const lf of leaves) {
        const tau = t - lf.t0 - PEEL * 0.6;
        if (tau < 0 || tau > 3) continue;
        const e = Math.exp(-2.6 * tau);
        rz += 1.25 * lf.sd * e * Math.sin(9.5 * tau);
        rx += 0.9 * e * Math.sin(8.0 * tau + 0.5);
        ry += 0.5 * lf.sd * e * Math.sin(7.0 * tau + 1.2);
      }
      G.position.set(pivot[0], pivot[1], pivot[2]);
      G.rotation.set(rx * DEG, ry * DEG, rz * DEG);
    }
    leaves.forEach((lf, i) => {
      const tau = t - lf.t0;
      const body = bodies.current[i];
      if (body) body.visible = tau < 0;
      const g = flyG.current[i], m = flyM.current[i];
      if (!g || !m) return;
      const flying = tau >= 0 && tau < PEEL + 0.95;
      g.visible = flying;
      // the transform is kept up to date even off-screen, so the blur planner never sees a jump
      const tc = Math.min(Math.max(tau, 0), PEEL + 0.95);
      const pos = lf.geo.attributes.position as THREE.BufferAttribute;
      let th0: number, k: number;
      let d: V3 = [0, 0, 0];
      let rot: V3 = [0, 0, 0];
      if (tc < PEEL) {
        // peel: the bottom lifts toward the lens and curls, the leading corner first
        const u = tc / PEEL;
        const e = u * u;
        th0 = 0.45 * e;
        k = ((1.9 - 0.45) * e) / hb;
      } else {
        // free flight: drag-limited throw, gravity, tumbling, and the paper fluttering as it goes
        const tf = tc - PEEL;
        const dr = (1 - Math.exp(-0.7 * tf)) / 0.7;
        d = [lf.v[0] * dr, lf.v[1] * dr - 0.5 * 420 * tf * tf, lf.v[2] * dr];
        const ar = (1 - Math.exp(-0.6 * tf)) / 0.6;
        rot = [lf.om[0] * ar, lf.om[1] * ar, lf.om[2] * ar];
        th0 = 0.45 * Math.exp(-2.5 * tf) + 0.32 * Math.sin(2 * Math.PI * lf.f1 * tf) * Math.exp(-1.2 * tf);
        k = (1.45 * Math.exp(-2.0 * tf) + 0.95 * Math.sin(2 * Math.PI * lf.f2 * tf) * Math.exp(-1.0 * tf)) / hb;
      }
      if (flying) {
        bendSheet(lf.rest, pos, w, th0, k, lf.twA, lf.twK);
        lf.geo.computeVertexNormals();
      }
      // the hinge (perforation) of this sheet in pad space; the sheet turns about its own centre once free
      const c = lf.centroid;
      const [jx] = lf.jit;
      g.position.set(jx + c.x + d[0], -hs + c.y + d[1], zOf(i) + SHEET / 2 + c.z + d[2]);
      g.rotation.set(rot[0], rot[1], rot[2]);
      m.position.set(-c.x, -c.y, -c.z);
    });
  });

  return (
    <group ref={outer}>
      <group position={calendarOrigin(n)}>
        {/* chipboard back, a little longer than the sheets */}
        <mesh position={[0, -(H + 30) / 2, -BOARD / 2]} material={mats.board} castShadow receiveShadow>
          <boxGeometry args={[w + 6, H + 30, BOARD]} />
        </mesh>
        <group position={[0, -(H + 30) / 2, -BOARD]}>
          <DropShadow w={w + 6} h={H + 30} z={0} strength={0.9} />
        </group>
        {/* the stack: every sheet is a stub and a body, slightly out of line with its neighbours */}
        {pages.map((_, i) => {
          const [jx, jr] = jitOf(i);
          const sm = mats.sheets[i];
          const z = zOf(i);
          return (
            <group key={i}>
              <mesh position={[jx, -hs / 2, z]} castShadow receiveShadow material={[mats.edge, mats.edge, mats.edge, mats.edge, sm.stub, mats.backFront]}>
                <boxGeometry args={[w, hs, SHEET]} />
              </mesh>
              <mesh ref={(el) => { bodies.current[i] = el; }} position={[jx, -hs - hb / 2, z]} rotation={[0, 0, jr * DEG]} castShadow receiveShadow
                material={[mats.edge, mats.edge, mats.edge, mats.edge, sm.body, mats.backFront]}>
                <boxGeometry args={[w, hb, SHEET]} />
              </mesh>
            </group>
          );
        })}
        {/* the torn sheets in flight: front print and plain back share one bending surface */}
        {leaves.map((lf, i) => (
          <group key={'f' + i} ref={(el) => { flyG.current[i] = el; }} visible={false}>
            <group ref={(el) => { flyM.current[i] = el; }}>
              <mesh geometry={lf.geo} material={mats.sheets[i].body} castShadow receiveShadow />
              <mesh geometry={lf.geo} material={mats.back} castShadow receiveShadow />
            </group>
          </group>
        ))}
        {binding.items.map((b, i) => (
          <mesh key={'w' + i} geometry={binding.loop} material={mats.wire} position={b.pos} rotation={[0, Math.PI / 2, 0]} castShadow />
        ))}
        <mesh geometry={binding.hanger} material={mats.wire} castShadow />
        <mesh geometry={binding.ring} material={mats.wire} position={[0, HANG, zMid]} rotation={[0, Math.PI / 2, 0]} castShadow />
      </group>
      <FlyProbes refs={flyG} count={leaves.length} />
    </group>
  );
};

/** The motion-blur planner watches every sheet (their transforms are always current, so positions never jump). */
const FlyProbes: React.FC<{refs: React.MutableRefObject<(THREE.Group | null)[]>; count: number}> = ({refs, count}) => (
  <>
    {Array.from({length: count}, (_, i) => <Probe key={i} get={() => refs.current[i]} />)}
  </>
);
const Probe: React.FC<{get: () => THREE.Object3D | null}> = ({get}) => {
  const proxy = useMemo(() => ({get current() { return get(); }}), []);
  useProbe(proxy as React.RefObject<THREE.Object3D | null>);
  return null;
};
