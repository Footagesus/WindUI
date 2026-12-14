// S05 (c1a): January 2021. A wall calendar hung on a line rips back through the years to JANUARY 2021,
// the camera whips along the line to a folded lockdown clipping that drops open on "lockdown", then to
// the game jam's itch.io page in a 3D browser: highlighter on the title, a STUDENTS ONLY stamp, the
// £5,000 prize card flying in with a mechanical counter, a red ink circle on "18 Entries", and the grid.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {Stage} from '../kit/Stage';
import {CameraRig} from '../kit/CameraRig';
import {Backdrop, LightLeak, MidProps, Particles} from '../kit/Env';
import {Browser3D} from '../kit/Browser3D';
import {Card, Rope} from '../kit/Card';
import {Counter3D} from '../kit/Counter3D';
import {Stamp} from '../kit/Stamp';
import {TearCalendar} from '../kit/Calendar';
import {FoldedClipping} from '../kit/Clipping';
import {useAnim} from '../kit/clock';
import {clamp, expoIn, expoOut, springAt, track1, wobble} from '../kit/motion';

// scene times (s). VO block c1a starts at VO_AT; word times from the narration's alignment
export const S05_TIMES = {
  VO_AT: 0.3,
  tear0: 0.45, tearEnd: 3.0, january: 3.08, year: 3.42,
  whipClip: 5.22, release: 5.62, lockdown: 5.94,
  whipJam: 6.78, title: 10.25, hl: 10.48, stampCam: 12.75, stamp: 14.42,
  card: 15.25, roll: 15.85, pounds: 17.0, cardOut: 18.12, entries: 18.2, circle: 18.62,
  pull: 19.25, whipOut: 21.45, end: 21.7,
};
const T = S05_TIMES;

type V3 = [number, number, number];

// the set: a washing line runs from the calendar to the clipping; the browser floats beyond it
const LINE_Y = 650;
const CAL_X = -2550;
const CAL_PIVOT: V3 = [CAL_X, LINE_Y - 34, 0];
const CLIP_PIVOT: V3 = [0, LINE_Y - 12, 0];
const CAL_W = 760;
const CAL_TOP = CAL_PIVOT[1] - 86; // top edge of the sheets

// browser placement and page -> world mapping (page px of page_jam.jpg, 2048 wide)
const BX = 2600, BY = 60;
const BW = 1700;
const k = BW / 2048;
const CHROME_H = (BW * 150) / 2560;
const VIEW_H = 1152;
const TOTAL_H = CHROME_H + VIEW_H * k;
const Y_TOP = TOTAL_H / 2 - CHROME_H;
const pp = (x: number, y: number, z = 0, scroll = 0): V3 => [BX - BW / 2 + x * k, BY + Y_TOP - (y - scroll) * k, z];

const PAGES = Array.from({length: 21}, (_, i) => `calp_${String(i).padStart(2, '0')}.jpg`);
// slow at first, then faster and faster back through the years, landing on January 2021 at "January"
const TEARS = Array.from({length: 20}, (_, i) => T.tear0 + (T.tearEnd - T.tear0) * Math.pow(i / 19, 0.62));

const CARD_TO: V3 = [BX - 150, BY + 20, 540];
const STAMP_PX = [1478, 218]; // white space between the title and "18 Entries", so the red ink reads
const STAMP_W = 600;

/** The key light rides with the set the camera is on (it moves only during whips, under the blur). */
const SetLights: React.FC = () => {
  const spot = useMemo(() => {
    const s = new THREE.SpotLight('#ffd9a8', 5.4, 0, 0.6, 0.85, 0);
    s.castShadow = true;
    s.shadow.mapSize.set(2048, 2048);
    s.shadow.camera.near = 300;
    s.shadow.camera.far = 9000;
    s.shadow.radius = 10;
    s.shadow.blurSamples = 16;
    s.shadow.bias = -0.0004;
    s.shadow.normalBias = 1.5;
    return s;
  }, []);
  const X = useMemo(() => track1(CAL_X, [
    {at: T.whipClip, to: CLIP_PIVOT[0], ease: 'whip', dur: 0.5},
    {at: T.whipJam, to: BX, ease: 'whip', dur: 0.5},
  ]), []);
  useAnim((t) => {
    const x = X(t);
    spot.position.set(x - 1550, 1380, 2300);
    spot.target.position.set(x + 60, 40, -150);
    spot.target.updateMatrixWorld();
  }, 1);
  return (
    <>
      <primitive object={spot} />
      <primitive object={spot.target} />
      <directionalLight position={[1300, 1000, -1400]} color="#9cc4ff" intensity={3.0} />
      <hemisphereLight args={['#c4b29a', '#262a33', 0.5]} />
    </>
  );
};

