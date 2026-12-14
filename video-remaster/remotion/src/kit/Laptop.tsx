// A detailed 15.6-inch notebook in the familiar silver HP-style build, with no maker's logo.
// - Chassis in two parts, as real ones are made: a top case with a polished diamond-cut chamfer
//   over a rounded bottom case, the seam between them, and rubber feet.
// - A full keyboard: function row with action icons, number row, QWERTY, numpad, half-height
//   arrows and a power key. Every cap is real geometry (one merged mesh) planar-mapped onto a
//   legend atlas drawn at runtime, with faint backlight in the legends and around the caps.
// - Speaker grille, clickpad and fingerprint reader with polished chamfers, two spec stickers,
//   polished patches on the palm rest and worn shiny WASD and space keys.
// - Side ports (USB-C, HDMI, USB-A, audio, barrel jack), a vent and charge LEDs.
// - A hinge barrel with metal end caps; a matte bezel with webcam, microphones and rubber bumpers;
//   a brushed lid with a plain polished ring emblem.
// - The LCD panel shader that resolves into RGB subpixels when the camera pushes in far enough.
import React, {useMemo, useRef} from 'react';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {mergeGeometries, toCreasedNormals} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {useAnim} from './clock';
import {DEG, rng} from './motion';

// ---------------------------------------------------------------------------------------------
// Dimensions (world units; about 4.17 units to the millimetre)
export const SCREEN = {w: 1380, h: 862.5, res: [1440, 900] as [number, number]};
const BASE = {w: 1500, d: 1000, r: 40};
const FEET = 6; // rubber feet: the case floats this far above the desk
const DC = 26; // bottom case height
const CC = 40; // top case height
/** Height of the keyboard deck above the desk (about 17 mm). */
export const DECK = FEET + DC + CC;
const LID = {w: 1500, h: 960, t: 22, r: 28};
const SCREEN_Y = LID.h / 2 + 18; // screen centre in lid coordinates, measured from the pivot
const SCREEN_Z = 0.9;
/** The lid pivot (hinge axis) in laptop coordinates; the laptop's origin is the desk under its centre. */
export const PIVOT = {y: DECK + 3, z: -BASE.d / 2 + 26};

/** World position of a canvas pixel on the display of a laptop placed at `pos`, lifted along the screen normal. */
export function laptopScreenPoint(
  pos: [number, number, number], open: number, cx: number, cy: number, lift = 0, rotY = 0,
): [number, number, number] {
  const tilt = (open - 90) * DEG;
  const lx = (cx / SCREEN.res[0] - 0.5) * SCREEN.w;
  const ly = (0.5 - cy / SCREEN.res[1]) * SCREEN.h + SCREEN_Y;
  const lz = SCREEN_Z + lift;
  const y = PIVOT.y + ly * Math.cos(tilt) + lz * Math.sin(tilt);
  const z = PIVOT.z - ly * Math.sin(tilt) + lz * Math.cos(tilt);
  const c = Math.cos(rotY * DEG), s = Math.sin(rotY * DEG);
  return [pos[0] + lx * c + z * s, pos[1] + y, pos[2] - lx * s + z * c];
}

// ---------------------------------------------------------------------------------------------
// LCD panel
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

// ---------------------------------------------------------------------------------------------
// Keyboard layout (laptop coordinates: x right, z towards the user, deck plane y = DECK)
type Leg =
  | {t: 'ch'; a: string; b?: string} // a centred letter, or a symbol under its shifted symbol
  | {t: 'word'; s: string; align: 'l' | 'r' | 'c'; icon?: string}
  | {t: 'fn'; n: string; icon: string; led?: boolean}
  | {t: 'icon'; icon: string; size?: number}
  | {t: 'num'; a: string; sub?: string}
  | {t: 'none'};
type Key = {x: number; z: number; w: number; d: number; leg: Leg; worn?: boolean; led?: boolean};

const P = 72; // key pitch, main block
const PN = 60; // numpad column pitch (narrower, as on 15-inch machines with a numpad)
const GAP = 12; // gap between caps
const FNR = 0.62; // function-row height in pitches
const NGAP = 22; // extra gap before the numpad
const KB_W = 15 * P + NGAP + 4 * PN;
const KB_X0 = -KB_W / 2;
const KB_Z0 = -392;
const KB_D = (FNR + 5) * P;
const NX0 = KB_X0 + 15 * P + NGAP;
const rowZ = (r: number) => KB_Z0 + FNR * P + (r - 0.5) * P; // rows 1..5
const FN_Z = KB_Z0 + (FNR * P) / 2;
const KEY_H = 10; // cap thickness
const KEY_UP = 4.5; // how far the caps stand proud of the deck
const KEY_R = 3.2; // cap edge radius
const HOLE = 3; // the dark gap visible around each cap
const KBB = {x0: KB_X0 - 8, x1: KB_X0 + KB_W + 8, z0: KB_Z0 - 8, z1: KB_Z0 + KB_D + 8}; // legend atlas bounds

const ch = (a: string, b?: string): Leg => ({t: 'ch', a, b});
const word = (s: string, align: 'l' | 'r' | 'c' = 'c', icon?: string): Leg => ({t: 'word', s, align, icon});

