// Render loop and post stack: adaptive accumulation motion blur, depth of field, bloom,
// lens chromatic aberration that grows with camera speed, ACES tone mapping and a film finish
// (split-tone grade, crushed blacks, deep vignette, frame-seeded 35 mm grain, hit flashes).
import * as THREE from 'three';
import {
  BloomEffect, DepthOfFieldEffect, Effect, EffectComposer, EffectPass, Pass, RenderPass, ToneMappingEffect, ToneMappingMode,
} from 'postprocessing';
import type {Clock} from './clock';

const FS_VERT = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

/** Renders the scene; when things move fast, renders it at several sub-frame times and averages them. */
class AccumRenderPass extends Pass {
  time = 0;
  lastSamples = 1;
  private sub: THREE.WebGLRenderTarget;
  private acc: THREE.WebGLRenderTarget;
  private addMat: THREE.ShaderMaterial;
  private copyMat: THREE.ShaderMaterial;
  private quad: THREE.Mesh;
  private qscene = new THREE.Scene();
  private qcam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private w = 1;
  private h = 1;

  constructor(private sceneRef: THREE.Scene, private cam: THREE.PerspectiveCamera, private clock: Clock,
              private maxSamples = 15, private msaa = 4) {
    super('AccumRenderPass', sceneRef, cam);
    this.needsSwap = false;
    // effects read depth from the composer's stable depth copy, which is only refreshed after passes that ask
    this.needsDepthBlit = true;
    this.sub = new THREE.WebGLRenderTarget(1, 1, {type: THREE.HalfFloatType, depthBuffer: true, samples: msaa});
    this.acc = new THREE.WebGLRenderTarget(1, 1, {type: THREE.HalfFloatType, depthBuffer: false});
    const common = {vertexShader: FS_VERT, depthTest: false, depthWrite: false};
    this.addMat = new THREE.ShaderMaterial({
      ...common, uniforms: {tex: {value: null}, w: {value: 1}},
      // straight sum of weighted samples (ONE, ONE): AdditiveBlending would scale by src alpha too, i.e. by w twice
      fragmentShader: `uniform sampler2D tex; uniform float w; varying vec2 vUv; void main(){ gl_FragColor = vec4(texture2D(tex, vUv).rgb * w, w); }`,
      blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
      blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, transparent: true,
    });
    this.copyMat = new THREE.ShaderMaterial({
      ...common, uniforms: {tex: {value: null}},
      fragmentShader: `uniform sampler2D tex; varying vec2 vUv; void main(){ gl_FragColor = texture2D(tex, vUv); }`,
      blending: THREE.NoBlending,
    });
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.addMat);
    this.quad.frustumCulled = false;
    this.qscene.add(this.quad);
  }

  setSize(w: number, h: number) {
    this.w = w;
    this.h = h;
    this.sub.setSize(w, h);
    this.acc.setSize(w, h);
  }

  /** Screen points (px) of the probes and a camera grid, evaluated at time t. */
  private sample(t: number, world: THREE.Vector3[]) {
    this.clock.run(t);
    this.sceneRef.updateMatrixWorld();
    this.cam.updateMatrixWorld();
    const pts: number[] = [];
    const v = new THREE.Vector3();
    const all = [...world];
    for (const p of this.clock.probes) {
      const q = p();
      if (q) all.push(q);
    }
    for (const p of all) {
      v.copy(p).project(this.cam);
      pts.push((v.x * 0.5 + 0.5) * this.w, (v.y * 0.5 + 0.5) * this.h, v.z);
    }
    return pts;
  }

  /** How many sub-frame samples this frame needs (odd, 1 = still). Also measures camera speed. */
  private plan(t: number) {
    const sh = 0.5 / this.clock.fps; // 180-degree shutter
    // fixed world points: a 3x3 grid on the focus plane and a nearer one, as seen at time t
    this.clock.run(t);
    this.cam.updateMatrixWorld();
    const world: THREE.Vector3[] = [];
    const fd = Math.max(50, this.cam.position.distanceTo(this.clock.focus));
    for (const depth of [fd, fd * 0.6]) {
      for (const x of [-0.8, 0, 0.8]) for (const y of [-0.8, 0, 0.8]) {
        const dir = new THREE.Vector3(x, y, 0.5).unproject(this.cam).sub(this.cam.position).normalize();
        const fwd = new THREE.Vector3();
        this.cam.getWorldDirection(fwd);
        world.push(this.cam.position.clone().add(dir.multiplyScalar(depth / Math.max(0.2, dir.dot(fwd)))));
      }
    }
    const a = this.sample(t - sh / 2, world);
    const b = this.sample(t + sh / 2, world);
    let maxd = 0;
    let camd = 0;
    let dx = 0;
    let dy = 0;
    for (let i = 0; i < Math.min(a.length, b.length); i += 3) {
      if (a[i + 2] > 1 || b[i + 2] > 1) continue; // behind the camera
      const ddx = b[i] - a[i];
      const ddy = b[i + 1] - a[i + 1];
      const d = Math.hypot(ddx, ddy);
      maxd = Math.max(maxd, d);
      if (i < 9 * 3) {
        camd = Math.max(camd, d);
        dx += ddx;
        dy += ddy;
      }
    }
    for (const s of this.clock.speeds) maxd = Math.max(maxd, s(t));
    // displacement over half a frame -> px per frame
    this.clock.speed = camd * 2;
    if (dx || dy) this.clock.dir.set(dx, dy).normalize();
    const want = Math.ceil(maxd / 2.5);
    const n = Math.min(this.maxSamples, want);
    const N = n <= 1 ? 1 : n % 2 ? n : n + 1;
    // past the sample cap the sub-frames separate into ghosts; a directional smear the size of the gap
    // joins them, but only for coherent (pan-like) motion, where one direction describes the whole frame
    let sumLen = 0;
    for (let i = 0; i < Math.min(9 * 3, a.length, b.length); i += 3) sumLen += Math.hypot(b[i] - a[i], b[i + 1] - a[i + 1]);
    const coherence = sumLen > 0 ? Math.hypot(dx, dy) / sumLen : 0;
    this.clock.smear = want > this.maxSamples ? (camd / Math.max(1, N - 1)) * Math.min(1, coherence * 1.2) : 0;
    return N;
  }

  render(renderer: THREE.WebGLRenderer, inputBuffer: THREE.WebGLRenderTarget) {
    const t = this.time;
    const N = this.plan(t);
    this.lastSamples = N;
    const prevClear = renderer.getClearColor(new THREE.Color());
    const prevAlpha = renderer.getClearAlpha();
    renderer.setClearColor(0x050505, 1);
    if (N === 1) {
      this.clock.run(t);
      renderer.setRenderTarget(inputBuffer);
      renderer.clear();
      renderer.render(this.sceneRef, this.cam);
    } else {
      const sh = 0.5 / this.clock.fps;
      const c = (N - 1) / 2;
      renderer.setRenderTarget(this.acc);
      renderer.setClearColor(0x000000, 0);
      renderer.clear();
      this.quad.material = this.addMat;
      this.addMat.uniforms.w.value = 1 / N;
      for (let k = 0; k < N; k++) {
        if (k === c) continue;
        this.clock.run(t + sh * (k / (N - 1) - 0.5));
        renderer.setClearColor(0x050505, 1);
        renderer.setRenderTarget(this.sub);
        renderer.clear();
        renderer.render(this.sceneRef, this.cam);
        this.addMat.uniforms.tex.value = this.sub.texture;
        renderer.setRenderTarget(this.acc);
        renderer.render(this.qscene, this.qcam);
      }
      // the centre sample last, straight into the input buffer, so depth (for DOF) is the frame's own
      this.clock.run(t);
      renderer.setClearColor(0x050505, 1);
      renderer.setRenderTarget(inputBuffer);
      renderer.clear();
      renderer.render(this.sceneRef, this.cam);
      this.addMat.uniforms.tex.value = inputBuffer.texture;
      renderer.setRenderTarget(this.acc);
      renderer.render(this.qscene, this.qcam);
      this.quad.material = this.copyMat;
      this.copyMat.uniforms.tex.value = this.acc.texture;
      renderer.setRenderTarget(inputBuffer);
      renderer.render(this.qscene, this.qcam);
    }
    renderer.setClearColor(prevClear, prevAlpha);
  }
}