const PrizeCard: React.FC = () => {
  const w1 = useMemo(() => wobble(501, 0.55), []), w2 = useMemo(() => wobble(502, 0.5), []);
  const from: V3 = [BX - 1450, BY - 1150, 260];
  const pose = (t: number) => {
    const u = springAt(t - T.card, {stiffness: 105, damping: 12.5});
    const L = (a: number, b: number) => a + (b - a) * u;
    let p: V3 = [L(from[0], CARD_TO[0]), L(from[1], CARD_TO[1]), L(from[2], CARD_TO[2])];
    let r: V3 = [L(62, -3), L(-38, 7), L(30, -2)];
    // thrown off to the left, past the lens, as the camera snaps away
    const x = Math.max(0, t - T.cardOut);
    const e = expoIn(clamp(x / 0.42));
    p = [p[0] - 1700 * e, p[1] + 380 * e, p[2] + 760 * e];
    r = [r[0] - 35 * e, r[1] - 80 * e, r[2] + 30 * e];
    return {
      p: [p[0] + w1(t) * 7, p[1] + w2(t) * 9, p[2]],
      r: [r[0] + w2(t + 3) * 1.3, r[1] + w1(t + 5) * 1.8, r[2] + w2(t + 7) * 0.6],
      s: t < T.card - 0.02 || x > 0.55 ? 0 : 1,
    };
  };
  // pounds roll up from zero; the odometer carries every drum, the thousands drum lands on 5 at "five"
  const value = (t: number) => 5000 * expoOut(clamp((t - T.roll) / 1.05));
  return (
    <Card tex="card_prize2.jpg" w={760} thick={10} pose={pose} shadow={1.5} gloss={0.12} tint="#bdb5a4">
      <Counter3D value={value} digits={4} size={112} pos={[0, -42, 0.5]} sep={[0]} prefix="£" blankLeading={false} />
    </Card>
  );
};

