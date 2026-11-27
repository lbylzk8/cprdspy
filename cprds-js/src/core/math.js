import { DEG, RAD, TAU } from './constants.js';

export const deg2rad = (d) => d * DEG;
export const rad2deg = (r) => r * RAD;

export function toRad(angle, useDegree = true) {
  return useDegree ? angle * DEG : angle;
}

export const clamp = (v, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const mod2pi = (a) => ((a % TAU) + TAU) % TAU;

export function linspace(a, b, n) {
  n = Math.max(2, Math.floor(n) || 2);
  const out = new Array(n);
  const step = (b - a) / (n - 1);
  for (let i = 0; i < n; i++) out[i] = a + step * i;
  out[n - 1] = b;
  return out;
}

export function arange(n) {
  const out = new Array(n);
  for (let i = 0; i < n; i++) out[i] = i;
  return out;
}

export function rotatePoint(point, theta) {
  const [x, y] = point;
  const c = Math.cos(theta);
  const s = Math.sin(theta);
  return [x * c - y * s, x * s + y * c];
}

export function rotatePointAround(point, pivot, theta) {
  const c = Math.cos(theta);
  const s = Math.sin(theta);
  const x = point[0] - pivot[0];
  const y = point[1] - pivot[1];
  return [pivot[0] + x * c - y * s, pivot[1] + x * s + y * c];
}

export const polar = (r, theta) => [r * Math.cos(theta), r * Math.sin(theta)];
export const hypot = (x, y) => Math.hypot(x, y);
export const approx = (a, b, eps = 1e-9) => Math.abs(a - b) <= eps;

export function composeMatrix(m1, m2) {
  const [a1, b1, c1, d1, e1, f1] = m1;
  const [a2, b2, c2, d2, e2, f2] = m2;
  return [
    a1 * a2 + c1 * b2,
    b1 * a2 + d1 * b2,
    a1 * c2 + c1 * d2,
    b1 * c2 + d1 * d2,
    a1 * e2 + c1 * f2 + e1,
    b1 * e2 + d1 * f2 + f1,
  ];
}

export function applyMatrix(m, point) {
  return [m[0] * point[0] + m[2] * point[1] + m[4], m[1] * point[0] + m[3] * point[1] + m[5]];
}

export function boundsOfPoints(points) {
  let minX = Infinity;
  let minY = Infinity;
  let maxX = -Infinity;
  let maxY = -Infinity;
  for (let i = 0; i < points.length; i++) {
    const [x, y] = points[i];
    if (x < minX) minX = x;
    if (x > maxX) maxX = x;
    if (y < minY) minY = y;
    if (y > maxY) maxY = y;
  }
  if (!Number.isFinite(minX)) return { minX: 0, minY: 0, maxX: 0, maxY: 0 };
  return { minX, minY, maxX, maxY };
}

export function unionBounds(list) {
  const b = { minX: Infinity, minY: Infinity, maxX: -Infinity, maxY: -Infinity };
  for (const item of list) {
    if (!item) continue;
    if (item.minX < b.minX) b.minX = item.minX;
    if (item.minY < b.minY) b.minY = item.minY;
    if (item.maxX > b.maxX) b.maxX = item.maxX;
    if (item.maxY > b.maxY) b.maxY = item.maxY;
  }
  if (!Number.isFinite(b.minX)) return { minX: 0, minY: 0, maxX: 0, maxY: 0 };
  return b;
}

export function boundsSize(b) {
  return { width: b.maxX - b.minX, height: b.maxY - b.minY };
}

export function normalizeBounds(bounds, minSize = 1e-6) {
  const w = bounds.maxX - bounds.minX;
  const h = bounds.maxY - bounds.minY;
  const cx = (bounds.maxX + bounds.minX) / 2;
  const cy = (bounds.maxY + bounds.minY) / 2;
  const width = Math.max(w, minSize);
  const height = Math.max(h, minSize);
  return { minX: cx - width / 2, minY: cy - height / 2, maxX: cx + width / 2, maxY: cy + height / 2 };
}

export function linspacePoints(a, b, n) {
  return linspace(a, b, n).map((t) => [t, 0]);
}