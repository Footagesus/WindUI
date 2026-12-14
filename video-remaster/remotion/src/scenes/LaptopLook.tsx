// Look-development views of the laptop on the S01 desk: one camera angle every 10 frames
// (render frame 10k + 5 for view k). Used to check the model's detail before it goes into shots.
import React from 'react';
import {Stage} from '../kit/Stage';
import {CameraRig} from '../kit/CameraRig';
import {laptopScreenPoint} from '../kit/Laptop';
import {S01Set, S01_PRE} from './S01Laptop';
import {Move} from '../kit/motion';

const LAP: [number, number, number] = [0, -420, 420];
const sp = (cx: number, cy: number, lift = 0) => laptopScreenPoint(LAP, 104, cx, cy, lift);
const add = (a: number[], b: number[]) => a.map((x, i) => x + b[i]);

/** [camera position, look point] per view. */
const VIEWS: [number[], number[]][] = [
  [[-1350, 420, 2150], [-80, -260, 330]], // 0 hero three-quarter
  [[-180, 260, 1180], [-260, -350, 250]], // 1 keyboard
  [[-430, -150, 600], [-470, -350, 190]], // 2 WASD macro
  [[-1450, -230, 860], [-750, -372, 260]], // 3 left side: ports and vent
  [[520, 0, 1350], [330, -350, 720]], // 4 palm rest: stickers, fingerprint reader, clickpad
  [add(sp(720, -12, 320), [-120, 40, 0]), sp(720, -12)], // 5 webcam and bezel
  [[-1500, 900, -1400], [0, -100, 200]], // 6 behind: lid and emblem
  [[0, 1500, 950], [0, -350, 420]], // 7 top down
];
export const LOOK_FRAMES = VIEWS.length * 10;

const step = (k: number, to: number[]): Move => ({at: (k * 10) / 30, to, ease: () => 1, dur: 0.01});

export const LaptopLook: React.FC = () => (
  <Stage preload={S01_PRE} focusRange={420} post={{bokeh: 5, dof: true, exposure: 1.1}}>
    <S01Set />
    <CameraRig
      fov={[35, []]}
      sway={0}
      pos={[VIEWS[0][0], VIEWS.slice(1).map((v, i) => step(i + 1, v[0]))]}
      look={[VIEWS[0][1], VIEWS.slice(1).map((v, i) => step(i + 1, v[1]))]}
    />
  </Stage>
);
