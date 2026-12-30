// Bake mechanisms from the Portfolio repo's PGA asset library into self-running SVG.
//
//   node scripts/export_mechanisms.mjs <path to Portfolio checkout> EN-04 MT-01 PU-03
//
// The library draws to a canvas from JavaScript, which a README cannot run. This replays one
// period of each mechanism into a recording context and writes every stroke as a path: fixed ones
// once, moving ones with their positions through the period. Run by hand when changing the
// selection; the README workflow only reads the committed scripts/mechanisms.json.
import { writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const [root, ...ids] = process.argv.slice(2);
const load = (f) => import(pathToFileURL(resolve(root, 'design/mockups', f)));
const { kit } = await load('pga-draw.js');
const library = (await Promise.all([1, 2, 3].map((n) => load(`pga-assets-${n}.js`)))).flatMap((m) => m.ASSETS);

const FRAMES = 24;
const PERIOD = { 'MT-01': (2 * Math.PI) / 1.4 }; // crank angle after which the picture repeats; default one turn
const col = { ink: '#1d1f20', accent: '#5980a6', ghost: '#7a7a7d', faint: '#b7b7ba', paper: '#fafafb' };
const n = (v) => String(Math.round(v * 10) / 10);

function recorder() {
  const out = [];
  let d = '';
  const put = (fill) => {
    const paint = fill ? `fill="${ctx.fillStyle}"` : `fill="none" stroke="${ctx.strokeStyle}" stroke-width="${ctx.lineWidth}"`;
    const dash = !fill && ctx.dash.length ? ` stroke-dasharray="${ctx.dash.join(' ')}"` : '';
    out.push({ style: paint + dash + (ctx.globalAlpha < 1 ? ` opacity="${n(ctx.globalAlpha)}"` : ''), d });
  };
  const ctx = {
    dash: [], setLineDash(v) { this.dash = v; }, setTransform() {}, clearRect() {}, save() {}, restore() {}, clip() {}, fillText() {},
    beginPath() { d = ''; }, closePath() { d += 'Z'; },
    moveTo(x, y) { d += `M${n(x)} ${n(y)}`; }, lineTo(x, y) { d += `L${n(x)} ${n(y)}`; },
    arc(x, y, r, a, b) {
      const at = (t) => `${n(x + r * Math.cos(t))} ${n(y + r * Math.sin(t))}`;
      const arc = (t, big) => `A${n(r)} ${n(r)} 0 ${big} 1 ${at(t)}`;
      d += `M${at(a)}` + (b - a > 6.28 ? arc(a + Math.PI, 0) + arc(b, 0) : arc(b, +(b - a > Math.PI)));
    },
    stroke() { put(false); }, fill() { put(true); },
  };
  return { ctx, take: () => out.splice(0) };
}

const result = {};
for (const id of ids) {
  const asset = library.find((a) => a.id === id);
  if (!asset) throw new Error(`no mechanism ${id}`);
  const rec = recorder();
  const g = kit({ getContext: () => rec.ctx }, 320, 230, col);
  g.hatch = () => {}; // needs a clip per use; the pivots read without it
  const st = {}, period = PERIOD[id] ?? 2 * Math.PI, frames = [];
  for (let k = -FRAMES; k <= FRAMES; k++) { // one period of run-in, so stateful mechanisms have settled
    g.st();
    asset.draw(g, { u: (k * period) / FRAMES, t: 0, dt: 1 / 60, traces: false }, st);
    const shot = rec.take();
    if (k >= 0) frames.push(shot);
  }
  if (frames.some((f) => f.length !== frames[0].length)) throw new Error(`${id}: stroke count changes`);
  const strokes = (moving) => frames[0].map((s, i) => {
    const ds = frames.map((f) => f[i].d);
    const still = new Set(ds).size === 1;
    if (!still && ds[0] !== ds[FRAMES]) throw new Error(`${id}: stroke ${i} does not repeat after one period`);
    return still || !moving
      ? `<path ${s.style} d="${s.d}"/>`
      : `<path ${s.style} d="${s.d}"><animate attributeName="d" dur="DUR" repeatCount="indefinite" values="${ds.join(';')}"/></path>`;
  }).join('');
  result[id] = { name: asset.n, live: strokes(true), still: strokes(false) };
  console.log(id, asset.n, frames[0].length, 'strokes', (result[id].live.length / 1024).toFixed(0), 'KB');
}
writeFileSync(new URL('./mechanisms.json', import.meta.url), JSON.stringify(result, null, 1) + '\n');
