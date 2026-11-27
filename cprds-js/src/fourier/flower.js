import { TAU } from '../core/constants.js';
import { deg2rad } from '../core/math.js';
import { num, pick, pointOf, useDegreeOf } from '../core/style.js';
import { buildGroup, circlePoints, strokeShape } from '../geometry/_helpers.js';
import { Shape } from '../core/node.js';
import { normalizeCoeffs, sortByAmp, epicycleState } from './complex.js';
import { polarPetalPoints, cartesianPetalPoints, complexPetalPoints } from './petals.js';

/** 自动生成有 n 重旋转对称性的花朵系数（k ≡ 1 mod n）。 */
export function autoFlowerCoeffs(nPetals = 6, numHarmonics = 5) {
  const coeffs = {};
  coeffs[1] = { re: 1, im: 0 };
  for (let j = 1; j < numHarmonics; j++) {
    coeffs[1 - j * nPetals] = { re: 0, im: 0.35 / j };
  }
  for (let j = 1; j < Math.min(numHarmonics, 3); j++) {
    coeffs[1 + j * nPetals] = { re: 0.12 / j, im: 0 };
  }
  return coeffs;
}

export function complexFlowerPoints(opts = {}) {
  const nPetals = Math.max(1, Math.floor(num(pick(opts, 'n_petals', 'nPetals'), 6)));
  const coeffs = normalizeCoeffs(
    pick(opts, 'coeffs') ?? autoFlowerCoeffs(nPetals, Math.floor(num(pick(opts, 'num_harmonics', 'numHarmonics'), 5)))
  );
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const scale = num(opts.scale, 1);
  const center = pointOf(opts.center);
  const count = Math.max(3, Math.floor(num(opts.points, 2000)));
  const cosR = Math.cos(rotation) * scale;
  const sinR = Math.sin(rotation) * scale;
  const out = [];
  for (let i = 0; i < count; i++) {
    const t = (TAU * i) / (count - 1);
    let x = 0;
    let y = 0;
    for (const c of coeffs) {
      const a = c.freq * t;
      const ca = Math.cos(a);
      const sa = Math.sin(a);
      x += c.re * ca - c.im * sa;
      y += c.re * sa + c.im * ca;
    }
    out.push([center[0] + x * cosR - y * sinR, center[1] + x * sinR + y * cosR]);
  }
  return out;
}

/** 复数傅里叶整花（返回 Group）。 */
export function fourierComplexFlower(opts = {}) {
  const pts = complexFlowerPoints(opts);
  const shape = strokeShape([{ points: pts, closed: true }], opts, '#0f0', 'complex-flower');
  shape.meta = { ...shape.meta, type: 'complexFlower' };
  return buildGroup([shape], {
    type: 'complexFlower',
    name: 'complex-flower',
    points: pts,
    coeffs: pick(opts, 'coeffs') ?? autoFlowerCoeffs(
      Math.max(1, Math.floor(num(pick(opts, 'n_petals', 'nPetals'), 6))),
      Math.floor(num(pick(opts, 'num_harmonics', 'numHarmonics'), 5))
    ),
  });
}

// ---- 整花预设 ----
export function complexFlowerPreset(name = 'classic', n = 6) {
  switch (String(name).toLowerCase()) {
    case 'simple':
      return { 1: { re: 1, im: 0 }, [1 - n]: { re: 0, im: 0.3 } };
    case 'classic':
      return {
        1: { re: 1, im: 0 },
        [1 - n]: { re: 0, im: 0.3 },
        [1 + n]: { re: 0.1, im: 0 },
      };
    case 'lotus':
      return {
        1: { re: 1, im: 0 },
        [1 - n]: { re: 0, im: 0.35 },
        [1 + n]: { re: 0.12, im: 0 },
        [1 - 2 * n]: { re: 0, im: 0.08 },
      };
    case 'star':
      return {
        1: { re: 1, im: 0 },
        [1 - n]: { re: 0, im: 0.5 },
        [1 - 2 * n]: { re: 0, im: 0.15 },
      };
    case 'daisy':
      return {
        1: { re: 1, im: 0 },
        [1 - n]: { re: 0, im: 0.2 },
        [1 + n]: { re: 0.08, im: 0 },
        [1 - 2 * n]: { re: 0, im: 0.05 },
        [1 + 2 * n]: { re: 0.03, im: 0 },
      };
    default:
      throw new Error(`未知整花预设: ${name}，可用 simple / classic / lotus / star / daisy`);
  }
}