/** Directional smear along the camera's motion, sized to the gap between motion-blur samples. */
class SmearEffect extends Effect {
  constructor(private clock: Clock) {
    super('Smear', `
      uniform vec2 uStep;
      void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
        if (dot(uStep, uStep) < 1e-12) { outputColor = inputColor; return; }
        vec3 acc = vec3(0.0); float ws = 0.0;
        for (int i = 0; i < 16; i++) {
          float f = (float(i) + 0.5) / 16.0 - 0.5;
          float w = 1.0 - abs(f) * 1.3;
          acc += texture2D(inputBuffer, uv + uStep * f).rgb * w;
          ws += w;
        }
        outputColor = vec4(acc / ws, inputColor.a);
      }`, {uniforms: new Map<string, THREE.Uniform>([['uStep', new THREE.Uniform(new THREE.Vector2())]])});
  }
  private res = new THREE.Vector2(1920, 1080);
  setSize(w: number, h: number) { this.res.set(w, h); }
  update() {
    const g = this.clock.smear;
    (this.uniforms.get('uStep')!.value as THREE.Vector2).set(this.clock.dir.x * g / this.res.x, this.clock.dir.y * g / this.res.y);
  }
}

/** Lens chromatic aberration: radial plus a push along the camera's motion. */
class LensCAEffect extends Effect {
  constructor(private clock: Clock) {
    super('LensCA', `
      uniform float uCA; uniform vec2 uDir;
      void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
        vec2 d = uv - 0.5;
        vec2 off = d * uCA * 0.010 + uDir * uCA * 0.0035;
        float r = texture2D(inputBuffer, uv + off).r;
        float b = texture2D(inputBuffer, uv - off).b;
        outputColor = vec4(r, inputColor.g, b, inputColor.a);
      }`, {uniforms: new Map<string, THREE.Uniform>([['uCA', new THREE.Uniform(0)], ['uDir', new THREE.Uniform(new THREE.Vector2(1, 0))]])});
  }
  update() {
    // baseline lens fringe, plus up to ~6x on whip-pans
    const s = this.clock.speed;
    this.uniforms.get('uCA')!.value = 0.1 + Math.min(1.6, s / 60) + this.clock.post.ca;
    (this.uniforms.get('uDir')!.value as THREE.Vector2).copy(this.clock.dir);
  }
}

