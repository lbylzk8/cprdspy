import { flattenShapes } from '../core/node.js';
import { dashPattern } from '../core/style.js';
import { normalizeColor } from '../core/color.js';
import { clamp } from '../core/math.js';

const MARKER_KINDS = new Set(['o', 's', '^', 'v', 'd', 'x', '+', '.', '*']);

function isNone(color) {
  return color == null || color === 'none' || color === 'transparent';
}

function tracePolylines(ctx, polylines) {
  ctx.beginPath();
  for (const line of polylines) {
    const pts = line.points;
    if (!pts || pts.length === 0) continue;
    ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    if (line.closed) ctx.closePath();
  }
}

function markerPath(ctx, kind, cx, cy, size) {
  const r = size / 2;
  ctx.beginPath();
  switch (kind) {
    case 's':
      ctx.rect(cx - r, cy - r, size, size);
      break;
    case '^':
      ctx.moveTo(cx, cy - r * 1.15);
      ctx.lineTo(cx + r * 1.1, cy + r * 0.85);
      ctx.lineTo(cx - r * 1.1, cy + r * 0.85);
      ctx.closePath();
      break;
    case 'v':
      ctx.moveTo(cx, cy + r * 1.15);
      ctx.lineTo(cx + r * 1.1, cy - r * 0.85);
      ctx.lineTo(cx - r * 1.1, cy - r * 0.85);
      ctx.closePath();
      break;
    case 'd':
      ctx.moveTo(cx, cy - r * 1.2);
      ctx.lineTo(cx + r * 1.2, cy);
      ctx.lineTo(cx, cy + r * 1.2);
      ctx.lineTo(cx - r * 1.2, cy);
      ctx.closePath();
      break;
    case 'x':
      ctx.moveTo(cx - r, cy - r);
      ctx.lineTo(cx + r, cy + r);
      ctx.moveTo(cx + r, cy - r);
      ctx.lineTo(cx - r, cy + r);
      break;
    case '+':
      ctx.moveTo(cx - r, cy);
      ctx.lineTo(cx + r, cy);
      ctx.moveTo(cx, cy - r);
      ctx.lineTo(cx, cy + r);
      break;
    case '.':
      ctx.arc(cx, cy, Math.max(0.6, r * 0.45), 0, Math.PI * 2);
      break;
    case '*':
      for (let i = 0; i < 6; i++) {
        const a = (Math.PI * i) / 3;
        ctx.moveTo(cx - Math.cos(a) * r, cy - Math.sin(a) * r);
        ctx.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);
      }
      break;
    case 'o':
    default:
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
  }
}

function drawMarkers(ctx, points, style, viewport, dpr, pointColors = null) {
  const kind = MARKER_KINDS.has(style.marker) ? style.marker : 'o';
  const size = Math.max(0.5, style.markersize ?? 5);
  const every = Number(style.markerEvery) || 0;
  const face = normalizeColor(style.markerfacecolor ?? style.color ?? '#1f77b4');
  const edge = normalizeColor(style.markeredgecolor ?? '#000');
  const edgeWidth = Math.max(0, style.markeredgewidth ?? 1);
  const stroked = kind === 'x' || kind === '+' || kind === '*';

  ctx.save();
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  for (let i = 0; i < points.length; i++) {
    if (every > 0 && i % every !== 0) continue;
    if (every < 0 && i !== 0 && i !== points.length - 1) continue;
    const [sx, sy] = viewport.worldToScreen(points[i]);
    markerPath(ctx, kind, sx, sy, size);
    if (!stroked) {
      const color = pointColors && pointColors[i] != null ? normalizeColor(pointColors[i]) : face;
      if (!isNone(color)) {
        ctx.fillStyle = color;
        ctx.fill();
      }
    }
    if (stroked || edgeWidth > 0) {
      ctx.lineWidth = Math.max(0.01, edgeWidth);
      ctx.strokeStyle = isNone(edge) ? normalizeColor(edge, '#000') : edge;
      ctx.stroke();
    }
  }
  ctx.restore();
}

