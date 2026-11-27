import { colorAt, normalizeValues } from './colormap.js';
import { normalizeColor } from './color.js';
import { isSingleColor } from './palette.js';

/** 将 colorBy 缩写解析为全名（支持前缀匹配）。 */
export function resolveColorBy(by, allowed = ['index', 'angle', 'radius', 'x', 'y']) {
  if (by == null) return null;
  const s = String(by).toLowerCase().trim();
  if (!s) throw new Error('colorBy 不能为空字符串');
  for (const name of allowed) {
    if (name.startsWith(s)) return name;
  }
  throw new Error(`不支持的 colorBy: ${by}，可选 ${allowed.join(' / ')}`);
}

/** 按维度计算每个点的数值。 */
export function pointMeasures(points, by) {
  switch (by) {
    case 'index':
      return points.map((_, i) => i);
    case 'angle':
      return points.map(([x, y]) => Math.atan2(y, x));
    case 'radius':
      return points.map(([x, y]) => Math.hypot(x, y));
    case 'x':
      return points.map(([x]) => x);
    case 'y':
      return points.map(([, y]) => y);
    default:
      return points.map((_, i) => i);
  }
}

/** 按维度计算每段线的数值。 */
export function segmentMeasures(segments, by) {
  switch (by) {
    case 'index':
      return segments.map((_, i) => i);
    case 'angle':
      return segments.map(([x1, y1, x2, y2]) => Math.atan2(y2 - y1, x2 - x1));
    case 'length':
      return segments.map(([x1, y1, x2, y2]) => Math.hypot(x2 - x1, y2 - y1));
    case 'x':
      return segments.map(([x1, , x2]) => (x1 + x2) / 2);
    case 'y':
      return segments.map(([, y1, , y2]) => (y1 + y2) / 2);
    default:
      return segments.map((_, i) => i);
  }
}

function mapValues(values, cmap) {
  return normalizeValues(values).map((t) => colorAt(cmap || 'viridis', t));
}

/**
 * 解析点颜色。
 * 返回 string[]（逐点颜色）或 null（使用统一 color）。
 */
export function resolvePointColors(points, opts = {}) {
  const colorBy = resolveColorBy(opts.colorBy ?? opts.color_by, ['index', 'angle', 'radius', 'x', 'y']);
  if (colorBy) return mapValues(pointMeasures(points, colorBy), opts.cmap);

  const color = opts.color;
  if (color != null && !isSingleColor(color)) {
    const seq = Array.from(color);
    if (seq.every((c) => typeof c === 'string' || (c && typeof c === 'object' && 'r' in c))) {
      return seq.map((c) => normalizeColor(c));
    }
    return mapValues(seq.map(Number), opts.cmap);
  }
  return null;
}

/**
 * 解析线段颜色（每段一个颜色，或每段顶点渐变）。
 * 返回 string[] 或 null（统一 color）。
 */
export function resolveSegmentColors(segments, opts = {}) {
  const colorBy = resolveColorBy(opts.colorBy ?? opts.color_by, ['index', 'angle', 'length', 'x', 'y']);
  if (colorBy) return mapValues(segmentMeasures(segments, colorBy), opts.cmap);

  const color = opts.color;
  if (color != null && !isSingleColor(color)) {
    const seq = Array.from(color);
    if (seq.every((c) => typeof c === 'string' || (c && typeof c === 'object' && 'r' in c))) {
      return seq.map((c) => normalizeColor(c));
    }
    return mapValues(seq.map(Number), opts.cmap);
  }
  return null;
}