/** Film finish: split-tone grade, crushed blacks, vignette, grain and flashes, after tone mapping. */
class FinishEffect extends Effect {
  frame = 0;
  constructor(private clock: Clock, private opts: {grain?: number; vignette?: number; warm?: number; sat?: number; exposure?: number}) {
    super('Finish', `
      uniform float uFrame; uniform float uGrain; uniform float uVig; uniform float uWarm; uniform float uSat;
      uniform float uFlash; uniform vec3 uFlashCol; uniform float uExpo;
      float h12(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
      void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
        vec3 c = inputColor.rgb * uExpo;
        float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
        c = mix(vec3(l), c, uSat);
        float sh = 1.0 - smoothstep(0.0, 0.42, l);
        float hi = smoothstep(0.35, 0.95, l);
        c = c * mix(vec3(1.0), vec3(0.86, 0.98, 1.08), sh * 0.55 * uWarm) + sh * vec3(0.0, 0.006, 0.010) * uWarm;
        c *= mix(vec3(1.0), vec3(1.07, 1.0, 0.86), hi * 0.6 * uWarm);
        c = max(c - 0.010, 0.0) / 0.99;
        // hit flash: overexpose first (highlights blow out, shadows keep shape), then lift toward the flash colour
        float fl = clamp(uFlash, 0.0, 1.0);
        c = c * (1.0 + 4.0 * fl);
        c = mix(c, uFlashCol, fl * fl * 0.55);
        vec2 d = (uv - 0.5) * vec2(aspect, 1.0);
        float r = length(d) / length(vec2(aspect, 1.0) * 0.5);
        float v = 1.0 - smoothstep(0.38, 1.05, r * uVig);
        c *= mix(0.16, 1.0, v);
        vec2 px = floor(uv * resolution);
        float g = (h12(px + uFrame * 17.13) + h12(floor(px * 0.5) + uFrame * 5.71 + 3.1) - 1.0);
        float lum = clamp(l, 0.0, 1.0);
        c += g * uGrain * 0.022 * (0.35 + 0.65 * (1.0 - lum));
        outputColor = vec4(max(c, 0.0), inputColor.a);
      }`, {uniforms: new Map<string, THREE.Uniform>([
      ['uFrame', new THREE.Uniform(0)], ['uGrain', new THREE.Uniform(1)], ['uVig', new THREE.Uniform(1)],
      ['uWarm', new THREE.Uniform(1)], ['uSat', new THREE.Uniform(1)], ['uFlash', new THREE.Uniform(0)],
      ['uFlashCol', new THREE.Uniform(new THREE.Color(1, 1, 1))], ['uExpo', new THREE.Uniform(1)],
    ])});
  }
  update() {
    const u = this.uniforms;
    u.get('uFrame')!.value = this.frame % 997;
    u.get('uGrain')!.value = (this.opts.grain ?? 1) * this.clock.post.grain;
    u.get('uVig')!.value = (this.opts.vignette ?? 1) * this.clock.post.vignette;
    u.get('uWarm')!.value = this.opts.warm ?? 1;
    u.get('uSat')!.value = this.opts.sat ?? 0.92;
    u.get('uFlash')!.value = this.clock.post.flash;
    (u.get('uFlashCol')!.value as THREE.Color).copy(this.clock.post.flashColor);
    u.get('uExpo')!.value = ((this.opts as any).exposure ?? 1) * this.clock.post.exposure;
  }
}

