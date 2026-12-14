import {createContext, useContext, useEffect, useRef} from 'react';
import * as THREE from 'three';

export type Updater = (t: number) => void;

/**
 * The scene clock. Every animated thing registers an updater that sets transforms from t;
 * the render loop can then evaluate the scene at any (sub-frame) time.
 */
export class Clock {
  fps = 30;
  t = 0;
  private ups: {fn: Updater; order: number; id: number}[] = [];
  private nid = 0;
  /** World points whose screen motion decides how many motion-blur samples a frame needs. */
  probes = new Set<() => THREE.Vector3 | null>();
  /** Extra motion (pixels per frame) that probes can't see, e.g. spinning counter drums. */
  speeds = new Set<(t: number) => number>();
  /** Depth-of-field target, set by the camera rig. */
  focus = new THREE.Vector3(0, 0, 0);
  focusRange = 380;
  /** Per-frame post values, set by updaters: flash 0..1, lens CA scale, exposure. */
  post = {flash: 0, flashColor: new THREE.Color(1, 0.96, 0.9), exposure: 1, ca: 0, vignette: 1, grain: 1};
  /** Camera speed in px/frame and direction, measured by the render loop. */
  speed = 0;
  dir = new THREE.Vector2(1, 0);
  /** Gap in px between motion-blur samples along `dir` when the sample cap is hit (fills ghosting). */
  smear = 0;

  add(fn: Updater, order = 0) {
    const id = ++this.nid;
    this.ups.push({fn, order, id});
    this.ups.sort((a, b) => a.order - b.order || a.id - b.id);
    return () => {
      this.ups = this.ups.filter((u) => u.id !== id);
    };
  }
  run(t: number) {
    this.t = t;
    this.post.flash = 0;
    this.post.exposure = 1;
    for (const u of this.ups) u.fn(t);
  }
}

export const ClockCtx = createContext<Clock | null>(null);
export const useClock = () => {
  const c = useContext(ClockCtx);
  if (!c) throw new Error('useClock outside <Stage>');
  return c;
};

/** Register an updater for the lifetime of the component. Order: objects 0, camera 10, post 20. */
export function useAnim(fn: Updater, order = 0) {
  const clock = useClock();
  const ref = useRef(fn);
  ref.current = fn;
  useEffect(() => clock.add((t) => ref.current(t), order), [clock, order]);
}

const tmp = new THREE.Vector3();
/** Let the motion-blur sampler watch an object's world position. */
export function useProbe(ref: React.RefObject<THREE.Object3D | null>) {
  const clock = useClock();
  useEffect(() => {
    const f = () => (ref.current ? ref.current.getWorldPosition(tmp).clone() : null);
    clock.probes.add(f);
    return () => {
      clock.probes.delete(f);
    };
  }, [clock, ref]);
}
