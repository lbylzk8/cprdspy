import { normalizeColor } from './color.js';

export function pick(obj, ...names) {
  for (const name of names) {
    if (name && obj && obj[name] !== undefined && obj[name] !== null) return obj[name];
  }
  return undefined;
}

export function num(value, fallback = 0) {
  const n = Number(value);
  return Number.isFinite(n) ? n : fallback;
}

export function pointOf(value, fallback = [0, 0]) {
  if (!value) return fallback.slice();
  if (Array.isArray(value) && value.length >= 2) return [num(value[0]), num(value[1])];
  if (typeof value === 'object' && value.x != null) return [num(value.x), num(value.y)];
  return fallback.slice();
}

export function baseStyle(opts = {}, defaultColor = '#0f0') {
  const color = normalizeColor(pick(opts, 'color', 'stroke', 'edge_color', 'edgeColor') ?? defaultColor, defaultColor);
  return {
    color,
    alpha: num(pick(opts, 'alpha', 'opacity'), 1),
    linewidth: num(pick(opts, 'linewidth', 'lineWidth', 'edge_width', 'edgeWidth'), 1),
    linestyle: pick(opts, 'linestyle', 'lineStyle', 'edge_style', 'edgeStyle') ?? '-',
    linecap: pick(opts, 'linecap', 'lineCap') ?? 'round',
    linejoin: pick(opts, 'linejoin', 'lineJoin') ?? 'round',
    marker: pick(opts, 'marker') ?? null,
    markersize: num(pick(opts, 'markersize', 'markerSize'), 5),
    markerfacecolor: normalizeColor(pick(opts, 'markerfacecolor', 'markerFaceColor') ?? color),
    markeredgecolor: normalizeColor(pick(opts, 'markeredgecolor', 'markerEdgeColor') ?? color),
    markeredgewidth: num(pick(opts, 'markeredgewidth', 'markerEdgeWidth'), 1),
    markerEvery: num(pick(opts, 'markerEvery'), 0),
    glow: pick(opts, 'glow', 'shadowColor') ?? null,
    glowBlur: num(pick(opts, 'glowBlur', 'shadowBlur'), 12),
    label: pick(opts, 'label') ?? null,
  };
}

export function fillStyle(opts = {}, defaultColor = '#0f0') {
  const style = baseStyle(opts, defaultColor);
  const fillColor = pick(opts, 'fill_color', 'fillColor', 'fillColorValue');
  const edgeColor = pick(opts, 'edge_color', 'edgeColor');
  style.fill = normalizeColor(fillColor ?? edgeColor ?? style.color);
  style.fillAlpha = num(pick(opts, 'fill_alpha', 'fillAlpha'), 0.3);
  if (edgeColor != null) style.color = normalizeColor(edgeColor);
  return style;
}

export function styleOf(opts = {}, defaultColor = '#0f0') {
  return baseStyle(opts, defaultColor);
}

export function useDegreeOf(opts = {}, fallback = true) {
  const v = pick(opts, 'use_degree', 'useDegree');
  return v === undefined ? fallback : !!v;
}

export function directionOf(opts = {}, fallback = 'ccw') {
  return pick(opts, 'direction') ?? fallback;
}

export function dashPattern(linestyle, linewidth = 1) {
  if (Array.isArray(linestyle)) return linestyle.map((v) => num(v, 0) * linewidth);
  switch (linestyle) {
    case '--':
    case 'dashed':
      return [6 * linewidth, 4 * linewidth];
    case ':':
    case 'dotted':
      return [1.5 * linewidth, 3.5 * linewidth];
    case '-.':
    case 'dashdot':
      return [6 * linewidth, 3 * linewidth, 1.5 * linewidth, 3 * linewidth];
    default:
      return null;
  }
}

export function mergeStyle(base, extra) {
  return { ...base, ...(extra || {}) };
}