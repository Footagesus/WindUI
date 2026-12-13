import React from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {useAnim, useClock} from './clock';
import {DEG, Move, Vec, shaker, track, wobble} from './motion';

export type CamProps = {
  pos: [Vec, Move[]];
  look: [Vec, Move[]];
  fov?: [number, Move[]];
  roll?: [number, Move[]];
  /** Yaw/pitch offsets in degrees applied after aiming: true whip-pans in angle space. */
  pan?: [Vec, Move[]];
  /** Optional separate focus track; defaults to the look point. */
  focus?: [Vec, Move[]];
  focusRange?: [number, Move[]];
  /** Handheld sway amplitude in degrees (always on, so no frame is ever still). */
  sway?: number;
  /** Shake impulses for hits: [{at, amp (deg)}]. */
  shakes?: {at: number; amp: number; decay?: number}[];
  /** Flash impulses: [{at, amp, dur}]. */
  flashes?: {at: number; amp?: number; dur?: number; color?: string}[];
};

/** The single virtual camera that moves through every scene. */
export const CameraRig: React.FC<CamProps> = ({pos, look, fov, roll, pan, focus, focusRange, sway = 0.3, shakes = [], flashes = []}) => {
  const {camera} = useThree();
  const clock = useClock();
  const cam = camera as THREE.PerspectiveCamera;
  const P = track(...pos);
  const L = track(...look);
  const F = fov ? track(fov[0], fov[1]) : () => [35];
  const R = roll ? track(roll[0], roll[1]) : () => [0];
  const PN = pan ? track(pan[0], pan[1]) : null;
  const FO = focus ? track(...focus) : null;
  const FR = focusRange ? track(focusRange[0], focusRange[1]) : null;
  const sx = wobble(11), sy = wobble(23), sz = wobble(37), px = wobble(51), py = wobble(67);
  const shk = shaker(5, shakes);
  const shk2 = shaker(9, shakes);
  const fl = flashes.map((f) => ({...f, c: new THREE.Color(f.color ?? '#fff6e8')}));
  useAnim((t) => {
    const p = P(t);
    const l = L(t);
    const dist = Math.hypot(p[0] - l[0], p[1] - l[1], p[2] - l[2]);
    // positional handheld drift scales with distance so close-ups don't swim
    const pd = Math.min(6, dist * 0.003);
    cam.position.set(p[0] + px(t) * pd, p[1] + py(t) * pd, p[2]);
    cam.up.set(0, 1, 0);
    cam.lookAt(l[0], l[1], l[2]);
    if (PN) {
      const pn = PN(t);
      cam.rotateY(-pn[0] * DEG);
      cam.rotateX(pn[1] * DEG);
    }
    cam.rotateZ((R(t)[0] + sz(t) * sway * 0.4 + shk2(t) * 0.5) * DEG);
    cam.rotateX((sx(t) * sway + shk(t)) * DEG);
    cam.rotateY((sy(t) * sway + shk2(t)) * DEG);
    const f = F(t)[0];
    cam.fov = f;
    cam.near = Math.min(30, Math.max(0.2, dist * 0.02));
    cam.far = 40000;
    cam.updateProjectionMatrix();
    if (FO) {
      const q = FO(t);
      clock.focus.set(q[0], q[1], q[2]);
    } else clock.focus.set(l[0], l[1], l[2]);
    if (FR) clock.focusRange = FR(t)[0];
    let flash = 0;
    for (const f of fl) {
      const tau = t - f.at;
      const d = f.dur ?? 0.12;
      if (tau >= 0 && tau < d * 3) {
        const a = (f.amp ?? 0.85) * Math.exp(-tau / d);
        if (a > flash) {
          flash = a;
          clock.post.flashColor.copy(f.c);
        }
      }
    }
    clock.post.flash = Math.max(clock.post.flash, flash);
  }, 10);
  return null;
};
