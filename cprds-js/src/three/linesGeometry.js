import { flattenShapes } from '../core/node.js';
import { parseColor } from '../core/color.js';

function rgbaOf(color) {
  const c = parseColor(color);
  return [c[0] / 255, c[1] / 255, c[2] / 255, c[3]];
}

/**
 * 把场景展开成 { positions, colors }（LineSegments 顶点格式，每段两个点）。
 * 纯数据，不依赖 three.js；适合大数据量合并绘制。
 */
export function sceneLineSegments(scene) {
  const positions = [];
  const colors = [];
  for (const item of flattenShapes(scene)) {
    if (item.kind !== 'paths') continue;
    const style = item.style || {};
    const baseOpacity = (item.opacity ?? 1) * (style.alpha ?? 1);
    for (const line of item.polylines) {
      const pts = line.points;
      if (!pts || pts.length < 2) continue;
      const [r, g, b, a] = rgbaOf(line.color ?? style.color ?? '#0f0');
      const alpha = baseOpacity * a;
      const count = line.closed ? pts.length : pts.length - 1;
      for (let i = 0; i < count; i++) {
        const p = pts[i];
        const q = pts[(i + 1) % pts.length];
        positions.push(p[0], p[1], p[2] ?? 0, q[0], q[1], q[2] ?? 0);
        colors.push(r, g, b, alpha, r, g, b, alpha);
      }
    }
  }
  return {
    positions: new Float32Array(positions),
    colors: new Float32Array(colors),
    segmentCount: positions.length / 6,
  };
}

/** 展开成折线列表，保留每段颜色与透明度。 */
export function sceneCurves(scene) {
  const curves = [];
  for (const item of flattenShapes(scene)) {
    const style = item.style || {};
    const opacity = (item.opacity ?? 1) * (style.alpha ?? 1);
    if (opacity <= 0.002) continue;
    if (item.kind === 'paths') {
      for (const line of item.polylines) {
        const [r, g, b, a] = rgbaOf(line.color ?? style.color ?? '#0f0');
        curves.push({
          kind: 'line',
          closed: !!line.closed,
          points: line.points,
          color: [r, g, b],
          opacity: opacity * a,
          linewidth: style.linewidth ?? 1,
          name: item.shape.name,
        });
      }
    } else if (item.kind === 'points') {
      for (let i = 0; i < item.points.length; i++) {
        const [r, g, b, a] = rgbaOf(
          item.pointColors && item.pointColors[i] != null ? item.pointColors[i] : style.color ?? '#1f77b4',
        );
        curves.push({
          kind: 'point',
          points: [item.points[i]],
          color: [r, g, b],
          opacity: opacity * a,
          size: style.markersize ?? 5,
          name: item.shape.name,
        });
      }
    }
  }
  return curves;
}