export type PostOpts = {dof?: boolean; msaa?: number; bokeh?: number; bloom?: number; grain?: number; vignette?: number; warm?: number;
  sat?: number; maxSamples?: number; exposure?: number};

export function buildPost(gl: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.PerspectiveCamera, clock: Clock,
                          o: PostOpts = {}) {
  const composer = new EffectComposer(gl, {frameBufferType: THREE.HalfFloatType, multisampling: o.msaa ?? 4});
  const accum = new AccumRenderPass(scene, camera, clock, o.maxSamples ?? 15, o.msaa ?? 4);
  if ((o as any).plain) {
    const rp = new RenderPass(scene, camera);
    const run = rp.render.bind(rp);
    rp.render = (r: any, i: any, out: any, d: any, st: any) => { clock.run(accum.time); run(r, i, out, d, st); };
    composer.addPass(rp);
  } else composer.addPass(accum);
  const dof = new DepthOfFieldEffect(camera, {focusDistance: 1700, focusRange: clock.focusRange, bokehScale: o.bokeh ?? 5,
    resolutionScale: 0.5});
  dof.target = clock.focus;
  // The rig changes near/far per shot, inside the render pass. The CoC pass copies them only once,
  // so resync right before it runs (after the scene has been evaluated for this frame).
  const dofUpdate = dof.update.bind(dof);
  dof.update = (r: THREE.WebGLRenderer, i: THREE.WebGLRenderTarget, d?: number) => {
    (dof as any).cocMaterial.copyCameraSettings(camera);
    (dof as any).cocMaterial.focusRange = clock.focusRange;
    dofUpdate(r, i, d);
  };
  if (o.dof !== false) composer.addPass(new EffectPass(camera, dof));
  composer.addPass(new EffectPass(camera, new SmearEffect(clock)));
  const bloom = new BloomEffect({mipmapBlur: true, intensity: o.bloom ?? 0.55, luminanceThreshold: 0.78,
    luminanceSmoothing: 0.22, radius: 0.7});
  const tone = new ToneMappingEffect({mode: ToneMappingMode.ACES_FILMIC});
  const finish = new FinishEffect(clock, o);
  composer.addPass(new EffectPass(camera, new LensCAEffect(clock), bloom, tone, finish));
  return {
    composer, accum, dof, finish,
    setSize: (w: number, h: number) => composer.setSize(w, h),
    render: (t: number, frame: number) => {
      accum.time = t;
      finish.frame = frame;
      composer.render(1 / clock.fps);
    },
  };
}
