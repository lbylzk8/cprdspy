import { Viewport } from '../core/viewport.js';
import { paintScene } from './painter.js';
import { defaultTicker } from '../animation/ticker.js';
import { clamp } from '../core/math.js';

function resolveCanvas(target) {
  if (typeof target === 'string') {
    if (typeof document === 'undefined') throw new Error('CanvasViewer 需要浏览器环境');
    target = document.querySelector(target);
  }
  if (!target) throw new Error('CanvasViewer: 找不到目标元素');
  if (target.tagName === 'CANVAS') return { canvas: target, container: target.parentElement || target };
  if (typeof document !== 'undefined' && typeof target.appendChild === 'function') {
    const canvas = document.createElement('canvas');
    target.appendChild(canvas);
    return { canvas, container: target };
  }
  throw new Error('CanvasViewer: 目标必须是 canvas 或容器元素');
}

/**
 * 2D 画布视图。负责尺寸 / DPR / 自适应取景 / 帧循环 / 交互。
 *   const viewer = new CanvasViewer('#app', { background: '#0b0b12' });
 *   viewer.render(cprds.flower(1, 1, { n: 4, N: 12 }));
 *   viewer.play((t) => cprds.epicycleGroup(...));   // 每帧返回新场景
 */
export class CanvasViewer {
  constructor(target, opts = {}) {
    const { canvas, container } = resolveCanvas(target);
    this.canvas = canvas;
    this.container = container;
    this.ctx = canvas.getContext('2d');
    if (!this.ctx) throw new Error('CanvasViewer: 浏览器不支持 Canvas 2D');

    this.options = opts;
    this.viewport = new Viewport({ padding: opts.padding ?? 0.08 });
    this.maxPixelRatio = opts.maxPixelRatio ?? 2.5;
    this.autoFit = opts.autoFit !== false;
    this.background = opts.background ?? null;
    this.ticker = opts.ticker || defaultTicker;
    this.interaction = !!opts.interaction;

    this.dpr = 1;
    this._scene = null;
    this._bounds = null;
    this._needsFit = true;
    this._playing = false;
    this._update = null;
    this._unsubscribe = null;
    this._width = 0;
    this._height = 0;
    this._resizeObserver = null;
    this._disposers = [];

    if (this.container !== this.canvas) {
      Object.assign(canvas.style, { display: 'block', width: '100%', height: '100%' });
    }
    canvas.style.touchAction = 'none';

    if (typeof ResizeObserver !== 'undefined') {
      this._resizeObserver = new ResizeObserver(() => this.resize());
      this._resizeObserver.observe(this.container === this.canvas ? this.canvas : this.container);
    } else if (typeof window !== 'undefined') {
      const onResize = () => this.resize();
      window.addEventListener('resize', onResize);
      this._disposers.push(() => window.removeEventListener('resize', onResize));
    }

    if (this.interaction) this._setupInteraction();
    this.resize();
  }

  get scene() {
    return this._scene;
  }

  get isPlaying() {
    return this._playing;
  }

  get size() {
    return { width: this._width, height: this._height, pixelRatio: this.dpr };
  }

  resize() {
    const canvas = this.canvas;
    const rect =
      typeof canvas.getBoundingClientRect === 'function'
        ? canvas.getBoundingClientRect()
        : { width: canvas.clientWidth, height: canvas.clientHeight };
    let w = Math.floor(rect.width || canvas.clientWidth || this._width || 640);
    let h = Math.floor(rect.height || canvas.clientHeight || this._height || 480);
    if (w < 2 || h < 2) {
      w = Math.max(2, this._width || 640);
      h = Math.max(2, this._height || 480);
    }
    const dpr = clamp(
      (typeof window !== 'undefined' ? window.devicePixelRatio : 1) || 1,
      1,
      this.maxPixelRatio,
    );
    this.dpr = dpr;
    this._width = w;
    this._height = h;
    this.viewport.setSize(w, h);
    const bw = Math.max(1, Math.round(w * dpr));
    const bh = Math.max(1, Math.round(h * dpr));
    if (canvas.width !== bw || canvas.height !== bh) {
      canvas.width = bw;
      canvas.height = bh;
    }
    if (this.autoFit && this._bounds) this.viewport.fit(this._bounds, this.options.padding);
    this.paint();
    return this;
  }