function buildKeys(): Key[] {
  const keys: Key[] = [];
  const main = (r: number, spec: [number, Leg, boolean?][]) => {
    let u = 0;
    for (const [wu, leg, worn] of spec) {
      keys.push({x: KB_X0 + (u + wu / 2) * P, z: rowZ(r), w: wu * P - GAP, d: P - GAP, leg, worn});
      u += wu;
    }
  };
  // function row: half-height caps
  const fd = FNR * P - GAP * 0.8;
  const fnIcons = ['help', 'sunDown', 'sunUp', 'display', 'kbLight', 'mute', 'volDown', 'volUp', 'prev', 'play', 'next', 'plane'];
  keys.push({x: KB_X0 + 0.5 * P, z: FN_Z, w: P - GAP, d: fd, leg: word('esc', 'c')});
  fnIcons.forEach((icon, i) => keys.push({x: KB_X0 + (1.5 + i) * P, z: FN_Z, w: P - GAP, d: fd, leg: {t: 'fn', n: 'f' + (i + 1), icon, led: icon === 'mute'}}));
  keys.push({x: KB_X0 + 13.5 * P, z: FN_Z, w: P - GAP, d: fd, leg: word('insert', 'c')});
  keys.push({x: KB_X0 + 14.5 * P, z: FN_Z, w: P - GAP, d: fd, leg: word('delete', 'c')});
  const nf: Leg[] = [word('prt sc', 'c'), word('home', 'c'), word('end', 'c'), {t: 'icon', icon: 'power', size: 15}];
  nf.forEach((leg, c) => keys.push({x: NX0 + (c + 0.5) * PN, z: FN_Z, w: PN - GAP, d: fd, leg}));

  main(1, [[1, ch('`', '~')], [1, ch('1', '!')], [1, ch('2', '@')], [1, ch('3', '#')], [1, ch('4', '$')], [1, ch('5', '%')],
    [1, ch('6', '^')], [1, ch('7', '&')], [1, ch('8', '*')], [1, ch('9', '(')], [1, ch('0', ')')], [1, ch('-', '_')],
    [1, ch('=', '+')], [2, word('backspace', 'r', 'bksp')]]);
  main(2, [[1.5, word('tab', 'l', 'tab')], [1, ch('Q')], [1, ch('W'), true], [1, ch('E'), true], [1, ch('R')], [1, ch('T')],
    [1, ch('Y')], [1, ch('U')], [1, ch('I')], [1, ch('O')], [1, ch('P')], [1, ch('[', '{')], [1, ch(']', '}')], [1.5, ch('\\', '|')]]);
  main(3, [[1.75, word('caps lock', 'l')], [1, ch('A'), true], [1, ch('S'), true], [1, ch('D'), true], [1, ch('F')], [1, ch('G')],
    [1, ch('H')], [1, ch('J')], [1, ch('K')], [1, ch('L')], [1, ch(';', ':')], [1, ch("'", '"')], [2.25, word('enter', 'r', 'enter')]]);
  keys[keys.length - 13].led = true; // caps lock indicator window
  main(4, [[2.25, word('shift', 'l', 'shift')], [1, ch('Z')], [1, ch('X')], [1, ch('C')], [1, ch('V')], [1, ch('B')],
    [1, ch('N')], [1, ch('M')], [1, ch(',', '<')], [1, ch('.', '>')], [1, ch('/', '?')], [2.75, word('shift', 'r', 'shift')]]);
  main(5, [[1.25, word('ctrl', 'l')], [1, word('fn', 'c')], [1, {t: 'icon', icon: 'win', size: 17}], [1, word('alt', 'c')],
    [5.75, {t: 'none'}, true], [1, word('alt', 'c')], [1, word('ctrl', 'c')]]);
  // half-height arrows: left and right sit low, up and down share a slot
  const half = (P - GAP - 6) / 2;
  const lo = rowZ(5) + half / 2 + 3, hi = rowZ(5) - half / 2 - 3;
  keys.push({x: KB_X0 + 12.5 * P, z: lo, w: P - GAP, d: half, leg: {t: 'icon', icon: 'left', size: 10}});
  keys.push({x: KB_X0 + 13.5 * P, z: hi, w: P - GAP, d: half, leg: {t: 'icon', icon: 'up', size: 10}});
  keys.push({x: KB_X0 + 13.5 * P, z: lo, w: P - GAP, d: half, leg: {t: 'icon', icon: 'down', size: 10}});
  keys.push({x: KB_X0 + 14.5 * P, z: lo, w: P - GAP, d: half, leg: {t: 'icon', icon: 'right', size: 10}});
  // numpad
  const np = (c: number, r: number, leg: Leg, cols = 1, rows = 1) => keys.push({
    x: NX0 + (c + cols / 2) * PN, z: rowZ(r) + ((rows - 1) * P) / 2, w: cols * PN - GAP, d: rows * P - GAP, leg,
  });
  np(0, 1, word('num lk', 'c'));
  np(1, 1, {t: 'num', a: '/'});
  np(2, 1, {t: 'num', a: '*'});
  np(3, 1, {t: 'num', a: '-'});
  np(0, 2, {t: 'num', a: '7', sub: 'home'});
  np(1, 2, {t: 'num', a: '8', sub: '^up'});
  np(2, 2, {t: 'num', a: '9', sub: 'pg up'});
  np(3, 2, {t: 'num', a: '+'}, 1, 2);
  np(0, 3, {t: 'num', a: '4', sub: '^left'});
  np(1, 3, {t: 'num', a: '5'});
  np(2, 3, {t: 'num', a: '6', sub: '^right'});
  np(0, 4, {t: 'num', a: '1', sub: 'end'});
  np(1, 4, {t: 'num', a: '2', sub: '^down'});
  np(2, 4, {t: 'num', a: '3', sub: 'pg dn'});
  np(3, 4, word('enter', 'c'), 1, 2);
  np(0, 5, {t: 'num', a: '0', sub: 'ins'}, 2);
  np(2, 5, {t: 'num', a: '.', sub: 'del'});
  return keys;
}

// palm rest furniture
const PAD = {x: KB_X0 + 7.125 * P, z: 220, w: 520, d: 312, r: 18}; // clickpad, centred under the space bar
const FP = {x: KB_X0 + 13.5 * P, z: 98, s: 44}; // fingerprint reader, under the arrows
const GRILLE = {x0: -560, x1: 560, z0: -446, z1: -411};

// ---------------------------------------------------------------------------------------------
// Canvas helpers
function makeCanvas(w: number, h: number) {
  const c = document.createElement('canvas');
  c.width = Math.round(w);
  c.height = Math.round(h);
  return c;
}
function rr(c: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  r = Math.max(0, Math.min(r, w / 2, h / 2));
  c.beginPath();
  c.moveTo(x + r, y);
  c.arcTo(x + w, y, x + w, y + h, r);
  c.arcTo(x + w, y + h, x, y + h, r);
  c.arcTo(x, y + h, x, y, r);
  c.arcTo(x, y, x + w, y, r);
  c.closePath();
}
function canvasTex(c: HTMLCanvasElement, srgb: boolean) {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.anisotropy = 8;
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  return t;
}
const KEYFONT = 'Keys, Carlito, "DejaVu Sans", sans-serif';

