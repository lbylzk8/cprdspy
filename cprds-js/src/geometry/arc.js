import { DEFAULT_POINTS, buildGroup, isCcw, optsFrom, sampleArc, sampleOvalArc, strokeShape } from './_helpers.js';
import { deg2rad } from '../core/math.js';
import { num, pick, pointOf, useDegreeOf } from '../core/style.js';

const ARC_ARGS = ['r', 'angle1', 'angle2', 'rotation'];
const ARC_POINT_ARGS = ['center', 'point1', 'point2'];
const OVAL_ARC_ARGS = ['a', 'b', 'angle1', 'angle2', 'angle'];

function anglesOf(opts) {
  const useDegree = useDegreeOf(opts, true);
  const conv = (v) => (useDegree ? deg2rad(v) : v);
  return {
    a1: conv(num(pick(opts, 'angle1', 'start', 'a1'), 45)),
    a2: conv(num(pick(opts, 'angle2', 'end', 'a2'), 135)),
    rotation: conv(num(opts.rotation, 0)),
  };
}

/** 圆弧采样，返回点数组（世界坐标）。支持 arc(r, angle1, angle2, rotation, opts)。 */
export function arcPoints(...args) {
  const opts = optsFrom(ARC_ARGS, args);
  const { a1, a2, rotation } = anglesOf(opts);
  return sampleArc({
    r: num(opts.r ?? opts.radius, 1),
    a1,
    a2,
    rotation,
    center: pointOf(opts.center),
    points: num(opts.points, DEFAULT_POINTS),
    direction: pick(opts, 'direction') ?? 'ccw',
  });
}

/** 绘制一段圆弧（返回 Group）。 */
export function arc(...args) {
  const opts = optsFrom(ARC_ARGS, args);
  const pts = arcPoints(opts);
  const shape = strokeShape([pts], opts, '#0f0', 'arc');
  shape.meta = {
    ...shape.meta,
    type: 'arc',
    start: pts[0],
    end: pts[pts.length - 1],
    center: pointOf(opts.center),
    r: num(opts.r ?? opts.radius, 1),
  };
  return buildGroup([shape], { type: 'arc', name: 'arc' });
}

export function arcInverse(...args) {
  return arc({ ...optsFrom(ARC_ARGS, args), direction: 'cw' });
}

/** 弧上点列（不绘制），与 Python arc_dot 一致。 */
export function arcDot(...args) {
  return arcPoints({ ...optsFrom(ARC_ARGS, args), direction: 'ccw' });
}

/** 反向弧上点列（不绘制），与 Python arc_dot_inverse 一致。 */
export function arcDotInverse(...args) {
  return arcPoints({ ...optsFrom(ARC_ARGS, args), direction: 'cw' });
}

/** 通过两点计算圆弧点列（以 center 为圆心），与 Python arc_point 一致。 */
export function arcPointPoints(...args) {
  const opts = optsFrom(ARC_POINT_ARGS, args);
  const center = pointOf(opts.center);
  const p1 = pointOf(pick(opts, 'point1', 'p1'), [1, 0]);
  const p2 = pointOf(pick(opts, 'point2', 'p2'), [-1, 0]);
  const v1 = [p1[0] - center[0], p1[1] - center[1]];
  const v2 = [p2[0] - center[0], p2[1] - center[1]];
  const r1 = Math.hypot(v1[0], v1[1]);
  const r2 = Math.hypot(v2[0], v2[1]);
  if (r1 < 1e-12 || r2 < 1e-12) throw new Error('point1/point2 不应与 center 重合');
  const a1 = Math.atan2(v1[1], v1[0]);
  const a2 = Math.atan2(v2[1], v2[0]);
  return sampleArc({
    r: r1,
    a1,
    a2,
    rotation: 0,
    center,
    points: num(opts.points, DEFAULT_POINTS),
    direction: pick(opts, 'direction') ?? 'ccw',
  });
}

/** 通过两点绘制圆弧（以 center 为圆心），与 Python arc_point 一致。 */
export function arcPoint(...args) {
  const opts = optsFrom(ARC_POINT_ARGS, args);
  const center = pointOf(opts.center);
  const p1 = pointOf(pick(opts, 'point1', 'p1'), [1, 0]);
  const pts = arcPointPoints(opts);
  const r = Math.hypot(p1[0] - center[0], p1[1] - center[1]);
  const shape = strokeShape([pts], opts, '#0f0', 'arc-point');
  shape.meta = { ...shape.meta, type: 'arcPoint', r, start: pts[0], end: pts[pts.length - 1] };
  return buildGroup([shape], { type: 'arc', name: 'arc-point' });
}

export function arcPointInverse(...args) {
  return arcPoint({ ...optsFrom(ARC_POINT_ARGS, args), direction: 'cw' });
}

/** angle2 端点固定在 center，并绕原点旋转（与 Python arc_rotate 一致）。 */
export function arcRotate(...args) {
  const opts = optsFrom(ARC_ARGS, args);
  const useDegree = useDegreeOf(opts, true);
  const { a1, a2 } = anglesOf(opts);
  const rot = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const r = num(opts.r ?? opts.radius, 1);
  const center = pointOf(opts.center);
  const anchor = [center[0] - r * Math.cos(a2), center[1] - r * Math.sin(a2)];
  const pts = sampleArc({
    r,
    a1,
    a2,
    rotation: 0,
    center: anchor,
    points: num(opts.points, DEFAULT_POINTS),
    direction: pick(opts, 'direction') ?? 'ccw',
  }).map(([x, y]) => [x * Math.cos(rot) - y * Math.sin(rot), x * Math.sin(rot) + y * Math.cos(rot)]);
  const shape = strokeShape([pts], opts, '#0f0', 'arc-rotate');
  shape.meta = { ...shape.meta, type: 'arcRotate', rotation: rot, anchor };
  return buildGroup([shape], { type: 'arc', name: 'arc-rotate' });
}

export function ovalArcPoints(...args) {
  const opts = optsFrom(OVAL_ARC_ARGS, args);
  const useDegree = useDegreeOf(opts, true);
  const conv = (v) => (useDegree ? deg2rad(v) : v);
  return sampleOvalArc({
    a: num(opts.a, 2),
    b: num(opts.b, 1),
    a1: conv(num(pick(opts, 'angle1', 'start', 'a1'), 45)),
    a2: conv(num(pick(opts, 'angle2', 'end', 'a2'), 135)),
    angle: conv(num(opts.angle ?? opts.rotation, 0)),
    center: pointOf(opts.center),
    points: num(opts.points, DEFAULT_POINTS),
  });
}

/** 椭圆弧（返回 Group）。 */
export function ovalArc(...args) {
  const opts = optsFrom(OVAL_ARC_ARGS, args);
  const pts = ovalArcPoints(opts);
  const shape = strokeShape([pts], opts, '#0f0', 'oval-arc');
  shape.meta = { ...shape.meta, type: 'ovalArc', start: pts[0], end: pts[pts.length - 1] };
  return buildGroup([shape], { type: 'ovalArc', name: 'oval-arc' });
}

// ---- camelCase 别名（与 Python 名称一一对应） ----
export const arcPointData = arcPoints;
export { isCcw };