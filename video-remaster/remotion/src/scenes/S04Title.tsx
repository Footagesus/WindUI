// S04: title card. THE BLOXD.IO / SITUATION as thick extruded type slamming onto torn paper plates,
// with torn page prints floating behind and the camera springing in on a slight orbit, then whipping out.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {Stage} from '../kit/Stage';
import {CameraRig} from '../kit/CameraRig';
import {Backdrop, LightLeak, Lights, MidProps, Particles, curledPlane} from '../kit/Env';
import {Type3D} from '../kit/Type3D';
import {tex} from '../kit/assets';
import {useAnim} from '../kit/clock';
import {DEG, wobble} from '../kit/motion';

export const S04_TIMES = {l1: 0.25, l2: 0.95, hit: 1.05, whip: 3.85, end: 4.4};
const T = S04_TIMES;

/** A torn paper plate: curled, alpha-tested so its torn edge casts a torn shadow. */
const Plate: React.FC<{name: string; w: number; pos: [number, number, number]; rot?: [number, number, number]; tint?: string; seed?: number}> = (
  {name, w, pos, rot = [0, 0, 0], tint = '#ffffff', seed = 1},
) => {
  const t = tex(name);
  const img = t.image as {width: number; height: number};
  const h = (w * img.height) / img.width;
  const g = useMemo(() => curledPlane(w, h, 0.25, 24), [w, h]);
  const nrm = useMemo(() => {
    const n = tex('paper_n.jpg', {linear: true, repeat: true});
    n.repeat.set(3, 3 * (h / w));
    return n;
  }, [w, h]);
  const ref = React.useRef<THREE.Mesh>(null);
  const wb = useMemo(() => [wobble(seed * 13, 0.4), wobble(seed * 29, 0.35)], [seed]);
  useAnim((tt) => {
    const m = ref.current;
    if (!m) return;
    m.position.set(pos[0] + wb[0](tt) * 6, pos[1] + wb[1](tt) * 8, pos[2]);
    m.rotation.set((rot[0] + wb[1](tt + 4) * 0.6) * DEG, (rot[1] + wb[0](tt + 2) * 0.8) * DEG, rot[2] * DEG);
  });
  return (
    <mesh ref={ref} geometry={g} castShadow receiveShadow>
      <meshStandardMaterial map={t} normalMap={nrm} normalScale={new THREE.Vector2(0.6, 0.6)} roughness={0.92} alphaTest={0.5}
        side={THREE.DoubleSide} color={tint} envMapIntensity={0.25} />
    </mesh>
  );
};

const Scene: React.FC = () => (
  <>
    <Lights keyLight={{pos: [-1700, 1500, 2200], target: [0, -60, -100], intensity: 9.5, angle: 0.62, penumbra: 0.8, radius: 9}}
      rim={{pos: [1600, 1100, -1300], intensity: 3.4}} fill={{intensity: 0.5}} />
    <Backdrop kind="grunge" tint={2.4} />
    <MidProps props={[
      {tex: 'print_math_wales.png', w: 640, pos: [-1650, 640, -420], rot: [6, 16, -7], alpha: true},
      {tex: 'print_crazygames.png', w: 600, pos: [1600, 700, -440], rot: [-5, -18, 6], alpha: true},
      {tex: 'print_play.png', w: 560, pos: [-1750, -620, -400], rot: [8, 20, 5], alpha: true},
      {tex: 'print_yt_banned.png', w: 620, pos: [1700, -640, -430], rot: [-6, -16, -8], alpha: true},
      {tex: 'print_discord.png', w: 520, pos: [-250, 1080, -460], rot: [12, 4, 4], alpha: true},
      {tex: 'print_hyper.png', w: 560, pos: [420, -1080, -450], rot: [-10, -6, -5], alpha: true},
    ]} />
    <Particles kind="bokeh" seed={14} colors={['#ffb766', '#ff9d4d', '#7fd3ff', '#ffd08a']} />
    {/* backers */}
    <Plate name="plate_kraft.png" w={1950} pos={[-40, 150, -90]} rot={[0, 0, -1.6]} seed={2} tint="#b9a78f" />
    <Plate name="plate_red.png" w={2120} pos={[30, -230, -45]} rot={[0, 0, 1.2]} seed={3} tint="#d8d0c8" />
    {/* the type */}
    <Type3D text="THE BLOXD.IO" size={250} depth={46} bevel={3} tracking={0.01} pos={[-20, 175, 0]} face="#1d1814" side="#0b0908" rough={0.6}
      enter={{at: T.l1, stagger: 0.04, from: [0, 60, 1100], rot: [0, -55, 10], spring: {stiffness: 190, damping: 15}}} />
    <Type3D text="SITUATION" size={360} depth={60} bevel={4} tracking={0.015} pos={[20, -225, 30]} face="#f1e8d6" side="#2a1712" rough={0.7}
      enter={{at: T.l2, stagger: 0.05, order: 'mid', from: [0, -40, 1300], rot: [25, 0, 0], spring: {stiffness: 200, damping: 14}}} />
    <Particles kind="dust" seed={15} count={170} box={[[-1500, -900, 150], [1500, 900, 1100]]} />
    <LightLeak strength={0.1} color="#ff9a50" seed={6} />
    <CameraRig
      pos={[[-1050, -420, 1650], [
        {at: 0.0, to: [380, 140, 2500], ease: 'spring', stiffness: 13, damping: 7},
        {at: T.hit + 0.6, to: [470, 170, 2280], ease: 'inout', dur: 2.2},
      ]]}
      look={[[-260, -80, 0], [
        {at: 0.0, to: [0, -10, 0], ease: 'spring', stiffness: 14, damping: 7},
      ]]}
      focus={[[0, 0, 20], []]}
      pan={[[0, 0], [{at: T.whip, to: [70, 4], ease: 'whip', dur: 0.5}]]}
      roll={[3, [{at: 0, to: -0.6, ease: 'spring', stiffness: 14, damping: 7}, {at: T.whip, to: -6, ease: 'whip', dur: 0.5}]]}
      shakes={[{at: T.hit, amp: 0.7}]}
      flashes={[{at: T.hit, amp: 0.55, dur: 0.08}]}
    />
  </>
);

const PRE = {
  tex: ['bg_grunge.jpg', ['bg_grunge_n.jpg', {linear: true}], ['paper_n.jpg', {linear: true}], ['ink_grain.png', {linear: true}], 'paper_albedo.jpg',
    'plate_kraft.png', 'plate_red.png', 'bokeh.png', 'dust.png', 'leak.png',
    'print_math_wales.png', 'print_crazygames.png', 'print_play.png', 'print_yt_banned.png', 'print_discord.png', 'print_hyper.png'] as any,
  ttf: ['Anton'],
};

export const S04_FRAMES = Math.round(T.end * 30);

export const S04Title: React.FC<{dof?: boolean}> = ({dof = true}) => (
  <Stage preload={PRE} focusRange={520} post={{bokeh: 5, dof, exposure: 1.05}}>
    <Scene />
  </Stage>
);