/** Keyboard symbols drawn as vector paths, centred on (x, y), about s pixels across. */
function icon(c: CanvasRenderingContext2D, kind: string, x: number, y: number, s: number) {
  c.save();
  c.translate(x, y);
  c.lineWidth = Math.max(1, s * 0.085);
  c.lineCap = 'round';
  c.lineJoin = 'round';
  const poly = (pts: number[][], fill = true) => {
    c.beginPath();
    pts.forEach(([px, py], i) => (i ? c.lineTo(px * s, py * s) : c.moveTo(px * s, py * s)));
    c.closePath();
    if (fill) c.fill();
    else c.stroke();
  };
  const line = (x0: number, y0: number, x1: number, y1: number) => {
    c.beginPath();
    c.moveTo(x0 * s, y0 * s);
    c.lineTo(x1 * s, y1 * s);
    c.stroke();
  };
  const speaker = () => poly([[-0.42, -0.11], [-0.27, -0.11], [-0.08, -0.3], [-0.08, 0.3], [-0.27, 0.11], [-0.42, 0.11]]);
  switch (kind) {
    case 'help': {
      c.beginPath();
      c.arc(0, 0, s * 0.4, 0, Math.PI * 2);
      c.stroke();
      c.font = `bold ${s * 0.56}px ${KEYFONT}`;
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillText('?', 0, s * 0.03);
      break;
    }
    case 'sunDown':
    case 'sunUp': {
      const r = s * 0.15;
      c.beginPath();
      c.arc(0, 0, r, 0, Math.PI * 2);
      if (kind === 'sunUp') c.fill();
      else c.stroke();
      const r0 = r + s * 0.1, r1 = r0 + s * (kind === 'sunUp' ? 0.16 : 0.08);
      for (let i = 0; i < 8; i++) {
        const a = (i * Math.PI) / 4;
        c.beginPath();
        c.moveTo(Math.cos(a) * r0, Math.sin(a) * r0);
        c.lineTo(Math.cos(a) * r1, Math.sin(a) * r1);
        c.stroke();
      }
      break;
    }
    case 'display': {
      c.strokeRect(-0.44 * s, -0.34 * s, 0.56 * s, 0.4 * s);
      c.strokeRect(-0.12 * s, -0.08 * s, 0.56 * s, 0.4 * s);
      break;
    }
    case 'kbLight': {
      rr(c, -0.42 * s, 0.0, 0.84 * s, 0.34 * s, 0.05 * s);
      c.stroke();
      for (let i = 0; i < 4; i++) c.fillRect((-0.3 + i * 0.17) * s, 0.09 * s, 0.09 * s, 0.07 * s);
      line(-0.24, 0.24, 0.24, 0.24);
      line(0, -0.1, 0, -0.38);
      line(-0.2, -0.08, -0.32, -0.3);
      line(0.2, -0.08, 0.32, -0.3);
      break;
    }
    case 'mute':
      speaker();
      line(0.08, -0.15, 0.36, 0.15);
      line(0.08, 0.15, 0.36, -0.15);
      break;
    case 'volDown':
    case 'volUp': {
      speaker();
      const arcs = kind === 'volUp' ? [0.17, 0.31] : [0.17];
      for (const r of arcs) {
        c.beginPath();
        c.arc(-0.08 * s, 0, r * s, -0.75, 0.75);
        c.stroke();
      }
      break;
    }
    case 'prev':
      c.fillRect(-0.4 * s, -0.22 * s, 0.07 * s, 0.44 * s);
      poly([[-0.31, 0], [-0.03, -0.22], [-0.03, 0.22]]);
      poly([[-0.03, 0], [0.25, -0.22], [0.25, 0.22]]);
      break;
    case 'next':
      c.fillRect(0.33 * s, -0.22 * s, 0.07 * s, 0.44 * s);
      poly([[0.31, 0], [0.03, -0.22], [0.03, 0.22]]);
      poly([[0.03, 0], [-0.25, -0.22], [-0.25, 0.22]]);
      break;
    case 'play':
      poly([[-0.34, -0.22], [0.0, 0], [-0.34, 0.22]]);
      c.fillRect(0.1 * s, -0.22 * s, 0.08 * s, 0.44 * s);
      c.fillRect(0.26 * s, -0.22 * s, 0.08 * s, 0.44 * s);
      break;
    case 'plane':
      c.rotate(Math.PI / 4);
      poly([[0, -0.42], [0.05, -0.33], [0.05, -0.1], [0.4, 0.08], [0.4, 0.15], [0.05, 0.06], [0.04, 0.27], [0.14, 0.35],
        [0.14, 0.4], [0, 0.36], [-0.14, 0.4], [-0.14, 0.35], [-0.04, 0.27], [-0.05, 0.06], [-0.4, 0.15], [-0.4, 0.08],
        [-0.05, -0.1], [-0.05, -0.33]]);
      break;
    case 'power':
      c.beginPath();
      c.arc(0, 0.03 * s, 0.32 * s, -Math.PI / 2 + 0.75, Math.PI * 1.5 - 0.75);
      c.stroke();
      line(0, -0.4, 0, -0.02);
      break;
    case 'win': {
      const q = 0.19 * s, g = 0.035 * s;
      c.fillRect(-q - g, -q - g, q, q);
      c.fillRect(g, -q - g, q, q);
      c.fillRect(-q - g, g, q, q);
      c.fillRect(g, g, q, q);
      break;
    }
    case 'up':
      poly([[0, -0.3], [0.32, 0.22], [-0.32, 0.22]]);
      break;
    case 'down':
      poly([[0, 0.3], [0.32, -0.22], [-0.32, -0.22]]);
      break;
    case 'left':
      poly([[-0.3, 0], [0.22, -0.32], [0.22, 0.32]]);
      break;
    case 'right':
      poly([[0.3, 0], [-0.22, -0.32], [-0.22, 0.32]]);
      break;
    case 'bksp':
      line(0.45, 0, -0.4, 0);
      poly([[-0.5, 0], [-0.28, -0.15], [-0.28, 0.15]]);
      break;
    case 'enter':
      line(0.4, -0.3, 0.4, 0.08);
      line(0.4, 0.08, -0.3, 0.08);
      poly([[-0.42, 0.08], [-0.22, -0.06], [-0.22, 0.22]]);
      break;
    case 'tab':
      line(-0.42, 0, 0.3, 0);
      poly([[0.38, 0], [0.18, -0.14], [0.18, 0.14]]);
      c.fillRect(0.4 * s, -0.17 * s, 0.07 * s, 0.34 * s);
      break;
    case 'shift':
      poly([[0, -0.42], [0.36, -0.02], [0.16, -0.02], [0.16, 0.36], [-0.16, 0.36], [-0.16, -0.02], [-0.36, -0.02]], false);
      break;
  }
  c.restore();
}

