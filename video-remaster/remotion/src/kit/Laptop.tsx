// A real 3D laptop: rounded aluminium shell, instanced keycaps, glossy bezel and an LCD panel
// shader that resolves into RGB subpixels when the camera pushes in far enough to see them.
import React, {useMemo, useRef} from 'react';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {useAnim} from './clock';
import {DEG} from './motion';

export const SCREEN = {w: 1380, h: 862.5, res: [1440, 900] as [number, number]};
const BASE = {w: 1500, d: 1000, t: 34};
const LID = {w: 1500, h: 960, t: 16};

const LCD_VERT = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const LCD_FRAG = `
uniform sampler2D map; uniform vec2 res; uniform float bright; uniform float sheen;
varying vec2 vUv;
void main() {
  vec2 p = vUv * res;
  vec2 fw = fwidth(p);
  float mag = 1.0 / max(max(fw.x, fw.y), 1e-5);      // fragments per panel pixel
  vec3 base = texture2D(map, vUv).rgb;
  vec2 cell = floor(p);
  vec2 f = fract(p);
  vec3 own = texture2D(map, (cell + 0.5) / res, -16.0).rgb; // the panel pixel's own colour, unfiltered
  // RGB stripe subpixels with dark gaps (the black matrix)
  float sx = f.x * 3.0;
  float k = floor(sx);
  float fx = fract(sx);
  float stripe = smoothstep(0.0, 0.16, fx) * smoothstep(1.0, 0.84, fx);
  float row = smoothstep(0.0, 0.07, f.y) * smoothstep(1.0, 0.93, f.y);
  vec3 m = k < 0.5 ? vec3(1.0, 0.06, 0.04) : (k < 1.5 ? vec3(0.05, 1.0, 0.08) : vec3(0.06, 0.08, 1.0));
  vec3 sub = own * m * stripe * row * 1.35;
  // the screen-door grid appears first, then each pixel splits into its three emitters
  float door = 0.84 + 0.16 * row * smoothstep(0.0, 0.05, f.x) * smoothstep(1.0, 0.95, f.x);
  vec3 col = mix(base, own * door, smoothstep(2.0, 5.0, mag));
  col = mix(col, sub, smoothstep(6.0, 16.0, mag));
  // a faint diagonal reflection across the glass
  float d = vUv.x * 0.8 + vUv.y * 0.55;
  col += vec3(0.020, 0.024, 0.030) * sheen * (smoothstep(0.55, 0.75, d) * smoothstep(0.98, 0.78, d));
  gl_FragColor = vec4(col * bright, 1.0);
}`;

export type ScreenPainter = (ctx: CanvasRenderingContext2D, t: number, w: number, h: number) => void;

