const nowMs = () =>
  typeof performance !== 'undefined' && typeof performance.now === 'function'
    ? performance.now()
    : Date.now();

const raf =
  typeof requestAnimationFrame === 'function'
    ? (fn) => requestAnimationFrame(fn)
    : (fn) => setTimeout(() => fn(nowMs()), 16);

const caf =
  typeof cancelAnimationFrame === 'function'
    ? (id) => cancelAnimationFrame(id)
    : (id) => clearTimeout(id);

/**
 * 极简帧循环。所有画面共用同一个 Ticker，避免多个 rAF 互相抢占。
 * 帧回调参数：{ time, dt, elapsed, now, frames }，时间单位为秒。
 */
export class Ticker {
  constructor(opts = {}) {
    this.maxDelta = opts.maxDelta ?? 0.1;
    this.time = 0;
    this.frames = 0;
    this._subs = new Set();
    this._running = false;
    this._id = null;
    this._last = null;
    this._tick = (ts) => this._frame(ts);
  }

  get running() {
    return this._running;
  }

  get size() {
    return this._subs.size;
  }

  add(fn) {
    if (typeof fn !== 'function') throw new TypeError('Ticker.add 需要函数');
    this._subs.add(fn);
    this.start();
    return () => this.remove(fn);
  }

  remove(fn) {
    this._subs.delete(fn);
    if (this._subs.size === 0) this.stop();
    return this;
  }

  clear() {
    this._subs.clear();
    this.stop();
    return this;
  }

  start() {
    if (this._running) return this;
    this._running = true;
    this._last = null;
    this._id = raf(this._tick);
    return this;
  }

  stop() {
    this._running = false;
    if (this._id != null) caf(this._id);
    this._id = null;
    this._last = null;
    return this;
  }

  reset() {
    this.time = 0;
    this.frames = 0;
    return this;
  }

  _frame(ts) {
    if (!this._running) return;
    const seconds = (Number.isFinite(ts) ? ts : nowMs()) / 1000;
    if (this._last == null) this._last = seconds;
    let dt = seconds - this._last;
    if (!(dt >= 0)) dt = 0;
    if (dt > this.maxDelta) dt = this.maxDelta;
    this._last = seconds;
    this.time += dt;
    this.frames += 1;

    const frame = { time: this.time, dt, elapsed: this.time, now: seconds * 1000, frames: this.frames };
    for (const fn of Array.from(this._subs)) {
      if (!this._subs.has(fn)) continue;
      try {
        fn(frame);
      } catch (err) {
        this._subs.delete(fn);
        if (typeof console !== 'undefined') console.error('[cprds] 帧回调异常，已移除该订阅：', err);
      }
    }
    if (this._running && this._subs.size > 0) this._id = raf(this._tick);
    else this.stop();
  }
}

export const defaultTicker = new Ticker();

export function onFrame(fn) {
  return defaultTicker.add(fn);
}