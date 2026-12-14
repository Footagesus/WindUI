// A newspaper clipping folded in half, hanging from a clothespin on the line. At `release` the folded-up
// lower half drops open under gravity, swings past, and settles with the crease still bent. The flap
// bends against the air as it moves, the clipping rocks on its pin, and the back of the sheet is printed.
import React, {useMemo, useRef} from 'react';
import * as THREE from 'three';
import {useAnim, useProbe} from './clock';
import {tex} from './assets';
import {DEG, wobble} from './motion';
import {ClothesPin} from './Card';

type V3 = [number, number, number];

/** Flap angle over time: -PI is folded up in front, 0 hangs straight down. Pendulum with damping and drag. */
function flapTrack(a0: number, eq: number, w0 = 12, zeta = 0.35, cd = 0.05, T = 4, dt = 1 / 1500) {
  const N = Math.ceil(T / dt);
  const A = new Float32Array(N + 1), V = new Float32Array(N + 1);
  let a = a0, v = 0;
  for (let i = 0; i <= N; i++) {
    A[i] = a;
    V[i] = v;
    const acc = -w0 * w0 * Math.sin(a - eq) - 2 * zeta * w0 * v - cd * v * Math.abs(v);
    v += acc * dt;
    a += v * dt;
  }
  return (tau: number): [number, number] => {
    if (tau <= 0) return [a0, 0];
    const x = Math.min(N - 1, tau / dt);
    const i = Math.floor(x), f = x - i;
    return [A[i] + (A[i + 1] - A[i]) * f, V[i] + (V[i + 1] - V[i]) * f];
  };
}

/** Bend a hanging sheet (rest x, y<=0 below its top edge): angle a at the top, curvature k (direction (0,-cos, -sin)). */
function bendFlap(rest: Float32Array, out: THREE.BufferAttribute, a: number, k: number, curl: number, w: number) {
  for (let i = 0; i < out.count; i++) {
    const x = rest[i * 2], s = -rest[i * 2 + 1];
    let Y: number, Z: number;
    if (Math.abs(k) < 1e-7) {
      Y = -s * Math.cos(a);
      Z = -s * Math.sin(a);
    } else {
      Y = -(Math.sin(a + k * s) - Math.sin(a)) / k;
      Z = (Math.cos(a + k * s) - Math.cos(a)) / k;
    }
    // a little cross-curl: newsprint never lies dead flat
    const xn = x / (w / 2);
    out.setXYZ(i, x, Y, Z + curl * (xn * xn - 0.33));
  }
  out.needsUpdate = true;
}

export const FoldedClipping: React.FC<{
  front: string;
  back: string;
  w: number;
  /** World position of the clothespin on the line. */
  pivot: V3;
  release: number;
  seed?: number;
}> = ({front, back, w, pivot, release, seed = 3}) => {
  const img = tex(front).image as {width: number; height: number};
  const H = (w * img.height) / img.width;
  const half = H / 2;
  const topY = 16; // the paper's top edge sits just above the line, under the pin
  const g = useRef<THREE.Group>(null);
  const flapRef = useRef<THREE.Mesh>(null);
  const track = useMemo(() => flapTrack(-Math.PI + 0.3, -0.19), []);
  const sw = useMemo(() => [wobble(seed * 7 + 1, 0.5), wobble(seed * 7 + 2, 0.45), wobble(seed * 7 + 3, 0.4)], [seed]);
  const parts = useMemo(() => {
    const nrm = tex('paper_n.jpg', {linear: true, repeat: true});
    nrm.repeat.set(3, 3 * (H / w));
    const mk = (name: string, off: number, side: THREE.Side) => {
      const m = tex(name, {clone: true});
      m.repeat.set(1, 0.5);
      m.offset.set(0, off);
      return new THREE.MeshStandardMaterial({map: m, alphaTest: 0.5, roughness: 0.9, normalMap: nrm, normalScale: new THREE.Vector2(0.4, 0.4),
        side, envMapIntensity: 0.25, color: '#f2ede2'});
    };
    const topF = mk(front, 0.5, THREE.FrontSide), topB = mk(back, 0.5, THREE.BackSide);
    const flapF = mk(front, 0, THREE.FrontSide), flapB = mk(back, 0, THREE.BackSide);
    // upper half: a gently curled sheet from the pin down to the crease
    const top = new THREE.PlaneGeometry(w, half, 16, 8);
    top.translate(0, -half / 2, 0);
    const tp = top.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < tp.count; i++) {
      const xn = tp.getX(i) / (w / 2), yn = -tp.getY(i) / half;
      tp.setZ(i, 5 * (xn * xn - 0.33) + 6 * yn * yn);
    }
    top.computeVertexNormals();
    const flap = new THREE.PlaneGeometry(w, half, 18, 16);
    flap.translate(0, -half / 2, 0);
    const fp = flap.attributes.position as THREE.BufferAttribute;
    const rest = new Float32Array(fp.count * 2);
    for (let i = 0; i < fp.count; i++) {
      rest[i * 2] = fp.getX(i);
      rest[i * 2 + 1] = fp.getY(i);
    }
    return {topF, topB, flapF, flapB, top, flap, rest};
  }, [front, back, w, H]);
  useProbe(g);
  useAnim((t) => {
    const G = g.current;
    if (!G) return;
    const tau = t - release;
    const [a, v] = track(tau);
    // the falling flap pulls the sheet forward on its pin, then it rocks back
    const kick = tau > 0.12 ? Math.exp(-2.4 * (tau - 0.12)) * Math.sin(7.5 * (tau - 0.12)) : 0;
    G.position.set(pivot[0], pivot[1], pivot[2]);
    G.rotation.set((0.4 * sw[0](t) + 3.2 * kick) * DEG, (0.9 * sw[1](t)) * DEG, (0.6 * sw[2](t) + 0.8 * kick) * DEG);
    // air drag bends the flap's free edge against its motion
    const lag = Math.max(-1.1, Math.min(1.1, -0.075 * v));
    bendFlap(parts.rest, parts.flap.attributes.position as THREE.BufferAttribute, a, lag / half, 4, w);
    parts.flap.computeVertexNormals();
  });
  const crease = topY - half;
  return (
    <group ref={g}>
      {/* a real peg is ~7 cm long against a ~40 cm clipping */}
      <group position={[0, -8, 9]} scale={2.2}>
        <ClothesPin />
      </group>
      <group position={[0, topY, 0]}>
        <mesh geometry={parts.top} material={parts.topF} castShadow receiveShadow />
        <mesh geometry={parts.top} material={parts.topB} castShadow receiveShadow />
      </group>
      <group position={[0, crease, 6.6]}>
        <mesh ref={flapRef} geometry={parts.flap} material={parts.flapF} castShadow receiveShadow />
        <mesh geometry={parts.flap} material={parts.flapB} castShadow receiveShadow />
      </group>
    </group>
  );
};
