// Bundle once, then render stills or videos with the pre-installed headless shell + software GL.
// usage: node render.mjs still <CompId> <frame> <out.png> [propsJson]
//        node render.mjs stills <CompId> <f1,f2,...> <outPrefix> [propsJson]   (one bundle, many frames)
//        node render.mjs video <CompId> <out.mp4> [from-to] [propsJson]
import {bundle} from '@remotion/bundler';
import {renderStill, renderMedia, selectComposition} from '@remotion/renderer';
import path from 'node:path';

const BROWSER = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const [mode, id, a, b, c] = process.argv.slice(2);
const t0 = Date.now();
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: path.resolve('public')});
const GL = process.env.GL || 'swangle';
const common = {serveUrl, browserExecutable: BROWSER, chromiumOptions: {gl: GL}, timeoutInMilliseconds: 240000,
  onBrowserLog: (l) => { if (!/Clock: This module|deprecated/.test(l.text)) console.log('[browser]', l.type, l.text.slice(0, 300)); }};
const inputProps = JSON.parse((mode === 'still' ? c : c) || '{}');
const composition = await selectComposition({...common, id, inputProps});
if (mode === 'still') {
  await renderStill({...common, composition, frame: Number(a), output: path.resolve(b), inputProps, imageFormat: 'png'});
} else if (mode === 'stills') {
  for (const f of a.split(',').map(Number)) {
    const t1 = Date.now();
    await renderStill({...common, composition, frame: f, output: path.resolve(`${b}_f${f}.png`), inputProps, imageFormat: 'png'});
    console.log(`frame ${f} in ${((Date.now() - t1) / 1000).toFixed(1)}s`);
  }
} else {
  const [from, to] = (b || `0-${composition.durationInFrames - 1}`).split('-').map(Number);
  await renderMedia({...common, composition, codec: 'h264', crf: 16, output: path.resolve(a), inputProps,
    frameRange: [from, to], concurrency: Number(process.env.CONC || 3),
    onProgress: ({progress}) => { if (Math.round(progress * 100) % 10 === 0) process.stdout.write(`\r${Math.round(progress * 100)}%`); }});
}
console.log(`\ndone in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