/** One cap's printed legend. X, Y: cap centre in pixels; w, d: cap size in pixels; K: pixels per unit. */
function drawLegend(c: CanvasRenderingContext2D, k: Key, X: number, Y: number, w: number, d: number, K: number) {
  const L = k.leg;
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  const font = (size: number, weight = 400) => (c.font = `${weight} ${size * K}px ${KEYFONT}`);
  switch (L.t) {
    case 'ch':
      if (!L.b) {
        font(19);
        c.fillText(L.a, X, Y + 0.6 * K);
      } else {
        font(/[a-z0-9]/i.test(L.a) ? 13.5 : 15);
        c.fillText(L.b, X, Y - d * 0.21);
        c.fillText(L.a, X, Y + d * 0.2);
      }
      break;
    case 'word': {
      font(L.s.length > 6 ? 9.5 : 11);
      if (L.align === 'c') {
        c.fillText(L.s, X, Y + 0.4 * K);
      } else {
        c.textAlign = L.align === 'l' ? 'left' : 'right';
        c.textBaseline = 'alphabetic';
        const tx = L.align === 'l' ? X - w / 2 + 7 * K : X + w / 2 - 7 * K;
        c.fillText(L.s, tx, Y + d / 2 - 8 * K);
        if (L.icon) {
          const is = 13 * K;
          const ix = L.align === 'l' ? X - w / 2 + 7 * K + is / 2 : X + w / 2 - 7 * K - is / 2;
          icon(c, L.icon, ix, Y - d / 2 + 8 * K + is / 2, is);
        }
      }
      break;
    }
    case 'fn':
      icon(c, L.icon, X + 2 * K, Y + 1.5 * K, 15 * K);
      font(7.5);
      c.textAlign = 'left';
      c.textBaseline = 'top';
      c.fillText(L.n, X - w / 2 + 4.5 * K, Y - d / 2 + 3 * K);
      break;
    case 'icon':
      icon(c, L.icon, X, Y, (L.size ?? 14) * K);
      break;
    case 'num':
      font(17);
      c.fillText(L.a, X, Y - (L.sub ? 6 : 0) * K);
      if (L.sub) {
        if (L.sub.startsWith('^')) icon(c, L.sub.slice(1), X, Y + d / 2 - 11 * K, 8 * K);
        else {
          font(7.5);
          c.fillText(L.sub, X, Y + d / 2 - 11 * K);
        }
      }
      break;
  }
}

// ---------------------------------------------------------------------------------------------
// Textures
/** Keycap atlas: colour, backlight and roughness, planar over the keyboard's bounds. */
function keyAtlas(keys: Key[]) {
  const KA = 3;
  const W = (KBB.x1 - KBB.x0) * KA, H = (KBB.z1 - KBB.z0) * KA;
  const alb = makeCanvas(W, H), glo = makeCanvas(W, H), rgh = makeCanvas(W / 3, H / 3);
  const a = alb.getContext('2d')!, g = glo.getContext('2d')!, r = rgh.getContext('2d')!;
  const R = rng(31);
  a.fillStyle = '#18191c';
  a.fillRect(0, 0, W, H);
  // moulded plastic is never perfectly even: a faint speckle
  for (let i = 0; i < 26000; i++) {
    a.fillStyle = R() < 0.5 ? `rgba(255,255,255,${0.012 + R() * 0.02})` : `rgba(0,0,0,${0.02 + R() * 0.03})`;
    a.fillRect(R() * W, R() * H, 2, 2);
  }
  g.fillStyle = '#000';
  g.fillRect(0, 0, W, H);
  r.fillStyle = 'rgb(0,150,0)'; // roughness 0.59 in the green channel
  r.fillRect(0, 0, rgh.width, rgh.height);
  for (const k of keys) {
    const X = (k.x - KBB.x0) * KA, Y = (k.z - KBB.z0) * KA, w = k.w * KA, d = k.d * KA;
    // a soft sheen band along the back edge of each cap, where the top curls into the edge radius
    const sh = a.createLinearGradient(0, Y - d / 2, 0, Y - d / 2 + 9 * KA);
    sh.addColorStop(0, 'rgba(255,255,255,0.05)');
    sh.addColorStop(1, 'rgba(255,255,255,0)');
    a.fillStyle = sh;
    a.fillRect(X - w / 2, Y - d / 2, w, 9 * KA);
    a.fillStyle = 'rgba(236,239,243,0.93)';
    a.strokeStyle = 'rgba(236,239,243,0.93)';
    drawLegend(a, k, X, Y, w, d, KA);
    g.fillStyle = '#ffffff';
    g.strokeStyle = '#ffffff';
    drawLegend(g, k, X, Y, w, d, KA);
    if (k.led || (k.leg.t === 'fn' && k.leg.led)) {
      // indicator window (off)
      const lx = k.leg.t === 'fn' ? X + w / 2 - 7 * KA : X - w / 2 + 7 * KA;
      a.fillStyle = '#3b3e44';
      rr(a, lx - 2 * KA, Y - d / 2 + 4 * KA, 4 * KA, 2.4 * KA, 1 * KA);
      a.fill();
    }
    if (k.worn) {
      // fingertips polish the middle of the cap
      const rx = X / 3, ry = Y / 3;
      const grd = r.createRadialGradient(rx, ry, 0, rx, ry, (Math.max(w, d) / 3) * 0.55);
      grd.addColorStop(0, 'rgb(0,96,0)');
      grd.addColorStop(1, 'rgba(0,150,0,0)');
      r.fillStyle = grd;
      r.fillRect(rx - w / 6, ry - d / 6, w / 3, d / 3);
    }
  }
  return {map: canvasTex(alb, true), glow: canvasTex(glo, true), rough: canvasTex(rgh, false)};
}

