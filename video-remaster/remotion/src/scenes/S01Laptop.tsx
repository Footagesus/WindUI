// S01: cold open (narration block o1). A laptop on a homework desk under an anglepoise lamp.
// "This website is called math dot wales." -> the URL is typed in close-up.
// "It isn't about maths." -> a highlighter sweeps over "math".
// "Click it, and you get this." -> click, load, flash, the Bloxd page.
// "A blocky little browser game called Blocks D." -> pull back, then dive through the glass into
// the RGB subpixels of the logo, and whip out into the next scene.
import React from 'react';
import * as THREE from 'three';
import {Stage} from '../kit/Stage';
import {CameraRig} from '../kit/CameraRig';
import {Backdrop, LightLeak, Lights, MidProps, Particles} from '../kit/Env';
import {Laptop, SCREEN} from '../kit/Laptop';
import {DeskLamp, Mug, Pencil, Sheet} from '../kit/Props';
import {tex} from '../kit/assets';
import {clamp, expoOut, inOut, snap} from '../kit/motion';

/** Beat times in seconds from the start of the scene (o1 narration starts at VO_AT). */
export const S01_TIMES = {
  VO_AT: 0.4,
  snap: 1.5, // wide -> address bar
  type0: 1.95, cps: 8, // "math.wales" typed while it is said
  hl: 4.35, // "It isn't about maths."
  move: 5.0, // cursor heads for the go arrow
  click: 5.95, // "Click it"
  reveal: 7.0, // "...and you get this."
  push: 9.45, // "...called Blocks D." dive into the pixels
  whip: 11.85,
  end: 12.4,
};
const T = S01_TIMES;
const URL = 'math.wales';

// laptop placement and the matching world-space points on its screen
const DESK_Y = -420;
const LAP = {x: 0, z: 420, open: 104};
const TILT = (LAP.open - 90) * (Math.PI / 180);
const HINGE = {y: DESK_Y + 34, z: LAP.z - 500 + 12};
/** World position of a point on the display, given canvas pixel coordinates, lifted along the screen normal. */
export function screenPoint(cx: number, cy: number, lift = 0): [number, number, number] {
  const lx = (cx / SCREEN.res[0] - 0.5) * SCREEN.w;
  const ly = (0.5 - cy / SCREEN.res[1]) * SCREEN.h + 480 + 18;
  const n = [0, Math.sin(TILT), Math.cos(TILT)];
  return [LAP.x + lx, HINGE.y + ly * Math.cos(TILT) + n[1] * lift, HINGE.z - ly * Math.sin(TILT) + n[2] * lift];
}
const add = (a: number[], b: number[]): [number, number, number] => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

