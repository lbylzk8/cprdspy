import { resolveSegmentColors } from '../core/coloring.js';
import { num, pick } from '../core/style.js';
import { Shape } from '../core/node.js';
import { DEFAULT_POINTS, buildGroup, optsFrom } from './_helpers.js';
import { dots, nDotsArrayPoints, nDotsPoints } from './dots.js';

/** 线段容器（对应 Python Lines），支持 + 拼接。 */
export class Lines {
  constructor() {
    this.segments = [];
  }

  addSegment(x1, y1, x2, y2) {
    this.segments.push([x1, y1, x2, y2]);
    return this;
  }

  static fromPoints(points, closed = false) {
    const lines = new Lines();
    const n = points.length;
    for (let i = 0; i < n - 1; i++) lines.addSegment(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1]);
    if (closed && n > 1) {
      lines.addSegment(points[n - 1][0], points[n - 1][1], points[0][0], points[0][1]);
    }
    return lines;
  }

  static allPairs(points) {
    const lines = new Lines();
    for (let i = 0; i < points.length; i++) {
      for (let j = i + 1; j < points.length; j++) {
        lines.addSegment(points[i][0], points[i][1], points[j][0], points[j][1]);
      }
    }
    return lines;
  }

  get length() {
    return this.segments.length;
  }

  add(other) {
    if (other instanceof Lines) this.segments.push(...other.segments);
    return this;
  }

  toGroup(opts = {}) {
    return linesToGroup(this, opts);
  }
}

function pointsOf(value) {
  if (Array.isArray(value)) return value.map((p) => [Number(p[0]), Number(p[1])]);
  if (value && Array.isArray(value.points)) return value.points.map((p) => [Number(p[0]), Number(p[1])]);
  if (value && value.meta && Array.isArray(value.meta.points)) return value.meta.points;
  return [];
}

function linesToGroup(lines, opts = {}) {
  const segments = lines.segments;
  const colors = resolveSegmentColors(segments, {
    colorBy: pick(opts, 'color_by', 'colorBy'),
    color: pick(opts, 'color'),
    cmap: pick(opts, 'cmap'),
  });
  const shape = new Shape({
    name: pick(opts, 'name') ?? 'lines',
    kind: 'paths',
    polylines: segments.map(([x1, y1, x2, y2], i) => ({
      points: [
        [x1, y1],
        [x2, y2],
      ],
      closed: false,
      color: colors ? colors[i] : undefined,
    })),
    style: {
      color: pick(opts, 'color') ?? '#0f0',
      alpha: num(pick(opts, 'alpha'), 1),
      linewidth: num(pick(opts, 'linewidth', 'lineWidth'), 1),
      linestyle: pick(opts, 'linestyle', 'lineStyle') ?? '-',
      linecap: pick(opts, 'linecap') ?? 'round',
      marker: null,
      glow: pick(opts, 'glow') ?? null,
    },
  });
  shape.meta = { ...(opts.meta || {}), type: 'lines', segments };
  return buildGroup([shape], { type: 'lines', name: 'lines', segments });
}

/** 依次连接点，生成折线/闭合多边形。 */
export function connect(value, opts = {}) {
  const pts = pointsOf(value);
  return linesToGroup(Lines.fromPoints(pts, opts.closed ?? true), opts);
}

/** 两两连接所有点（全连接图）。 */
export function connectAll(value, opts = {}) {
  const pts = pointsOf(value);
  return linesToGroup(Lines.allPairs(pts), opts);
}

/** 多层正 n 边形（每层闭合）。 */
export function multiPolygon(...args) {
  const opts = optsFrom(['n', 'm', 'R', 'a', 'b', 'p', 'q', 'rotation', 'd_rotation', 'shape', 'direction', 'center'], args);
  const pts = nDotsArrayPoints(opts);
  const n = Math.max(3, Math.floor(num(opts.n, 6)));
  const lines = new Lines();
  for (let start = 0; start + n <= pts.length; start += n) {
    lines.add(Lines.fromPoints(pts.slice(start, start + n), true));
  }
  return linesToGroup(lines, opts);
}

/** 类梅塔特隆立方体：m 层半径 1..m 的圆上 n 等分点全连接。 */
export function metatronCube(...args) {
  const opts = optsFrom(['n', 'm', 'rotation', 'center'], args);
  const n = Math.max(3, Math.floor(num(opts.n, 6)));
  const m = Math.max(1, Math.floor(num(opts.m, 3)));
  const center = pick(opts, 'center') ?? [0, 0];
  const rot = num(opts.rotation, 0);
  const pts = [];
  for (let i = 0; i < m; i++) {
    pts.push(...nDotsPoints({ n, R: i + 1, rotation: rot, use_degree: false, center }));
  }
  return linesToGroup(Lines.allPairs(pts), opts);
}

/** 水晶立方体：点阵全连接。 */
export function krystalCube(...args) {
  const opts = optsFrom(['n', 'm', 'rotation', 'direction', 'center'], args);
  if (opts.d_rotation == null && opts.dRotation == null) {
    opts.d_rotation = 180 / Math.max(3, Math.floor(num(opts.n, 6)));
  }
  return linesToGroup(Lines.allPairs(nDotsArrayPoints(opts)), opts);
}

