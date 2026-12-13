// Extruded 3D type from real font outlines (opentype.js -> THREE.Shape -> ExtrudeGeometry).
// Every glyph is its own mesh, so letters can fly in on springs, and each casts a real shadow.
import React, {useMemo, useRef} from 'react';
import * as THREE from 'three';
import {useAnim} from './clock';
import {tex, ttf} from './assets';
import {DEG, springAt, SpringCfg} from './motion';

type V3 = [number, number, number];

export type Glyph = {geo: THREE.ExtrudeGeometry; centre: THREE.Vector3; ch: string};

/** Glyph geometries for one line of text, laid out by the font's advances and kerning, centred on the line. */
export function makeGlyphs(fontName: string, text: string, size: number, o: {depth?: number; bevel?: number; tracking?: number; curve?: number} = {}): {glyphs: Glyph[]; width: number; height: number} {
  const font = ttf(fontName);
  const depth = o.depth ?? size * 0.16;
  const bevel = o.bevel ?? size * 0.012;
  const paths = font.getPaths(text, 0, 0, size, {kerning: true, letterSpacing: o.tracking ?? 0});
  const glyphs: Glyph[] = [];
  const all = new THREE.Box3();
  paths.forEach((p: any, i: number) => {
    const sp = new THREE.ShapePath();
    for (const c of p.commands) {
      if (c.type === 'M') sp.moveTo(c.x, -c.y);
      else if (c.type === 'L') sp.lineTo(c.x, -c.y);
      else if (c.type === 'Q') sp.quadraticCurveTo(c.x1, -c.y1, c.x, -c.y);
      else if (c.type === 'C') sp.bezierCurveTo(c.x1, -c.y1, c.x2, -c.y2, c.x, -c.y);
    }
    const shapes = sp.toShapes(false);
    if (!shapes.length) return;
    const geo = new THREE.ExtrudeGeometry(shapes, {
      depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel * 0.8, bevelSegments: 3, curveSegments: o.curve ?? 10,
    });
    geo.computeBoundingBox();
    const bb = geo.boundingBox!;
    all.union(bb);
    const centre = bb.getCenter(new THREE.Vector3());
    geo.translate(-centre.x, -centre.y, -centre.z);
    glyphs.push({geo, centre, ch: text[i] ?? ''});
  });
  // centre the whole line on the origin (x and baseline-ish y)
  const lc = all.getCenter(new THREE.Vector3());
  for (const g of glyphs) g.centre.sub(lc);
  return {glyphs, width: all.max.x - all.min.x, height: all.max.y - all.min.y};
}

export type TypeEnter = {at: number; stagger?: number; from?: V3; rot?: V3; spring?: SpringCfg; order?: 'ltr' | 'rtl' | 'mid'};

/**
 * One line of extruded type. Faces are printed paper with ink grain; sides are a dark core, so the
 * thickness reads under the key light and the cool rim catches the bevels.
 */
export const Type3D: React.FC<{
  text: string;
  font?: string;
  size: number;
  depth?: number;
  bevel?: number;
  tracking?: number;
  pos?: V3;
  rot?: V3;
  face?: string;
  side?: string;
  rough?: number;
  enter?: TypeEnter;
  /** Extra per-frame offset for the whole line (e.g. a hit pulse); returns [dx, dy, dz, scale]. */
  live?: (t: number) => [number, number, number, number];
}> = ({text, font = 'Anton', size, depth, bevel, tracking, pos = [0, 0, 0], rot = [0, 0, 0], face = '#efe6d2', side = '#17110d', rough = 0.72, enter, live}) => {
  const {glyphs} = useMemo(() => makeGlyphs(font, text, size, {depth, bevel, tracking}), [font, text, size, depth, bevel, tracking]);
  const mats = useMemo(() => {
    const grain = tex('ink_grain.png', {linear: true, repeat: true});
    grain.repeat.set(1 / (size * 2.2), 1 / (size * 2.2));
    const paper = tex('paper_albedo.jpg', {repeat: true});
    paper.repeat.set(1 / (size * 3), 1 / (size * 3));
    const f = new THREE.MeshPhysicalMaterial({color: face, map: paper, roughness: rough, roughnessMap: grain, bumpMap: grain, bumpScale: 1.2,
      clearcoat: 0.08, envMapIntensity: 0.55});
    const s = new THREE.MeshStandardMaterial({color: side, roughness: 0.55, metalness: 0.05, envMapIntensity: 0.6});
    return [f, s];
  }, [face, side, size, rough]);
  const refs = useRef<(THREE.Mesh | null)[]>([]);
  const grp = useRef<THREE.Group>(null);
  const n = glyphs.length;
  useAnim((t) => {
    if (grp.current && live) {
      const [dx, dy, dz, sc] = live(t);
      grp.current.position.set(pos[0] + dx, pos[1] + dy, pos[2] + dz);
      grp.current.scale.setScalar(sc);
    }
    glyphs.forEach((g, i) => {
      const m = refs.current[i];
      if (!m) return;
      let u = 1;
      if (enter) {
        const k = enter.order === 'rtl' ? n - 1 - i : enter.order === 'mid' ? Math.abs(i - (n - 1) / 2) : i;
        u = springAt(t - enter.at - k * (enter.stagger ?? 0.035), enter.spring ?? {stiffness: 170, damping: 17});
      }
      const fr = enter?.from ?? [0, 0, 900];
      const rr = enter?.rot ?? [0, -40, 0];
      const a = 1 - u;
      m.position.set(g.centre.x + fr[0] * a, g.centre.y + fr[1] * a, g.centre.z + fr[2] * a);
      m.rotation.set(rr[0] * a * DEG, rr[1] * a * DEG, rr[2] * a * DEG);
      m.visible = !enter || t >= enter.at + (enter.order === 'rtl' ? n - 1 - i : i) * (enter.stagger ?? 0.035) - 0.0001;
    });
  });
  return (
    <group ref={grp} position={pos} rotation={[rot[0] * DEG, rot[1] * DEG, rot[2] * DEG]}>
      {glyphs.map((g, i) => (
        <mesh key={i} ref={(el) => { refs.current[i] = el; }} geometry={g.geo} material={mats} castShadow receiveShadow />
      ))}
    </group>
  );
};
