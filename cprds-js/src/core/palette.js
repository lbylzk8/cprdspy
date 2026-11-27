import { normalizeColor } from './color.js';

/** 判断是否为单个颜色：颜色字符串、{r,g,b}、或长度 3/4 的数值序列。 */
export function isSingleColor(value) {
  if (value == null) return false;
  if (typeof value === 'string') return true;
  if (Array.isArray(value) || value instanceof Float64Array || value instanceof Float32Array) {
    return (
      (value.length === 3 || value.length === 4) &&
      Array.from(value).every((c) => typeof c === 'number' && Number.isFinite(c))
    );
  }
  if (typeof value === 'object' && 'r' in value) return true;
  return false;
}

/**
 * 把颜色参数展开成 M×N 颜色矩阵（第 j 层第 i 瓣）。
 * 与 Python resolve_petal_colors 语义一致：
 *   单个颜色 → 全部同色
 *   一维调色板 → 按层循环
 *   二维矩阵 → 外层按层循环、内层按瓣循环
 */
export function resolveColorMatrix(value, M, N, fallback = '#0f0') {
  if (value == null) {
    return Array.from({ length: M }, () => Array.from({ length: N }, () => fallback));
  }
  if (isSingleColor(value)) {
    return Array.from({ length: M }, () => Array.from({ length: N }, () => value));
  }
  const seq = Array.from(value);
  if (!seq.length) {
    return Array.from({ length: M }, () => Array.from({ length: N }, () => fallback));
  }
  if (seq.every(isSingleColor)) {
    return Array.from({ length: M }, (_, j) => Array.from({ length: N }, () => seq[j % seq.length]));
  }
  return Array.from({ length: M }, (_, j) => {
    const row = Array.from(seq[j % seq.length] ?? []) ;
    if (!row.length) return Array.from({ length: N }, () => fallback);
    return Array.from({ length: N }, (_, i) => row[i % row.length]);
  });
}

/** 逐层逐瓣填充色：fillColors 优先，其次全局 fillColor，最后沿用花瓣色。 */
export function resolveFillMatrix(fillColors, fillColor, baseMatrix, M, N) {
  if (fillColors != null) {
    const m = resolveColorMatrix(fillColors, M, N, null);
    return m.map((row, j) => row.map((c, i) => c ?? baseMatrix[j][i]));
  }
  if (fillColor != null) {
    return Array.from({ length: M }, () => Array.from({ length: N }, () => fillColor));
  }
  return baseMatrix.map((row) => row.slice());
}

/** 按尺寸从大到小返回层索引（大花瓣先画）。 */
export function largeFirst(scales) {
  return scales.map((_, i) => i).sort((a, b) => scales[b] - scales[a]);
}

/** 统一解析成 canvas 颜色字符串（失败时回退）。 */
export function toColor(value, fallback = '#0f0') {
  return normalizeColor(value ?? fallback, fallback);
}