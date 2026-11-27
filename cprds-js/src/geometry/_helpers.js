import { Group, Shape, shapePoints, shapePolyline } from '../core/node.js';
import { baseStyle, fillStyle, num, pick } from '../core/style.js';
import { normalizeColor } from '../core/color.js';
import { TAU } from '../core/constants.js';

export const DEFAULT_POINTS = 256;

function styleFor(opts, defaultColor) {
  return pick(opts, 'style') ? { ...baseStyle(opts, defaultColor), ...opts.style } : baseStyle(opts, defaultColor);
}

/** 创建一条描边折线 Shape（可含多段）。 */
export function strokeShape(polylines, opts = {}, defaultColor = '#0f0', name = '') {
  const lines = Array.isArray(polylines) && Array.isArray(polylines[0]) && typeof polylines[0][0] === 'number'
    ? [{ points: polylines, closed: false }]
    : polylines;
  return new Shape({
    name: name || pick(opts, 'name') || 'path',
    kind: 'paths',
    polylines: lines,
    style: styleFor(opts, defaultColor),
    meta: opts.meta,
  });
}

/** 创建一个闭合填充 Shape（无描边）。 */
export function fillShape(points, fill, opts = {}, name = 'fill') {
  const style = {
    ...baseStyle(opts, fill),
    color: 'none',
    fill: normalizeColor(fill),
    fillAlpha: num(pick(opts, 'fill_alpha', 'fillAlpha'), 0.3),
    linewidth: 0,
  };
  const shape = new Shape({
    name,
    kind: 'paths',
    polylines: [{ points, closed: true }],
    style,
  });
  return shape;
}

/** 带填充的 Shape：同一闭合路径先填后描。 */
export function filledShape(points, fill, opts = {}, defaultColor = '#0f0', name = 'filled') {
  const style = {
    ...fillStyle(opts, defaultColor),
    fill: normalizeColor(fill),
    fillAlpha: num(pick(opts, 'fill_alpha', 'fillAlpha'), 0.3),
  };
  const edge = pick(opts, 'edge_color', 'edgeColor');
  if (edge != null) style.color = normalizeColor(edge);
  const edgeWidth = pick(opts, 'edge_width', 'edgeWidth');
  if (edgeWidth != null) style.linewidth = num(edgeWidth, style.linewidth);
  return new Shape({
    name,
    kind: 'paths',
    polylines: [{ points, closed: true }],
    style,
    meta: opts.meta,
  });
}

export function pointShape(points, opts = {}, defaultColor = '#1f77b4') {
  const style = styleFor(opts, defaultColor);
  const size = pick(opts, 'size', 'markersize', 'markerSize');
  if (size != null) style.markersize = num(size, 6);
  if (!style.marker) style.marker = 'o';
  return shapePoints(points, {
    name: pick(opts, 'name') || 'dots',
    style,
    pointColors: pick(opts, 'pointColors', 'point_colors'),
  });
}

export function buildGroup(children, meta = {}) {
  const group = new Group({ name: meta.name || '' });
  if (children && children.length) group.add(...children.filter(Boolean));
  group.meta = { ...(group.meta || {}), ...meta };
  return group;
}

/**
 * 同时支持「按位置传参」和「选项对象」两种调用风格。
 *   optsFrom(['R', 'r'], [1, 1, { n: 4 }]) → { R: 1, r: 1, n: 4 }
 *   optsFrom(['R', 'r'], [{ R: 1, r: 1, n: 4 }]) → { R: 1, r: 1, n: 4 }
 */
export function optsFrom(names, args) {
  const out = {};
  let idx = 0;
  for (const a of args) {
    if (a && typeof a === 'object' && !Array.isArray(a)) {
      Object.assign(out, a);
    } else if (idx < names.length) {
      out[names[idx++]] = a;
    }
  }
  return out;
}

export function isCcw(direction = 'ccw') {
  const d = String(direction).toLowerCase();
  return !(d === 'cw' || d === 'clockwise' || d === 'clockwise' || d === 'inverse' || d === 'i');
}

