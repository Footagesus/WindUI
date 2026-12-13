// Mechanical rolling counter: real drums printed with 0-9, each turning on its axle behind a
// window plate. Lower drums carry the higher ones over (odometer), so digits roll, never pop.
import React, {useEffect, useMemo, useRef} from 'react';
import * as THREE from 'three';
import {useAnim, useClock} from './clock';
import {tex} from './assets';
import {odometerDigit} from './motion';

const TAU = Math.PI * 2;

/**
 * The front arc of a drum around the X axis: only the part a window can ever show. Turning the drum
 * scrolls its printed strip across this arc (texture offset), so the counter stays shallow enough to
 * sit on a card. Digits are upright at the front; faces point outward.
 */
function drumArc(r: number, width: number, half: number, seg = 28) {
  const pos: number[] = [], nor: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let i = 0; i <= seg; i++) {
    const psi = -half + (2 * half * i) / seg; // 0 at the front, + upward
    for (const sx of [-0.5, 0.5]) {
      pos.push(sx * width, r * Math.sin(psi), r * Math.cos(psi));
      nor.push(0, Math.sin(psi), Math.cos(psi));
      uv.push(sx + 0.5, psi / TAU);
    }
  }
  for (let i = 0; i < seg; i++) {
    const a = i * 2, b = a + 1, c = a + 2, d = a + 3;
    idx.push(a, b, c, b, d, c);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}

/** Depth of the counter body behind its window plate (world units), for mounting it on a surface. */
export const counterDepth = (size: number) => size * 0.3;

/** Strip offset (in turns) that brings continuous digit value d (0..10) to the front. */
const turnFor = (d: number) => 0.95 - d / 10;

