import { TAU } from '../core/constants.js';
import { deg2rad } from '../core/math.js';
import { num, pick } from '../core/style.js';
import { buildGroup, strokeShape } from '../geometry/_helpers.js';

/**
 * 单个花瓣的两段圆弧参数（与参考网页 getArcParams 一致）。
 * 返回 { arc1, arc2 }，每个弧包含 { cx, cy, r, t1, t2, rot }。
 */
export function petalArcs(R = 1, r = 1, n = 4, rotation = 0) {
  const alpha = TAU / n;
  const a = R * Math.sin(Math.PI / n);
  if (r < a - 1e-12) return null;
  const beta = Math.acos(Math.min(1, Math.max(-1, a / r)));
  const thetaArc = Math.PI / 2 - Math.PI / n + beta;

  const c1t = rotation + alpha / 2;
  const c2t = rotation - alpha / 2;
  return {
    arc1: {
      cx: R * Math.cos(c1t),
      cy: R * Math.sin(c1t),
      r,
      t1: Math.PI + alpha / 2,
      t2: Math.PI + alpha / 2 + thetaArc,
      rot: rotation,
    },
    arc2: {
      cx: R * Math.cos(c2t),
      cy: R * Math.sin(c2t),
      r,
      t1: Math.PI / 2 - beta,
      t2: Math.PI / 2 - beta + thetaArc,
      rot: rotation,
    },
  };
}

/** 生成多层花朵的全部圆弧（顺序：[花瓣0弧1, 花瓣0弧2, 花瓣1弧1, ...]）。 */
export function genAllArcs(opts = {}) {
  const R = num(opts.R, 1);
  const r = num(opts.r, 1);
  const n = Math.max(3, num(opts.n, 4));
  const N = Math.max(1, Math.floor(num(opts.N, 12)));
  const M = Math.max(1, Math.floor(num(opts.M, 1)));
  const rho = num(opts.rho ?? opts.ratio, 1);
  const arcs = [];
  for (let j = 1; j <= M; j++) {
    const Rj = R * rho ** (j - 1);
    const rj = r * rho ** (j - 1);
    for (let i = 0; i < N; i++) {
      const rot = (2 * i * Math.PI) / N + ((j - 1) * Math.PI) / N + Math.PI / 2;
      const pair = petalArcs(Rj, rj, n, rot);
      if (pair) {
        pair.arc1.layer = j;
        pair.arc1.idx = i;
        pair.arc2.layer = j;
        pair.arc2.idx = i;
        arcs.push(pair.arc1, pair.arc2);
      }
    }
  }
  return arcs;
}

/** 采样一段弧，返回点列。 */
export function arcPolyline(arc, samples = 100) {
  const n = Math.max(2, Math.floor(samples));
  const out = [];
  for (let i = 0; i < n; i++) {
    const s = i / (n - 1);
    const theta = arc.t1 + (arc.t2 - arc.t1) * s;
    out.push([arc.cx + arc.r * Math.cos(theta + arc.rot), arc.cy + arc.r * Math.sin(theta + arc.rot)]);
  }
  return out;
}

/** 花瓣追踪轮廓：每片花瓣 arc1（底→尖）+ arc2（尖→底）形成闭合回路。 */
export function petalTraceOutline(arcs, samplesPerArc = 100) {
  const outline = [];
  for (let i = 0; i < arcs.length; i += 2) {
    const arc1 = arcs[i];
    const arc2 = arcs[i + 1];
    outline.push(...arcPolyline(arc1, samplesPerArc));
    const back = arcPolyline(arc2, samplesPerArc);
    for (let j = back.length - 1; j >= 0; j--) outline.push(back[j]);
  }
  return outline;
}

/** 射线与圆弧交点（返回射线参数 t 列表）。 */
export function rayArcIntersect(theta, arc) {
  const cosT = Math.cos(theta);
  const sinT = Math.sin(theta);
  const b = arc.cx * cosT + arc.cy * sinT;
  const c = arc.cx * arc.cx + arc.cy * arc.cy - arc.r * arc.r;
  const disc = b * b - c;
  if (disc < 0) return [];
  const sqrtD = Math.sqrt(Math.max(0, disc));
  const results = [];
  for (const t of [b - sqrtD, b + sqrtD]) {
    if (t <= 1e-10) continue;
    const x = t * cosT;
    const y = t * sinT;
    let thetaLocal = Math.atan2(y - arc.cy, x - arc.cx) - arc.rot;
    while (thetaLocal < arc.t1 - 1e-10) thetaLocal += TAU;
    while (thetaLocal > arc.t1 + TAU + 1e-10) thetaLocal -= TAU;
    if (thetaLocal >= arc.t1 - 1e-10 && thetaLocal <= arc.t2 + 1e-10) results.push(t);
  }
  return results;
}

/** 解析轮廓：每个极角取所有弧交点的最大半径。 */
export function analyticalOutline(arcs, samples = 720) {
  const outline = [];
  for (let i = 0; i < samples; i++) {
    const theta = (TAU * i) / samples;
    let maxT = 0;
    for (const arc of arcs) {
      for (const t of rayArcIntersect(theta, arc)) {
        if (t > maxT) maxT = t;
      }
    }
    outline.push([maxT * Math.cos(theta), maxT * Math.sin(theta)]);
  }
  return outline;
}

/**
 * 花朵轮廓（返回 Group）：
 *   method='trace'     逐花瓣追踪（默认，适合 DFT）
 *   method='analytic'  射线-圆弧解析轮廓
 */
export function flowerOutline(opts = {}) {
  const arcs = genAllArcs(opts);
  const method = pick(opts, 'method') ?? 'trace';
  const outline =
    method === 'analytic'
      ? analyticalOutline(arcs, num(opts.samples, 720))
      : petalTraceOutline(arcs, num(opts.samplesPerArc ?? opts.samples, 100));
  const shape = strokeShape([{ points: outline, closed: true }], opts, '#00d4ff', 'flower-outline');
  shape.meta = { ...shape.meta, type: 'flowerOutline', arcs, method };
  const group = buildGroup([shape], { type: 'flowerOutline', name: 'flower-outline', arcs, outline, method });
  return group;
}

/** 生成圆弧集合的调试可视化（返回 Group，每个弧一条折线）。 */
export function arcsGroup(arcs, opts = {}) {
  const samples = num(opts.samples, 100);
  const shapes = [];
  const layerColors = pick(opts, 'layerColors') ?? ['#ff6bcb', '#00d4ff', '#7b2ff7', '#ffc832'];
  for (const arc of arcs) {
    const color = layerColors[(arc.layer - 1) % layerColors.length];
    shapes.push(
      strokeShape([arcPolyline(arc, samples)], { ...opts, color }, color, 'arc')
    );
  }
  return buildGroup(shapes, { type: 'arcs', name: 'arcs' });
}

export const computePetalTraceOutline = petalTraceOutline;
export const computeAnalyticalOutline = analyticalOutline;
export const getArcParams = petalArcs;