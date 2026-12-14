// Asset cache: textures, CSS fonts (for canvas text) and TTF outlines (for extruded 3D type).
// A <Stage> preloads everything a scene lists before mounting it, so frames never render half-loaded.
import * as THREE from 'three';
import {staticFile} from 'remotion';
// @ts-ignore no types bundled
import opentype from 'opentype.js';

export type TexOpts = {linear?: boolean};
const texP = new Map<string, Promise<THREE.Texture>>();
const texReady = new Map<string, THREE.Texture>();
const keyOf = (name: string, o: TexOpts = {}) => name + (o.linear ? '#lin' : '');

export function loadTex(name: string, o: TexOpts = {}): Promise<THREE.Texture> {
  const key = keyOf(name, o);
  if (!texP.has(key)) {
    texP.set(
      key,
      new Promise((res, rej) => {
        new THREE.TextureLoader().load(
          staticFile('tex/' + name),
          (t) => {
            t.colorSpace = o.linear ? THREE.NoColorSpace : THREE.SRGBColorSpace;
            t.anisotropy = 8;
            t.generateMipmaps = true;
            t.minFilter = THREE.LinearMipmapLinearFilter;
            texReady.set(key, t);
            res(t);
          },
          undefined,
          (e) => rej(new Error('texture failed: ' + name + ' ' + String(e))),
        );
      }),
    );
  }
  return texP.get(key)!;
}

/** A preloaded texture. Pass clone=true to get an independent offset/repeat/wrap (same GPU image). */
export function tex(name: string, o: TexOpts & {clone?: boolean; repeat?: boolean} = {}): THREE.Texture {
  const t = texReady.get(keyOf(name, o));
  if (!t) throw new Error('texture not preloaded: ' + name);
  if (!o.clone && !o.repeat) return t;
  const c = t.clone();
  if (o.repeat) c.wrapS = c.wrapT = THREE.RepeatWrapping;
  c.needsUpdate = true;
  return c;
}

const fontP = new Map<string, Promise<void>>();
export const FONTS: Record<string, string> = {
  Anton: 'Anton-Regular.ttf',
  Bebas: 'BebasNeue-Regular.ttf',
  Elite: 'SpecialElite-Regular.ttf',
  Marker: 'PermanentMarker-Regular.ttf',
  Mono: 'JetBrainsMono-Medium.ttf',
  MonoX: 'JetBrainsMono-ExtraBold.ttf',
  Caveat: 'Caveat-Bold.ttf',
  Keys: 'Carlito-Regular.ttf', // keyboard legends and small device print (SIL OFL)
};
/** Register a CSS font face for canvas text. */
export function loadFont(family: keyof typeof FONTS | string): Promise<void> {
  if (!fontP.has(family)) {
    const ff = new FontFace(family, `url(${staticFile('fonts/' + FONTS[family])})`);
    fontP.set(
      family,
      ff.load().then((f) => {
        (document.fonts as any).add(f);
      }),
    );
  }
  return fontP.get(family)!;
}

const ttfP = new Map<string, Promise<any>>();
const ttfReady = new Map<string, any>();
export function loadTTF(family: string): Promise<any> {
  if (!ttfP.has(family)) {
    ttfP.set(
      family,
      fetch(staticFile('fonts/' + FONTS[family]))
        .then((r) => r.arrayBuffer())
        .then((b) => {
          const f = opentype.parse(b);
          ttfReady.set(family, f);
          return f;
        }),
    );
  }
  return ttfP.get(family)!;
}
export function ttf(family: string) {
  const f = ttfReady.get(family);
  if (!f) throw new Error('ttf not preloaded: ' + family);
  return f;
}

export type Preload = {tex?: (string | [string, TexOpts])[]; fonts?: string[]; ttf?: string[]};
export function preloadAll(p: Preload) {
  return Promise.all([
    ...(p.tex ?? []).map((x) => (typeof x === 'string' ? loadTex(x) : loadTex(x[0], x[1]))),
    ...(p.fonts ?? []).map((f) => loadFont(f)),
    ...(p.ttf ?? []).map((f) => loadTTF(f)),
  ]);
}
