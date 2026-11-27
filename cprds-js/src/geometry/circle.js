import { DEFAULT_POINTS, buildGroup, circlePoints, ellipsePoints, filledShape, strokeShape } from './_helpers.js';
import { deg2rad } from '../core/math.js';
import { num, pick, pointOf, useDegreeOf } from '../core/style.js';
import { Shape } from '../core/node.js';
import { normalizeColor } from '../core/color.js';

function circleLayers(opts, { fill = false } = {}) {
  const radius = num(opts.radius ?? opts.r, 1);
  const center = pointOf(opts.center);
  const pts = circlePoints(radius, center, num(opts.points, DEFAULT_POINTS));
  const children = [];
  if (fill) {
    children.push(
      filledShape(
        pts,
        pick(opts, 'fill_color', 'fillColor') ?? pick(opts, 'edge_color', 'edgeColor') ?? pick(opts, 'color') ?? '#0F0',
        opts,
        '#0F0',
        'circle-fill'
      )
    );
  }
  const stroke = strokeShape([{ points: pts, closed: true }], opts, '#0F0', 'circle');
  stroke.meta = { ...stroke.meta, type: 'circle', radius, center };
  children.push(stroke);
  return buildGroup(children, { type: 'circle', name: 'circle', radius, center });
}

/** 圆。 */
export function circle(opts = {}) {
  return circleLayers(opts, { fill: false });
}

/** 带填充的圆。 */
export function circleFill(opts = {}) {
  return circleLayers(opts, { fill: true });
}

/** 通过圆心与圆上一点画圆。 */
export function circleP(opts = {}) {
  const center = pointOf(opts.center);
  const point = pointOf(pick(opts, 'point', 'p'), [1, 0]);
  const radius = Math.hypot(point[0] - center[0], point[1] - center[1]);
  return circle({ ...opts, radius, center, color: pick(opts, 'color') ?? 'b' });
}

export function ellipsePointsOf(opts = {}) {
  const useDegree = useDegreeOf(opts, true);
  return ellipsePoints(
    num(opts.a, 2),
    num(opts.b, 1),
    useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0),
    pointOf(opts.center),
    num(opts.points, DEFAULT_POINTS)
  );
}

/** 椭圆。 */
export function ellipse(opts = {}) {
  const pts = ellipsePointsOf(opts);
  const shape = strokeShape([{ points: pts, closed: true }], opts, '#0f0', 'ellipse');
  shape.meta = { ...shape.meta, type: 'ellipse', a: num(opts.a, 2), b: num(opts.b, 1) };
  return buildGroup([shape], { type: 'ellipse', name: 'ellipse' });
}

/** 带填充的椭圆。 */
export function ellipseFill(opts = {}) {
  const pts = ellipsePointsOf(opts);
  const fill = filledShape(
    pts,
    pick(opts, 'fill_color', 'fillColor') ?? pick(opts, 'edge_color', 'edgeColor') ?? pick(opts, 'color') ?? '#0f0',
    opts,
    '#0f0',
    'ellipse-fill'
  );
  return buildGroup([fill], { type: 'ellipse', name: 'ellipse-fill' });
}

function radiiOf(opts) {
  const n = Math.max(0, Math.floor(num(opts.n, 3)));
  const radius = num(opts.radius, 1);
  const param = num(opts.param, 0.5);
  const mode = String(pick(opts, 'mode') ?? 'arithmetic').toLowerCase();
  const direction = String(pick(opts, 'direction') ?? 'both').toLowerCase();
  const radii = [];
  if (mode.startsWith('a')) {
    const d = param;
    for (let i = 1; i <= n; i++) {
      if (direction === 'both' || direction === 'out' || direction === 'o') radii.push(radius + i * d);
      if (direction === 'both' || direction === 'in' || direction === 'i') radii.push(radius - i * d);
    }
  } else if (mode.startsWith('g')) {
    if (param === 0) throw new Error('ratio (param) 在等比模式下不能为 0');
    for (let i = 1; i <= n; i++) {
      if (direction === 'both' || direction === 'out' || direction === 'o') radii.push(radius * param ** i);
      if (direction === 'both' || direction === 'in' || direction === 'i') radii.push(radius / param ** i);
    }
  }
  radii.push(radius);
  return [...new Set(radii.filter((r) => r > 0))].sort((a, b) => a - b);
}

function centerMarker(opts) {
  if (pick(opts, 'show_center', 'showCenter') === false) return null;
  return new Shape({
    kind: 'points',
    points: [pointOf(opts.center)],
    style: {
      color: normalizeColor(pick(opts, 'color') ?? '#0F0'),
      marker: pick(opts, 'marker') ?? 'o',
      markersize: num(pick(opts, 'center_size', 'centerSize', 'markersize'), 5),
      alpha: num(opts.alpha, 1),
    },
    name: 'center',
  });
}

/** 同心圆（等差 / 等比）。 */
export function concentricCircles(opts = {}) {
  const radii = radiiOf(opts);
  const points = num(opts.points, DEFAULT_POINTS);
  const center = pointOf(opts.center);
  const shape = strokeShape(
    radii.map((r) => ({ points: circlePoints(r, center, points), closed: true })),
    opts,
    '#0F0',
    'concentric-circles'
  );
  shape.meta = { ...shape.meta, type: 'concentricCircles', radii };
  const children = [shape];
  const marker = centerMarker(opts);
  if (marker) children.push(marker);
  return buildGroup(children, { type: 'concentricCircles', name: 'concentric-circles', radii });
}