/** 生成圆弧上的点（弧度制），与 Python arc 的采样规则一致。 */
export function sampleArc({ r = 1, a1, a2, rotation = 0, center = [0, 0], points = DEFAULT_POINTS, direction = 'ccw' }) {
  const n = Math.max(2, Math.floor(points));
  let t1 = a1;
  let t2 = a2;
  const out = [];
  if (isCcw(direction)) {
    while (t2 <= t1) t2 += TAU;
    for (let i = 0; i < n; i++) {
      const t = t1 + ((t2 - t1) * i) / (n - 1) + rotation;
      out.push([center[0] + r * Math.cos(t), center[1] + r * Math.sin(t)]);
    }
  } else {
    while (t1 <= t2) t1 += TAU;
    for (let i = 0; i < n; i++) {
      const t = t2 + ((t1 - t2) * i) / (n - 1) + rotation;
      out.push([center[0] + r * Math.cos(t), center[1] + r * Math.sin(t)]);
    }
  }
  return out;
}

/** 椭圆弧（弧度制），与 Python oval_arc 一致。 */
export function sampleOvalArc({ a = 2, b = 1, a1 = 0, a2 = Math.PI, angle = 0, center = [0, 0], points = DEFAULT_POINTS }) {
  const n = Math.max(2, Math.floor(points));
  const ca = Math.cos(angle);
  const sa = Math.sin(angle);
  const out = [];
  for (let i = 0; i < n; i++) {
    const t = a1 + ((a2 - a1) * i) / (n - 1);
    out.push([
      center[0] + a * Math.cos(t) * ca - b * Math.sin(t) * sa,
      center[1] + a * Math.cos(t) * sa + b * Math.sin(t) * ca,
    ]);
  }
  return out;
}

/** 将两条共享端点的弧合并为闭合多边形点列（用于填充花瓣）。 */
export function joinArcs(arc1, arc2) {
  const eps = 1e-9;
  const head = arc1;
  const tail = arc2;
  const d1 = (p, q) => (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2;
  // 选择衔接顺序：arc1 尾接 arc2 头 / arc1 尾接 arc2 尾 …
  if (d1(head[head.length - 1], tail[0]) < eps) return head.concat(tail.slice(1));
  if (d1(head[head.length - 1], tail[tail.length - 1]) < eps) return head.concat(tail.slice(0, -1).reverse());
  if (d1(head[0], tail[0]) < eps) return head.slice().reverse().concat(tail.slice(1));
  if (d1(head[0], tail[tail.length - 1]) < eps) return head.slice().reverse().concat(tail.slice(0, -1).reverse());
  return head.concat(tail);
}

/** 圆形采样点列。 */
export function circlePoints(radius = 1, center = [0, 0], points = DEFAULT_POINTS) {
  const n = Math.max(3, Math.floor(points));
  const out = [];
  for (let i = 0; i < n; i++) {
    const t = (TAU * i) / (n - 1);
    out.push([center[0] + radius * Math.cos(t), center[1] + radius * Math.sin(t)]);
  }
  return out;
}

/** 椭圆采样点列（含旋转）。 */
export function ellipsePoints(a = 2, b = 1, rotation = 0, center = [0, 0], points = DEFAULT_POINTS) {
  const n = Math.max(3, Math.floor(points));
  const ca = Math.cos(rotation);
  const sa = Math.sin(rotation);
  const out = [];
  for (let i = 0; i < n; i++) {
    const t = (TAU * i) / (n - 1);
    out.push([
      center[0] + a * Math.cos(t) * ca - b * Math.sin(t) * sa,
      center[1] + a * Math.cos(t) * sa + b * Math.sin(t) * ca,
    ]);
  }
  return out;
}

export function rotatePoint(point, theta) {
  const c = Math.cos(theta);
  const s = Math.sin(theta);
  return [point[0] * c - point[1] * s, point[0] * s + point[1] * c];
}

export function shiftPoints(points, dx, dy) {
  return points.map((p) => [p[0] + dx, p[1] + dy]);
}

export function uniqueSorted(values, { reverse = false, key = (v) => v } = {}) {
  const seen = new Map();
  for (const v of values) {
    const k = Math.round(Number(key(v)) * 1e12);
    if (!seen.has(k)) seen.set(k, v);
  }
  return Array.from(seen.values()).sort((p, q) => (key(p) - key(q)) * (reverse ? -1 : 1));
}