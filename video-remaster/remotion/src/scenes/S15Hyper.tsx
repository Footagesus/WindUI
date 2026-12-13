// S15 (test cut): HyperRank. The store page in a 3D browser, a red ink circle on "$11.99/month",
// a spotlight on the perks table, then perk cards fly off the page toward the lens with rolling
// counters (homes 3 -> 7, protectors 8 -> 16, plots 5 -> 12).
import React from 'react';
import {Stage} from '../kit/Stage';
import {CameraRig} from '../kit/CameraRig';
import {Backdrop, LightLeak, Lights, MidProps, Particles} from '../kit/Env';
import {Browser3D} from '../kit/Browser3D';
import {Card} from '../kit/Card';
import {Counter3D} from '../kit/Counter3D';
import {clamp, expoOut, inOut, springAt, wobble} from '../kit/motion';

export const S15_TIMES = {circle: 1.45, under: 2.25, dim: 3.0, cards: 3.75, gap: 0.42, end: 7.5};
const T = S15_TIMES;

// browser placement (world) and page->world mapping for camera targets
const BW = 1700;
const BPOS: [number, number, number] = [0, 40, 0];
const PAGE_W = 2048;
const k = BW / PAGE_W;
const CHROME_H = (BW * 150) / 2560;
const VIEW_H = 1152;
const TOTAL_H = CHROME_H + VIEW_H * k;
/** World point of a page pixel on the (unrotated) browser. */
const pp = (x: number, y: number, z = 0): [number, number, number] => [BPOS[0] - BW / 2 + x * k, BPOS[1] + TOTAL_H / 2 - CHROME_H - y * k, BPOS[2] + z];

const PERKS = [
  {tex: 'card_perk_homes.jpg', from: 3, to: 7, digits: 1, at: [-610, -30, 540], rot: [4, 20, -3]},
  {tex: 'card_perk_protectors.jpg', from: 8, to: 16, digits: 2, at: [0, 30, 640], rot: [-3, 0, 2]},
  {tex: 'card_perk_plots.jpg', from: 5, to: 12, digits: 2, at: [610, -20, 540], rot: [3, -20, 3]},
];

const PerkCard: React.FC<{i: number}> = ({i}) => {
  const p = PERKS[i];
  const t0 = T.cards + i * T.gap;
  const w1 = wobble(300 + i, 0.6), w2 = wobble(400 + i, 0.5);
  // flies off the page (from behind, small) toward the lens on a spring, then floats
  const pose = (t: number) => {
    const u = springAt(t - t0, {stiffness: 120, damping: 13});
    const src = pp(1180, 360 + i * 120, -20);
    const q = [src[0] + (p.at[0] - src[0]) * u, src[1] + (p.at[1] - src[1]) * u, src[2] + (p.at[2] - src[2]) * u];
    return {
      p: [q[0] + w1(t) * 8, q[1] + w2(t) * 10, q[2]],
      r: [p.rot[0] * u + (1 - u) * -70 + w2(t + 3) * 1.5, p.rot[1] * u + w1(t + 5) * 2, p.rot[2] * u + (1 - u) * 20],
      s: clamp(u * 1.6, 0, 1) * (0.35 + 0.65 * Math.min(1, u)),
    };
  };
  const value = (t: number) => p.from + (p.to - p.from) * expoOut(clamp((t - t0 - 0.55) / 1.1));
  return (
    <Card tex={p.tex} w={420} thick={10} pose={pose} shadow={1.4} gloss={0.1} tint="#b7af9f">
      {/* the counter body is glued to the card face, below the title */}
      <Counter3D value={value} digits={p.digits} size={118} pos={[0, -36, 0.5]} />
    </Card>
  );
};