export const Laptop: React.FC<{
  pos?: [number, number, number];
  rotY?: number;
  open?: number;
  paint: ScreenPainter;
  fps?: number;
  bright?: number;
  /** Screen light on the keyboard and desk over time (1 = default); follow the page's brightness. */
  glow?: (t: number) => number;
}> = ({pos = [0, 0, 0], rotY = 0, open = 104, paint, fps = 30, bright = 1.0, glow}) => {
  const canvas = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = SCREEN.res[0];
    c.height = SCREEN.res[1];
    return c;
  }, []);
  const ctex = useMemo(() => {
    const t = new THREE.CanvasTexture(canvas);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter;
    t.magFilter = THREE.LinearFilter;
    return t;
  }, [canvas]);
  const lcd = useMemo(() => new THREE.ShaderMaterial({
    vertexShader: LCD_VERT, fragmentShader: LCD_FRAG,
    uniforms: {map: {value: ctex}, res: {value: new THREE.Vector2(...SCREEN.res)}, bright: {value: bright}, sheen: {value: 1}},
  }), [ctex]);
  const mats = useMemo(() => ({
    alu: new THREE.MeshPhysicalMaterial({color: '#55595f', metalness: 0.85, roughness: 0.34, clearcoat: 0.15, envMapIntensity: 1.2}),
    aluDark: new THREE.MeshPhysicalMaterial({color: '#383b40', metalness: 0.8, roughness: 0.42, envMapIntensity: 1.0}),
    bezel: new THREE.MeshPhysicalMaterial({color: '#050506', roughness: 0.18, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.04, envMapIntensity: 1.4}),
    key: new THREE.MeshStandardMaterial({color: '#131417', roughness: 0.62, envMapIntensity: 0.5}),
    pad: new THREE.MeshPhysicalMaterial({color: '#4b4f55', metalness: 0.55, roughness: 0.28, clearcoat: 0.5, envMapIntensity: 1.0}),
    well: new THREE.MeshStandardMaterial({color: '#202226', roughness: 0.7, metalness: 0.3}),
  }), []);
  const geo = useMemo(() => ({
    base: new RoundedBoxGeometry(BASE.w, BASE.t, BASE.d, 4, 16),
    lid: new RoundedBoxGeometry(LID.w, LID.h, LID.t, 4, 14),
    key: new RoundedBoxGeometry(80, 12, 80, 2, 6),
    pad: new RoundedBoxGeometry(600, 3, 360, 2, 16),
  }), []);
  // keycaps: 14 x 5 grid plus a space row
  const keys = useMemo(() => {
    const mesh = new THREE.InstancedMesh(geo.key, mats.key, 14 * 5 + 9);
    const m = new THREE.Matrix4();
    let n = 0;
    const pitch = 92;
    for (let r = 0; r < 5; r++) {
      for (let c = 0; c < 14; c++) {
        const wide = (r === 4 && (c === 0 || c === 13)) ? 1.0 : 1.0;
        m.makeScale(wide, 1, 1);
        m.setPosition(-pitch * 6.5 + c * pitch + (r % 2) * 14, BASE.t / 2 + 4, -BASE.d / 2 + 150 + r * pitch);
        mesh.setMatrixAt(n++, m);
      }
    }
    const zr = -BASE.d / 2 + 150 + 5 * pitch;
    const row = [-4, -3, -2, 0, 2, 3, 4, 5, -5];
    for (const c of row) {
      if (c === 0) {
        m.makeScale(5.6, 1, 1);
        m.setPosition(-pitch * 0.5, BASE.t / 2 + 4, zr);
      } else {
        m.makeScale(1, 1, 1);
        m.setPosition(c * pitch * 1.18 + (c > 0 ? 120 : -120), BASE.t / 2 + 4, zr);
      }
      mesh.setMatrixAt(n++, m);
    }
    mesh.count = n;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }, []);
  const screenLight = useMemo(() => {
    const s = new THREE.SpotLight('#cfe0ff', 1.4, 0, 1.0, 1.0, 0);
    s.position.set(0, LID.h * 0.45, 40);
    return s;
  }, []);
  const lastFrame = useRef(-1);
  useAnim((t) => {
    screenLight.intensity = 1.4 * (glow ? glow(t) : 1);
  }, 0);
  useAnim((t) => {
    const f = Math.round(t * fps);
    if (f === lastFrame.current) return;
    lastFrame.current = f;
    const ctx = canvas.getContext('2d')!;
    paint(ctx, f / fps, canvas.width, canvas.height);
    ctex.needsUpdate = true;
  }, -5);
  const tilt = (open - 90) * DEG;
  return (
    <group position={pos} rotation={[0, rotY * DEG, 0]}>
      <mesh geometry={geo.base} material={mats.alu} castShadow receiveShadow />
      {/* keyboard well and keys */}
      <mesh position={[0, BASE.t / 2 + 0.6, -BASE.d / 2 + 150 + 2.5 * 92]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={mats.well}>
        <planeGeometry args={[14 * 92 + 40, 6 * 92 + 40]} />
      </mesh>
      <primitive object={keys} />
      <mesh geometry={geo.pad} material={mats.pad} position={[0, BASE.t / 2 + 1, BASE.d / 2 - 230]} receiveShadow />
      {/* lid on its hinge */}
      <group position={[0, BASE.t / 2, -BASE.d / 2 + 12]} rotation={[-tilt, 0, 0]}>
        <mesh rotation={[0, 0, Math.PI / 2]} material={mats.aluDark} castShadow>
          <cylinderGeometry args={[14, 14, LID.w - 120, 24]} />
        </mesh>
        <mesh geometry={geo.lid} material={mats.alu} position={[0, LID.h / 2, -LID.t / 2]} castShadow receiveShadow />
        <mesh position={[0, LID.h / 2, 0.6]} material={mats.bezel} receiveShadow>
          <planeGeometry args={[LID.w - 20, LID.h - 20]} />
        </mesh>
        <mesh position={[0, LID.h / 2 + 18, 1.2]} material={lcd}>
          <planeGeometry args={[SCREEN.w, SCREEN.h]} />
        </mesh>
        <mesh position={[0, LID.h - 22, 1.4]}>
          <circleGeometry args={[6, 20]} />
          <meshPhysicalMaterial color="#0c0f14" roughness={0.1} clearcoat={1} />
        </mesh>
        <primitive object={screenLight} />
        <primitive object={screenLight.target} position={[0, -200, 700]} />
      </group>
    </group>
  );
};
