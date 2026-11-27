import { deg2rad } from '../core/math.js';
import { num, pick, pointOf, useDegreeOf } from '../core/style.js';
import { resolveColorMatrix, resolveFillMatrix, largeFirst } from '../core/palette.js';
import { DEFAULT_POINTS, buildGroup, fillShape, joinArcs, optsFrom, rotatePoint, sampleArc, strokeShape } from './_helpers.js';

function wantsFill(opts) {
  return (
    pick(opts, 'fill') === true ||
    pick(opts, 'fill_color', 'fillColor') != null ||
    pick(opts, 'fill_colors', 'fillColors') != null
  );
}

/** 任意宽度花瓣：两段半径相同的圆弧拼成，宽度由 d 控制。 */
export function petalAny(...args) {
  const opts = optsFrom(['r', 'd'], args);
  const r = num(opts.r, 1);
  const d = Math.abs(num(opts.d, 0.5));
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const center = pointOf(opts.center);
  const points = num(opts.points, DEFAULT_POINTS);
  const direction = pick(opts, 'direction') ?? 'ccw';

  if (d > 2 * r + 1e-12) {
    return buildGroup([], { type: 'petal', error: `d=${d} 大于 2r=${2 * r}，无法形成花瓣` });
  }
  const a = Math.sqrt(Math.max(0, r * r - (d * d) / 4));
  const theta = 2 * Math.atan2(2 * a, d);

  const center1 = [
    center[0] + (a * Math.cos(rotation) - (d / 2) * Math.sin(rotation)),
    center[1] + (a * Math.sin(rotation) + (d / 2) * Math.cos(rotation)),
  ];
  const center2 = [
    center[0] + (a * Math.cos(rotation) + (d / 2) * Math.sin(rotation)),
    center[1] + (a * Math.sin(rotation) - (d / 2) * Math.cos(rotation)),
  ];

  const tb1 = (3 * Math.PI) / 2 - theta / 2;
  const te1 = (3 * Math.PI) / 2 + theta / 2;
  const tb2 = Math.PI / 2 - theta / 2;
  const te2 = Math.PI / 2 + theta / 2;

  const arc1 = sampleArc({ r, a1: tb1, a2: te1, rotation, center: center1, points, direction });
  const arc2 = sampleArc({ r, a1: tb2, a2: te2, rotation, center: center2, points, direction });

  const children = [];
  if (wantsFill(opts)) {
    const fillColor = pick(opts, 'fill_color', 'fillColor') ?? pick(opts, 'color') ?? '#0f0';
    children.push(fillShape(joinArcs(arc1, arc2), fillColor, opts, 'petal-fill'));
  }
  children.push(strokeShape([arc1, arc2], opts, '#0f0', 'petal-any'));
  return buildGroup(children, { type: 'petal', r, d, centers: [center1, center2], theta });
}

/** 任意宽度单层花。 */
export function flowerAny(...args) {
  const opts = optsFrom(['r', 'd', 'N'], args);
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const useDegree = useDegreeOf(opts, true);
  const rotation = num(opts.rotation, 0);
  const petals = [];
  for (let i = 0; i < N; i++) {
    const rot = useDegree ? rotation + (i * 360) / N : rotation + (i * 2 * Math.PI) / N;
    petals.push(petalAny({ ...opts, rotation: rot }));
  }
  return buildGroup(petals, { type: 'flowerAny', name: 'flower-any', N });
}

/** 任意宽度多层花。 */
export function flowersAny(...args) {
  const opts = optsFrom(['r', 'd', 'ratio', 'M', 'N'], args);
  const r = num(opts.r, 1);
  const d = num(opts.d, 0.5);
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
        petalAny({
          ...opts,
          r: r * ratio ** (j - 1),
          d: d * ratio ** (j - 1),
          rotation: rot,
          use_degree: false,
        })
      );
    }
  }
  return buildGroup(petals, { type: 'flowersAny', name: 'flowers-any', M, N, ratio });
}

/** 任意宽度单层花（填充版）。 */
export function flowerAnyFill(...args) {
  return flowerAny(...args, { fill: true });
}

/** 任意宽度多层花（填充版，支持颜色矩阵）。 */
export function flowersAnyFill(...args) {
  const opts = optsFrom(['r', 'd', 'ratio', 'M', 'N'], args);
  const r = num(opts.r, 1);
  const d = num(opts.d, 0.5);
  const ratio = num(opts.ratio, Math.SQRT2);
  const M = Math.max(1, Math.floor(num(opts.M, 3)));
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const useDegree = useDegreeOf(opts, false);
  const theta = useDegree ? deg2rad(num(opts.theta, 0)) : num(opts.theta, 0);
  const scales = Array.from({ length: M }, (_, j) => ratio ** j);
  const base = resolveColorMatrix(pick(opts, 'colors'), M, N, pick(opts, 'color') ?? '#0f0');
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
        petalAny({
          ...opts,
          r: r * scales[k],
          d: d * scales[k],
          rotation: rot,
          use_degree: false,
          color: base[k][i],
          fill_color: fills[k][i],
          fill: true,
        })
      );
    }
  }
  return buildGroup(petals, { type: 'flowersAnyFill', name: 'flowers-any-fill', M, N, ratio });
}

export const petalAnyFill = (...args) => petalAny(...args, { fill: true });
export { rotatePoint };