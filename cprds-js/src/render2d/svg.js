import { flattenShapes } from '../core/node.js';
import { dashPattern } from '../core/style.js';
import { normalizeColor } from '../core/color.js';

function pathData(line, X, Y) {
  const pts = line.points;
  if (!pts || pts.length === 0) return '';
  let d = `M${X(pts[0][0])} ${Y(pts[0][1])}`;
  for (let i = 1; i < pts.length; i++) d += `L${X(pts[i][0])} ${Y(pts[i][1])}`;
  if (line.closed) d += 'Z';
  return d;
}

/**
 * 把场景导出为静态 SVG 字符串（无外部依赖，可在浏览器或 Node 里用）。
 * 支持描边、填充、虚线、逐点颜色；marker 统一导出为圆点。
 */
export function toSVG(scene, opts = {}) {
  const width = Math.max(16, Math.round(opts.width ?? 800));
  const padding = Math.min(0.4, Math.max(0, opts.padding ?? 0.06));
  const bounds = opts.bounds ?? (typeof scene.bounds === 'function' ? scene.bounds() : scene);
  const bw = Math.max(bounds.maxX - bounds.minX, 1e-9);
  const bh = Math.max(bounds.maxY - bounds.minY, 1e-9);
  const height = Math.max(16, Math.round(opts.height ?? (width * bh) / bw));
  const scale = Math.min((width * (1 - 2 * padding)) / bw, (height * (1 - 2 * padding)) / bh);
  const ox = width / 2 - (scale * (bounds.minX + bounds.maxX)) / 2;
  const oy = height / 2 + (scale * (bounds.minY + bounds.maxY)) / 2;
  const X = (x) => +(x * scale + ox).toFixed(3);
  const Y = (y) => +(-y * scale + oy).toFixed(3);

  const parts = [
    `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">`,
  ];
  const background = opts.background ?? scene.background ?? null;
  if (background && background !== 'transparent') {
    parts.push(`<rect width="${width}" height="${height}" fill="${normalizeColor(background, '#000')}"/>`);
  }

  for (const item of flattenShapes(scene)) {
    const style = item.style || {};
    const opacity = (item.opacity ?? 1) * (style.alpha ?? 1);
    if (opacity <= 0.002) continue;

    if (item.kind === 'paths') {
      const polylines = item.polylines || [];
      if (style.fill && style.fill !== 'none' && style.fill !== 'transparent') {
        const d = polylines.map((line) => pathData(line, X, Y)).join(' ');
        const fillAlpha = (style.fillAlpha ?? 0.3) * opacity;
        parts.push(
          `<path d="${d}" fill="${normalizeColor(style.fill, '#0f0')}" fill-opacity="${+fillAlpha.toFixed(4)}" stroke="none"/>`,
        );
      }
      if (style.color !== 'none' && style.color !== 'transparent' && (style.linewidth ?? 1) > 0) {
        const dash = dashPattern(style.linestyle, style.linewidth ?? 1);
        const dashAttr = dash ? ` stroke-dasharray="${dash.map((v) => +v.toFixed(3)).join(' ')}"` : '';
        for (const line of polylines) {
          const d = pathData(line, X, Y);
          if (!d) continue;
          const color = normalizeColor(line.color ?? style.color, '#0f0');
          parts.push(
            `<path d="${d}" fill="none" stroke="${color}" stroke-width="${style.linewidth ?? 1}" stroke-linecap="${style.linecap ?? 'round'}" stroke-linejoin="${style.linejoin ?? 'round'}" stroke-opacity="${+opacity.toFixed(4)}"${dashAttr}/>`,
          );
        }
      }
    } else if (item.kind === 'points') {
      const size = style.markersize ?? 5;
      const color = normalizeColor(style.color ?? '#1f77b4');
      for (let i = 0; i < item.points.length; i++) {
        const p = item.points[i];
        const fill = item.pointColors && item.pointColors[i] != null
          ? normalizeColor(item.pointColors[i])
          : color;
        parts.push(
          `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="${+(size / 2).toFixed(2)}" fill="${fill}" fill-opacity="${+opacity.toFixed(4)}"/>`,
        );
      }
    }
  }

  parts.push('</svg>');
  return parts.join('\n');
}

/** 浏览器里触发下载（Node 下用 toSVG 返回的字符串自行落盘）。 */
export function downloadSVG(scene, filename = 'cprds.svg', opts = {}) {
  const svg = toSVG(scene, opts);
  if (typeof document === 'undefined') return svg;
  const blob = new Blob([svg], { type: 'image/svg+xml;charset=utf-8' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  return svg;
}