const Scene: React.FC = () => {
  const title = pp(653, 155);
  const entries = pp(1950, 152);
  const stampAt = pp(STAMP_PX[0], STAMP_PX[1]);
  return (
    <>
      <SetLights />
      <Backdrop kind="plaster" w={12000} h={4600} tint={2.3} normal={0.45} />
      <MidProps seed={51} props={[
        {tex: 'calp_04.jpg', w: 380, pos: [CAL_X - 1000, 470, -430], rot: [5, 18, -8]},
        {tex: 'clip_lockdown.png', w: 560, pos: [CAL_X - 1080, -540, -450], rot: [8, 20, 5], alpha: true},
        {tex: 'calp_12.jpg', w: 360, pos: [CAL_X + 1060, -580, -390], rot: [-6, -15, 6]},
        {tex: 'cal_jan2021.jpg', w: 400, pos: [-1180, 620, -430], rot: [-4, -12, 7]},
        {tex: 'calp_17.jpg', w: 340, pos: [1180, 660, -440], rot: [-5, -14, -6]},
        {tex: 'print_jam.png', w: 640, pos: [1150, -610, -420], rot: [6, -16, -5], alpha: true},
        {tex: 'pol_jam.jpg', w: 380, pos: [4080, 560, -430], rot: [5, -18, 6]},
        {tex: 'clip_lockdown.png', w: 520, pos: [4100, -580, -400], rot: [-6, -15, -4], alpha: true},
      ]} />
      <Particles kind="bokeh" seed={52} count={70} box={[[-5400, -1700, -760], [5400, 1700, -560]]} />
      {/* the line: it dips where the calendar's weight hangs on it */}
      <Rope points={() => [[-5600, LINE_Y + 70, -10], CAL_PIVOT, CLIP_PIVOT, [1700, LINE_Y + 60, -10]]} radius={2.1} color="#b09a76" sag={0.022} rough={0.85} />
      <TearCalendar pages={PAGES} w={CAL_W} tears={TEARS} pivot={CAL_PIVOT} />
      <FoldedClipping front="clip_lockdown.png" back="clip_lockdown_back.png" w={1000} pivot={CLIP_PIVOT} release={T.release} />
      <Browser3D id="jam" w={BW} viewH={VIEW_H} glow={0.42}
        pose={(t) => ({p: [BX, BY, 0], r: [1.2 + wobble(53)(t) * 0.6, -3.5 + wobble(54)(t) * 0.8, 0]})}
        scroll={[0, [{at: T.pull, to: 1080, ease: 'inout', dur: 1.8}]]}
        marks={[
          {kind: 'hl', rect: [256, 124, 794, 66], at: T.hl, dur: 1.0},
          {kind: 'circle', rect: [1906, 110, 92, 88], at: T.circle, dur: 0.7, width: 8},
          {kind: 'ink', rect: [STAMP_PX[0] - STAMP_W / k / 2, STAMP_PX[1] - STAMP_W * (440 / 1400) / k / 2, STAMP_W / k, (STAMP_W * (440 / 1400)) / k],
            at: T.stamp, tex: 'stamp_students.png', angle: -7},
        ]}
      >
        <Stamp tex="stamp_students.png" w={STAMP_W} at={T.stamp} pos={[stampAt[0] - BX, stampAt[1] - BY, 1.4]} angle={-7} ink={false} />
      </Browser3D>
      <PrizeCard />
      <Particles kind="dust" seed={55} count={420} box={[[-3900, -900, 150], [4300, 1000, 1500]]} />
      <LightLeak strength={0.08} color="#ffd2a0" seed={11} />
      <CameraRig
        pos={[[CAL_X + 190, 130, 1560], [
          {at: 0, to: [CAL_X + 120, 120, 1420], ease: 'spring', stiffness: 14, damping: 7.5},
          {at: T.january - 0.02, to: [CAL_X + 40, 265, 930], ease: 'snap', dur: 0.75},
          {at: 3.9, to: [CAL_X + 20, 285, 780], ease: 'inout', dur: 1.4},
          {at: T.whipClip, to: [110, 470, 1450], ease: 'whip', dur: 0.5},
          {at: 5.85, to: [50, 430, 1120], ease: 'inout', dur: 0.95},
          {at: T.whipJam, to: [2280, 380, 1400], ease: 'whip', dur: 0.5},
          {at: 7.4, to: [2520, 370, 1280], ease: 'inout', dur: 2.7},
          {at: T.title, to: [title[0] - 20, title[1] + 25, 760], ease: 'snap', dur: 0.7},
          {at: T.stampCam, to: [stampAt[0] - 40, stampAt[1] + 95, 1500], ease: 'spring', stiffness: 22, damping: 9},
          {at: T.card, to: [CARD_TO[0] + 40, CARD_TO[1] + 90, CARD_TO[2] + 1180], ease: 'spring', stiffness: 24, damping: 9},
          {at: T.entries, to: [entries[0] - 70, entries[1] + 30, 700], ease: 'snap', dur: 0.55},
          {at: T.pull, to: [BX + 60, BY + 40, 2050], ease: 'inout', dur: 1.7},
          {at: T.whipOut, to: [BX + 1700, BY + 40, 2050], ease: 'whip', dur: 0.5},
        ]]}
        look={[[CAL_X + 10, 95, 0], [
          {at: T.january - 0.02, to: [CAL_X, 300, 0], ease: 'snap', dur: 0.75},
          {at: 3.9, to: [CAL_X, CAL_TOP - 250, 0], ease: 'inout', dur: 1.4},
          {at: T.whipClip, to: [0, 440, 0], ease: 'whip', dur: 0.5},
          {at: 5.85, to: [0, 410, 0], ease: 'inout', dur: 0.95},
          {at: T.whipJam, to: [2250, 290, 0], ease: 'whip', dur: 0.5},
          {at: 7.4, to: [2480, 290, 0], ease: 'inout', dur: 2.7},
          {at: T.title, to: title, ease: 'snap', dur: 0.7},
          {at: T.stampCam, to: stampAt, ease: 'spring', stiffness: 22, damping: 9},
          {at: T.card, to: CARD_TO, ease: 'spring', stiffness: 24, damping: 9},
          {at: T.entries, to: entries, ease: 'snap', dur: 0.55},
          {at: T.pull, to: [BX + 20, BY, 0], ease: 'inout', dur: 1.7},
          {at: T.whipOut, to: [BX + 1700, BY, 0], ease: 'whip', dur: 0.5},
        ]]}
        pan={[[-48, 0], [{at: -0.22, to: [0, 0], ease: 'whip', dur: 0.45}, {at: T.whipOut, to: [34, 0], ease: 'whip', dur: 0.5}]]}
        roll={[-5, [{at: -0.22, to: 0, ease: 'whip', dur: 0.45}, {at: T.whipClip, to: 3, ease: 'whip', dur: 0.25}, {at: T.whipClip + 0.25, to: 0, ease: 'snap', dur: 0.5},
          {at: T.whipJam, to: -3, ease: 'whip', dur: 0.25}, {at: T.whipJam + 0.25, to: 0, ease: 'snap', dur: 0.5}, {at: T.whipOut, to: 4, ease: 'whip', dur: 0.5}]]}
        shakes={[{at: T.year, amp: 0.4}, {at: T.stamp + 0.01, amp: 0.55}, {at: T.pounds - 0.05, amp: 0.16}]}
        flashes={[{at: T.year, amp: 0.7, dur: 0.1}, {at: T.stamp + 0.01, amp: 0.3, dur: 0.07}, {at: T.pounds - 0.05, amp: 0.22, dur: 0.1}]}
      />
    </>
  );
};

const PRE = {
  tex: ['bg_plaster.jpg', ['bg_plaster_n.jpg', {linear: true}], ['paper_n.jpg', {linear: true}], ['ink_grain.png', {linear: true}], ['hl_stroke.png', {linear: true}],
    'bokeh.png', 'dust.png', 'leak.png', 'shadow_soft.png', 'shadow_tight.png', 'page_jam.jpg', 'chrome_jam.jpg', 'digits.jpg', 'digits_dark.jpg',
    ...PAGES, 'desk_wood.jpg', 'cal_jan2021.jpg', 'clip_lockdown.png', 'clip_lockdown_back.png', 'stamp_students.png', 'card_prize2.jpg', 'print_jam.png', 'pol_jam.jpg'] as any,
  ttf: ['Anton'],
};

export const S05_FRAMES = Math.round(T.end * 30);

export const S05Jam: React.FC<{dof?: boolean}> = ({dof = true}) => (
  <Stage preload={PRE} focusRange={480} post={{bokeh: 5, dof, exposure: 0.95}}>
    <Scene />
  </Stage>
);
