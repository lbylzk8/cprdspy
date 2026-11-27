import { defaultTicker } from './ticker.js';
import { cubicInOut } from './easing.js';

function lerpValue(a, b, p) {
  if (typeof a === 'number' && typeof b === 'number') return a + (b - a) * p;
  if (Array.isArray(a) && Array.isArray(b)) {
    const n = Math.max(a.length, b.length);
    const out = new Array(n);
    for (let i = 0; i < n; i++) out[i] = lerpValue(a[i] ?? 0, b[i] ?? 0, p);
    return out;
  }
  if (a && b && typeof a === 'object' && typeof b === 'object') {
    const out = {};
    for (const key of Object.keys(a)) out[key] = lerpValue(a[key], b[key] ?? a[key], p);
    return out;
  }
  return p < 1 ? a : b;
}

/**
 * 数值 / 数组 / 对象插值。支持 delay、loop、yoyo，与渲染同源（默认共享 Ticker）。
 * 时间单位：duration / delay 为毫秒。
 */
export class Tween {
  constructor(opts = {}) {
    this.from = opts.from ?? 0;
    this.to = opts.to ?? 1;
    this.duration = Math.max(1e-6, opts.duration ?? 1000);
    this.delay = Math.max(0, opts.delay ?? 0);
    this.easing = opts.easing ?? cubicInOut;
    this.onUpdate = opts.onUpdate ?? null;
    this.onComplete = opts.onComplete ?? null;
    this.loop = !!opts.loop;
    this.yoyo = !!opts.yoyo;
    this.ticker = opts.ticker ?? defaultTicker;
    this.elapsed = 0;
    this.value = this.from;
    this.progress = 0;
    this.done = false;
    this.paused = false;
    this._unsubscribe = null;
  }

  get running() {
    return this._unsubscribe != null;
  }

  start() {
    if (this._unsubscribe) return this;
    this._unsubscribe = this.ticker.add((frame) => this._step(frame));
    return this;
  }

  pause() {
    this.paused = true;
    return this;
  }

  resume() {
    this.paused = false;
    return this;
  }

  stop() {
    if (this._unsubscribe) {
      this._unsubscribe();
      this._unsubscribe = null;
    }
    this.paused = false;
    return this;
  }

  reset() {
    this.elapsed = 0;
    this.value = this.from;
    this.progress = 0;
    this.done = false;
    return this;
  }

  _step(frame) {
    if (this.paused || this.done) return;
    this.elapsed += frame.dt * 1000;
    if (this.elapsed < this.delay) return;
    const local = this.elapsed - this.delay;
    const cycles = Math.floor(local / this.duration);
    let p = (local - cycles * this.duration) / this.duration;
    if (!this.loop && cycles >= 1) {
      p = 1;
      this.done = true;
    }
    const reverse = this.yoyo && cycles % 2 === 1;
    const raw = reverse ? 1 - p : p;
    const eased = this.easing(raw);
    this.progress = raw;
    this.value = lerpValue(this.from, this.to, eased);
    if (this.onUpdate) this.onUpdate(this.value, raw, this);
    if (this.done) {
      this.stop();
      if (this.onComplete) this.onComplete(this);
    }
  }
}

export function tween(opts) {
  return new Tween(opts).start();
}

/** 极简序列：依次执行 [{duration(ms), easing, onUpdate}]。 */
export class Timeline {
  constructor(opts = {}) {
    this.ticker = opts.ticker ?? defaultTicker;
    this.loop = !!opts.loop;
    this.steps = [];
    this.index = 0;
    this.elapsed = 0;
    this.done = false;
    this._unsubscribe = null;
  }

  add(duration, onUpdate, opts = {}) {
    this.steps.push({ duration: Math.max(1e-6, duration), onUpdate, easing: opts.easing ?? ((t) => t) });
    return this;
  }

  start() {
    if (this._unsubscribe) return this;
    this._unsubscribe = this.ticker.add((frame) => this._step(frame));
    return this;
  }

  stop() {
    if (this._unsubscribe) {
      this._unsubscribe();
      this._unsubscribe = null;
    }
    return this;
  }

  _step(frame) {
    if (this.done) return;
    this.elapsed += frame.dt * 1000;
    if (this.index >= this.steps.length) {
      if (!this.loop) {
        this.done = true;
        this.stop();
        return;
      }
      this.index = 0;
      this.elapsed = 0;
    }
    let step = this.steps[this.index];
    while (step && this.elapsed >= step.duration) {
      if (step.onUpdate) step.onUpdate(step.easing(1), 1, this);
      this.elapsed -= step.duration;
      this.index += 1;
      step = this.steps[this.index];
    }
    if (!step) {
      if (!this.loop) {
        this.done = true;
        this.stop();
      } else {
        this.index = 0;
        this.elapsed = 0;
      }
      return;
    }
    const p = this.elapsed / step.duration;
    if (step.onUpdate) step.onUpdate(step.easing(p), p, this);
  }
}

export function timeline(opts) {
  return new Timeline(opts);
}