const Scene: React.FC = () => {
  const price = pp(1090, 1057);
  const priceCam = pp(1040, 1000, 900);
  const table = pp(1430, 500);
  const tableCam = pp(1250, 560, 1650);
  return (
    <>
      <Lights keyLight={{pos: [-1700, 1500, 2300], target: [0, 0, 0], intensity: 9, angle: 0.66, penumbra: 0.8}}
        rim={{pos: [1500, 1000, -1300], intensity: 3.6, color: '#8fb8ff'}} fill={{intensity: 0.5}} />
      <Backdrop kind="blue" tint={2.2} />
      <MidProps props={[
        {tex: 'print_hyper.png', w: 620, pos: [-1700, 620, -430], rot: [6, 18, -6], alpha: true},
        {tex: 'print_yt_hyper.png', w: 600, pos: [1750, 680, -420], rot: [-5, -18, 5], alpha: true},
        {tex: 'print_play.png', w: 520, pos: [-1650, -700, -400], rot: [8, 16, 6], alpha: true},
        {tex: 'print_discord.png', w: 520, pos: [1650, -720, -440], rot: [-6, -14, -6], alpha: true},
      ]} />
      <Particles kind="bokeh" seed={21} colors={['#7fd3ff', '#5aa0ff', '#ffd08a', '#b08cff']} />
      <Browser3D id="hyper" w={BW} viewH={VIEW_H}
        pose={(t) => ({p: [BPOS[0], BPOS[1], BPOS[2]], r: [1.5 + wobble(51)(t) * 0.6, -4 + wobble(52)(t) * 0.8, 0]})}
        marks={[
          {kind: 'circle', rect: [968, 1034, 246, 46], at: T.circle, dur: 0.75, width: 9},
          {kind: 'under', rect: [996, 1080, 126, 22], at: T.under, color: '#ff3b30'},
          {kind: 'dim', rect: [850, 215, 1162, 595], at: T.dim, amount: 0.8},
        ]}
        cursor={{path: [[1520, 820], [{at: 0.7, to: [1120, 1066], ease: 'spring', stiffness: 30, damping: 9}]], show: [0, T.dim]}}
      />
      {PERKS.map((_, i) => <PerkCard key={i} i={i} />)}
      <Particles kind="dust" seed={22} count={170} box={[[-1500, -900, 150], [1500, 900, 1300]]} />
      <LightLeak strength={0.09} color="#9ac4ff" seed={9} />
      <CameraRig
        pos={[[-300, 120, 2600], [
          {at: 0.0, to: [150, 60, 2350], ease: 'spring', stiffness: 18, damping: 8},
          {at: T.circle - 0.45, to: priceCam, ease: 'snap', dur: 0.8},
          {at: T.dim - 0.3, to: tableCam, ease: 'spring', stiffness: 24, damping: 9},
          {at: T.cards + 0.2, to: [40, 10, 2350], ease: 'inout', dur: 1.4},
          {at: T.cards + 1.9, to: [-40, 0, 2150], ease: 'inout', dur: 1.8},
        ]]}
        look={[[0, 40, 0], [
          {at: T.circle - 0.45, to: price, ease: 'snap', dur: 0.8},
          {at: T.dim - 0.3, to: table, ease: 'spring', stiffness: 24, damping: 9},
          {at: T.cards + 0.2, to: [0, 0, 480], ease: 'inout', dur: 1.4},
        ]]}
        pan={[[-55, 0], [{at: 0, to: [0, 0], ease: 'whip', dur: 0.45}]]}
        roll={[-5, [{at: 0, to: 0, ease: 'whip', dur: 0.45}]]}
        shakes={[{at: T.circle + 0.1, amp: 0.25}]}
      />
    </>
  );
};

const PRE = {
  tex: ['bg_blue.jpg', ['bg_blue_n.jpg', {linear: true}], ['paper_n.jpg', {linear: true}], ['ink_grain.png', {linear: true}], ['hl_stroke.png', {linear: true}],
    'bokeh.png', 'dust.png', 'leak.png', 'shadow_soft.png', 'shadow_tight.png', 'page_hyper.jpg', 'chrome_hyper.jpg', 'digits.jpg', 'digits_dark.jpg',
    'card_perk_homes.jpg', 'card_perk_protectors.jpg', 'card_perk_plots.jpg',
    'print_hyper.png', 'print_yt_hyper.png', 'print_play.png', 'print_discord.png'] as any,
};

export const S15_FRAMES = Math.round(T.end * 30);

export const S15Hyper: React.FC<{dof?: boolean}> = ({dof = true}) => (
  <Stage preload={PRE} focusRange={480} post={{bokeh: 5, dof, exposure: 1.05}}>
    <Scene />
  </Stage>
);

export {inOut};