/** Deck (top case) maps: colour; packed height/roughness/metalness; backlight bleed around the caps. */
function deckMaps(keys: Key[]) {
  const K = 2;
  const W = BASE.w * K, H = BASE.d * K;
  const X = (x: number) => (x + BASE.w / 2) * K;
  const Z = (z: number) => (z + BASE.d / 2) * K;
  const R = rng(17);
  const alb = makeCanvas(W, H), dat = makeCanvas(W, H), glo = makeCanvas(W / 2, H / 2);
  const a = alb.getContext('2d')!, d = dat.getContext('2d')!, g = glo.getContext('2d')!;
  // anodised silver
  a.fillStyle = '#a9acb1';
  a.fillRect(0, 0, W, H);
  for (let i = 0; i < 46; i++) {
    const x = R() * W, y = R() * H, rad = 200 + R() * 700;
    const gr = a.createRadialGradient(x, y, 0, x, y, rad);
    gr.addColorStop(0, R() < 0.5 ? 'rgba(0,0,0,0.035)' : 'rgba(255,255,255,0.045)');
    gr.addColorStop(1, 'rgba(0,0,0,0)');
    a.fillStyle = gr;
    a.fillRect(x - rad, y - rad, rad * 2, rad * 2);
  }
  // packed data: R height, G roughness, B metalness
  d.fillStyle = 'rgb(128,128,180)';
  d.fillRect(0, 0, W, H);
  // fine directional grain
  for (let i = 0; i < 16000; i++) {
    const y = R() * H, x = R() * W, l = 30 + R() * 800, o = 0.02 + R() * 0.05;
    a.fillStyle = R() < 0.5 ? `rgba(255,255,255,${o})` : `rgba(40,42,46,${o})`;
    a.fillRect(x, y, l, 1);
    if (i % 3 === 0) {
      d.fillStyle = R() < 0.5 ? 'rgba(128,108,180,0.5)' : 'rgba(128,150,180,0.5)';
      d.fillRect(x, y, l, 1);
    }
  }
  // palm rests polished by wrists
  for (const [px, pz, pr] of [[-430, 300, 240], [300, 330, 230], [-150, 420, 260]] as const) {
    const gr = d.createRadialGradient(X(px), Z(pz), 0, X(px), Z(pz), pr * K);
    gr.addColorStop(0, 'rgba(128,92,180,0.8)');
    gr.addColorStop(1, 'rgba(128,128,180,0)');
    d.fillStyle = gr;
    d.fillRect(X(px - pr), Z(pz - pr), pr * 2 * K, pr * 2 * K);
  }
  // key openings
  for (const k of keys) {
    const x0 = X(k.x - k.w / 2 - HOLE), z0 = Z(k.z - k.d / 2 - HOLE), w = (k.w + HOLE * 2) * K, dd = (k.d + HOLE * 2) * K;
    a.fillStyle = '#0c0d0f';
    rr(a, x0, z0, w, dd, (KEY_R + HOLE) * K);
    a.fill();
    d.fillStyle = 'rgb(0,235,0)';
    rr(d, x0, z0, w, dd, (KEY_R + HOLE) * K);
    d.fill();
  }
  // speaker grille: a slightly darker perforated field
  a.fillStyle = 'rgba(0,0,0,0.12)';
  rr(a, X(GRILLE.x0 - 4), Z(GRILLE.z0 - 1), (GRILLE.x1 - GRILLE.x0 + 8) * K, (GRILLE.z1 - GRILLE.z0 + 2) * K, 4 * K);
  a.fill();
  const pitch = 6.0;
  for (let row = 0, z = GRILLE.z0 + 3; z < GRILLE.z1 - 2; row++, z += pitch * 0.866) {
    for (let x = GRILLE.x0 + (row % 2) * (pitch / 2); x <= GRILLE.x1; x += pitch) {
      for (const [ctx, col] of [[a, '#0e0f11'], [d, 'rgb(20,230,0)']] as const) {
        ctx.fillStyle = col;
        ctx.beginPath();
        ctx.arc(X(x), Z(z), 1.8 * K, 0, Math.PI * 2);
        ctx.fill();
      }
    }
  }
  // diamond-cut chamfers around the clickpad and the fingerprint reader
  const chamfer = (cx: number, cz: number, w: number, dd: number, r: number) => {
    for (const [ctx, col] of [[a, '#eef0f3'], [d, 'rgb(96,26,255)']] as const) {
      ctx.strokeStyle = col;
      ctx.lineWidth = 3.4 * K;
      rr(ctx, X(cx - w / 2 - 1.2), Z(cz - dd / 2 - 1.2), (w + 2.4) * K, (dd + 2.4) * K, (r + 1.2) * K);
      ctx.stroke();
    }
  };
  chamfer(PAD.x, PAD.z, PAD.w, PAD.d, PAD.r);
  chamfer(FP.x, FP.z, FP.s, FP.s, 7);
  // two spec stickers on the right palm rest, no brands
  const sticker = (x0: number, z0: number, w: number, dd: number, paint: (c: CanvasRenderingContext2D, x: number, y: number, w: number, h: number) => void) => {
    a.save();
    rr(a, X(x0), Z(z0), w * K, dd * K, 3 * K);
    a.clip();
    paint(a, X(x0), Z(z0), w * K, dd * K);
    a.restore();
    d.fillStyle = 'rgb(140,64,0)';
    rr(d, X(x0), Z(z0), w * K, dd * K, 3 * K);
    d.fill();
  };
  sticker(392, 330, 88, 56, (c, x, y, w, h) => {
    const gr = c.createLinearGradient(x, y, x + w, y + h);
    gr.addColorStop(0, '#0d1626');
    gr.addColorStop(1, '#1f3b68');
    c.fillStyle = gr;
    c.fillRect(x, y, w, h);
    c.strokeStyle = 'rgba(210,225,255,0.8)';
    c.lineWidth = 1.2 * K;
    rr(c, x + 3 * K, y + 3 * K, w - 6 * K, h - 6 * K, 2 * K);
    c.stroke();
    c.fillStyle = '#e9f0ff';
    c.textAlign = 'left';
    c.textBaseline = 'alphabetic';
    c.font = `700 ${21 * K}px ${KEYFONT}`;
    c.fillText('FHD', x + 9 * K, y + 31 * K);
    c.font = `400 ${8.5 * K}px ${KEYFONT}`;
    c.fillText('15.6" IPS  ·  250 nits', x + 9 * K, y + 45 * K);
    c.fillStyle = '#5fb2ff';
    c.fillRect(x + 62 * K, y + 14 * K, 16 * K, 3 * K);
  });
  sticker(490, 330, 58, 56, (c, x, y, w, h) => {
    const gr = c.createLinearGradient(x, y, x + w, y + h);
    gr.addColorStop(0, '#d5dbe2');
    gr.addColorStop(0.35, '#ecdff0');
    gr.addColorStop(0.6, '#d6ecea');
    gr.addColorStop(1, '#c4c9d1');
    c.fillStyle = gr;
    c.fillRect(x, y, w, h);
    c.fillStyle = '#14161a';
    c.textAlign = 'center';
    c.textBaseline = 'alphabetic';
    c.font = `700 ${26 * K}px ${KEYFONT}`;
    c.fillText('8', x + w / 2, y + 30 * K);
    c.font = `700 ${8 * K}px ${KEYFONT}`;
    c.fillText('CORE', x + w / 2, y + 42 * K);
    c.font = `400 ${6.5 * K}px ${KEYFONT}`;
    c.fillText('16 GB', x + w / 2, y + 51 * K);
  });
  // backlight bleeding out of the key gaps
  g.fillStyle = '#000';
  g.fillRect(0, 0, glo.width, glo.height);
  g.filter = 'blur(1.6px)';
  g.strokeStyle = '#ffffff';
  g.lineWidth = 2.2;
  for (const k of keys) {
    rr(g, X(k.x - k.w / 2 - HOLE * 0.6) / 2, Z(k.z - k.d / 2 - HOLE * 0.6) / 2, ((k.w + HOLE * 1.2) * K) / 2, ((k.d + HOLE * 1.2) * K) / 2, ((KEY_R + 2) * K) / 2);
    g.stroke();
  }
  g.filter = 'none';
  return {map: canvasTex(alb, true), data: canvasTex(dat, false), glow: canvasTex(glo, true)};
}