/** 卍字螺旋点（raw 数组）。 */
export function swastikaPoints(opts = {}) {
  const n = Math.max(1, Math.floor(num(opts.n, 3)));
  const R = num(opts.R, 1);
  const rotation = num(opts.rotation, 0);
  const pts = [];
  for (let i = 0; i < n; i++) {
    const a = (i * Math.PI) / 4 + rotation;
    const r = R * Math.SQRT2 ** i;
    pts.push([r * Math.cos(a), r * Math.sin(a)]);
  }
  return pts;
}

/** 卍字螺旋点集（对应 Python swastika 返回的 Dots）。 */
export function swastika(...args) {
  const opts = optsFrom(['n', 'R', 'rotation'], args);
  return dots(swastikaPoints(opts), opts);
}

function swastikaLinesRaw(opts) {
  const n = Math.max(2, Math.floor(num(opts.n, 3)));
  const R = num(opts.R, 1);
  const rotation = num(opts.rotation, 0);
  const lines = new Lines();

  const spoke = (r, a) => {
    lines.addSegment(r * Math.cos(a), r * Math.sin(a), 0, 0);
  };

  if (n === 2) {
    for (let i = 0; i < 4; i++) spoke(R, (i * Math.PI) / 2 + rotation);
  } else if (n % 2 === 1) {
    const r1 = R * Math.SQRT2 ** (n - 3);
    const r2 = R * Math.SQRT2 ** (n - 2);
    for (let i = 0; i < 4; i++) {
      spoke(r1, (i * Math.PI) / 2 + rotation);
      spoke(r2, (i * Math.PI) / 2 + Math.PI / 4 + rotation);
    }
  } else {
    const r1 = R * Math.SQRT2 ** (n - 2);
    const r2 = R * Math.SQRT2 ** (n - 3);
    for (let i = 0; i < 4; i++) {
      spoke(r1, (i * Math.PI) / 2 + rotation);
      spoke(r2, (i * Math.PI) / 2 + Math.PI / 4 + rotation);
    }
  }

  for (let i = 0; i < 4; i++) {
    lines.add(Lines.fromPoints(swastikaPoints({ n, R, rotation: i * (Math.PI / 2) + rotation }), false));
  }
  return lines;
}

/** 卍字图案：中心辐条 + 4 条螺旋臂。 */
export function swastikaLines(...args) {
  const opts = optsFrom(['n', 'R', 'rotation'], args);
  return linesToGroup(swastikaLinesRaw(opts), opts);
}

/** 多个旋转卍字图案（对应 Python draw_swastikas）。 */
export function swastikas(...args) {
  const opts = optsFrom(['n', 'R', 'm'], args);
  const m = Math.max(1, Math.floor(num(opts.m, 4)));
  const rotation = num(opts.rotation, 0);
  const lines = new Lines();
  for (let i = 0; i < m; i++) {
    lines.add(swastikaLinesRaw({ ...opts, rotation: (i * Math.PI) / m + rotation }));
  }
  return linesToGroup(lines, opts);
}

// ---- 连线辅助（兼容 Python 旧版 API） ----
export function nPoints(N, R = 1, theta = 0) {
  return nDotsPoints({ n: N, R, rotation: theta });
}

export function connectInOrder(points, color = 'g') {
  const style = typeof color === 'string' ? { color } : color ?? {};
  return connect(points, { ...style, closed: false });
}

export function connectWithPoints(points, colorp = 'b', colorl = 'g') {
  const pointStyle = typeof colorp === 'string' ? { color: colorp } : colorp ?? {};
  const lineStyle = typeof colorl === 'string' ? { color: colorl } : colorl ?? {};
  const pointGroup = dots(points, pointStyle);
  const lineGroup = connect(points, { ...lineStyle, closed: true });
  return buildGroup([...pointGroup.children, ...lineGroup.children], {
    type: 'connectWithPoints',
    name: 'connect-with-points',
  });
}

export function connectAllWithPoints(points, colorp = 'b', colorl = 'g') {
  const pointStyle = typeof colorp === 'string' ? { color: colorp } : colorp ?? {};
  const lineStyle = typeof colorl === 'string' ? { color: colorl } : colorl ?? {};
  const pointGroup = dots(points, pointStyle);
  const lineGroup = connectAll(points, lineStyle);
  return buildGroup([...pointGroup.children, ...lineGroup.children], {
    type: 'connectAllWithPoints',
    name: 'connect-all-with-points',
  });
}

export function connectLikeMetatron(n, m, color = 'b', theta = 0) {
  return metatronCube({ n, m, color, rotation: theta });
}

// Python 的 Lines 绘制包装在 JS 中统一由渲染器完成
export const drawLines = (lines, opts = {}) => (lines instanceof Lines ? lines.toGroup(opts) : lines);

// draw_* 系列在 JS 中就是几何函数本身（样式通过 opts 传入）
export const drawMultiPolygon = multiPolygon;
export const drawMetatronCube = metatronCube;
export const drawKrystalCube = krystalCube;
export const drawSwastika = swastikaLines;
export const drawSwastikas = swastikas;