  /** 将场景（或包围盒）适配到画布可视区域。 */
  fit(target = this._scene, padding = this.options.padding) {
    if (target == null) return this;
    const bounds = typeof target.bounds === 'function' ? target.bounds() : target;
    if (!bounds) return this;
    this._bounds = bounds;
    this.viewport.fit(bounds, padding);
    this._needsFit = false;
    this.paint();
    return this;
  }

  render(scene, opts = {}) {
    this._scene = scene;
    if (scene && typeof scene.bounds === 'function') this._bounds = scene.bounds();
    if (opts.fit || (this.autoFit && this._needsFit)) {
      if (this._bounds) this.viewport.fit(this._bounds, this.options.padding);
      this._needsFit = false;
    }
    this.paint();
    return this;
  }

  paint() {
    if (!this._scene) return this;
    paintScene(this.ctx, this._scene, this.viewport, {
      pixelRatio: this.dpr,
      background: this.background,
    });
    return this;
  }

  /**
   * 每帧调用 update(time, dt)，返回新场景（返回 undefined 则重绘当前场景）。
   * 时间单位：秒。
   */
  play(update, opts = {}) {
    this.stop();
    this._playing = true;
    this._update = update;
    if (opts.fit) this._needsFit = true;
    this._unsubscribe = this.ticker.add((frame) => this._frame(frame));
    return this;
  }

  _frame(frame) {
    if (!this._playing) return;
    const scene = this._update ? this._update(frame.time, frame.dt, frame) : this._scene;
    if (scene) {
      this._scene = scene;
      if (this.autoFit && this._needsFit) {
        const bounds = typeof scene.bounds === 'function' ? scene.bounds() : null;
        if (bounds) {
          this._bounds = bounds;
          this.viewport.fit(bounds, this.options.padding);
        }
        this._needsFit = false;
      }
    }
    this.paint();
  }

  stop() {
    this._playing = false;
    if (this._unsubscribe) {
      this._unsubscribe();
      this._unsubscribe = null;
    }
    return this;
  }

  setBackground(color) {
    this.background = color;
    this.paint();
    return this;
  }

  toDataURL(type = 'image/png', quality) {
    this.paint();
    return this.canvas.toDataURL(type, quality);
  }

  _setupInteraction() {
    const canvas = this.canvas;
    let dragging = false;
    let last = null;

    const onWheel = (ev) => {
      ev.preventDefault();
      const rect = canvas.getBoundingClientRect();
      const p = [ev.clientX - rect.left, ev.clientY - rect.top];
      const factor = clamp(Math.exp(-ev.deltaY * 0.0015), 0.2, 5);
      this.viewport.zoomAt(factor, p);
      this._needsFit = false;
      this.paint();
    };
    const onDown = (ev) => {
      dragging = true;
      last = [ev.clientX, ev.clientY];
      if (canvas.setPointerCapture) canvas.setPointerCapture(ev.pointerId);
      canvas.style.cursor = 'grabbing';
    };
    const onMove = (ev) => {
      if (!dragging) return;
      const dx = ev.clientX - last[0];
      const dy = ev.clientY - last[1];
      last = [ev.clientX, ev.clientY];
      this.viewport.pan(dx, dy);
      this._needsFit = false;
      this.paint();
    };
    const onUp = (ev) => {
      dragging = false;
      if (canvas.releasePointerCapture) canvas.releasePointerCapture(ev.pointerId);
      canvas.style.cursor = 'grab';
    };
    const onDblClick = () => {
      if (this._bounds) this.fit(this._bounds);
    };

    canvas.style.cursor = 'grab';
    canvas.addEventListener('wheel', onWheel, { passive: false });
    canvas.addEventListener('pointerdown', onDown);
    canvas.addEventListener('pointermove', onMove);
    canvas.addEventListener('pointerup', onUp);
    canvas.addEventListener('pointercancel', onUp);
    canvas.addEventListener('dblclick', onDblClick);

    this._disposers.push(() => {
      canvas.removeEventListener('wheel', onWheel);
      canvas.removeEventListener('pointerdown', onDown);
      canvas.removeEventListener('pointermove', onMove);
      canvas.removeEventListener('pointerup', onUp);
      canvas.removeEventListener('pointercancel', onUp);
      canvas.removeEventListener('dblclick', onDblClick);
    });
  }

  destroy() {
    this.stop();
    if (this._resizeObserver) this._resizeObserver.disconnect();
    for (const dispose of this._disposers) dispose();
    this._disposers = [];
    this._scene = null;
    return this;
  }
}

export function createViewer(target, opts) {
  return new CanvasViewer(target, opts);
}