/** Brushed lid exterior. */
function lidMap() {
  const W = 1500, H = 960;
  const cv = makeCanvas(W, H);
  const c = cv.getContext('2d')!;
  const R = rng(5);
  c.fillStyle = '#b5b8bd';
  c.fillRect(0, 0, W, H);
  for (let i = 0; i < 9000; i++) {
    c.fillStyle = R() < 0.5 ? `rgba(255,255,255,${0.02 + R() * 0.05})` : `rgba(40,42,46,${0.02 + R() * 0.05})`;
    c.fillRect(R() * W, R() * H, 30 + R() * 500, 1);
  }
  return canvasTex(cv, true);
}

/** Port openings drawn at 8 px per unit on a transparent canvas (alpha-tested planes on the case sides). */
type PortKind = 'usbA' | 'usbC' | 'hdmi' | 'audio' | 'dc' | 'vent';
const PORT_SIZE: Record<PortKind, [number, number]> = {usbA: [54, 20], usbC: [36, 12], hdmi: [60, 20], audio: [26, 26], dc: [30, 30], vent: [170, 22]};
function portTex(kind: PortKind) {
  const k = 8;
  const [w, h] = PORT_SIZE[kind];
  const cv = makeCanvas(w * k, h * k);
  const c = cv.getContext('2d')!;
  const RIM = '#3b3e43', VOID = '#050506';
  const circle = (x: number, y: number, r: number, col: string) => {
    c.fillStyle = col;
    c.beginPath();
    c.arc(x * k, y * k, r * k, 0, Math.PI * 2);
    c.fill();
  };
  switch (kind) {
    case 'usbA':
      c.fillStyle = RIM;
      rr(c, 0.5 * k, 0.5 * k, 53 * k, 19 * k, 2 * k);
      c.fill();
      c.fillStyle = VOID;
      rr(c, 2.2 * k, 2.2 * k, 49.6 * k, 15.6 * k, 1 * k);
      c.fill();
      c.fillStyle = '#5c6066';
      c.fillRect(3 * k, 2.6 * k, 48 * k, 1.1 * k);
      c.fillStyle = '#2152d9';
      c.fillRect(5 * k, 5 * k, 44 * k, 4.8 * k);
      c.fillStyle = 'rgba(255,255,255,0.28)';
      c.fillRect(5 * k, 5 * k, 44 * k, 0.8 * k);
      break;
    case 'usbC':
      c.fillStyle = RIM;
      rr(c, 0.5 * k, 0.5 * k, 35 * k, 11 * k, 5.5 * k);
      c.fill();
      c.fillStyle = VOID;
      rr(c, 2 * k, 2 * k, 32 * k, 8 * k, 4 * k);
      c.fill();
      c.fillStyle = '#2b2d32';
      rr(c, 7 * k, 5.1 * k, 22 * k, 1.8 * k, 0.9 * k);
      c.fill();
      break;
    case 'hdmi': {
      const trap = (i: number) => {
        c.beginPath();
        c.moveTo((0.5 + i) * k, (0.5 + i) * k);
        c.lineTo((59.5 - i) * k, (0.5 + i) * k);
        c.lineTo((59.5 - i) * k, (12 - i * 0.4) * k);
        c.lineTo((52 - i * 0.6) * k, (19.5 - i) * k);
        c.lineTo((8 + i * 0.6) * k, (19.5 - i) * k);
        c.lineTo((0.5 + i) * k, (12 - i * 0.4) * k);
        c.closePath();
      };
      c.fillStyle = RIM;
      trap(0);
      c.fill();
      c.fillStyle = VOID;
      trap(1.8);
      c.fill();
      c.fillStyle = '#1c1d21';
      c.fillRect(10 * k, 6.5 * k, 40 * k, 4.5 * k);
      c.fillStyle = '#b48d3c';
      for (let i = 0; i < 19; i++) c.fillRect((11 + i * 2.05) * k, 6.7 * k, 0.9 * k, 1.4 * k);
      break;
    }
    case 'audio':
      circle(13, 13, 12.5, RIM);
      circle(13, 13, 11, '#26282c');
      circle(13, 13, 6.4, VOID);
      break;
    case 'dc':
      circle(15, 15, 14.5, RIM);
      circle(15, 15, 12.6, VOID);
      circle(15, 15, 2.6, '#9aa0a7');
      break;
    case 'vent':
      for (let i = 0; i < 13; i++) {
        c.fillStyle = RIM;
        rr(c, (2 + i * 12.9) * k, 0.5 * k, 9 * k, 21 * k, 3 * k);
        c.fill();
        c.fillStyle = VOID;
        rr(c, (3 + i * 12.9) * k, 1.6 * k, 7 * k, 18.8 * k, 2.4 * k);
        c.fill();
        c.fillStyle = '#17181b';
        c.fillRect((3.6 + i * 12.9) * k, 9 * k, 5.8 * k, 1.4 * k); // a fin of the heatsink behind
      }
      break;
  }
  return canvasTex(cv, true);
}

// ---------------------------------------------------------------------------------------------
// Geometry
function rrShape(w: number, h: number, r: number, cx = 0, cy = 0) {
  const s = new THREE.Shape();
  const x0 = cx - w / 2, y0 = cy - h / 2;
  s.moveTo(x0 + r, y0);
  s.lineTo(x0 + w - r, y0);
  s.absarc(x0 + w - r, y0 + r, r, -Math.PI / 2, 0, false);
  s.lineTo(x0 + w, y0 + h - r);
  s.absarc(x0 + w - r, y0 + h - r, r, 0, Math.PI / 2, false);
  s.lineTo(x0 + r, y0 + h);
  s.absarc(x0 + r, y0 + h - r, r, Math.PI / 2, Math.PI, false);
  s.lineTo(x0, y0 + r);
  s.absarc(x0 + r, y0 + r, r, Math.PI, Math.PI * 1.5, false);
  return s;
}

/** A rounded-rectangle slab from y0 to y1 with bevelled edges (one segment = a chamfer), UVs planar over its plan. */
function slab(w: number, d: number, r: number, y0: number, y1: number, bevel: number, segs: number) {
  const shape = rrShape(w - bevel * 2, d - bevel * 2, Math.max(1, r - bevel));
  const g = new THREE.ExtrudeGeometry(shape, {
    depth: y1 - y0 - bevel * 2, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: segs, curveSegments: 18,
  });
  g.rotateX(-Math.PI / 2); // extrusion axis z -> y; the shape's y -> -z
  g.translate(0, y0 + bevel, 0);
  const out = toCreasedNormals(g, 35 * DEG);
  const p = out.attributes.position, uv = out.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / w + 0.5, 0.5 - p.getZ(i) / d);
  uv.needsUpdate = true;
  return out;
}

