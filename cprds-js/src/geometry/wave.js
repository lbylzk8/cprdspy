import { TAU } from '../core/constants.js';
import { deg2rad } from '../core/math.js';
import { num, pick, pointOf, useDegreeOf } from '../core/style.js';
import { buildGroup, optsFrom } from './_helpers.js';
import { concentricCircles, concentricCirclesFill } from './circle.js';

function placeCenters(opts) {
  const P = Math.max(0, Math.floor(num(opts.P, 12)));
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const center = pointOf(opts.center);
  const out = [];
  for (let i = 0; i <= P; i++) {
    const ang = (i * TAU) / P + Math.PI / 2 + rotation;
    out.push([center[0] + Math.cos(ang), center[1] + Math.sin(ang)]);
  }
  return out;
}

function waveCore(opts, mode, fill) {
  const centers = placeCenters(opts);
  const children = [];
  const fn = fill ? concentricCirclesFill : concentricCircles;
  for (const center of centers) {
    children.push(
      fn({
        center,
        n: num(opts.F, 3),
        radius: num(opts.R, 1),
        param: num(opts.A, 1),
        mode,
        direction: pick(opts, 'direction') ?? 'both',
        color: pick(opts, 'color') ?? '#0f0',
        alpha: num(opts.alpha, 1),
        points: num(opts.points, 200),
        linestyle: pick(opts, 'linestyle') ?? '-',
        linewidth: num(opts.linewidth, 1),
        marker: pick(opts, 'marker') ?? 'o',
        show_center: pick(opts, 'show_center', 'showCenter') ?? true,
        fill_color: pick(opts, 'fill_color', 'fillColor'),
        fill_alpha: pick(opts, 'fill_alpha', 'fillAlpha'),
        edge_color: pick(opts, 'edge_color', 'edgeColor'),
        edge_width: pick(opts, 'edge_width', 'edgeWidth'),
        edge_style: pick(opts, 'edge_style', 'edgeStyle'),
      })
    );
  }
  return children;
}

/** 等差波形。 */
export function waveAri(...args) {
  const opts = optsFrom(['A', 'F', 'P', 'rotation'], args);
  return buildGroup(waveCore(opts, 'arithmetic', false), { type: 'wave', name: 'wave-ari' });
}

/** 等比波形。 */
export function waveGeo(...args) {
  const opts = optsFrom(['A', 'F', 'P', 'rotation'], args);
  return buildGroup(waveCore(opts, 'geometric', false), { type: 'wave', name: 'wave-geo' });
}

/** 统一波形（默认等比）。 */
export function wave(...args) {
  const opts = optsFrom(['A', 'F', 'P', 'rotation'], args);
  const mode = String(pick(opts, 'mode') ?? 'geometric');
  return buildGroup(waveCore(opts, mode, false), { type: 'wave', name: 'wave' });
}

/** 波形之波形：在每个波形圆位置递归放置一个小波形。 */
export function waveWave(...args) {
  const opts = optsFrom(['A', 'F', 'P', 'rotation'], args);
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const centers = placeCenters(opts);
  const mode = String(pick(opts, 'mode') ?? 'geometric');
  const children = [];
  for (const center of centers) {
    children.push(
      wave({
        A: num(opts.A, 1),
        F: num(opts.F, 3),
        P: num(opts.P, 12),
        rotation,
        use_degree: false,
        mode,
        direction: pick(opts, 'direction') ?? 'both',
        color: pick(opts, 'color') ?? '#0f0',
        alpha: num(opts.alpha, 1),
        R: num(opts.R, 1),
        center,
        points: num(opts.points, 200),
        linestyle: pick(opts, 'linestyle') ?? '-',
        linewidth: num(opts.linewidth, 1),
        show_center: pick(opts, 'show_center', 'showCenter') ?? true,
      })
    );
  }
  return buildGroup(children, { type: 'waveWave', name: 'wave-wave' });
}

// ---- 填充版本 ----
export function waveAriFill(...args) {
  const opts = optsFrom(['A', 'F', 'P', 'rotation'], args);
  return buildGroup(waveCore(opts, 'arithmetic', true), { type: 'waveFill', name: 'wave-ari-fill' });
}

export function waveGeoFill(...args) {
  const opts = optsFrom(['A', 'F', 'P', 'rotation'], args);
  return buildGroup(waveCore(opts, 'geometric', true), { type: 'waveFill', name: 'wave-geo-fill' });
}

export function waveFill(...args) {
  const opts = optsFrom(['A', 'F', 'P', 'rotation'], args);
  const mode = String(pick(opts, 'mode') ?? 'geometric');
  return buildGroup(waveCore(opts, mode, true), { type: 'waveFill', name: 'wave-fill' });
}

export function waveWaveFill(...args) {
  const opts = optsFrom(['A', 'F', 'P', 'rotation'], args);
  const useDegree = useDegreeOf(opts, true);
  const rotation = useDegree ? deg2rad(num(opts.rotation, 0)) : num(opts.rotation, 0);
  const centers = placeCenters(opts);
  const mode = String(pick(opts, 'mode') ?? 'geometric');
  const children = [];
  for (const center of centers) {
    children.push(
      waveFill({
        ...opts,
        rotation,
        use_degree: false,
        mode,
        center,
      })
    );
  }
  return buildGroup(children, { type: 'waveWaveFill', name: 'wave-wave-fill' });
}