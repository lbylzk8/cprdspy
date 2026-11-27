import { deg2rad } from '../core/math.js';
import { num, pick, pointOf, useDegreeOf } from '../core/style.js';
import { isSingleColor, resolveColorMatrix, resolveFillMatrix, largeFirst } from '../core/palette.js';
import { DEFAULT_POINTS, buildGroup, fillShape, joinArcs, optsFrom, rotatePoint, sampleArc, sampleOvalArc, strokeShape } from './_helpers.js';
import { ovalArcPoints } from './arc.js';

function wantsFill(opts) {
  return (
    pick(opts, 'fill') === true ||
    pick(opts, 'fill_color', 'fillColor') != null ||
    pick(opts, 'fill_colors', 'fillColors') != null
  );
}

function petalGroup(arc1, arc2, opts, defaultColor = '#0f0', meta = {}) {
  const children = [];
  if (wantsFill(opts)) {
    const fillColor = pick(opts, 'fill_color', 'fillColor') ?? pick(opts, 'color') ?? defaultColor;
    children.push(fillShape(joinArcs(arc1, arc2), fillColor, opts, 'petal-fill'));
  }
  children.push(strokeShape([arc1, arc2], opts, defaultColor, 'petal'));
  return buildGroup(children, { type: 'petal', ...meta });
}

/**
 * 圆花瓣：两段半径相同的圆弧拼成。
 * 返回 Group；参数不合法时返回空 Group（meta.error 说明原因）。
 */
export function flowerPetal(...args) {
  const opts = optsFrom(['R', 'r', 'n'], args);
  const R = num(opts.R, 1);
  const r = num(opts.r, 1);
  const n = Math.max(2, num(opts.n, 4));
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const center = pointOf(opts.center);
  const points = num(opts.points, DEFAULT_POINTS);
  const direction = pick(opts, 'direction') ?? 'ccw';

  const angle = (2 * Math.PI) / n;
  const a = R * Math.sin(Math.PI / n);
  if (r > 0 && a / r > 1 + 1e-9) {
    return buildGroup([], { type: 'petal', error: `r=${r} 小于 a=${a.toFixed(3)}，无法形成花瓣` });
  }
  const beta = r > 0 ? Math.acos(Math.min(1, Math.max(-1, a / r))) : 0;
  const thetaArc = Math.PI / 2 - Math.PI / n + Math.acos(Math.min(1, Math.max(-1, a / r)));

  const center1 = [center[0] + Math.cos(rotation + angle / 2) * R, center[1] + Math.sin(rotation + angle / 2) * R];
  const center2 = [center[0] + Math.cos(rotation - angle / 2) * R, center[1] + Math.sin(rotation - angle / 2) * R];

  const t1 = Math.PI + angle / 2;
  const t2 = t1 + thetaArc;
  let t3;
  let t4;
  if (Math.abs(r - a) < 1e-12) {
    t3 = Math.PI / 2;
    t4 = t3 + thetaArc;
  } else {
    t3 = Math.PI / 2 - beta;
    t4 = t3 + thetaArc;
  }

  const arc1 = sampleArc({ r, a1: t1, a2: t2, rotation, center: center1, points, direction });
  const arc2 = sampleArc({ r, a1: t3, a2: t4, rotation, center: center2, points, direction });

  return petalGroup(arc1, arc2, opts, '#0f0', {
    R,
    r,
    n,
    rotation,
    centers: [center1, center2],
    arcAngles: [t1, t2, t3, t4],
  });
}

/** 单层圆花瓣花。 */
export function flower(...args) {
  const opts = optsFrom(['R', 'r', 'n', 'N'], args);
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const useDegree = useDegreeOf(opts, true);
  const rotation = num(opts.rotation, 0);
  const petals = [];
  for (let i = 0; i < N; i++) {
    const rot = useDegree ? rotation + (i * 360) / N + 90 : rotation + (i * 2 * Math.PI) / N + Math.PI / 2;
    petals.push(flowerPetal({ ...opts, rotation: rot }));
  }
  return buildGroup(petals, { type: 'flower', name: 'flower', N });
}

/** 单层圆花瓣花（填充版）。 */
export function flowerFill(...args) {
  const opts = optsFrom(['R', 'r', 'n', 'N'], args);
  return flower({ ...opts, fill: true });
}

/**
 * 多层圆花瓣花。
 * 第 j 层（1..M）缩放 ratio^(j-1)，整体额外旋转 (j-1)π/N。
 * 注意：theta 默认按弧度解释（与 Python 一致），除非 use_degree=True。
 */
export function flowers(...args) {
  const opts = optsFrom(['R', 'r', 'n', 'ratio', 'M', 'N'], args);
  const R = num(opts.R, 1);
  const r = num(opts.r, 1);
  const n = Math.max(2, num(opts.n, 4));
  const ratio = num(opts.ratio, Math.SQRT2);
  const M = Math.max(1, Math.floor(num(opts.M, 3)));
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const useDegree = useDegreeOf(opts, false);
  const theta = useDegree ? deg2rad(num(opts.theta, 0)) : num(opts.theta, 0);
  const petals = [];
  for (let j = 1; j <= M; j++) {
    for (let i = 0; i < N; i++) {
      const rot = (2 * i * Math.PI) / N + ((j - 1) * Math.PI) / N + theta + Math.PI / 2;
      petals.push(
        flowerPetal({
          ...opts,
          R: R * ratio ** (j - 1),
          r: r * ratio ** (j - 1),
          n,
          rotation: rot,
          use_degree: false,
        })
      );
    }
  }
  return buildGroup(petals, { type: 'flowers', name: 'flowers', M, N, ratio });
}