export const COMPLEX_FLOWER_PRESETS = ['simple', 'classic', 'lotus', 'star', 'daisy'];

// ======================== 花瓣排列 ========================

/**
 * 把任意花瓣函数排列成一朵花。
 * petalFn(petalOpts) → Group；内置的 fourierPolarPetal / fourierCartesianPetal / fourierComplexPetal 均适用。
 */
export function fourierFlower(petalFn, opts = {}) {
  const nPetals = Math.max(1, Math.floor(num(pick(opts, 'n_petals', 'nPetals'), 12)));
  const useDegree = useDegreeOf(opts, true);
  const rotation = num(opts.rotation, 0);
  const colors = pick(opts, 'colors');
  const petalOpts = pick(opts, 'petal') ?? {};
  const children = [];
  for (let i = 0; i < nPetals; i++) {
    const rot = useDegree ? rotation + (i * 360) / nPetals : rotation + (i * TAU) / nPetals;
    const color = Array.isArray(colors) ? colors[i % colors.length] : pick(opts, 'color') ?? '#0f0';
    children.push(
      petalFn({
        ...petalOpts,
        rotation: rot,
        color,
        alpha: num(opts.alpha, 1),
        center: pointOf(opts.center),
        use_degree: useDegree,
        linewidth: num(opts.linewidth, 1),
        linestyle: pick(opts, 'linestyle') ?? '-',
      })
    );
  }
  return buildGroup(children, { type: 'fourierFlower', name: 'fourier-flower', nPetals });
}

/** 多层花瓣排列（等比缩放 + 半瓣错位）。 */
export function fourierFlowers(petalFn, opts = {}) {
  const nPetals = Math.max(1, Math.floor(num(pick(opts, 'n_petals', 'nPetals'), 12)));
  const nLayers = Math.max(1, Math.floor(num(pick(opts, 'n_layers', 'nLayers'), 3)));
  const ratio = num(opts.ratio, Math.SQRT2);
  const useDegree = useDegreeOf(opts, false);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const petalOpts = pick(opts, 'petal') ?? {};
  const colors = pick(opts, 'colors');
  const children = [];
  for (let j = 1; j <= nLayers; j++) {
    const sj = ratio ** (j - 1);
    const offset = ((j - 1) * Math.PI) / nPetals;
    for (let i = 0; i < nPetals; i++) {
      const rot = (2 * Math.PI * i) / nPetals + offset + rotation + Math.PI / 2;
      const color = Array.isArray(colors) ? colors[(j - 1) % colors.length] : pick(opts, 'color') ?? 'b';
      children.push(
        petalFn({
          ...petalOpts,
          scale: num(petalOpts.scale, 1) * sj,
          rotation: rot,
          color,
          alpha: num(opts.alpha, 1),
          center: pointOf(opts.center),
          use_degree: false,
          linewidth: num(opts.linewidth, 1),
          linestyle: pick(opts, 'linestyle') ?? '-',
        })
      );
    }
  }
  return buildGroup(children, { type: 'fourierFlowers', name: 'fourier-flowers', nPetals, nLayers, ratio });
}

