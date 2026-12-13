import React, {useEffect, useMemo, useRef, useState} from 'react';
import * as THREE from 'three';
import {ThreeCanvas} from '@remotion/three';
import {useFrame, useThree} from '@react-three/fiber';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {continueRender, delayRender, useCurrentFrame, useVideoConfig} from 'remotion';
import {Clock, ClockCtx} from './clock';
import {buildPost, PostOpts} from './post';
import {Preload, preloadAll} from './assets';

/** Renderer setup: VSM soft shadows, a dim studio environment for reflections, linear output into post. */
const Setup: React.FC<{envIntensity: number}> = ({envIntensity}) => {
  const {gl, scene} = useThree();
  useMemo(() => {
    gl.shadowMap.enabled = true;
    gl.shadowMap.type = THREE.VSMShadowMap;
    gl.toneMapping = THREE.NoToneMapping;
    const pm = new THREE.PMREMGenerator(gl);
    const env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = env;
    scene.environmentIntensity = envIntensity;
    scene.background = new THREE.Color(0x050505);
    pm.dispose();
  }, [gl, scene, envIntensity]);
  return null;
};

const Loop: React.FC<{clock: Clock; post?: PostOpts}> = ({clock, post}) => {
  const {gl, scene, camera, size} = useThree();
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const fr = useRef(frame);
  fr.current = frame;
  const sys = useMemo(() => buildPost(gl, scene, camera as THREE.PerspectiveCamera, clock, post), [gl, scene, camera, clock]);
  useEffect(() => {
    sys.setSize(size.width, size.height);
    const db = gl.getDrawingBufferSize(new THREE.Vector2());
    console.log(`[stage] size=${size.width}x${size.height} dpr=${gl.getPixelRatio()} drawingBuffer=${db.x}x${db.y} input=${(sys.composer as any).inputBuffer.width}x${(sys.composer as any).inputBuffer.height}`);
  }, [sys, size]);
  useFrame(() => {
    sys.render(fr.current / fps, fr.current);
    if (typeof window !== 'undefined' && (window as any).remotion_isPlayer !== true) {
      const cam = camera as THREE.PerspectiveCamera;
      console.log(`[stage] f=${fr.current} samples=${sys.accum.lastSamples} speed=${clock.speed.toFixed(1)} focus=${cam.position.distanceTo(clock.focus).toFixed(0)} cam=${cam.position.toArray().map((x) => x.toFixed(0)).join(',')}`);
    }
  }, 1);
  return null;
};

/** Holds the frame until every asset is loaded and the scene has rendered once with them. */
const Gate: React.FC<{preload: Preload; children: React.ReactNode; clock: Clock; post?: PostOpts}> = ({preload, children, clock, post}) => {
  const [handle] = useState(() => delayRender('Stage assets', {timeoutInMilliseconds: 180000}));
  const [ready, setReady] = useState(false);
  const {advance} = useThree();
  useEffect(() => {
    preloadAll(preload).then(() => setReady(true)).catch((e) => {
      console.error(e);
      throw e;
    });
  }, []);
  useEffect(() => {
    if (!ready) return;
    advance(performance.now());
    continueRender(handle);
  }, [ready]);
  if (!ready) return null;
  return (
    <>
      {children}
      <Loop clock={clock} post={post} />
    </>
  );
};

export type StageProps = {
  preload: Preload;
  children: React.ReactNode;
  post?: PostOpts;
  fov?: number;
  env?: number;
  focusRange?: number;
};

/** A true-3D scene: perspective camera (world units = px at z=0), lights live in the scene, full post stack. */
export const Stage: React.FC<StageProps> = ({preload, children, post, fov = 35, env = 0.35, focusRange = 380}) => {
  const {width, height, fps} = useVideoConfig();
  const clock = useMemo(() => {
    const c = new Clock();
    c.fps = fps;
    c.focusRange = focusRange;
    return c;
  }, [fps]);
  const dist = height / 2 / Math.tan((fov * Math.PI) / 360);
  return (
    <ThreeCanvas
      width={width}
      height={height}
      shadows
      gl={{antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}}
      camera={{position: [0, 0, dist], fov, near: 5, far: 30000}}
      style={{background: '#050505'}}
    >
      <ClockCtx.Provider value={clock}>
        <Setup envIntensity={env} />
        <Gate preload={preload} clock={clock} post={post}>
          {children}
        </Gate>
      </ClockCtx.Provider>
    </ThreeCanvas>
  );
};

export const CAM_DIST = (height = 1080, fov = 35) => height / 2 / Math.tan((fov * Math.PI) / 360);
