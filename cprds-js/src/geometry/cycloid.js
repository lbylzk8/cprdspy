import { TAU } from '../core/constants.js';
import { formulaFn } from '../core/formula.js';
import { num, pick } from '../core/style.js';
import { buildGroup, optsFrom, strokeShape } from './_helpers.js';

function curve(points, opts, name, defaultColor = '#0f0') {
  const shape = strokeShape([points], opts, defaultColor, name);
  return buildGroup([shape], { type: name, name });
}

/** 把公式字符串求值成第 i 项的频率系数（与 Python Cycloid.func 一致）。 */
export function func(i, r, formula = 'r') {
  return formulaFn(formula)(i, Number(r), []);
}

export function cycloidPoints(opts = {}) {
  const r = num(opts.r, 1);
  const n = Math.max(2, Math.floor(num(opts.points ?? opts.n, 1000)));
  const out = [];
  for (let i = 0; i < n; i++) {
    const t = (8 * Math.PI * i) / (n - 1);
    out.push([r * (t - Math.sin(t) / 2), r * (1 - Math.cos(t) / 2)]);
  }
  return out;
}

/** 摆线。 */
export function cycloid(...args) {
  const opts = optsFrom(['r', 'points'], args);
  return curve(cycloidPoints(opts), opts, 'cycloid');
}

export function cycloidRingPoints(opts = {}) {
  const R = num(opts.R, 10);
  const r = num(opts.r, 3);
  const T = num(opts.T, 12);
  const n = Math.max(2, Math.floor(num(opts.points, 1000)));
  const out = [];
  for (let i = 0; i < n; i++) {
    const t = (T * TAU * i) / (n - 1);
    out.push([R * Math.cos(t) + r * Math.cos((R / r) * t), R * Math.sin(t) + r * Math.sin((R / r) * t)]);
  }
  return out;
}

/** 圆周摆线环。 */
export function cycloidRing(...args) {
  const opts = optsFrom(['R', 'r', 'T'], args);
  return curve(cycloidRingPoints(opts), opts, 'cycloid-ring');
}

export function fourierRPoints(opts = {}) {
  const r = Array.from(pick(opts, 'r') ?? []).map(Number);
  const T = num(opts.T, 10);
  const n = Math.max(2, Math.floor(num(opts.points, 1000)));
  if (!r.length) return [];
  const x = new Float64Array(n);
  const y = new Float64Array(n);
  for (let k = 0; k < n; k++) {
    const t = (T * TAU * k) / (n - 1);
    let px = r[0] * Math.cos(t);
    let py = r[0] * Math.sin(t);
    let theta = t;
    for (let i = 1; i < r.length; i++) {
      theta = (r[i - 1] / r[i]) * t;
      px += r[i] * Math.cos(theta);
      py += r[i] * Math.sin(theta);
    }
    x[k] = px;
    y[k] = py;
  }
  return Array.from({ length: n }, (_, k) => [x[k], y[k]]);
}

export function fourierR(...args) {
  const opts = optsFrom(['r', 'T'], args);
  return curve(fourierRPoints(opts), opts, 'fourier-r');
}

/**
 * 通用傅里叶叠加曲线。
 * formula 支持数字/函数/安全表达式字符串（可用 i, R[i], r, n）。
 */
