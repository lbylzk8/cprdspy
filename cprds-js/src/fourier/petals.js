import { TAU } from '../core/constants.js';
import { deg2rad } from '../core/math.js';
import { num, pick, pointOf, useDegreeOf } from '../core/style.js';
import { buildGroup, fillShape, strokeShape } from '../geometry/_helpers.js';
import { normalizeCoeffs } from './complex.js';

function fillWanted(opts) {
  return pick(opts, 'fill') === true || pick(opts, 'fill_color', 'fillColor') != null;
}

function petalOutput(points, opts, defaultColor, name, meta = {}) {
  const children = [];
  if (fillWanted(opts)) {
    children.push(
      fillShape(points, pick(opts, 'fill_color', 'fillColor') ?? pick(opts, 'color') ?? defaultColor, opts, 'petal-fill')
    );
  }
  children.push(strokeShape([{ points, closed: true }], opts, defaultColor, name));
  return buildGroup(children, { type: name, name, points, ...meta });
}

// ======================== 极坐标傅里叶花瓣 ========================

export function polarPetalPoints(opts = {}) {
  const coeffs = Array.from(pick(opts, 'coeffs') ?? []).map(Number);
  const n = Math.max(2, num(opts.n, 6));
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const center = pointOf(opts.center);
  const count = Math.max(3, Math.floor(num(opts.points, 500)));
  const scale = num(opts.scale, 1);
  const half = Math.PI / n;
  const out = [];
  for (let i = 0; i < count; i++) {
    const theta = -half + ((2 * half) * i) / (count - 1);
    let r = 0;
    coeffs.forEach((am, m) => {
      r += am * Math.cos((m * n * theta) / 2);
    });
    out.push([center[0] + scale * r * Math.cos(theta + rotation), center[1] + scale * r * Math.sin(theta + rotation)]);
  }
  return out;
}

/** 极坐标傅里叶花瓣（返回 Group）。 */
export function fourierPolarPetal(opts = {}) {
  const pts = polarPetalPoints(opts);
  return petalOutput(pts, opts, '#0f0', 'polar-petal', { n: num(opts.n, 6) });
}

// ---- 极坐标预设 ----

export function polarPreset(name = 'cos', n = 6, harmonics = 1) {
  switch (String(name).toLowerCase()) {
    case 'cos': {
      const c = new Array(harmonics + 1).fill(0);
      c[1] = 1;
      return c;
    }
    case 'sincos': {
      const c = new Array(harmonics + 1).fill(0);
      c[0] = 0.25;
      if (c.length > 1) c[1] = 0.5;
      if (c.length > 2) c[2] = 0.25;
      return c;
    }
    case 'bell': {
      const pts = 1000;
      const half = Math.PI / n;
      const c = new Array(harmonics + 1).fill(0);
      const dt = (2 * half) / (pts - 1);
      for (let m = 0; m <= harmonics; m++) {
        let sum = 0;
        for (let i = 0; i < pts; i++) {
          const t = -half + i * dt;
          const f = Math.exp(-(((n * t) / Math.PI) ** 2));
          sum += f * Math.cos((m * n * t) / 2) * (i === 0 || i === pts - 1 ? 0.5 : 1);
        }
        c[m] = (2 * sum * dt) / (2 * half);
        if (m === 0) c[m] /= 2;
      }
      return c;
    }
    case 'ripple': {
      const c = new Array(Math.max(harmonics, 3) + 1).fill(0);
      c[1] = 1;
      c[3] = 0.1;
      return c;
    }
    case 'pointed': {
      const c = new Array(harmonics + 1).fill(0);
      c[0] = 0.5;
      if (c.length > 1) c[1] = 0.5;
      return c;
    }
    default:
      throw new Error(`未知极坐标预设: ${name}，可用 cos / sincos / bell / ripple / pointed`);
  }
}

export const POLAR_PRESETS = ['cos', 'sincos', 'bell', 'ripple', 'pointed'];

// ======================== 直角坐标傅里叶花瓣 ========================

export function cartesianPetalPoints(opts = {}) {
  const cx = pick(opts, 'coeffsX', 'coeffs_x') ?? { a: [], b: [] };
  const cy = pick(opts, 'coeffsY', 'coeffs_y') ?? { a: [], b: [] };
  const ax = Array.from(cx.a ?? cx[0] ?? []).map(Number);
  const bx = Array.from(cx.b ?? cx[1] ?? []).map(Number);
  const ay = Array.from(cy.a ?? cy[0] ?? []).map(Number);
  const by = Array.from(cy.b ?? cy[1] ?? []).map(Number);
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const scale = num(opts.scale, 1);
  const center = pointOf(opts.center);
  const count = Math.max(3, Math.floor(num(opts.points, 500)));
  const cosR = Math.cos(rotation);
  const sinR = Math.sin(rotation);
  const out = [];
  for (let i = 0; i < count; i++) {
    const t = (TAU * i) / (count - 1);
    let x = ax.length ? ax[0] / 2 : 0;
    for (let m = 1; m < ax.length; m++) x += ax[m] * Math.cos(m * t);
    for (let m = 1; m < bx.length; m++) x += bx[m] * Math.sin(m * t);
    let y = ay.length ? ay[0] / 2 : 0;
    for (let m = 1; m < ay.length; m++) y += ay[m] * Math.cos(m * t);
    for (let m = 1; m < by.length; m++) y += by[m] * Math.sin(m * t);
    x *= scale;
    y *= scale;
    out.push([center[0] + x * cosR - y * sinR, center[1] + x * sinR + y * cosR]);
  }
  return out;
}