export const Counter3D: React.FC<{
  value: (t: number) => number;
  digits: number;
  size: number;
  pos?: [number, number, number];
  rot?: [number, number, number];
  dark?: boolean;
  /** Hide leading zeros (their drums show blank). */
  blankLeading?: boolean;
  plate?: string;
}> = ({value, digits, size, pos = [0, 0, 0], rot = [0, 0, 0], dark = false, blankLeading = true, plate = '#18171a'}) => {
  const clock = useClock();
  const r = (10 * size) / TAU;
  const dw = size * 0.8;
  const gap = size * 0.12;
  const W = digits * dw + (digits - 1) * gap;
  const D = counterDepth(size);
  // the arc covers the window (+-0.56 size) with margin for oblique views
  const half = Math.asin(Math.min(0.95, (size * 0.8) / r));
  const geo = useMemo(() => drumArc(r, dw, half), [r, dw, half]);
  const mats = useMemo(() => {
    const src = tex(dark ? 'digits_dark.jpg' : 'digits.jpg');
    // one strip per drum: clones share the image, each scrolls on its own
    const drums = Array.from({length: digits}, () => {
      const map = src.clone();
      map.wrapT = THREE.RepeatWrapping;
      map.needsUpdate = true;
      return new THREE.MeshStandardMaterial({map, color: '#d9d3c6', roughness: 0.55, envMapIntensity: 0.35});
    });
    const blank = new THREE.MeshStandardMaterial({color: dark ? '#141214' : '#e2dccb', roughness: 0.7});
    const face = new THREE.MeshPhysicalMaterial({color: plate, roughness: 0.45, metalness: 0.25, clearcoat: 0.55, clearcoatRoughness: 0.3, envMapIntensity: 0.55});
    const inner = new THREE.MeshStandardMaterial({color: '#0b0a0c', roughness: 0.9});
    return {drums, blank, face, inner};
  }, [dark, plate, digits]);
  // window plate: a slab with one rounded window per drum, extruded with a bevel
  const plateGeo = useMemo(() => {
    const padX = size * 0.28, padY = size * 0.42;
    const w = W + padX * 2, h = size * 1.12 + padY * 2;
    const s = new THREE.Shape();
    const rr = size * 0.12;
    const rect = (sh: THREE.Shape | THREE.Path, x: number, y: number, ww: number, hh: number, rad: number) => {
      sh.moveTo(x + rad, y);
      sh.lineTo(x + ww - rad, y);
      sh.quadraticCurveTo(x + ww, y, x + ww, y + rad);
      sh.lineTo(x + ww, y + hh - rad);
      sh.quadraticCurveTo(x + ww, y + hh, x + ww - rad, y + hh);
      sh.lineTo(x + rad, y + hh);
      sh.quadraticCurveTo(x, y + hh, x, y + hh - rad);
      sh.lineTo(x, y + rad);
      sh.quadraticCurveTo(x, y, x + rad, y);
    };
    rect(s, -w / 2, -h / 2, w, h, rr * 1.6);
    for (let i = 0; i < digits; i++) {
      const hole = new THREE.Path();
      const x = -W / 2 + i * (dw + gap);
      rect(hole, x - size * 0.02, -size * 0.56, dw + size * 0.04, size * 1.12, rr * 0.7);
      s.holes.push(hole);
    }
    const g = new THREE.ExtrudeGeometry(s, {depth: size * 0.08, bevelEnabled: true, bevelThickness: size * 0.03, bevelSize: size * 0.025, bevelSegments: 3, curveSegments: 8});
    return {g, w, h};
  }, [W, size, digits]);
  const drums = useRef<(THREE.Mesh | null)[]>([]);
  // spinning drums are invisible to the probe-based blur planner: report their surface speed
  useEffect(() => {
    const f = (t: number) => {
      const dt = 1 / 60;
      const v0 = value(t - dt), v1 = value(t + dt);
      const units = Math.abs(v1 - v0) / (2 * dt) / 30; // value change per frame (units digit)
      return Math.min(400, Math.min(units, 3) * size * 0.35);
    };
    clock.speeds.add(f);
    return () => {
      clock.speeds.delete(f);
    };
  }, [clock]);
  useAnim((t) => {
    const v = Math.max(0, value(t));
    const lead = Math.floor(v).toString().length;
    for (let i = 0; i < digits; i++) {
      const m = drums.current[i];
      if (!m) continue;
      const place = digits - 1 - i;
      const d = odometerDigit(v, place);
      const mat = mats.drums[i];
      mat.map!.offset.y = turnFor(d) - Math.floor(turnFor(d));
      const isLead = blankLeading && place >= lead && place > 0;
      m.material = isLead ? mats.blank : mat;
    }
  });
  // origin = the mounting surface (back of the housing); the plate face is D + ~0.2 size in front of it
  return (
    <group position={pos} rotation={[rot[0] * (Math.PI / 180), rot[1] * (Math.PI / 180), rot[2] * (Math.PI / 180)]}>
      {/* housing: walls and a back boxing in the drums, dark inside */}
      {(() => {
        const th = size * 0.06, hw = plateGeo.w * 0.96, hh = plateGeo.h * 0.94;
        const box = (k: string, p: [number, number, number], a: [number, number, number], m: THREE.Material) => (
          <mesh key={k} position={p} castShadow receiveShadow material={m}>
            <boxGeometry args={a} />
          </mesh>
        );
        return [
          box('t', [0, hh / 2 - th / 2, D / 2], [hw, th, D], mats.face),
          box('b', [0, -hh / 2 + th / 2, D / 2], [hw, th, D], mats.face),
          box('l', [-hw / 2 + th / 2, 0, D / 2], [th, hh, D], mats.face),
          box('r', [hw / 2 - th / 2, 0, D / 2], [th, hh, D], mats.face),
          box('k', [0, 0, th / 2], [hw - th * 2, hh - th * 2, th], mats.inner),
        ];
      })()}
      {Array.from({length: digits}, (_, i) => (
        <mesh key={i} ref={(el) => { drums.current[i] = el; }} geometry={geo} material={mats.drums[i]}
          position={[-W / 2 + dw / 2 + i * (dw + gap), 0, D + size * 0.03 - r]} castShadow receiveShadow />
      ))}
      <mesh geometry={plateGeo.g} material={mats.face} position={[0, 0, D + size * 0.06]} castShadow receiveShadow />
    </group>
  );
};
