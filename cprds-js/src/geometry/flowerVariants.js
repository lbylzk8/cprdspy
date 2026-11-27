import { deg2rad } from '../core/math.js';
import { num, pick, useDegreeOf } from '../core/style.js';
import { resolveColorMatrix, resolveFillMatrix, largeFirst } from '../core/palette.js';
import { buildGroup, optsFrom } from './_helpers.js';
import { flowers, flowersFill } from './flower.js';
import { flowersAny, flowersAnyFill, petalAny } from './flowerAny.js';
import { flowerPetal } from './flower.js';

/** 规整多层圆花瓣花：ratio = cos(π/n) / cos(π/n + π/N)。 */
export function flowersReg(...args) {
  const opts = optsFrom(['R', 'r', 'n', 'M', 'N'], args);
  const n = Math.max(2, num(opts.n, 4));
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const ratio = Math.cos(Math.PI / n) / Math.cos(Math.PI / n + Math.PI / N);
  return flowers({ ...opts, ratio });
}

/** 规整多层任意宽度花：把 flowers_reg 的 alpha 换成花瓣半张角 phi。 */
export function flowersAnyReg(...args) {
  const opts = optsFrom(['r', 'd', 'M', 'N'], args);
  const r = num(opts.r, 1);
  const d = num(opts.d, 0.5);
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const a = Math.sqrt(Math.max(0, r * r - (d * d) / 4));
  if (a === 0) return buildGroup([], { type: 'flowersAnyReg', error: 'd 过大，a=0' });
  const ratio = 1 / (Math.cos(Math.PI / N) - (d / (2 * a)) * Math.sin(Math.PI / N));
  return flowersAny({ ...opts, ratio });
}

/** 按任意角度步长旋转的多层圆花瓣花。 */
export function flowersRot(...args) {
  const opts = optsFrom(['R', 'r', 'n', 'ratio', 'M', 'N'], args);
  const R = num(opts.R, 1);
  const r = num(opts.r, 1);
  const n = Math.max(2, num(opts.n, 4));
  const ratio = num(opts.ratio, Math.SQRT2);
  const M = Math.max(1, Math.floor(num(opts.M, 3)));
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const useDegree = useDegreeOf(opts, false);
  const theta = useDegree ? deg2rad(num(opts.theta, 0)) : num(opts.theta, 0);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const petals = [];
  for (let j = 1; j <= M; j++) {
    for (let i = 0; i < N; i++) {
      const rot = (2 * i * Math.PI) / N + Math.PI / 2 + j * theta + rotation;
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
  return buildGroup(petals, { type: 'flowersRot', name: 'flowers-rot', M, N, ratio });
}

/** 按任意角度步长旋转的多层任意宽度花。 */
export function flowersAnyRot(...args) {
  const opts = optsFrom(['r', 'd', 'ratio', 'M', 'N'], args);
  const r = num(opts.r, 1);
  const d = num(opts.d, 0.5);
  const ratio = num(opts.ratio, Math.SQRT2);
  const M = Math.max(1, Math.floor(num(opts.M, 3)));
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const useDegree = useDegreeOf(opts, false);
  const theta = useDegree ? deg2rad(num(opts.theta, 0)) : num(opts.theta, 0);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const petals = [];
  for (let j = 1; j <= M; j++) {
    for (let i = 0; i < N; i++) {
      const rot = (2 * i * Math.PI) / N + Math.PI / 2 + j * theta + rotation;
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
  return buildGroup(petals, { type: 'flowersAnyRot', name: 'flowers-any-rot', M, N, ratio });
}

// ======================== 填充版 ========================

export function flowersRegFill(...args) {
  const opts = optsFrom(['R', 'r', 'n', 'M', 'N'], args);
  const n = Math.max(2, num(opts.n, 4));
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const ratio = Math.cos(Math.PI / n) / Math.cos(Math.PI / n + Math.PI / N);
  return flowersFill({ ...opts, ratio, fill: true });
}

export function flowersAnyRegFill(...args) {
  const opts = optsFrom(['r', 'd', 'M', 'N'], args);
  const r = num(opts.r, 1);
  const d = num(opts.d, 0.5);
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const a = Math.sqrt(Math.max(0, r * r - (d * d) / 4));
  if (a === 0) return buildGroup([], { type: 'flowersAnyRegFill', error: 'd 过大，a=0' });
  const ratio = 1 / (Math.cos(Math.PI / N) - (d / (2 * a)) * Math.sin(Math.PI / N));
  return flowersAnyFill({ ...opts, ratio, fill: true });
}

function rotatedFill(opts, petalFn, defaults) {
  const R = num(opts.R, defaults.R);
  const r = num(opts.r, defaults.r);
  const d = num(opts.d, 0.5);
  const n = Math.max(2, num(opts.n, 4));
  const ratio = num(opts.ratio, Math.SQRT2);
  const M = Math.max(1, Math.floor(num(opts.M, 3)));
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const useDegree = useDegreeOf(opts, false);
  const theta = useDegree ? deg2rad(num(opts.theta, 0)) : num(opts.theta, 0);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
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
      const rot = (2 * i * Math.PI) / N + Math.PI / 2 + (k + 1) * theta + rotation;
      petals.push(
        petalFn({
          ...opts,
          R: R * scales[k],
          r: r * scales[k],
          d: d * scales[k],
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
  return petals;
}

/** flowers_rot 的填充版。 */
export function flowersRotFill(...args) {
  const opts = optsFrom(['R', 'r', 'n', 'ratio', 'M', 'N'], args);
  return buildGroup(rotatedFill(opts, flowerPetal, { R: 1, r: 1 }), { type: 'flowersRotFill', name: 'flowers-rot-fill' });
}

/** flowers_any_rot 的填充版（d 参数）。 */
export function flowersAnyRotFill(...args) {
  const opts = optsFrom(['r', 'd', 'ratio', 'M', 'N'], args);
  return buildGroup(rotatedFill(opts, petalAny, { R: 1, r: 1 }), { type: 'flowersAnyRotFill', name: 'flowers-any-rot-fill' });
}