/** 同心圆（带填充，外层先填）。 */
export function concentricCirclesFill(opts = {}) {
  const radii = radiiOf(opts);
  const points = num(opts.points, DEFAULT_POINTS);
  const center = pointOf(opts.center);
  const fillColor =
    pick(opts, 'fill_color', 'fillColor') ?? pick(opts, 'edge_color', 'edgeColor') ?? pick(opts, 'color') ?? '#0F0';
  const children = radii
    .slice()
    .sort((a, b) => b - a)
    .map((r) =>
      filledShape(circlePoints(r, center, points), fillColor, { ...opts, linewidth: 0, alpha: 1 }, '#0F0', 'disc-fill')
    );
  children.push(
    strokeShape(
      radii.map((r) => ({ points: circlePoints(r, center, points), closed: true })),
      opts,
      '#0F0',
      'concentric-circles'
    )
  );
  const marker = centerMarker(opts);
  if (marker) children.push(marker);
  return buildGroup(children, { type: 'concentricCirclesFill', name: 'concentric-circles-fill', radii });
}

function ellipseSetOf(opts) {
  const n = Math.max(0, Math.floor(num(opts.n, 3)));
  const a0 = num(opts.a, 2);
  const b0 = num(opts.b, 1);
  const param = num(opts.param, 0.5);
  const mode = String(pick(opts, 'mode') ?? 'arithmetic').toLowerCase();
  const direction = String(pick(opts, 'direction') ?? 'both').toLowerCase();
  const pairs = [];
  if (mode.startsWith('a')) {
    const d = param;
    for (let i = 1; i <= n; i++) {
      if (direction === 'both' || direction === 'out' || direction === 'o') pairs.push([a0 + i * d, b0 + i * d]);
      if (direction === 'both' || direction === 'in' || direction === 'i') pairs.push([a0 - i * d, b0 - i * d]);
    }
  } else if (mode.startsWith('g')) {
    if (param === 0) throw new Error('ratio (param) 在等比模式下不能为 0');
    for (let i = 1; i <= n; i++) {
      if (direction === 'both' || direction === 'out' || direction === 'o') pairs.push([a0 * param ** i, b0 * param ** i]);
      if (direction === 'both' || direction === 'in' || direction === 'i') pairs.push([a0 / param ** i, b0 / param ** i]);
    }
  }
  pairs.push([a0, b0]);
  const seen = new Map();
  for (const [a, b] of pairs) {
    if (a > 0 && b > 0) seen.set(`${a.toFixed(12)}|${b.toFixed(12)}`, [a, b]);
  }
  return [...seen.values()].sort((p, q) => p[0] * p[1] - q[0] * q[1]);
}

function ellipseRotationOf(opts) {
  return useDegreeOf(opts, true) ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
}

/** 同心椭圆（等差 / 等比）。 */
export function concentricEllipse(opts = {}) {
  const pairs = ellipseSetOf(opts);
  const rot = ellipseRotationOf(opts);
  const center = pointOf(opts.center);
  const points = num(opts.points, DEFAULT_POINTS);
  const shape = strokeShape(
    pairs.map(([a, b]) => ({ points: ellipsePoints(a, b, rot, center, points), closed: true })),
    opts,
    '#0F0',
    'concentric-ellipses'
  );
  shape.meta = { ...shape.meta, type: 'concentricEllipse', pairs };
  const children = [shape];
  const marker = centerMarker(opts);
  if (marker) children.push(marker);
  return buildGroup(children, { type: 'concentricEllipse', name: 'concentric-ellipses', pairs });
}

/** 同心椭圆（带填充，外层先填）。 */
export function concentricEllipseFill(opts = {}) {
  const pairs = ellipseSetOf(opts);
  const rot = ellipseRotationOf(opts);
  const center = pointOf(opts.center);
  const points = num(opts.points, DEFAULT_POINTS);
  const fillColor =
    pick(opts, 'fill_color', 'fillColor') ?? pick(opts, 'edge_color', 'edgeColor') ?? pick(opts, 'color') ?? '#0F0';
  const children = pairs
    .slice()
    .sort((p, q) => q[0] * q[1] - p[0] * p[1])
    .map(([a, b]) =>
      filledShape(ellipsePoints(a, b, rot, center, points), fillColor, { ...opts, linewidth: 0, alpha: 1 }, '#0F0', 'oval-fill')
    );
  children.push(
    strokeShape(
      pairs.map(([a, b]) => ({ points: ellipsePoints(a, b, rot, center, points), closed: true })),
      opts,
      '#0F0',
      'concentric-ellipses'
    )
  );
  const marker = centerMarker(opts);
  if (marker) children.push(marker);
  return buildGroup(children, { type: 'concentricEllipseFill', name: 'concentric-ellipses-fill', pairs });
}

// ---- 兼容别名 ----
export const drawCircle = circle;
export const circleRadius = (opts) => circlePoints(num(opts.radius ?? opts.r, 1), pointOf(opts.center), num(opts.points, DEFAULT_POINTS));