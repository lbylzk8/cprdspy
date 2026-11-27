import { TAU } from '../core/constants.js';
import { deg2rad } from '../core/math.js';
import { resolvePointColors } from '../core/coloring.js';
import { num, pick, pointOf, useDegreeOf } from '../core/style.js';
import { DEFAULT_POINTS, buildGroup, optsFrom } from './_helpers.js';
import { Shape } from '../core/node.js';
import { baseStyle } from '../core/style.js';

export function resolveShape(shape = 'circle') {
  const s = String(shape).toLowerCase().trim();
  if (!s) throw new Error('shape 不能为空字符串');
  for (const name of ['circle', 'ellipse', 'superellipse']) {
    if (name.startsWith(s)) return name;
  }
  throw new Error(`不支持的 shape: ${shape}（可用 circle / ellipse / superellipse 或前缀）`);
}

export function resolveDirection(direction = 'both') {
  const d = String(direction).toLowerCase().trim();
  if (!d) throw new Error('direction 不能为空字符串');
  for (const name of ['in', 'out', 'both']) {
    if (name.startsWith(d)) return name;
  }
  throw new Error(`不支持的 direction: ${direction}（可用 in / out / both 或前缀）`);
}

/** n 等分点坐标（数组）：与 Python n_dots 完全一致。 */
export function nDotsPoints(opts = {}) {
  const n = Math.max(1, Math.floor(num(opts.n, 12)));
  const R = num(opts.R ?? opts.r, 1);
  const a = num(opts.a, 1);
  const b = num(opts.b, 1);
  const p = num(opts.p, 2);
  const q = num(opts.q, 2);
  const shape = resolveShape(pick(opts, 'shape') ?? 'circle');
  const center = pointOf(opts.center);
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);

  const out = [];
  for (let i = 0; i < n; i++) {
    const t = (i * TAU) / n + Math.PI / 2 + rotation;
    let x;
    let y;
    if (shape === 'circle') {
      x = center[0] + R * Math.cos(t);
      y = center[1] + R * Math.sin(t);
    } else if (shape === 'ellipse') {
      x = center[0] + R * a * Math.cos(t);
      y = center[1] + R * b * Math.sin(t);
    } else {
      const cs = Math.sign(Math.cos(t));
      const sn = Math.sign(Math.sin(t));
      const ca = Math.abs(Math.cos(t));
      const sa = Math.abs(Math.sin(t));
      x = center[0] + R * a * cs * (ca > 0 ? ca ** (2 / p) : 0);
      y = center[1] + R * b * sn * (sa > 0 ? sa ** (2 / q) : 0);
    }
    out.push([x, y]);
  }
  return out;
}

function dotsShape(points, opts, defaultColor = '#1f77b4') {
  const style = baseStyle(opts, defaultColor);
  if (pick(opts, 'size') != null) style.markersize = num(opts.size, 6);
  if (!style.marker) style.marker = pick(opts, 'marker') ?? 'o';
  const pointColors = resolvePointColors(points, {
    colorBy: pick(opts, 'color_by', 'colorBy'),
    color: pick(opts, 'color'),
    cmap: pick(opts, 'cmap'),
  });
  return new Shape({
    name: pick(opts, 'name') ?? 'dots',
    kind: 'points',
    points,
    pointColors,
    style: { ...style, colorBy: undefined },
    meta: { ...(opts.meta || {}), type: 'dots' },
  });
}

/** n 等分点集（返回 Group）。 */
export function nDots(...args) {
  const opts = optsFrom(['n', 'R'], args);
  const pts = nDotsPoints(opts);
  const shape = dotsShape(pts, opts, pick(opts, 'color') ?? 'b');
  shape.meta = { ...shape.meta, n: num(opts.n, 12), R: num(opts.R ?? opts.r, 1) };
  return buildGroup([shape], { type: 'dots', name: 'n-dots', points: pts });
}