/** 直角坐标傅里叶花瓣（返回 Group）。 */
export function fourierCartesianPetal(opts = {}) {
  const pts = cartesianPetalPoints(opts);
  return petalOutput(pts, opts, '#0f0', 'cartesian-petal');
}

// ---- 直角坐标预设 ----

export function cartesianPreset(name = 'teardrop') {
  switch (String(name).toLowerCase()) {
    case 'teardrop':
      return {
        x: { a: [0, 0, 0], b: [0, 0, 0.5] },
        y: { a: [1, 0, -0.5], b: [0, 0, 0] },
      };
    case 'leaf':
      return {
        x: { a: [0, 0], b: [0, 1] },
        y: { a: [0, 0, 0], b: [0, 0, 0.5] },
      };
    case 'heart':
      return {
        x: { a: [0, -1], b: [0, 1, 0.5] },
        y: { a: [2, 0], b: [0, 0] },
      };
    case 'diamond': {
      const pi = Math.PI;
      return {
        x: { a: [0, 0], b: [0, 1] },
        y: { a: [4 / pi, 0, -4 / (3 * pi), 0, -4 / (15 * pi)], b: [0, 0, 0, 0, 0] },
      };
    }
    default:
      throw new Error(`未知直角坐标预设: ${name}，可用 teardrop / leaf / heart / diamond`);
  }
}

export const CARTESIAN_PRESETS = ['teardrop', 'leaf', 'heart', 'diamond'];

// ======================== 复数傅里叶花瓣 ========================

export function complexPetalPoints(opts = {}) {
  const coeffs = normalizeCoeffs(pick(opts, 'coeffs'));
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const scale = num(opts.scale, 1);
  const center = pointOf(opts.center);
  const count = Math.max(3, Math.floor(num(opts.points, 500)));
  const reverse = pick(opts, 'reverse') === true;
  const cosR = Math.cos(rotation) * scale;
  const sinR = Math.sin(rotation) * scale;
  const out = [];
  for (let i = 0; i < count; i++) {
    const s = reverse ? count - 1 - i : i;
    const t = (TAU * s) / (count - 1);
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

/** 复数傅里叶花瓣（返回 Group）。 */
export function fourierComplexPetal(opts = {}) {
  const pts = complexPetalPoints(opts);
  return petalOutput(pts, opts, '#0f0', 'complex-petal');
}

function complexPresetRound() {
  const pts = 2000;
  const t = [];
  for (let i = 0; i < pts; i++) t.push((Math.PI * i) / (pts - 1));
  const zRe = [];
  const zIm = [];
  for (const ti of t) {
    const s = Math.max(Math.sin(ti), 1e-10);
    const r = Math.sqrt(s);
    zRe.push(r * Math.cos(ti));
    zIm.push(r * Math.sin(ti));
  }
  const dt = (2 * Math.PI) / (2 * pts - 1);
  const coeffs = {};
  for (let k = -5; k <= 5; k++) {
    let re = 0;
    let im = 0;
    for (let i = 0; i < pts; i++) {
      const tt = (2 * Math.PI * i) / (2 * pts - 1);
      const ca = Math.cos(k * tt);
      const sa = Math.sin(k * tt);
      // z * e^{-ikt}
      re += (zRe[i] * ca + zIm[i] * sa) * dt;
      im += (zIm[i] * ca - zRe[i] * sa) * dt;
    }
    re /= 2 * Math.PI;
    im /= 2 * Math.PI;
    if (Math.hypot(re, im) > 0.005) coeffs[k] = { re, im };
  }
  return coeffs;
}

let roundCache = null;

export function complexPetalPreset(name = 'teardrop') {
  switch (String(name).toLowerCase()) {
    case 'teardrop':
      return { 0: { re: 0, im: 0.5 }, 2: { re: 0, im: -0.5 } };
    case 'pointed':
      return {
        '-1': { re: -0.25, im: 0 },
        1: { re: 0.5, im: 0 },
        3: { re: -0.25, im: 0 },
      };
    case 'round':
      if (!roundCache) roundCache = complexPresetRound();
      return { ...roundCache };
    case 'asymmetric':
      return {
        0: { re: 0, im: 0.5 },
        2: { re: 0, im: -0.5 },
        '-1': { re: 0.1, im: 0 },
        3: { re: -0.1, im: 0 },
      };
    default:
      throw new Error(`未知复数预设: ${name}，可用 teardrop / pointed / round / asymmetric`);
  }
}

export const COMPLEX_PETAL_PRESETS = ['teardrop', 'pointed', 'round', 'asymmetric'];