import { normalizeBounds } from './math.js';

export class Viewport {
  constructor(opts = {}) {
    this.width = opts.width ?? 1;
    this.height = opts.height ?? 1;
    this.padding = opts.padding ?? 0.08;
    this.scale = opts.scale ?? 1;
    this.ox = opts.ox ?? this.width / 2;
    this.oy = opts.oy ?? this.height / 2;
    this.bounds = null;
    this.minExtent = opts.minExtent ?? 1e-3;
  }

  setSize(width, height) {
    this.width = Math.max(1, width);
    this.height = Math.max(1, height);
    return this;
  }

  fit(bounds, padding = this.padding) {
    const b = normalizeBounds(bounds, this.minExtent);
    this.bounds = b;
    const pad = Math.max(0, Math.min(0.45, padding));
    const availW = this.width * (1 - 2 * pad);
    const availH = this.height * (1 - 2 * pad);
    const bw = Math.max(b.maxX - b.minX, this.minExtent);
    const bh = Math.max(b.maxY - b.minY, this.minExtent);
    this.scale = Math.max(1e-12, Math.min(availW / bw, availH / bh));
    const cx = (b.minX + b.maxX) / 2;
    const cy = (b.minY + b.maxY) / 2;
    this.ox = this.width / 2 - this.scale * cx;
    this.oy = this.height / 2 + this.scale * cy;
    return this;
  }

  worldToScreen(point) {
    return [point[0] * this.scale + this.ox, -point[1] * this.scale + this.oy];
  }

  screenToWorld(point) {
    return [(point[0] - this.ox) / this.scale, -(point[1] - this.oy) / this.scale];
  }

  get matrix() {
    return [this.scale, 0, 0, -this.scale, this.ox, this.oy];
  }

  zoomAt(factor, screenPoint) {
    const [wx, wy] = this.screenToWorld(screenPoint);
    this.scale *= factor;
    this.ox = screenPoint[0] - wx * this.scale;
    this.oy = screenPoint[1] + wy * this.scale;
    return this;
  }

  pan(dx, dy) {
    this.ox += dx;
    this.oy += dy;
    return this;
  }
}