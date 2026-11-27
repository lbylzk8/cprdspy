import { TAU } from '../core/constants.js';
import { deg2rad } from '../core/math.js';
import { num, pick, useDegreeOf } from '../core/style.js';
import { buildGroup, optsFrom, strokeShape } from './_helpers.js';

export function logSpiralPoints(opts = {}) {
  const n = Math.max(2, num(opts.n, 4));
  const a = num(opts.a, 1);
  const b = num(opts.b, 1);
  const cyc = num(opts.cyc, 0.5);
  const theta = num(opts.theta, 0);
  const rotation = num(opts.rotation, 0);
  const direction = String(pick(opts, 'direction') ?? 'both');
  const count = Math.max(2, Math.floor(num(opts.points, 512)));
  if (!['both', 'in', 'out'].includes(direction)) throw new Error("direction 必须是 'both' / 'in' / 'out'");
  const t0 = direction === 'both' ? -cyc * TAU : 0;
  const t1 = direction === 'both' ? cyc * TAU : direction === 'out' ? cyc * TAU : -cyc * TAU;
  const base = Math.cos(Math.PI / n);
  const pts = [];
  for (let i = 0; i < count; i++) {
    const t = t0 + ((t1 - t0) * i) / (count - 1);
    const r = base ** ((-n * t) / Math.PI);
    const ang = t + theta + rotation;
    pts.push([a * r * Math.cos(ang), b * r * Math.sin(ang)]);
  }
  return pts;
}

/** 广义对数螺线。 */
export function logSpiral(...args) {
  const opts = optsFrom(['n', 'a', 'b', 'cyc'], args);
  const useDegree = useDegreeOf(opts, true);
  const conv = (v) => (useDegree ? deg2rad(num(v, 0)) : num(v, 0));
  const pts = logSpiralPoints({
    ...opts,
    theta: conv(pick(opts, 'theta') ?? 0),
    rotation: conv(pick(opts, 'rotation') ?? 0),
  });
  const shape = strokeShape([pts], opts, 'b', 'log-spiral');
  shape.meta = { ...shape.meta, type: 'logSpiral', n: num(opts.n, 4) };
  return buildGroup([shape], { type: 'logSpiral', name: 'log-spiral' });
}

/** n 边形螺旋（2N 条对称螺线）。 */
export function nSpiral(...args) {
  const opts = optsFrom(['n', 'a', 'N', 'cyc'], args);
  const N = Math.max(1, Math.floor(num(opts.N, 4)));
  const useDegree = useDegreeOf(opts, true);
  const theta = useDegree ? deg2rad(num(opts.theta, 0)) : num(opts.theta, 0);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const children = [];
  for (let i = 0; i < N; i++) {
    const ang = (i * TAU) / N;
    children.push(strokeShape([logSpiralPoints({ ...opts, theta: theta + ang, rotation })], opts, 'b', 'spiral'));
    children.push(strokeShape([logSpiralPoints({ ...opts, theta: -theta + ang, rotation: -rotation })], opts, 'b', 'spiral'));
  }
  return buildGroup(children, { type: 'nSpiral', name: 'n-spiral', N });
}

/** 多头 n 边形螺旋（x 方向镜像）。 */
export function nSpirals(...args) {
  const opts = optsFrom(['n', 'N', 'cyc'], args);
  const N = Math.max(1, Math.floor(num(opts.N, 4)));
  const useDegree = useDegreeOf(opts, true);
  const theta = useDegree ? deg2rad(num(opts.theta, 0)) : num(opts.theta, 0);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const children = [];
  for (let i = 0; i < N; i++) {
    const ang = (i * TAU) / N;
    children.push(strokeShape([logSpiralPoints({ ...opts, a: 1, theta: theta + ang, rotation })], opts, 'b', 'spiral'));
    children.push(strokeShape([logSpiralPoints({ ...opts, a: -1, theta: -theta + ang, rotation: -rotation })], opts, 'b', 'spiral'));
  }
  return buildGroup(children, { type: 'nSpirals', name: 'n-spirals', N });
}

/** 马蹄莲花瓣（一对镜像螺线）。 */
export function callaPetal(...args) {
  const opts = optsFrom(['n', 'a', 'cyc', 'theta'], args);
  const useDegree = useDegreeOf(opts, true);
  const theta = useDegree ? deg2rad(num(opts.theta, 0)) : num(opts.theta, 0);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const a = num(opts.a, 1);
  const children = [
    strokeShape([logSpiralPoints({ ...opts, a, theta, rotation })], opts, 'b', 'calla-arm'),
    strokeShape([logSpiralPoints({ ...opts, a: -a, theta: -theta, rotation: -rotation })], opts, 'b', 'calla-arm'),
  ];
  return buildGroup(children, { type: 'callaPetal', name: 'calla-petal' });
}

/** 完整马蹄莲。 */
export function calla(...args) {
  const opts = optsFrom(['n', 'a', 'cyc', 'N'], args);
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const useDegree = useDegreeOf(opts, true);
  const theta = useDegree ? deg2rad(num(opts.theta, 0)) : num(opts.theta, 0);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const colors = pick(opts, 'colors') ?? ['r', 'g', 'b', 'r', 'g', 'b', 'r', 'g', 'b', 'r', 'g', 'b'];
  const children = [];
  for (let i = 0; i < N; i++) {
    const color = Array.isArray(colors) ? colors[i % colors.length] : colors;
    children.push(callaPetal({ ...opts, theta: theta + (i * TAU) / N, rotation, color }));
  }
  return buildGroup(children, { type: 'calla', name: 'calla', N });
}