/** 多层圆花瓣花（填充版，支持逐层逐瓣颜色矩阵）。 */
export function flowersFill(...args) {
  const opts = optsFrom(['R', 'r', 'n', 'ratio', 'M', 'N'], args);
  const R = num(opts.R, 1);
  const r = num(opts.r, 1);
  const n = Math.max(2, num(opts.n, 4));
  const ratio = num(opts.ratio, Math.SQRT2);
  const M = Math.max(1, Math.floor(num(opts.M, 3)));
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const useDegree = useDegreeOf(opts, false);
  const theta = useDegree ? deg2rad(num(opts.theta, 0)) : num(opts.theta, 0);
  const scales = Array.from({ length: M }, (_, j) => ratio ** j);
  const base = resolveColorMatrix(pick(opts, 'colors'), M, N, pick(opts, 'color') ?? 'b');
  const fills = resolveFillMatrix(
    pick(opts, 'fill_colors', 'fillColors'),
    pick(opts, 'fill_color', 'fillColor'),
    base,
    M,
    N
  );
  const petals = [];
  for (const k of largeFirst(scales)) {
    for (let i = 0; i < N; i++) {
      const rot = (2 * i * Math.PI) / N + (k * Math.PI) / N + theta + Math.PI / 2;
      petals.push(
        flowerPetal({
          ...opts,
          R: R * scales[k],
          r: r * scales[k],
          n,
          rotation: rot,
          use_degree: false,
          color: base[k][i],
          fill_color: fills[k][i],
          fill: true,
        })
      );
    }
  }
  return buildGroup(petals, { type: 'flowersFill', name: 'flowers-fill', M, N, ratio });
}

// ======================== 椭圆花瓣 ========================

/** 椭圆花瓣（两段椭圆弧拼成）。 */
export function ovalPetal(...args) {
  const opts = optsFrom(['a', 'b', 'd'], args);
  const a = num(opts.a, 2);
  const b = num(opts.b, 1);
  const d = num(opts.d, 0.5);
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const center = pointOf(opts.center);
  const points = num(opts.points, DEFAULT_POINTS);
  const rotByCenter = pick(opts, 'rot_by_center', 'rotByCenter') !== false;

  if (d === 0) return buildGroup([], { type: 'ovalPetal', error: 'd 不能为 0' });
  const x0 = (b / (2 * a)) * (Math.sqrt(4 * a * a - d * d) / (d / 2));
  const beta = Math.atan(x0);

  const b1 = Math.PI / 2 - beta;
  const e1 = Math.PI / 2 + beta;
  const b2 = (3 * Math.PI) / 2 - beta;
  const e2 = (3 * Math.PI) / 2 + beta;

  const c1Raw = [center[0], center[1] - d / 2];
  const c2Raw = [center[0], center[1] + d / 2];
  const c1 = rotByCenter ? rotatePoint(c1Raw, rotation) : rotatePoint([a, center[1] - d / 2], rotation);
  const c2 = rotByCenter ? rotatePoint(c2Raw, rotation) : rotatePoint([a, center[1] + d / 2], rotation);

  const arc1 = sampleOvalArc({ a, b, a1: b1, a2: e1, angle: rotation, center: c1, points });
  const arc2 = sampleOvalArc({ a, b, a1: b2, a2: e2, angle: rotation, center: c2, points });

  return petalGroup(arc1, arc2, opts, '#0f0', { type: 'ovalPetal', centers: [c1, c2] });
}

export function ovalPetalFill(...args) {
  const opts = optsFrom(['a', 'b', 'd'], args);
  return ovalPetal({ ...opts, fill: true });
}

function pushOvalPetal(list, opts, rotation) {
  list.push(ovalPetal({ ...opts, rotation, use_degree: false }));
}

/** 椭圆花瓣花（rot_by_center=True）。 */
export function ovalFlower(...args) {
  const opts = optsFrom(['a', 'b', 'd', 'n'], args);
  const n = Math.max(1, Math.floor(num(opts.n, 12)));
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const petals = [];
  for (let i = 0; i < n; i++) pushOvalPetal(petals, { ...opts, rot_by_center: true }, rotation + (i * 2 * Math.PI) / n);
  return buildGroup(petals, { type: 'ovalFlower', name: 'oval-flower', n });
}

/** 椭圆花瓣花（rot_by_center=False）。 */
export function ovalFlowerA(...args) {
  const opts = optsFrom(['a', 'b', 'd', 'n'], args);
  const n = Math.max(1, Math.floor(num(opts.n, 12)));
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const petals = [];
  for (let i = 0; i < n; i++) pushOvalPetal(petals, { ...opts, rot_by_center: false }, rotation + (i * 2 * Math.PI) / n);
  return buildGroup(petals, { type: 'ovalFlowerA', name: 'oval-flower-a', n });
}

export function ovalFlowerFill(...args) {
  return ovalFlower(...args, { fill: true });
}

export function ovalFlowerAFill(...args) {
  return ovalFlowerA(...args, { fill: true });
}

/** 简化版椭圆花瓣（与 oval_petal_a 对应）。 */
export function ovalPetalA(...args) {
  const opts = optsFrom(['a', 'b', 'd'], args);
  return ovalPetal({ ...opts, rot_by_center: false });
}

export const flowerPetalFill = (...args) => flowerPetal(...args, { fill: true });

// 便于外部判断颜色参数格式
export { isSingleColor, resolveColorMatrix, resolveFillMatrix };