function roundRect(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

// cursor path in canvas pixels: drifts in from the lower right, then lands on the go arrow
const SUG: [number, number] = [300, 108]; // where the cursor clicks: the first suggestion row
const CUR = (t: number): [number, number] => {
  const a: [number, number] = [930, 560];
  const u = inOut(clamp((t - (T.click - 0.95)) / 0.85));
  return [a[0] + (SUG[0] - a[0]) * u, a[1] + (SUG[1] - a[1]) * u];
};
const T_TYPED = T.type0 + URL.length / T.cps;
const T_DROP = T_TYPED + 0.25;
const PAGE_IN = T.reveal - 0.05;
const TILES = ['classroom', 'homework', 'maths', 'videos', 'music', 'mail'];

const paint = (ctx: CanvasRenderingContext2D, t: number, W: number, H: number) => {
  const top = 82;
  // new-tab page: dark, a little vignette, search pill and shortcut tiles
  const g = ctx.createRadialGradient(W / 2, H * 0.45, 60, W / 2, H * 0.45, W * 0.75);
  g.addColorStop(0, '#2a2a31');
  g.addColorStop(1, '#141417');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = '#34343c';
  roundRect(ctx, W / 2 - 330, 360, 660, 60, 30);
  ctx.fill();
  ctx.fillStyle = '#8a8a96';
  ctx.font = '500 22px Mono';
  ctx.textAlign = 'center';
  ctx.fillText('search or type a web address', W / 2, 398);
  TILES.forEach((name, i) => {
    const x = W / 2 + (i - 2.5) * 128;
    ctx.fillStyle = '#2f2f37';
    ctx.beginPath();
    ctx.arc(x, 520, 36, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = ['#7aa2e8', '#e0a35a', '#7cc48a', '#e06a5a', '#b48ae0', '#d8d06a'][i];
    ctx.font = '800 26px MonoX';
    ctx.fillText(name[0].toUpperCase(), x, 530);
    ctx.fillStyle = '#7d7d88';
    ctx.font = '500 15px Mono';
    ctx.fillText(name, x, 584);
  });
  ctx.textAlign = 'left';
  // the Bloxd page arrives
  if (t >= PAGE_IN) {
    const img = tex('page_math_wales.jpg').image as HTMLImageElement;
    const a = expoOut(clamp((t - PAGE_IN) / 0.3));
    ctx.globalAlpha = a;
    const ih = (W * img.height) / img.width;
    ctx.drawImage(img, 0, top + (1 - a) * 24, W, ih);
    ctx.globalAlpha = 1;
  } else if (t >= T.click) {
    ctx.fillStyle = 'rgba(20,20,23,0.55)';
    ctx.fillRect(0, top, W, H - top);
  }
  // chrome: tab strip and toolbar
  ctx.fillStyle = '#26262c';
  ctx.fillRect(0, 0, W, top);
  ctx.fillStyle = '#34343b';
  roundRect(ctx, 96, 6, 330, 30, 9);
  ctx.fill();
  ctx.fillStyle = '#d8d4cc';
  ctx.font = '500 16px Mono';
  const loading = t >= T.click && t < T.reveal;
  const title = t >= T.reveal ? 'Bloxd.io - Play Free Online Ga…' : loading ? 'math.wales' : 'New Tab';
  ctx.fillText(title, loading ? 140 : 114, 26);
  if (loading) {
    ctx.strokeStyle = '#e8c860';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    const a0 = t * 9;
    ctx.arc(122, 21, 7, a0, a0 + 4.2);
    ctx.stroke();
  }
  ['#d0574a', '#d6aa46', '#6ea95a'].forEach((c, i) => {
    ctx.fillStyle = c;
    ctx.beginPath();
    ctx.arc(26 + i * 22, 21, 7, 0, Math.PI * 2);
    ctx.fill();
  });
  // address field
  ctx.fillStyle = '#121215';
  roundRect(ctx, 96, 42, W - 192, 32, 16);
  ctx.fill();
  const n = Math.max(0, Math.min(URL.length, Math.floor((t - T.type0) * T.cps)));
  const typed = URL.slice(0, n);
  ctx.font = '500 21px Mono';
  ctx.fillStyle = '#f2eee6';
  ctx.fillText(typed, 128, 65);
  // highlighter marker sweeping over "math": a rough yellow stroke, the letters go dark underneath
  const hu = snap(clamp((t - T.hl) / 0.42));
  if (hu > 0 && t < T.click) {
    const mw = ctx.measureText('math').width;
    const x0 = 122, x1 = 122 + (mw + 12) * hu;
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(x0, 47);
    for (let x = x0; x <= x1; x += 6) ctx.lineTo(x, 46 + Math.sin(x * 0.9) * 0.8);
    ctx.lineTo(x1, 72);
    for (let x = x1; x >= x0; x -= 6) ctx.lineTo(x, 72 + Math.sin(x * 1.3) * 0.9);
    ctx.closePath();
    ctx.fillStyle = '#f3d23c';
    ctx.fill();
    ctx.clip();
    ctx.fillStyle = '#17140c';
    ctx.fillText(typed, 128, 65);
    ctx.restore();
  }
  const caretX = 128 + ctx.measureText(typed).width + 2;
  if (t < T.hl && Math.floor(t * 2.2) % 2 === 0) {
    ctx.fillStyle = '#f2eee6';
    ctx.fillRect(caretX, 47, 2, 23);
  }
  // suggestion dropdown under the address field, as browsers show while you type
  if (t >= T_DROP && t < T.click + 0.12) {
    const a = expoOut(clamp((t - T_DROP) / 0.22));
    ctx.save();
    ctx.globalAlpha = a;
    ctx.translate(0, (1 - a) * -8);
    ctx.fillStyle = '#1d1d22';
    roundRect(ctx, 96, 80, 760, 92, 12);
    ctx.fill();
    ctx.strokeStyle = '#34343c';
    ctx.lineWidth = 1.5;
    ctx.stroke();
    const hover = t > T.click - 0.32;
    if (hover) {
      ctx.fillStyle = '#3a3a46';
      roundRect(ctx, 102, 86, 748, 40, 8);
      ctx.fill();
    }
    // globe icon, then the address in bold
    ctx.strokeStyle = '#9a9aa6';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(132, 106, 10, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(132, 106, 4.5, 10, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(122, 106); ctx.lineTo(142, 106); ctx.stroke();
    ctx.fillStyle = '#f2eee6';
    ctx.font = '800 19px MonoX';
    ctx.fillText('math.wales', 156, 113);
    // second row: search for it
    ctx.strokeStyle = '#7d7d88';
    ctx.beginPath(); ctx.arc(130, 149, 7, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(135, 154); ctx.lineTo(141, 160); ctx.stroke();
    ctx.fillStyle = '#9a9aa6';
    ctx.font = '500 18px Mono';
    ctx.fillText('math.wales - search', 156, 155);
    ctx.restore();
  }
  // loading bar
  if (t >= T.click && t < T.reveal + 0.35) {
    const u = t < T.reveal ? 0.86 * expoOut((t - T.click) / 0.9) : 1;
    ctx.globalAlpha = t < T.reveal ? 1 : 1 - (t - T.reveal) / 0.35;
    ctx.fillStyle = '#e8c860';
    ctx.fillRect(0, top - 3, W * u, 3);
    ctx.globalAlpha = 1;
  }
  // cursor arrow with a click ripple
  const [cx, cy] = CUR(t);
  if (t > T.click - 0.95 && t < T.reveal + 0.6) {
    const k = t - T.click;
    if (k > 0 && k < 0.45) {
      ctx.strokeStyle = `rgba(232,200,96,${1 - k / 0.45})`;
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(cx, cy, 8 + k * 90, 0, Math.PI * 2);
      ctx.stroke();
    }
    const s = k > 0 && k < 0.12 ? 0.85 : 1;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(s * 1.5, s * 1.5);
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(0, 22); ctx.lineTo(5.5, 17); ctx.lineTo(9.5, 26); ctx.lineTo(13, 24.5); ctx.lineTo(9, 15.5); ctx.lineTo(16, 15.5);
    ctx.closePath();
    ctx.fillStyle = '#ffffff';
    ctx.strokeStyle = '#000000';
    ctx.lineWidth = 1.6;
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }
};

/** The screen lights the keys dimly on the dark new-tab page, brightly once the game page is up. */
const glow = (t: number) => 0.55 + 1.5 * expoOut(clamp((t - PAGE_IN) / 0.4));

const Desk: React.FC = () => {
  const map = tex('desk_wood.jpg', {repeat: true});
  const nm = tex('desk_wood_n.jpg', {linear: true, repeat: true});
  return (
    <mesh position={[0, DESK_Y - 40, 300]} receiveShadow castShadow>
      <boxGeometry args={[7200, 80, 2600]} />
      <meshStandardMaterial attach="material" map={map} normalMap={nm} normalScale={new THREE.Vector2(0.6, 0.6)} roughness={0.68} metalness={0} envMapIntensity={0.3} />
    </mesh>
  );
};

// the lamp is the key light
const LAMP = {base: [-2050, DESK_Y, -250] as [number, number, number], elbow: [-2250, 600, 150] as [number, number, number],
  head: [-1250, 1000, 550] as [number, number, number], aim: [-50, DESK_Y + 120, 150] as [number, number, number]};

const Scene: React.FC = () => {
  const addr = screenPoint(300, 58);
  const addrCam = add(screenPoint(300, 58, 560), [-60, 30, 0]);
  const hl = screenPoint(150, 60);
  const hlCam = add(screenPoint(150, 60, 300), [-25, 10, 0]);
  const bar = screenPoint(380, 112);
  const barCam = add(screenPoint(400, 150, 640), [-40, 20, 0]);
  const go = screenPoint(SUG[0], SUG[1]);
  const goCam = add(screenPoint(SUG[0] + 20, SUG[1] + 20, 390), [-20, 10, 0]);
  const mid = screenPoint(720, 470);
  const midCam = add(screenPoint(720, 470, 2050), [-520, 220, 0]);
  const midCam2 = add(screenPoint(700, 440, 1750), [-420, 170, 0]);
  const pix = screenPoint(118, 121);
  const pixMid = screenPoint(118, 121, 260);
  const pixCam = screenPoint(118, 121, 9);
  return (
    <>
      <Lights keyLight={{pos: LAMP.head, target: LAMP.aim, intensity: 12, angle: 0.66, penumbra: 0.85, radius: 8}}
        rim={{pos: [1500, 900, -1200], intensity: 2.4}} fill={{intensity: 0.42}} />
      <Backdrop kind="plaster" tint={2.6} />
      <Desk />
      <MidProps props={[
        {tex: 'worksheet_0.jpg', w: 520, pos: [-1350, 520, -430], rot: [6, 18, 8]},
        {tex: 'worksheet_1.jpg', w: 480, pos: [1350, 380, -470], rot: [-4, -20, -6], tint: '#7d7973'},
        {tex: 'worksheet_2.jpg', w: 460, pos: [-560, 900, -520], rot: [10, 8, -12]},
        {tex: 'print_math_wales.png', w: 560, pos: [900, 900, -500], rot: [4, -10, 5], alpha: true},
      ]} />
      <Particles kind="bokeh" seed={8} colors={['#ffb35c', '#ff9a40', '#ffd28a']} />
      <DeskLamp {...LAMP} />
      <Sheet tex="worksheet_1.jpg" w={760} pos={[-1250, DESK_Y + 2, 1150]} rotY={0.32} />
      <Pencil pos={[-1150, DESK_Y + 4, 1220]} rotY={-0.55} />
      <Mug pos={[1350, DESK_Y, 760]} rotY={-0.6} />
      <Laptop pos={[LAP.x, DESK_Y + 17, LAP.z]} open={LAP.open} paint={paint} glow={glow} />
      <Particles kind="dust" seed={9} count={200} box={[[-1500, -300, 200], [1100, 1100, 1700]]} />
      <LightLeak strength={0.08} color="#ff9a50" />
      <CameraRig
        fov={[38, [{at: T.snap, to: 35, ease: 'snap', dur: 0.7}]]}
        pos={[[250, 1250, 3300], [
          {at: 0.0, to: [-50, 800, 2500], ease: 'spring', stiffness: 5, damping: 4.2},
          {at: T.snap, to: addrCam, ease: 'snap', dur: 0.7},
          {at: T.hl - 0.05, to: hlCam, ease: 'spring', stiffness: 120, damping: 15},
          {at: T.move, to: barCam, ease: 'spring', stiffness: 30, damping: 10},
          {at: T.click - 0.4, to: goCam, ease: 'spring', stiffness: 110, damping: 15},
          {at: T.reveal - 0.1, to: midCam, ease: 'spring', stiffness: 26, damping: 9},
          {at: T.reveal + 1.2, to: midCam2, ease: 'inout', dur: 1.3},
          {at: T.push, to: pixMid, ease: 'inout', dur: 1.15},
          {at: T.push + 1.1, to: pixCam, ease: 'expo', dur: 0.95},
        ]]}
        look={[[-450, 250, 50], [
          {at: 0.0, to: [-300, 200, 0], ease: 'spring', stiffness: 5, damping: 4.2},
          {at: T.snap, to: addr, ease: 'snap', dur: 0.7},
          {at: T.hl - 0.05, to: hl, ease: 'spring', stiffness: 120, damping: 15},
          {at: T.move, to: bar, ease: 'spring', stiffness: 30, damping: 10},
          {at: T.click - 0.4, to: go, ease: 'spring', stiffness: 110, damping: 15},
          {at: T.reveal - 0.1, to: mid, ease: 'spring', stiffness: 26, damping: 9},
          {at: T.push, to: pix, ease: 'inout', dur: 1.15},
        ]]}
        pan={[[0, 0], [{at: T.whip, to: [70, -6], ease: 'whip', dur: 0.5}]]}
        focus={[[-150, 180, -150], [
          {at: T.snap, to: addr, ease: 'snap', dur: 0.7},
          {at: T.hl - 0.05, to: hl, ease: 'spring', stiffness: 120, damping: 15},
          {at: T.move, to: bar, ease: 'spring', stiffness: 30, damping: 10},
          {at: T.click - 0.4, to: go, ease: 'spring', stiffness: 110, damping: 15},
          {at: T.reveal - 0.1, to: mid, ease: 'spring', stiffness: 26, damping: 9},
          {at: T.push, to: pix, ease: 'inout', dur: 1.15},
        ]]}
        roll={[-3, [
          {at: 0, to: -1.2, ease: 'spring', stiffness: 5, damping: 4.2},
          {at: T.snap, to: 0, ease: 'snap', dur: 0.7},
          {at: T.reveal - 0.1, to: -2, ease: 'spring', stiffness: 26, damping: 9},
          {at: T.push, to: 0, ease: 'inout', dur: 1.15},
          {at: T.whip, to: 7, ease: 'whip', dur: 0.5},
        ]]}
        shakes={[{at: T.reveal, amp: 0.35}]}
        flashes={[{at: T.reveal, amp: 0.5, dur: 0.09}]}
      />
    </>
  );
};

const PRE = {
  tex: ['bg_plaster.jpg', ['bg_plaster_n.jpg', {linear: true}], ['paper_n.jpg', {linear: true}], 'desk_wood.jpg', ['desk_wood_n.jpg', {linear: true}],
    'bokeh.png', 'dust.png', 'leak.png', 'worksheet_0.jpg', 'worksheet_1.jpg', 'worksheet_2.jpg', 'print_math_wales.png', 'page_math_wales.jpg'] as any,
  fonts: ['Mono', 'MonoX'],
};

export const S01_FRAMES = Math.round(T.end * 30);

export const S01Laptop: React.FC<{dof?: boolean}> = ({dof = true}) => (
  <Stage preload={PRE} focusRange={420} post={{bokeh: 5, dof, exposure: 1.1}}>
    <Scene />
  </Stage>
);
