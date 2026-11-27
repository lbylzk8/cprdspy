// 复数工具：统一使用 { re, im } 表示
export const C0 = { re: 0, im: 0 };

export function cplx(re = 0, im = 0) {
  return { re, im };
}

/** 复数 → 直角坐标。 */
export function complexToCartesian(z) {
  return [z.re, z.im];
}

/** 直角坐标 → 复数。 */
export function cartesianToComplex(x, y) {
  return { re: Number(x), im: Number(y) };
}

export function cAdd(a, b) {
  return { re: a.re + b.re, im: a.im + b.im };
}

export function cSub(a, b) {
  return { re: a.re - b.re, im: a.im - b.im };
}

export function cMul(a, b) {
  return { re: a.re * b.re - a.im * b.im, im: a.re * b.im + a.im * b.re };
}

export function cScale(a, s) {
  return { re: a.re * s, im: a.im * s };
}

export function cAbs(a) {
  return Math.hypot(a.re, a.im);
}

export function cArg(a) {
  return Math.atan2(a.im, a.re);
}

/** e^{iθ} */
export function cExp(theta) {
  return { re: Math.cos(theta), im: Math.sin(theta) };
}

/** a · e^{iθ} */
export function cMulExp(a, theta) {
  const c = Math.cos(theta);
  const s = Math.sin(theta);
  return { re: a.re * c - a.im * s, im: a.re * s + a.im * c };
}

export function cFromPolar(amp, phase) {
  return { re: amp * Math.cos(phase), im: amp * Math.sin(phase) };
}

/** 兼容多种系数输入：Map / 普通对象 / 数组。返回 [{freq, re, im}]。 */
export function normalizeCoeffs(input) {
  if (!input) return [];
  if (input instanceof Map) {
    return [...input.entries()].map(([k, v]) => ({ freq: Number(k), re: v.re ?? v[0] ?? 0, im: v.im ?? v[1] ?? 0 }));
  }
  if (Array.isArray(input)) {
    if (input.length && typeof input[0] === 'object' && 'freq' in input[0]) {
      return input.map((c) => ({ freq: Number(c.freq), re: c.re ?? 0, im: c.im ?? 0 }));
    }
    // 复数对数组 [[re, im], ...]，频率取下标
    return input.map((v, i) => ({ freq: i, re: v.re ?? v[0] ?? 0, im: v.im ?? v[1] ?? 0 }));
  }
  return Object.entries(input).map(([k, v]) => ({
    freq: Number(k),
    re: typeof v === 'number' ? v : v.re ?? v[0] ?? 0,
    im: typeof v === 'number' ? 0 : v.im ?? v[1] ?? 0,
  }));
}

/** 复数系数数组按振幅从大到小排序。 */
export function sortByAmp(coeffs) {
  return coeffs
    .map((c) => ({ ...c, amp: Math.hypot(c.re, c.im), phase: Math.atan2(c.im, c.re) }))
    .sort((a, b) => b.amp - a.amp);
}

/**
 * 对闭合轮廓做复数 DFT（与参考网页完全一致）。
 * 返回按振幅降序的 [{ freq, re, im, amp, phase }]。
 */
export function dft(points) {
  const N = points.length;
  const out = [];
  for (let k = -Math.floor(N / 2); k < Math.ceil(N / 2); k++) {
    let re = 0;
    let im = 0;
    for (let n = 0; n < N; n++) {
      const angle = (-2 * Math.PI * k * n) / N;
      const ca = Math.cos(angle);
      const sa = Math.sin(angle);
      re += points[n][0] * ca - points[n][1] * sa;
      im += points[n][0] * sa + points[n][1] * ca;
    }
    re /= N;
    im /= N;
    out.push({ freq: k, re, im, amp: Math.hypot(re, im), phase: Math.atan2(im, re) });
  }
  return out.sort((a, b) => b.amp - a.amp);
}

/** 用系数在时刻 t 重建曲线点。 */
export function reconstructAt(coeffs, t) {
  let x = 0;
  let y = 0;
  for (const c of coeffs) {
    const a = c.freq * t + (c.phase ?? Math.atan2(c.im, c.re));
    const amp = c.amp ?? Math.hypot(c.re, c.im);
    x += amp * Math.cos(a);
    y += amp * Math.sin(a);
  }
  return [x, y];
}

/** 重建整条曲线。 */
export function reconstructCurve(coeffs, points = 2000) {
  const out = [];
  for (let i = 0; i < points; i++) {
    out.push(reconstructAt(coeffs, (2 * Math.PI * i) / (points - 1)));
  }
  return out;
}

/**
 * 计算某时刻的旋转圆链（本轮）状态，用于 Canvas 绘制。
 * 返回 { start:[x,y], steps:[{x,y,r,angle,amp,freq,phase}], end:[x,y] }。
 */
export function epicycleState(coeffs, t, maxCircles = 50) {
  const list = coeffs.slice(0, maxCircles);
  let x = 0;
  let y = 0;
  const steps = [];
  for (const c of list) {
    const amp = c.amp ?? Math.hypot(c.re, c.im);
    const phase = c.phase ?? Math.atan2(c.im, c.re);
    const angle = c.freq * t + phase;
    const nx = x + amp * Math.cos(angle);
    const ny = y + amp * Math.sin(angle);
    steps.push({ from: [x, y], to: [nx, ny], r: amp, angle, amp, freq: c.freq, phase });
    x = nx;
    y = ny;
  }
  return { start: [0, 0], steps, end: [x, y] };
}

/** 将系数转换为 {freq: {re, im}} 对象（便于序列化）。 */
export function coeffsToObject(coeffs) {
  const obj = {};
  for (const c of coeffs) obj[c.freq] = { re: c.re, im: c.im };
  return obj;
}