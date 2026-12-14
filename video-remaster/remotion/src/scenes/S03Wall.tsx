// S03: the evidence wall. Hanging polaroids on a line over a dark corkboard, joined by red string.
import React, {useMemo, useRef} from 'react';
import * as THREE from 'three';
import {Stage} from '../kit/Stage';
import {CameraRig} from '../kit/CameraRig';
import {Backdrop, LightLeak, Lights, MidProps, Particles} from '../kit/Env';
import {HangingPolaroid, PushPin, Rope} from '../kit/Card';
import {Vec} from '../kit/motion';

const LINE_Y = 420;
const SPAN = 2700;
const SAG = 0.018;
const lineY = (x: number) => LINE_Y - Math.sin((Math.PI * (x + SPAN)) / (2 * SPAN)) * 2 * SPAN * SAG;

const PICS: {name: string; x: number; z: number; enter: number; yaw: number; tilt: number}[] = [
  {name: 'jam', x: -980, z: 10, enter: 0.0, yaw: 8, tilt: -2},
  {name: 'home', x: -490, z: -30, enter: 0.25, yaw: -5, tilt: 1.5},
  {name: 'quit', x: 0, z: 20, enter: 0.5, yaw: 4, tilt: -1},
  {name: 'strike', x: 490, z: -20, enter: 0.75, yaw: -7, tilt: 2},
  {name: 'hyper', x: 980, z: 0, enter: 1.0, yaw: 6, tilt: -1.5},
];

const W = 380;
const H = W * 1.2;

const Wall: React.FC = () => {
  const pins = useRef<(THREE.Object3D | null)[]>([]);
  const wp = useMemo(() => new THREE.Vector3(), []);
  const pinAt = (i: number): Vec => {
    const o = pins.current[i];
    if (!o) return [0, 0, 0];
    o.updateWorldMatrix(true, false);
    o.getWorldPosition(wp);
    return [wp.x, wp.y, wp.z];
  };
  return (
    <>
      <Lights keyLight={{pos: [-1500, 1500, 2100], target: [-100, 0, -300]}} />
      <Backdrop kind="cork" />
      <MidProps props={[
        {tex: 'print_crazygames.png', w: 760, pos: [-1250, -260, -420], rot: [4, 10, -6], alpha: true},
        {tex: 'print_jam.png', w: 680, pos: [-300, -520, -380], rot: [-6, -4, 5], alpha: true},
        {tex: 'print_discord.png', w: 700, pos: [700, -380, -440], rot: [3, -12, 4], alpha: true},
        {tex: 'print_yt_banned.png', w: 720, pos: [1500, 120, -400], rot: [0, -16, -3], alpha: true},
        {tex: 'worksheet_0.jpg', w: 520, pos: [-1700, 380, -460], rot: [0, 14, 7]},
        {tex: 'print_math_wales.png', w: 640, pos: [200, 560, -470], rot: [6, 4, -4], alpha: true},
      ]} />
      <Particles kind="bokeh" seed={3} />
      {/* the line the polaroids hang from */}
      <Rope points={() => [[-SPAN, LINE_Y, 26], [SPAN, LINE_Y, 26]]} sag={SAG} radius={2.4} color="#cdbb94" rough={0.9} />
      {PICS.map((p, i) => (
        <HangingPolaroid key={p.name} name={p.name} at={[p.x, lineY(p.x) - 6, p.z]} w={W} enter={p.enter} yaw={p.yaw} tilt={p.tilt} seed={i + 1}>
          <group ref={(el) => { pins.current[i] = el; }} position={[i % 2 ? W * 0.36 : -W * 0.36, -H * 0.28, 4]}>
            <PushPin color={i % 2 ? '#c8231f' : '#d7a21c'} />
          </group>
        </HangingPolaroid>
      ))}
      {[0, 1, 2, 3].map((i) => (
        <Rope key={i} points={() => [pinAt(i), pinAt(i + 1)].map((p) => [p[0], p[1], p[2] + 16])} sag={0.05} radius={2.1}
          draw={(t) => (t - 1.4 - i * 0.35) / 0.6} />
      ))}
      <Particles kind="dust" seed={4} />
      <LightLeak strength={0.4} />
      <CameraRig
        pos={[[-1200, 140, 1500], [
          {at: 0.0, to: [-520, 60, 1320], ease: 'spring', stiffness: 22, damping: 9},
          {at: 2.2, to: [10, 40, 980], ease: 'spring', stiffness: 30, damping: 11},
          {at: 4.2, to: [520, 60, 1150], ease: 'spring', stiffness: 26, damping: 10},
        ]]}
        look={[[-1100, 120, 0], [
          {at: 0.0, to: [-490, 80, 0], ease: 'spring', stiffness: 24, damping: 9},
          {at: 2.2, to: [0, 60, 0], ease: 'spring', stiffness: 30, damping: 11},
          {at: 4.2, to: [490, 70, 0], ease: 'spring', stiffness: 26, damping: 10},
        ]]}
        roll={[-2, [{at: 0, to: 1, ease: 'spring', stiffness: 12, damping: 7}, {at: 2.2, to: -0.8, ease: 'spring', stiffness: 14, damping: 8}]]}
      />
    </>
  );
};

const PRE = {
  tex: ['bg_cork.jpg', ['bg_cork_n.jpg', {linear: true}], ['paper_n.jpg', {linear: true}], 'shadow_soft.png', 'shadow_tight.png',
    'bokeh.png', 'dust.png', 'leak.png', 'print_crazygames.png', 'print_jam.png', 'print_discord.png', 'print_yt_banned.png',
    'worksheet_0.jpg', 'print_math_wales.png', ...PICS.map((p) => `pol_${p.name}.jpg`)] as any,
};

export const S03Wall: React.FC<{dof?: boolean; msaa?: number; plain?: boolean}> = ({dof = true, msaa = 4, plain = false}) => (
  <Stage preload={PRE} focusRange={380} post={{bokeh: 5.5, dof, msaa, plain} as any}>
    <Wall />
  </Stage>
);