/** 多层点阵坐标（数组）。 */
export function nDotsArrayPoints(opts = {}) {
  const n = Math.max(3, Math.floor(num(opts.n, 12)));
  const m = Math.max(1, Math.floor(num(opts.m, 3)));
  const R = num(opts.R, 1);
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const dRotation = useDegree ? deg2rad(num(opts.d_rotation ?? opts.dRotation, 0)) : num(opts.d_rotation ?? opts.dRotation, 0);
  const direction = resolveDirection(pick(opts, 'direction') ?? 'both');

  const cosHalf = Math.cos(Math.PI / n);
  const layers = [];
  const pushLayer = (radiusScale, rot) =>
    layers.push(
      nDotsPoints({
        ...opts,
        n,
        R: R * radiusScale,
        rotation: rot,
        use_degree: false,
        useDegree: false,
      })
    );

  if (direction === 'in') {
    for (let i = 0; i < m; i++) pushLayer(cosHalf ** i, rotation + i * (Math.PI / n + dRotation));
  } else if (direction === 'out') {
    for (let i = 0; i < m; i++) pushLayer(cosHalf ** -i, rotation + i * (Math.PI / n + dRotation));
  } else {
    for (let i = 0; i < m; i++) {
      pushLayer(cosHalf ** i, rotation + i * (Math.PI / n + dRotation));
      pushLayer(cosHalf ** -i, rotation + i * (Math.PI / n - dRotation));
    }
  }
  return layers.flat();
}

/** 多层点阵（返回 Group）。 */
export function nDotsArray(...args) {
  const opts = optsFrom(['n', 'm'], args);
  const pts = nDotsArrayPoints(opts);
  const shape = dotsShape(pts, opts, pick(opts, 'color') ?? 'b');
  shape.meta = { ...shape.meta, type: 'nDotsArray', n: num(opts.n, 12), m: num(opts.m, 3) };
  return buildGroup([shape], { type: 'dots', name: 'n-dots-array', points: pts });
}

/** 把任意点数组包装成 Group。 */
export function dots(points, opts = {}) {
  const pts = Array.isArray(points) ? points.map((p) => [Number(p[0]), Number(p[1])]) : [];
  const shape = dotsShape(pts, opts, pick(opts, 'color') ?? '#1f77b4');
  return buildGroup([shape], { type: 'dots', name: 'dots', points: pts });
}

// ---- 旧版别名（兼容 Python 位置参数与选项对象） ----
function isPlainObject(value) {
  return value != null && typeof value === 'object' && !Array.isArray(value);
}

function legacyArrayArgs(args, direction) {
  if (args.length === 1 && isPlainObject(args[0])) {
    return nDotsArrayPoints({ ...args[0], direction });
  }
  const [n, m, alpha0 = 0, rotation = 0, center] = args;
  return nDotsArrayPoints({ n, m, R: 1, rotation: alpha0, d_rotation: rotation, direction, center });
}

export const Dots = dots;
export function nDotsArrayInner(...args) {
  return legacyArrayArgs(args, 'in');
}
export function nDotsArrayOuter(...args) {
  return legacyArrayArgs(args, 'out');
}
export const nDotsArrayInnerRotate = nDotsArrayInner;
export const nDotsArrayOuterRotate = nDotsArrayOuter;
export const drawDots = dots;

export function drawNDotsArray(...args) {
  return nDotsArray(...args);
}

function legacyDrawArgs(args, direction) {
  if (args.length === 1 && isPlainObject(args[0])) {
    return nDotsArray({ ...args[0], direction });
  }
  const [n, m, opts = {}] = args;
  return nDotsArray({ ...(isPlainObject(opts) ? opts : {}), n, m, direction });
}

export function drawNDotsArrayInner(...args) {
  return legacyDrawArgs(args, 'in');
}
export function drawNDotsArrayOuter(...args) {
  return legacyDrawArgs(args, 'out');
}