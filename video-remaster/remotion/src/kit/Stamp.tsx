// A physical rubber stamp: a lacquered wooden block with a knob handle and a red rubber die. It drops
// out of the lens on an exponential curve, slams the paper (squash, camera shake comes from the scene),
// and springs back up and away, leaving a wet ink impression that soaks into the paper grain.
import React, {useMemo, useRef} from 'react';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {useAnim, useProbe} from './clock';
import {tex} from './assets';
import {clamp, expoIn, springAt} from './motion';

const INK_FRAG = `
uniform sampler2D uMap; uniform sampler2D uGrain; uniform float uAge; uniform vec3 uColor; uniform float uOpacity;
varying vec2 vUv;
void main() {
  vec4 s = texture2D(uMap, vUv);
  float g = texture2D(uGrain, vUv * 3.0).r;
  // wet at contact (dense, slightly spread), then it soaks in: the paper grain breaks the ink up
  float wet = exp(-uAge * 5.0);
  float a = s.a * mix(0.78 + 0.22 * g, 1.0, wet) * uOpacity;
  vec3 c = mix(uColor * (0.82 + 0.3 * g), uColor * 1.08, wet);
  if (a < 0.01) discard;
  gl_FragColor = vec4(c, a);
}`;
const INK_VERT = `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;

/**
 * Lives in the local frame of the surface it hits (+z = out of the paper). `w` is the impression width;
 * its height follows the stamp texture's aspect.
 */
export const Stamp: React.FC<{
  tex: string;
  w: number;
  at: number;
  pos?: [number, number, number];
  /** In-plane rotation of the impression (degrees). */
  angle?: number;
  color?: string;
  /** Where the stamp comes from and goes back to (local, relative to the impression). */
  from?: [number, number, number];
  /** Leave the impression to the surface (e.g. a Browser3D 'ink' mark that scrolls with the page). */
  ink?: boolean;
}> = ({tex: tname, w, at, pos = [0, 0, 0], angle = -8, color = '#b3191c', from = [160, 260, 1500], ink: ownInk = true}) => {
  const map = tex(tname);
  const img = map.image as {width: number; height: number};
  const h = (w * img.height) / img.width;
  const tool = useRef<THREE.Group>(null);
  const ink = useRef<THREE.Mesh>(null);
  const parts = useMemo(() => {
    const pad = 1.08;
    const baseH = Math.min(w, h) * 0.22;
    // lacquered beech: real grain from the desk wood texture, run along the block
    const grain = tex('desk_wood.jpg', {repeat: true});
    grain.repeat.set(0.16, 0.09);
    const wood = new THREE.MeshPhysicalMaterial({color: '#ffd2a0', map: grain, roughness: 0.4, clearcoat: 0.75, clearcoatRoughness: 0.22, envMapIntensity: 0.55,
      emissive: new THREE.Color('#3a2210'), emissiveIntensity: 0.25});
    // index label on top of the block: what the stamp prints, readable from above
    const label = new THREE.MeshStandardMaterial({color: '#e8e0cc', roughness: 0.85});
    const labelInk = new THREE.MeshStandardMaterial({map, color: '#ffffff', roughness: 0.8, transparent: true, depthWrite: false});
    const rubber = new THREE.MeshStandardMaterial({color: '#7a1414', roughness: 0.75});
    const brass = new THREE.MeshStandardMaterial({color: '#b08a4a', metalness: 0.9, roughness: 0.35, envMapIntensity: 0.8});
    const base = new RoundedBoxGeometry(w * pad, h * pad, baseH, 3, Math.min(w, h) * 0.05);
    const die = new RoundedBoxGeometry(w * pad * 0.98, h * pad * 0.98, baseH * 0.18, 2, 4);
    const knob = new THREE.LatheGeometry(
      [[0, 0], [w * 0.11, 0], [w * 0.075, h * 0.12], [w * 0.065, h * 0.35], [w * 0.1, h * 0.52], [w * 0.11, h * 0.6], [w * 0.06, h * 0.68], [0, h * 0.69]]
        .map(([x, y]) => new THREE.Vector2(x, y)), 28);
    const ferrule = new THREE.CylinderGeometry(w * 0.115, w * 0.12, h * 0.05, 28);
    const inkMat = new THREE.ShaderMaterial({vertexShader: INK_VERT, fragmentShader: INK_FRAG, transparent: true, depthWrite: false,
      uniforms: {uMap: {value: map}, uGrain: {value: tex('ink_grain.png', {linear: true, repeat: true})}, uAge: {value: 0},
        uColor: {value: new THREE.Color(color)}, uOpacity: {value: 0}},
      polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
    // the die face: raised letters wet with ink. Same layout as the impression, seen from below it reads mirrored.
    const dieInk = new THREE.MeshStandardMaterial({map, color: '#5c1414', roughness: 0.22, alphaTest: 0.35, side: THREE.BackSide, envMapIntensity: 0.7});
    return {baseH, wood, rubber, brass, base, die, knob, ferrule, inkMat, dieInk, label, labelInk};
  }, [tname, w, h, color]);
  useProbe(tool);
  useAnim((t) => {
    const g = tool.current;
    if (!g) return;
    const tau = t - at;
    // down: exponential drop over 0.24 s; contact 0.07 s; back up on a spring
    let k: number;
    let squash = 1;
    if (tau < 0) k = 1 - expoIn(clamp((tau + 0.24) / 0.24));
    else if (tau < 0.07) {
      k = 0;
      squash = 1 - 0.12 * Math.sin((Math.PI * tau) / 0.07);
    } else k = springAt(tau - 0.07, {stiffness: 90, damping: 14});
    const lift = Math.max(0, k);
    // the group origin is the rubber face, so the contact is exact and the squash compresses toward the paper
    g.position.set(pos[0] + from[0] * lift, pos[1] + from[1] * lift, pos[2] + 0.5 + from[2] * lift);
    g.rotation.set(0.35 * lift, -0.25 * lift, (angle * Math.PI) / 180 + 0.4 * lift);
    g.scale.set(1, 1, squash);
    g.visible = tau > -0.26 && lift < 0.98;
    const m = ink.current;
    if (m) {
      m.visible = ownInk && tau >= 0;
      const u = parts.inkMat.uniforms;
      u.uAge.value = Math.max(0, tau);
      u.uOpacity.value = tau < 0 ? 0 : 0.93;
    }
  });
  return (
    <>
      <mesh ref={ink} position={[pos[0], pos[1], pos[2] + 0.6]} rotation={[0, 0, (angle * Math.PI) / 180]} material={parts.inkMat} renderOrder={6}>
        <planeGeometry args={[w, h]} />
      </mesh>
      <group ref={tool}>
        <mesh material={parts.dieInk} position={[0, 0, -0.3]}>
          <planeGeometry args={[w, h]} />
        </mesh>
        <mesh geometry={parts.die} material={parts.rubber} position={[0, 0, parts.baseH * 0.09]} castShadow />
        <mesh geometry={parts.base} material={parts.wood} position={[0, 0, parts.baseH * 0.68]} castShadow receiveShadow />
        <mesh material={parts.label} position={[0, 0, parts.baseH * 1.18 + 0.25]} receiveShadow>
          <planeGeometry args={[w * 0.9, h * 0.86]} />
        </mesh>
        <mesh material={parts.labelInk} position={[0, 0, parts.baseH * 1.18 + 0.45]} renderOrder={4}>
          <planeGeometry args={[w * 0.82, h * 0.78]} />
        </mesh>
        <mesh geometry={parts.ferrule} material={parts.brass} position={[0, 0, parts.baseH * 1.18 + h * 0.025]} rotation={[Math.PI / 2, 0, 0]} castShadow />
        <mesh geometry={parts.knob} material={parts.wood} position={[0, 0, parts.baseH * 1.18 + h * 0.05]} rotation={[Math.PI / 2, 0, 0]} castShadow />
      </group>
    </>
  );
};