export function fourierPoints(opts = {}) {
  const R = Array.from(pick(opts, 'R') ?? []).map(Number);
  const P = Array.from(pick(opts, 'P') ?? []).map(Number);
  const T = num(opts.T, 1);
  const n = Math.max(2, Math.floor(num(opts.points, 1000)));
  if (!R.length) return [];
  let expr = pick(opts, 'formula') ?? '1';
  if (typeof expr === 'string') expr = expr.replace(/\br\[/g, 'R[');
  const fn = formulaFn(expr);
  const out = [];
  for (let k = 0; k < n; k++) {
    const t = (T * TAU * k) / (n - 1);
    let x = R[0] * Math.cos(t);
    let y = R[0] * Math.sin(t);
    for (let i = 1; i < R.length; i++) {
      const theta = fn(i, R[i], R) * t;
      const phi = (P[i] ?? 0) * Math.PI;
      x += R[i] * Math.cos(theta + phi);
      y += R[i] * Math.sin(theta + phi);
    }
    out.push([x, y]);
  }
  return out;
}

/** 通用傅里叶曲线（返回 Group）。 */
export function fourier(...args) {
  const opts = optsFrom(['R', 'P', 'T'], args);
  return curve(fourierPoints(opts), opts, 'fourier');
}

export function fourierCopilotPoints(opts = {}) {
  const R = Array.from(pick(opts, 'R') ?? []).map(Number);
  const A = Array.from(pick(opts, 'A') ?? []).map(Number);
  const phi = Array.from(pick(opts, 'phi', 'P') ?? []).map(Number);
  const T = num(opts.T, 1);
  const n = Math.max(2, Math.floor(num(opts.points, 1000)));
  if (!R.length || R.length !== A.length || R.length !== phi.length) {
    throw new Error('R、A、phi 必须等长且非空');
  }
  const out = [];
  for (let k = 0; k < n; k++) {
    const t = (T * TAU * k) / (n - 1);
    let x = 0;
    let y = 0;
    for (let i = 0; i < R.length; i++) {
      const ang = A[i] * t + phi[i];
      x += R[i] * Math.cos(ang);
      y += R[i] * Math.sin(ang);
    }
    out.push([x, y]);
  }
  return out;
}

/** 科氏傅里叶曲线（x=Σrᵢcos(aᵢθ+φᵢ), y=Σrᵢsin(...)）。 */
export function fourierCopilot(...args) {
  const opts = optsFrom(['R', 'A', 'phi', 'T'], args);
  return curve(fourierCopilotPoints(opts), opts, 'fourier-copilot');
}

/** 三维傅里叶曲线（球坐标叠加），返回 { x, y, z, points }。 */
export function fourier3D(opts = {}) {
  const R = Array.from(pick(opts, 'R') ?? []).map(Number);
  const A = Array.from(pick(opts, 'A') ?? []).map(Number);
  const delta = Array.from(pick(opts, 'delta', 'D') ?? []).map(Number);
  const B = Array.from(pick(opts, 'B') ?? A).map(Number);
  const gamma = Array.from(pick(opts, 'gamma') ?? R.map(() => 0)).map(Number);
  const T = num(opts.T, 1);
  const n = Math.max(2, Math.floor(num(opts.points, 1000)));
  if (!R.length || R.length !== A.length || R.length !== delta.length || R.length !== B.length || R.length !== gamma.length) {
    throw new Error('R、A、delta、B、gamma 必须等长且非空');
  }
  const x = new Float64Array(n);
  const y = new Float64Array(n);
  const z = new Float64Array(n);
  for (let k = 0; k < n; k++) {
    const t = (T * TAU * k) / (n - 1);
    let px = 0;
    let py = 0;
    let pz = 0;
    for (let i = 0; i < R.length; i++) {
      const theta = A[i] * t + delta[i];
      const phi = B[i] * t + gamma[i];
      px += R[i] * Math.cos(theta) * Math.cos(phi);
      py += R[i] * Math.cos(theta) * Math.sin(phi);
      pz += R[i] * Math.sin(theta);
    }
    x[k] = px;
    y[k] = py;
    z[k] = pz;
  }
  return { x, y, z, points: Array.from({ length: n }, (_, k) => [x[k], y[k], z[k]]), color: pick(opts, 'color') ?? '#0f0' };
}

/** 高维傅里叶曲线，返回 { x, y, z, points }。 */
export function hyperFourier(opts = {}) {
  const R = Array.from(pick(opts, 'R') ?? []).map(Number);
  const T = num(opts.T, 1);
  const n = Math.max(2, Math.floor(num(opts.points, 1000)));
  const fTheta = formulaFn(pick(opts, 'formula') ?? '1');
  const fPhi = formulaFn(pick(opts, 'formula_phi', 'formulaPhi') ?? pick(opts, 'formula') ?? '1');
  const x = new Float64Array(n);
  const y = new Float64Array(n);
  const z = new Float64Array(n);
  for (let k = 0; k < n; k++) {
    const t = (T * TAU * k) / (n - 1);
    let px = 0;
    let py = 0;
    let pz = 0;
    for (let i = 0; i < R.length; i++) {
      const theta = fTheta(i, R[i], R) * t;
      const phi = fPhi(i, R[i], R) * t;
      px += R[i] * Math.cos(theta) * Math.cos(phi);
      py += R[i] * Math.sin(theta) * Math.cos(phi);
      pz += R[i] * Math.sin(phi);
    }
    x[k] = px;
    y[k] = py;
    z[k] = pz;
  }
  return { x, y, z, points: Array.from({ length: n }, (_, k) => [x[k], y[k], z[k]]), color: pick(opts, 'color') ?? '#0f0' };
}

export const cycliodRing = cycloidRing;