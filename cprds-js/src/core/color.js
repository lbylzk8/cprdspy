import { clamp } from './math.js';

const MATPLOTLIB_SHORT = {
  b: '#1f77b4',
  g: '#2ca02c',
  r: '#d62728',
  c: '#17becf',
  m: '#9467bd',
  y: '#bcbd22',
  k: '#000000',
  w: '#ffffff',
};

const CSS_NAMED = new Set([
  'aliceblue', 'antiquewhite', 'aqua', 'aquamarine', 'azure', 'beige', 'bisque', 'black',
  'blanchedalmond', 'blue', 'blueviolet', 'brown', 'burlywood', 'cadetblue', 'chartreuse',
  'chocolate', 'coral', 'cornflowerblue', 'cornsilk', 'crimson', 'cyan', 'darkblue', 'darkcyan',
  'darkgoldenrod', 'darkgray', 'darkgreen', 'darkgrey', 'darkkhaki', 'darkmagenta',
  'darkolivegreen', 'darkorange', 'darkorchid', 'darkred', 'darksalmon', 'darkseagreen',
  'darkslateblue', 'darkslategray', 'darkslategrey', 'darkturquoise', 'darkviolet', 'deeppink',
  'deepskyblue', 'dimgray', 'dimgrey', 'dodgerblue', 'firebrick', 'floralwhite', 'forestgreen',
  'fuchsia', 'gainsboro', 'ghostwhite', 'gold', 'goldenrod', 'gray', 'green', 'greenyellow',
  'grey', 'honeydew', 'hotpink', 'indianred', 'indigo', 'ivory', 'khaki', 'lavender',
  'lavenderblush', 'lawngreen', 'lemonchiffon', 'lightblue', 'lightcoral', 'lightcyan',
  'lightgoldenrodyellow', 'lightgray', 'lightgreen', 'lightgrey', 'lightpink',
  'lightsalmon', 'lightseagreen', 'lightskyblue', 'lightslategray', 'lightslategrey',
  'lightsteelblue', 'lightyellow', 'lime', 'limegreen', 'linen', 'magenta', 'maroon',
  'mediumaquamarine', 'mediumblue', 'mediumorchid', 'mediumpurple', 'mediumseagreen',
  'mediumslateblue', 'mediumspringgreen', 'mediumturquoise', 'mediumvioletred', 'midnightblue',
  'mintcream', 'mistyrose', 'moccasin', 'navajowhite', 'navy', 'oldlace', 'olive', 'olivedrab',
  'orange', 'orangered', 'orchid', 'palegoldenrod', 'palegreen', 'paleturquoise',
  'palevioletred', 'papayawhip', 'peachpuff', 'peru', 'pink', 'plum', 'powderblue', 'purple',
  'rebeccapurple', 'red', 'rosybrown', 'royalblue', 'saddlebrown', 'salmon', 'sandybrown',
  'seagreen', 'seashell', 'sienna', 'silver', 'skyblue', 'slateblue', 'slategray', 'slategrey',
  'snow', 'springgreen', 'steelblue', 'tan', 'teal', 'thistle', 'tomato', 'turquoise', 'violet',
  'wheat', 'white', 'whitesmoke', 'yellow', 'yellowgreen', 'transparent',
]);

export function normalizeColor(color, fallback = '#0f0') {
  if (color == null) return fallback;
  if (typeof color === 'string') {
    const key = color.trim();
    if (MATPLOTLIB_SHORT[key]) return MATPLOTLIB_SHORT[key];
    if (key.length === 4 && key[0] === '#' && /^[0-9a-f]{3}$/i.test(key.slice(1))) {
      return `#${key[1]}${key[1]}${key[2]}${key[2]}${key[3]}${key[3]}`;
    }
    return key;
  }
  if (Array.isArray(color) || ArrayBuffer.isView(color)) {
    const values = Array.from(color);
    if (values.length >= 3) {
      const scale = values.slice(0, 3).every((v) => v <= 1.0000001) ? 255 : 1;
      const [r, g, b] = values.map((v, i) => (i < 3 ? Math.round(clamp(v, 0, scale) * scale) : v));
      const a = values.length > 3 ? clamp(values[3], 0, 1) : 1;
      return a >= 1 ? `rgb(${r},${g},${b})` : `rgba(${r},${g},${b},${a})`;
    }
  }
  if (typeof color === 'object' && color.r != null) {
    const { r = 0, g = 0, b = 0, a = 1 } = color;
    const scale = [r, g, b].every((v) => v <= 1.0000001) ? 255 : 1;
    const rv = Math.round(clamp(r, 0, scale) * scale);
    const gv = Math.round(clamp(g, 0, scale) * scale);
    const bv = Math.round(clamp(b, 0, scale) * scale);
    return a >= 1 ? `rgb(${rv},${gv},${bv})` : `rgba(${rv},${gv},${bv},${clamp(a, 0, 1)})`;
  }
  return fallback;
}

export function parseColor(color) {
  const c = normalizeColor(color);
  if (c[0] === '#') {
    let hex = c.slice(1);
    if (hex.length === 3) hex = hex.split('').map((h) => h + h).join('');
    const n = parseInt(hex, 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255, 1];
  }
  const m = c.match(/rgba?\(([^)]+)\)/i);
  if (m) {
    const parts = m[1].split(',').map((v) => parseFloat(v.trim()));
    return [parts[0] || 0, parts[1] || 0, parts[2] || 0, parts[3] ?? 1];
  }
  if (c === 'transparent') return [0, 0, 0, 0];
  if (typeof document !== 'undefined') {
    const el = document.createElement('div');
    el.style.color = c;
    document.body.appendChild(el);
    const computed = getComputedStyle(el).color;
    document.body.removeChild(el);
    return parseColor(computed);
  }
  return [15, 255, 15, 1];
}

export function rgbString([r, g, b], alpha = 1) {
  const rr = Math.round(clamp(r, 0, 255));
  const gg = Math.round(clamp(g, 0, 255));
  const bb = Math.round(clamp(b, 0, 255));
  return alpha >= 1 ? `rgb(${rr},${gg},${bb})` : `rgba(${rr},${gg},${bb},${clamp(alpha, 0, 1)})`;
}

export function withAlpha(color, alpha) {
  const [r, g, b, a] = parseColor(color);
  return rgbString([r, g, b], a * clamp(alpha, 0, 1));
}

export function mix(colorA, colorB, t) {
  const a = parseColor(colorA);
  const b = parseColor(colorB);
  return rgbString([
    a[0] + (b[0] - a[0]) * t,
    a[1] + (b[1] - a[1]) * t,
    a[2] + (b[2] - a[2]) * t,
  ], a[3] + (b[3] - a[3]) * t);
}

export function hsl(h, s = 70, l = 60, alpha = 1) {
  h = ((h % 360) + 360) % 360;
  return `hsla(${h},${s}%,${l}%,${alpha})`;
}

export function colorNameValid(name) {
  return typeof name === 'string' && (CSS_NAMED.has(name.toLowerCase()) || MATPLOTLIB_SHORT[name] != null || name[0] === '#' || name.startsWith('rgb') || name.startsWith('hsl'));
}

export function hexToRgb(hex) {
  return parseColor(hex).slice(0, 3);
}

export function luminance(color) {
  const [r, g, b] = parseColor(color);
  return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255;
}