/**
 * 把一个场景绘制到 CanvasRenderingContext2D。
 * @param {CanvasRenderingContext2D} ctx
 * @param {import('../core/node.js').Scene|import('../core/node.js').Group} scene
 * @param {import('../core/viewport.js').Viewport} viewport
 * @param {{pixelRatio?:number, background?:string|null}} opts
 */
export function paintScene(ctx, scene, viewport, opts = {}) {
  const dpr = opts.pixelRatio ?? 1;
  const scale = viewport.scale;
  const canvas = ctx.canvas;

  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const background = opts.background ?? scene?.background ?? null;
  if (background && background !== 'transparent') {
    ctx.fillStyle = normalizeColor(background, '#000');
    ctx.fillRect(0, 0, canvas.width, canvas.height);
  } else {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
  }

  ctx.setTransform(dpr * scale, 0, 0, -dpr * scale, dpr * viewport.ox, dpr * viewport.oy);
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.miterLimit = 10;

  for (const item of flattenShapes(scene)) {
    const style = item.style || {};
    const opacity = clamp(item.opacity ?? 1, 0, 1);
    const baseAlpha = opacity * clamp(style.alpha ?? 1, 0, 1);
    if (baseAlpha <= 0.002) continue;

    if (item.kind === 'paths') {
      const polylines = item.polylines;
      if (!polylines || polylines.length === 0) continue;

      const fill = isNone(style.fill) ? null : normalizeColor(style.fill, null);
      if (fill) {
        const fillAlpha = baseAlpha * clamp(style.fillAlpha ?? 0.3, 0, 1);
        if (fillAlpha > 0.002) {
          ctx.save();
          ctx.globalAlpha = fillAlpha;
          if (style.glow) {
            ctx.shadowColor = normalizeColor(style.glow, '#fff');
            ctx.shadowBlur = Math.max(0, style.glowBlur ?? 12) * dpr;
          }
          tracePolylines(ctx, polylines);
          ctx.fillStyle = fill;
          ctx.fill('nonzero');
          ctx.restore();
        }
      }

      const linewidth = Math.max(0, style.linewidth ?? 1);
      if (linewidth > 0 && !isNone(style.color)) {
        ctx.save();
        ctx.globalAlpha = baseAlpha;
        if (style.glow) {
          ctx.shadowColor = normalizeColor(style.glow, '#fff');
          ctx.shadowBlur = Math.max(0, style.glowBlur ?? 12) * dpr;
        }
        ctx.lineWidth = Math.max(0.0001, linewidth / scale);
        ctx.lineCap = style.linecap ?? 'round';
        ctx.lineJoin = style.linejoin ?? 'round';
        const dash = dashPattern(style.linestyle, linewidth);
        ctx.setLineDash(dash ? dash.map((v) => v / scale) : []);
        for (const line of polylines) {
          const color = isNone(line.color) ? style.color : line.color;
          const grad = Array.isArray(line.colors) ? line.colors : null;
          if (grad) {
            for (let i = 1; i < line.points.length; i++) {
              ctx.beginPath();
              ctx.moveTo(line.points[i - 1][0], line.points[i - 1][1]);
              ctx.lineTo(line.points[i][0], line.points[i][1]);
              ctx.strokeStyle = normalizeColor(grad[Math.min(i - 1, grad.length - 1)], color);
              ctx.stroke();
            }
          } else {
            tracePolylines(ctx, [line]);
            ctx.strokeStyle = normalizeColor(color, '#0f0');
            ctx.stroke();
          }
        }
        ctx.restore();
      }

      if (style.marker) {
        ctx.save();
        ctx.globalAlpha = baseAlpha;
        const all = [];
        for (const line of polylines) {
          for (const p of line.points) all.push(p);
        }
        drawMarkers(ctx, all, style, viewport, dpr, item.pointColors);
        ctx.restore();
      }
    } else if (item.kind === 'points') {
      ctx.save();
      ctx.globalAlpha = baseAlpha;
      drawMarkers(ctx, item.points, style, viewport, dpr, item.pointColors);
      ctx.restore();
    }
  }

  ctx.restore();
}

export { drawMarkers, markerPath };