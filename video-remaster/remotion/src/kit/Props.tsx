// Desk dressing for the hero set: an articulated lamp whose shade is the key light, a glazed mug,
// a sheet of homework and a pencil. All real geometry, all cast and receive shadows.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {tex} from './assets';
import {curledPlane} from './Env';

type V3 = [number, number, number];
const v3 = (a: V3) => new THREE.Vector3(a[0], a[1], a[2]);

/** A rod (cylinder) between two points. */
const Rod: React.FC<{a: V3; b: V3; r: number; mat: THREE.Material}> = ({a, b, r, mat}) => {
  const {pos, quat, len} = useMemo(() => {
    const A = v3(a), B = v3(b);
    const d = B.clone().sub(A);
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
    return {pos: A.clone().add(B).multiplyScalar(0.5), quat: q, len: d.length()};
  }, [a, b]);
  return (
    <mesh position={pos} quaternion={quat} material={mat} castShadow receiveShadow>
      <cylinderGeometry args={[r, r, len, 20]} />
    </mesh>
  );
};

/**
 * Anglepoise-style lamp. `head` is where the light leaves the shade and `aim` where it points;
 * place the scene's key SpotLight at `head` aimed at `aim` so the lamp visibly makes the light.
 */
export const DeskLamp: React.FC<{base: V3; elbow: V3; head: V3; aim: V3; bulb?: number}> = ({base, elbow, head, aim, bulb = 6}) => {
  const mats = useMemo(() => ({
    enamel: new THREE.MeshPhysicalMaterial({color: '#1c1d20', metalness: 0.35, roughness: 0.38, clearcoat: 0.6, clearcoatRoughness: 0.2, envMapIntensity: 0.8}),
    steel: new THREE.MeshStandardMaterial({color: '#5d5953', metalness: 0.85, roughness: 0.5, envMapIntensity: 0.45}),
    inner: new THREE.MeshStandardMaterial({color: '#d9cdb8', roughness: 0.55, side: THREE.BackSide, emissive: new THREE.Color('#ffcf8a'), emissiveIntensity: 0.35}),
    bulb: new THREE.MeshBasicMaterial({color: new THREE.Color('#ffe2b0').multiplyScalar(bulb), toneMapped: true}),
  }), [bulb]);
  const dir = useMemo(() => v3(aim).sub(v3(head)).normalize(), [head, aim]);
  // shade: cone whose mouth sits at `head`, opening along dir
  const shadeLen = 300;
  const shadeQuat = useMemo(() => new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir), [dir]);
  const shadeCentre = useMemo(() => v3(head).addScaledVector(dir, -shadeLen / 2), [head, dir]);
  const shadeBack = useMemo(() => v3(head).addScaledVector(dir, -shadeLen - 20), [head, dir]);
  const bulbPos = useMemo(() => v3(head).addScaledVector(dir, -shadeLen * 0.55), [head, dir]);
  const pivot: V3 = [base[0], base[1] + 60, base[2]];
  const sb: V3 = [shadeBack.x, shadeBack.y, shadeBack.z];
  // parallel rods for each arm, offset sideways, like a real spring-balanced lamp
  const side = useMemo(() => {
    const up = new THREE.Vector3(0, 1, 0);
    const d1 = v3(elbow).sub(v3(pivot)).normalize();
    return new THREE.Vector3().crossVectors(d1, up).normalize().multiplyScalar(22);
  }, [elbow, base]);
  const off = (p: V3, s: number): V3 => [p[0] + side.x * s, p[1] + side.y * s, p[2] + side.z * s];
  return (
    <group>
      {/* weighted base */}
      <mesh position={[base[0], base[1] + 22, base[2]]} material={mats.enamel} castShadow receiveShadow>
        <cylinderGeometry args={[190, 205, 44, 48]} />
      </mesh>
      <mesh position={[base[0], base[1] + 50, base[2]]} material={mats.enamel} castShadow>
        <cylinderGeometry args={[34, 40, 24, 24]} />
      </mesh>
      {/* arms */}
      <Rod a={off(pivot, 1)} b={off(elbow, 1)} r={10} mat={mats.enamel} />
      <Rod a={off(pivot, -1)} b={off(elbow, -1)} r={10} mat={mats.enamel} />
      <Rod a={off(elbow, 1)} b={off(sb, 1)} r={9} mat={mats.enamel} />
      <Rod a={off(elbow, -1)} b={off(sb, -1)} r={9} mat={mats.enamel} />
      {/* springs, thin and bright */}
      <Rod a={[pivot[0], pivot[1] + 60, pivot[2]]} b={v3(pivot).lerp(v3(elbow), 0.55).toArray() as V3} r={5} mat={mats.steel} />
      <mesh position={elbow} material={mats.steel} castShadow>
        <sphereGeometry args={[30, 24, 16]} />
      </mesh>
      <mesh position={sb} material={mats.steel} castShadow>
        <sphereGeometry args={[26, 24, 16]} />
      </mesh>
      {/* shade, outside dark enamel, inside warm and lit */}
      <group position={shadeCentre} quaternion={shadeQuat}>
        <mesh material={mats.enamel} castShadow>
          <cylinderGeometry args={[62, 210, shadeLen, 48, 1, true]} />
        </mesh>
        <mesh material={mats.inner}>
          <cylinderGeometry args={[60, 207, shadeLen - 2, 48, 1, true]} />
        </mesh>
        <mesh position={[0, shadeLen / 2 + 14, 0]} material={mats.enamel} castShadow>
          <cylinderGeometry args={[48, 64, 32, 32]} />
        </mesh>
      </group>
      <mesh position={bulbPos} material={mats.bulb}>
        <sphereGeometry args={[70, 32, 20]} />
      </mesh>
    </group>
  );
};