/** 便捷封装：按类型选择花瓣函数。type: 'polar' | 'cartesian' | 'complex'。 */
export function fourierFlowerOf(type, opts = {}) {
  const t = String(type).toLowerCase();
  const maker = t.startsWith('c') ? complexPetalPoints : t.startsWith('p') ? polarPetalPoints : cartesianPetalPoints;
  return fourierFlower((po) => {
    const pts = maker(po);
    const shape = strokeShape([{ points: pts, closed: true }], po, '#0f0', 'petal');
    return buildGroup([shape], { type: 'petal', name: 'petal' });
  }, opts);
}

// ======================== 本轮可视化 ========================

/** 静态本轮图：每个傅里叶分量画一个圆 + 连线，返回 Group。 */
export function epicycleGroup(coeffs, t = 0, opts = {}) {
  const list = sortByAmp(normalizeCoeffs(coeffs));
  const state = epicycleState(list, t, Math.floor(num(pick(opts, 'maxCircles', 'max_circles'), 50)));
  const circles = [];
  const lines = [];
  for (const s of state.steps) {
    if (s.r < 1e-12) continue;
    circles.push({ points: circlePoints(s.r, [s.from[0], s.from[1]], 64), closed: true });
    lines.push([{ points: [s.from, s.to], closed: false }]);
  }
  const children = [];
  if (circles.length) {
    children.push(
      strokeShape(circles, {
        color: pick(opts, 'circleColor', 'circle_color') ?? 'rgba(120,80,220,0.35)',
        linewidth: num(pick(opts, 'circleWidth', 'circle_width'), 1),
      }, '#7850dc', 'epicycle-circles')
    );
  }
  for (const seg of lines) {
    children.push(strokeShape(seg, { color: pick(opts, 'armColor', 'arm_color') ?? 'rgba(255,107,203,0.55)', linewidth: 1 }, '#ff6bcb', 'epicycle-arm'));
  }
  children.push(
    new Shape({
      kind: 'points',
      points: [state.end],
      style: { color: pick(opts, 'dotColor', 'dot_color') ?? '#ff6bcb', marker: 'o', markersize: num(pick(opts, 'dotSize', 'dot_size'), 4) },
      name: 'epicycle-dot',
    })
  );
  const group = buildGroup(children, { type: 'epicycles', name: 'epicycles', state });
  return group;
}

/**
 * 本轮动画播放器（数据层，不依赖渲染器）。
 * 每帧调用 step(dt) 后读取 group() 得到当前帧的场景。
 */
export class EpicyclePlayer {
  constructor(opts = {}) {
    this.coeffs = sortByAmp(normalizeCoeffs(pick(opts, 'coeffs')));
    this.speed = num(pick(opts, 'speed'), 0.008);
    this.maxCircles = Math.floor(num(pick(opts, 'maxCircles', 'max_circles'), 50));
    this.trailLimit = Math.floor(num(pick(opts, 'trailLimit', 'trail_limit'), 2000));
    this.time = 0;
    this.trail = [];
    this.opts = opts;
  }

  step(dt = this.speed) {
    this.time += dt;
    const state = epicycleState(this.coeffs, this.time, this.maxCircles);
    this.trail.push(state.end);
    if (this.trail.length > this.trailLimit) this.trail.shift();
    return state.end;
  }

  reset() {
    this.time = 0;
    this.trail = [];
    return this;
  }

  /** 当前帧的完整场景（本轮 + 轨迹）。 */
  group() {
    const state = epicycleState(this.coeffs, this.time, this.maxCircles);
    const children = [epicycleGroup(this.coeffs, this.time, this.opts)];
    if (this.trail.length > 1) {
      children.push(
        strokeShape([{ points: this.trail.slice(), closed: false }], {
          color: pick(this.opts, 'trailColor', 'trail_color') ?? '#00d4ff',
          linewidth: num(pick(this.opts, 'trailWidth', 'trail_width'), 1.5),
          alpha: 0.9,
        }, '#00d4ff', 'epicycle-trail')
      );
    }
    return buildGroup(children, { type: 'epicycleFrame', name: 'epicycle-frame', state, time: this.time });
  }
}