// Motion maths for the 3D rig. Everything is a pure function of time t (seconds), so a
// frame can be re-evaluated at sub-frame times for true motion blur, in any order.
import {Easing} from 'remotion';

export const DEG = Math.PI / 180;
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;

/** cubic-bezier(0.16, 1, 0.3, 1): snappy start, long soft landing. */
export const snap = Easing.bezier(0.16, 1, 0.3, 1);
/** A weighty in-out for slow camera travel. */
export const inOut = Easing.bezier(0.65, 0, 0.35, 1);
/** Exponential in-out: the whip-pan curve, almost all of the travel happens mid-move. */
export const whip = (u: number) => {
  u = clamp(u);
  if (u === 0 || u === 1) return u;
  return u < 0.5 ? Math.pow(2, 20 * u - 10) / 2 : (2 - Math.pow(2, -20 * u + 10)) / 2;
};
export const expoOut = (u: number) => (u >= 1 ? 1 : 1 - Math.pow(2, -10 * clamp(u)));
export const expoIn = (u: number) => (u <= 0 ? 0 : Math.pow(2, 10 * clamp(u) - 10));

export type SpringCfg = {stiffness?: number; damping?: number; mass?: number};

/** Damped harmonic oscillator released from rest at 0, settling at 1 (closed form, any real t). */
export function springAt(t: number, {stiffness = 170, damping = 26, mass = 1}: SpringCfg = {}): number {
  if (t <= 0) return 0;
  const w0 = Math.sqrt(stiffness / mass);
  const zeta = damping / (2 * Math.sqrt(stiffness * mass));
  if (Math.abs(zeta - 1) < 1e-6) return 1 - Math.exp(-w0 * t) * (1 + w0 * t);
  if (zeta < 1) {
    const wd = w0 * Math.sqrt(1 - zeta * zeta);
    return 1 - Math.exp(-zeta * w0 * t) * (Math.cos(wd * t) + ((zeta * w0) / wd) * Math.sin(wd * t));
  }
  const s = Math.sqrt(zeta * zeta - 1);
  const r1 = -w0 * (zeta - s);
  const r2 = -w0 * (zeta + s);
  const A = r2 / (r1 - r2);
  const B = -r1 / (r1 - r2);
  return 1 + A * Math.exp(r1 * t) + B * Math.exp(r2 * t);
}

export type Ease = 'spring' | 'snap' | 'whip' | 'inout' | 'expo' | 'expoIn' | ((u: number) => number);
export type Vec = number[];
/** One move: starting at `at` seconds, travel to `to` with the given curve. */
export type Move = {at: number; to: Vec | number; ease?: Ease; dur?: number} & SpringCfg;

const arr = (v: Vec | number): Vec => (typeof v === 'number' ? [v] : v.slice());

function easeAt(m: Move, tau: number): number {
  if (tau <= 0) return 0;
  const e = m.ease ?? 'spring';
  if (e === 'spring') return springAt(tau, m);
  const u = clamp(tau / (m.dur ?? 0.8));
  if (typeof e === 'function') return e(u);
  switch (e) {
    case 'snap': return snap(u);
    case 'whip': return whip(u);
    case 'inout': return inOut(u);
    case 'expo': return expoOut(u);
    case 'expoIn': return expoIn(u);
  }
  return u;
}

/**
 * Additive keyed track: value(t) = start + sum of each move's delta times its own curve.
 * Moves may overlap, so a new move can begin before the last one settles without a jump.
 */
export function track(start: Vec | number, moves: Move[] = []): (t: number) => Vec {
  const v0 = arr(start);
  let prev = v0;
  const ms = moves.map((m) => {
    const to = arr(m.to);
    const delta = to.map((x, i) => x - (prev[i] ?? 0));
    prev = to;
    return {m, delta};
  });
  return (t: number) => {
    const out = v0.slice();
    for (const {m, delta} of ms) {
      const e = easeAt(m, t - m.at);
      if (e === 0) continue;
      for (let i = 0; i < out.length; i++) out[i] += delta[i] * e;
    }
    return out;
  };
}
export const track1 = (start: number, moves: Move[] = []) => {
  const f = track(start, moves);
  return (t: number) => f(t)[0];
};

/** Seeded PRNG (mulberry32). */
export function rng(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Smooth, deterministic handheld noise in roughly [-1, 1]: incommensurate sines. */
export function wobble(seed: number, speed = 1) {
  const r = rng(seed * 7919 + 13);
  const f = [0.093, 0.171, 0.297, 0.533].map((x) => x * speed * (0.85 + 0.3 * r()));
  const p = f.map(() => r() * Math.PI * 2);
  const a = [0.5, 0.28, 0.15, 0.07];
  return (t: number) => a.reduce((s, ai, i) => s + ai * Math.sin(2 * Math.PI * f[i] * t + p[i]), 0) / 0.62;
}

/** Decaying shake impulses: [{at, amp}] -> offset, for stamp slams and hits. */
export function shaker(seed: number, hits: {at: number; amp: number; decay?: number}[]) {
  const n1 = wobble(seed, 38);
  return (t: number) => {
    let s = 0;
    for (const h of hits) {
      const tau = t - h.at;
      if (tau < 0 || tau > 1.5) continue;
      s += h.amp * Math.exp(-tau * (h.decay ?? 7)) * n1(t);
    }
    return s;
  };
}

/** Odometer digit for position p (0 = units) of value v, rolling continuously over the last tenth. */
export function odometerDigit(v: number, p: number) {
  const scaled = v / Math.pow(10, p);
  const base = Math.floor(scaled);
  if (p === 0) return scaled % 10;
  const lower = v % Math.pow(10, p);
  const roll = clamp((lower / Math.pow(10, p) - 0.9) * 10);
  return (base % 10) + roll;
}