/** Glazed ceramic mug with coffee in it. */
export const Mug: React.FC<{pos: V3; rotY?: number; color?: string}> = ({pos, rotY = 0, color = '#2b2523'}) => {
  const {body, handle} = useMemo(() => {
    const pts: THREE.Vector2[] = [];
    // outer wall up, lip, inner wall down to the coffee
    pts.push(new THREE.Vector2(0, 0), new THREE.Vector2(140, 0), new THREE.Vector2(152, 10), new THREE.Vector2(156, 40));
    pts.push(new THREE.Vector2(160, 300), new THREE.Vector2(158, 318), new THREE.Vector2(146, 320), new THREE.Vector2(140, 300), new THREE.Vector2(136, 60));
    pts.push(new THREE.Vector2(0, 56));
    const body = new THREE.LatheGeometry(pts, 64);
    const handle = new THREE.TorusGeometry(80, 20, 20, 40, Math.PI * 1.25);
    return {body, handle};
  }, []);
  const mat = useMemo(() => new THREE.MeshPhysicalMaterial({color, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.08, envMapIntensity: 0.9}), [color]);
  return (
    <group position={pos} rotation={[0, rotY, 0]}>
      <mesh geometry={body} material={mat} castShadow receiveShadow />
      <mesh geometry={handle} material={mat} position={[160, 170, 0]} rotation={[0, 0, -Math.PI * 0.625]} castShadow />
      <mesh position={[0, 250, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[137, 48]} />
        <meshPhysicalMaterial color="#120a05" roughness={0.08} clearcoat={1} />
      </mesh>
    </group>
  );
};

/** A sheet of paper lying on the desk, gently curled. */
export const Sheet: React.FC<{tex: string; w: number; pos: V3; rotY?: number; curl?: number; tint?: string}> = ({tex: name, w, pos, rotY = 0, curl = 0.25, tint = '#b9b2a6'}) => {
  const t = tex(name);
  const img = t.image as {width: number; height: number};
  const h = (w * img.height) / img.width;
  const g = useMemo(() => curledPlane(w, h, curl, 16), [w, h, curl]);
  const nrm = useMemo(() => tex('paper_n.jpg', {linear: true}), []);
  return (
    <mesh geometry={g} position={pos} rotation={[-Math.PI / 2, 0, rotY]} castShadow receiveShadow>
      <meshStandardMaterial map={t} normalMap={nrm} normalScale={new THREE.Vector2(0.4, 0.4)} roughness={0.9} color={tint} envMapIntensity={0.2} />
    </mesh>
  );
};

/** Hexagonal yellow pencil with a sharpened tip. */
export const Pencil: React.FC<{pos: V3; rotY?: number; len?: number}> = ({pos, rotY = 0, len = 820}) => {
  const mats = useMemo(() => ({
    paint: new THREE.MeshPhysicalMaterial({color: '#d4a12a', roughness: 0.35, clearcoat: 0.7, envMapIntensity: 0.7}),
    wood: new THREE.MeshStandardMaterial({color: '#c99a6a', roughness: 0.8}),
    lead: new THREE.MeshStandardMaterial({color: '#1c1c1e', roughness: 0.35, metalness: 0.4}),
    ferrule: new THREE.MeshStandardMaterial({color: '#b9b4a8', metalness: 0.9, roughness: 0.3}),
    eraser: new THREE.MeshStandardMaterial({color: '#c9746b', roughness: 0.85}),
  }), []);
  const r = 17;
  return (
    <group position={[pos[0], pos[1] + r * 0.87, pos[2]]} rotation={[0, rotY, Math.PI / 2]}>
      <mesh material={mats.paint} castShadow receiveShadow>
        <cylinderGeometry args={[r, r, len, 6]} />
      </mesh>
      <mesh material={mats.wood} position={[0, -len / 2 - 45, 0]} rotation={[Math.PI, 0, 0]} castShadow>
        <cylinderGeometry args={[4, r, 90, 6]} />
      </mesh>
      <mesh material={mats.lead} position={[0, -len / 2 - 86, 0]} rotation={[Math.PI, 0, 0]}>
        <coneGeometry args={[5, 14, 12]} />
      </mesh>
      <mesh material={mats.ferrule} position={[0, len / 2 + 22, 0]} castShadow>
        <cylinderGeometry args={[r + 1, r + 1, 44, 20]} />
      </mesh>
      <mesh material={mats.eraser} position={[0, len / 2 + 66, 0]} castShadow>
        <cylinderGeometry args={[r, r, 46, 20]} />
      </mesh>
    </group>
  );
};
