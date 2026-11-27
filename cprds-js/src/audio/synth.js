/**
 * 把傅里叶系数直接听成和声：第 k 个分量 → 频率 basePitch·2^(k/12)。
 * 与参考网页一致：振幅映射为增益，最多 24 个正弦声部。
 */
export class SpectrumSynth {
  constructor(opts = {}) {
    this.masterGain = opts.masterGain ?? 0.3;
    this.maxVoices = opts.maxVoices ?? 24;
    this.minFreq = opts.minFreq ?? 30;
    this.maxFreq = opts.maxFreq ?? 8000;
    this.waveform = opts.waveform ?? 'sine';
    this.gainScale = opts.gainScale ?? 0.15;
    this.attack = opts.attack ?? 0.02;
    this.release = opts.release ?? 0.08;
    this.ctx = null;
    this.master = null;
    this.voices = [];
    this.coeffs = null;
    this.basePitch = 440;
  }

  get available() {
    return (
      typeof window !== 'undefined' && !!(window.AudioContext || window.webkitAudioContext)
    );
  }

  get playing() {
    return this.voices.length > 0;
  }

  init() {
    if (this.ctx) return this;
    const AC =
      typeof window !== 'undefined' ? window.AudioContext || window.webkitAudioContext : null;
    if (!AC) throw new Error('SpectrumSynth: 当前环境不支持 WebAudio');
    this.ctx = new AC();
    this.master = this.ctx.createGain();
    this.master.gain.value = this.masterGain;
    this.master.connect(this.ctx.destination);
    return this;
  }

  resume() {
    if (this.ctx && this.ctx.state === 'suspended') return this.ctx.resume();
    return Promise.resolve();
  }

  setVolume(value) {
    this.masterGain = Math.max(0, Math.min(1, value));
    if (this.master) this.master.gain.value = this.masterGain;
    return this;
  }

  /** coeffs: [{freq, amp, phase}]，freq 为半音偏移（可为负）。 */
  tune(coeffs, basePitch = 440) {
    this.init();
    this.resume();
    this.stopVoices(0.01);
    this.coeffs = coeffs;
    this.basePitch = basePitch;
    const list = (coeffs || [])
      .filter((c) => c && c.amp >= 0.001)
      .slice(0, this.maxVoices);
    const t0 = this.ctx.currentTime;
    for (const c of list) {
      const freq = basePitch * Math.pow(2, (c.freq || 0) / 12);
      if (!(freq >= this.minFreq && freq <= this.maxFreq)) continue;
      const osc = this.ctx.createOscillator();
      const gain = this.ctx.createGain();
      osc.type = this.waveform;
      osc.frequency.value = freq;
      const target = Math.min(1, c.amp) * this.gainScale;
      gain.gain.setValueAtTime(0, t0);
      gain.gain.linearRampToValueAtTime(Math.max(0.0001, target), t0 + this.attack);
      osc.connect(gain);
      gain.connect(this.master);
      osc.start(t0);
      this.voices.push({ osc, gain, freq, coeff: c });
    }
    return this.voices.length;
  }

  play(coeffs, basePitch = 440) {
    return this.tune(coeffs, basePitch);
  }

  stopVoices(fade = this.release) {
    if (!this.ctx) return this;
    const t0 = this.ctx.currentTime;
    for (const voice of this.voices) {
      try {
        const g = voice.gain.gain;
        g.cancelScheduledValues(t0);
        g.setValueAtTime(g.value, t0);
        g.linearRampToValueAtTime(0.0001, t0 + fade);
        voice.osc.stop(t0 + fade + 0.02);
      } catch (e) {
        /* 忽略已停止的声部 */
      }
    }
    this.voices = [];
    return this;
  }

  stop() {
    return this.stopVoices();
  }

  dispose() {
    this.stopVoices(0.01);
    if (this.ctx) {
      try {
        this.ctx.close();
      } catch (e) {
        /* ignore */
      }
    }
    this.ctx = null;
    this.master = null;
    this.coeffs = null;
    return this;
  }
}

export function createSynth(opts) {
  return new SpectrumSynth(opts);
}