/** The lid shell: rounded plan in x/y, from z = -t (outside) to z = 0 (inside face), rounded edges. */
function lidShell() {
  const b = 4;
  const shape = rrShape(LID.w - b * 2, LID.h - b * 2, LID.r - b, 0, LID.h / 2);
  const g = new THREE.ExtrudeGeometry(shape, {
    depth: LID.t - b * 2, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 3, curveSegments: 18,
  });
  g.translate(0, 0, -(LID.t - b));
  const out = toCreasedNormals(g, 35 * DEG);
  const p = out.attributes.position, uv = out.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / LID.w + 0.5, p.getY(i) / LID.h);
  uv.needsUpdate = true;
  return out;
}

function keycaps(keys: Key[]) {
  const parts = keys.map((k) => {
    const g = new RoundedBoxGeometry(k.w, KEY_H, k.d, 2, KEY_R);
    g.translate(k.x, DECK + KEY_UP - KEY_H / 2, k.z);
    return g;
  });
  const g = mergeGeometries(parts)!;
  const p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) {
    uv.setXY(i, (p.getX(i) - KBB.x0) / (KBB.x1 - KBB.x0), 1 - (p.getZ(i) - KBB.z0) / (KBB.z1 - KBB.z0));
  }
  uv.needsUpdate = true;
  return g;
}

/** Ports and the vent on the case sides: planes whose normal points out of the side wall. */
type SidePart = {kind: PortKind; side: -1 | 1; z: number; y?: number};
const PORTS: SidePart[] = [
  {kind: 'vent', side: -1, z: -345},
  {kind: 'usbC', side: -1, z: -228},
  {kind: 'hdmi', side: -1, z: -152},
  {kind: 'usbA', side: -1, z: -70},
  {kind: 'usbA', side: -1, z: 8},
  {kind: 'dc', side: 1, z: -300},
  {kind: 'usbA', side: 1, z: -220},
  {kind: 'usbA', side: 1, z: -142},
  {kind: 'audio', side: 1, z: -66},
];
const PORT_Y = FEET + DC + CC / 2 - 1; // centred on the top case wall

// ---------------------------------------------------------------------------------------------
export type ScreenPainter = (ctx: CanvasRenderingContext2D, t: number, w: number, h: number) => void;

export const Laptop: React.FC<{
  /** Desk point under the laptop's centre. */
  pos?: [number, number, number];
  rotY?: number;
  open?: number;
  paint: ScreenPainter;
  fps?: number;
  bright?: number;
  /** Screen light on the keyboard and desk over time (1 = default); follow the page's brightness. */
  glow?: (t: number) => number;
  /** Keyboard backlight, 0 (off) to 1. */
  backlight?: number;
}> = ({pos = [0, 0, 0], rotY = 0, open = 104, paint, fps = 30, bright = 1.0, glow, backlight = 0.5}) => {
  const canvas = useMemo(() => makeCanvas(SCREEN.res[0], SCREEN.res[1]), []);
  const ctex = useMemo(() => canvasTex(canvas, true), [canvas]);
  const lcd = useMemo(() => new THREE.ShaderMaterial({
    vertexShader: LCD_VERT, fragmentShader: LCD_FRAG,
    uniforms: {map: {value: ctex}, res: {value: new THREE.Vector2(...SCREEN.res)}, bright: {value: bright}, sheen: {value: 1}},
  }), [ctex]);

  const kit = useMemo(() => {
    if (!(document as any).fonts?.check?.('20px Keys')) console.warn('[laptop] keyboard font "Keys" not preloaded; legends fall back');
    const keys = buildKeys();
    const ka = keyAtlas(keys);
    const dm = deckMaps(keys);
    const lidTex = lidMap();
    const mats = {
      deck: new THREE.MeshPhysicalMaterial({
        map: dm.map, roughnessMap: dm.data, metalnessMap: dm.data, bumpMap: dm.data, bumpScale: 1.4, roughness: 1, metalness: 1,
        emissiveMap: dm.glow, emissive: new THREE.Color('#d8e6ff'), emissiveIntensity: 0.35 * backlight, envMapIntensity: 1.1,
      }),
      side: new THREE.MeshPhysicalMaterial({color: '#b9bcc1', metalness: 0.9, roughness: 0.24, envMapIntensity: 1.25}),
      bottom: new THREE.MeshPhysicalMaterial({color: '#8f9399', metalness: 0.75, roughness: 0.42, envMapIntensity: 1.0}),
      key: new THREE.MeshPhysicalMaterial({
        map: ka.map, roughnessMap: ka.rough, roughness: 1, metalness: 0, emissiveMap: ka.glow,
        emissive: new THREE.Color('#e4ecff'), emissiveIntensity: 0.55 * backlight, clearcoat: 0.08, clearcoatRoughness: 0.5, envMapIntensity: 0.7,
      }),
      pad: new THREE.MeshPhysicalMaterial({color: '#7f8287', metalness: 0.3, roughness: 0.5, clearcoat: 0.12, clearcoatRoughness: 0.4, envMapIntensity: 0.9}),
      chrome: new THREE.MeshPhysicalMaterial({color: '#eceef1', metalness: 1, roughness: 0.1, envMapIntensity: 1.6}),
      fp: new THREE.MeshPhysicalMaterial({color: '#0a0b0d', metalness: 0.1, roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.08, envMapIntensity: 1.2}),
      rubber: new THREE.MeshStandardMaterial({color: '#0f0f10', roughness: 0.92, metalness: 0}),
      lidCap: new THREE.MeshPhysicalMaterial({map: lidTex, metalness: 0.88, roughness: 0.3, envMapIntensity: 1.2}),
      bezel: new THREE.MeshStandardMaterial({color: '#0d0d0e', roughness: 0.55, metalness: 0, envMapIntensity: 0.6}),
      border: new THREE.MeshPhysicalMaterial({color: '#060607', roughness: 0.14, clearcoat: 0.7, clearcoatRoughness: 0.06, envMapIntensity: 1.2}),
      hinge: new THREE.MeshPhysicalMaterial({color: '#2b2c30', metalness: 0.25, roughness: 0.38, clearcoat: 0.3, envMapIntensity: 0.9}),
      camRing: new THREE.MeshPhysicalMaterial({color: '#141519', roughness: 0.22, clearcoat: 1, envMapIntensity: 1.2}),
      lens: new THREE.MeshPhysicalMaterial({
        color: '#05070c', roughness: 0.05, clearcoat: 1, iridescence: 1, iridescenceIOR: 1.8, iridescenceThicknessMinimum: 220, iridescenceThicknessMaximum: 480, envMapIntensity: 2.4,
      }),
      dot: new THREE.MeshStandardMaterial({color: '#020203', roughness: 0.9}),
      satin: new THREE.MeshPhysicalMaterial({color: '#a7aab0', metalness: 0.95, roughness: 0.42, envMapIntensity: 1.1}),
      ledWhite: new THREE.MeshBasicMaterial({color: new THREE.Color('#ffffff').multiplyScalar(3.2)}),
      ledAmber: new THREE.MeshBasicMaterial({color: new THREE.Color('#ffae42').multiplyScalar(2.6)}),
    };
    const portMats = {} as Record<PortKind, THREE.Material>;
    for (const kind of Object.keys(PORT_SIZE) as PortKind[]) {
      portMats[kind] = new THREE.MeshStandardMaterial({
        map: portTex(kind), alphaTest: 0.5, roughness: 0.5, metalness: 0.15, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
      });
    }
    const geo = {
      bottom: slab(BASE.w, BASE.d, BASE.r, FEET, FEET + DC, 3.5, 3),
      top: slab(BASE.w, BASE.d, BASE.r, FEET + DC, DECK, 2.6, 1),
      keys: keycaps(keys),
      pad: slab(PAD.w, PAD.d, PAD.r, DECK - 2.4, DECK + 0.5, 1.4, 1),
      fp: slab(FP.s, FP.s, 7, DECK - 2.4, DECK + 0.4, 1.2, 1),
      foot: new RoundedBoxGeometry(1240, FEET + 3, 34, 2, 3.5),
      lid: lidShell(),
      bezel: new THREE.ShapeGeometry(rrShape(LID.w - 14, LID.h - 14, LID.r - 7, 0, LID.h / 2), 12),
      bumper: new RoundedBoxGeometry(26, 7, 2.6, 2, 1.2),
    };
    const ports = PORTS.map((p) => {
      const [w, h] = PORT_SIZE[p.kind];
      return {...p, w, h, mat: portMats[p.kind]};
    });
    return {mats, geo, ports};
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

  const {mats, geo, ports} = kit;
  const tilt = (open - 90) * DEG;
  const SIDE_X = BASE.w / 2 + 0.3;
  return (
    <group position={pos} rotation={[0, rotY * DEG, 0]}>
      {/* chassis: bottom case, top case (deck), feet */}
      <mesh geometry={geo.bottom} material={mats.bottom} castShadow receiveShadow />
      <mesh geometry={geo.top} material={[mats.deck, mats.side]} castShadow receiveShadow />
      <mesh geometry={geo.foot} material={mats.rubber} position={[0, (FEET + 3) / 2, -405]} />
      <mesh geometry={geo.foot} material={mats.rubber} position={[0, (FEET + 3) / 2, 410]} />
      {/* keyboard, clickpad, fingerprint reader */}
      <mesh geometry={geo.keys} material={mats.key} castShadow receiveShadow />
      <mesh geometry={geo.pad} material={[mats.pad, mats.chrome]} position={[PAD.x, 0, PAD.z]} receiveShadow />
      <mesh geometry={geo.fp} material={[mats.fp, mats.chrome]} position={[FP.x, 0, FP.z]} receiveShadow />
      {/* ports, vent and status lights on the sides */}
      {ports.map((p, i) => (
        <mesh key={i} material={p.mat} position={[p.side * SIDE_X, p.y ?? PORT_Y, p.z]} rotation={[0, (p.side * Math.PI) / 2, 0]}>
          <planeGeometry args={[p.w, p.h]} />
        </mesh>
      ))}
      <mesh material={mats.ledWhite} position={[-SIDE_X - 0.05, PORT_Y + 9, -196]} rotation={[0, -Math.PI / 2, 0]}>
        <circleGeometry args={[1.8, 16]} />
      </mesh>
      <mesh material={mats.ledAmber} position={[SIDE_X + 0.05, PORT_Y + 9, -268]} rotation={[0, Math.PI / 2, 0]}>
        <circleGeometry args={[1.8, 16]} />
      </mesh>
      {/* lid on its hinge */}
      <group position={[0, PIVOT.y, PIVOT.z]} rotation={[-tilt, 0, 0]}>
        <mesh rotation={[0, 0, Math.PI / 2]} material={mats.hinge} castShadow receiveShadow>
          <cylinderGeometry args={[17, 17, 1150, 40]} />
        </mesh>
        {[-1, 1].map((s) => (
          <mesh key={s} position={[s * 607, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={mats.hinge} castShadow>
            <cylinderGeometry args={[17.6, 17.6, 60, 40]} />
          </mesh>
        ))}
        <mesh geometry={geo.lid} material={[mats.lidCap, mats.side]} castShadow receiveShadow />
        <mesh geometry={geo.bezel} material={mats.bezel} position={[0, 0, 0.35]} receiveShadow />
        <mesh position={[0, SCREEN_Y, 0.6]} material={mats.border}>
          <planeGeometry args={[SCREEN.w + 10, SCREEN.h + 10]} />
        </mesh>
        <mesh position={[0, SCREEN_Y, SCREEN_Z]} material={lcd}>
          <planeGeometry args={[SCREEN.w, SCREEN.h]} />
        </mesh>
        {/* webcam, its activity light and two microphones */}
        <group position={[0, LID.h - 19, 0.5]}>
          <mesh material={mats.camRing}>
            <circleGeometry args={[8.5, 40]} />
          </mesh>
          <mesh position={[0, 0, 0.1]} material={mats.lens}>
            <circleGeometry args={[4.4, 40]} />
          </mesh>
          <mesh position={[0, 0, 0.15]} material={mats.dot}>
            <circleGeometry args={[1.5, 20]} />
          </mesh>
          <mesh position={[22, 0, 0.1]} material={mats.camRing}>
            <circleGeometry args={[1.6, 16]} />
          </mesh>
          {[-80, 80].map((x) => (
            <mesh key={x} position={[x, 0, 0.1]} material={mats.dot}>
              <circleGeometry args={[1.4, 14]} />
            </mesh>
          ))}
        </group>
        {/* rubber bumpers that cushion the lid when it closes */}
        {[[-1, LID.h - 16], [1, LID.h - 16], [-1, 40], [1, 40]].map(([s, y], i) => (
          <mesh key={i} geometry={geo.bumper} material={mats.rubber} position={[s * (LID.w / 2 - 48), y, 1.6]} />
        ))}
        {/* plain polished ring emblem on the lid's outside */}
        <group position={[0, LID.h / 2, -LID.t - 0.15]} rotation={[0, Math.PI, 0]}>
          <mesh material={mats.chrome}>
            <ringGeometry args={[44, 54, 96]} />
          </mesh>
          <mesh position={[0, 0, -0.05]} material={mats.satin}>
            <circleGeometry args={[44, 96]} />
          </mesh>
        </group>
        <primitive object={screenLight} />
        <primitive object={screenLight.target} position={[0, -200, 700]} />
      </group>
    </group>
  );
};
