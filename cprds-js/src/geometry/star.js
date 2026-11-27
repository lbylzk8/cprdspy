import { num } from '../core/style.js';
import { optsFrom } from './_helpers.js';
import { flower, flowers } from './flower.js';

/**
 * 星形（圆花瓣花的低采样版本）。
 * 默认 points=4，得到多边形棱角效果；可调高获得圆润花瓣。
 */
export function star(...args) {
  const opts = optsFrom(['R', 'r', 'n', 'N'], args);
  return flower({ ...opts, points: num(opts.points, 4) });
}

/** 多层星形。 */
export function stars(...args) {
  const opts = optsFrom(['R', 'r', 'n', 'ratio', 'M', 'N'], args);
  return flowers({ ...opts, points: num(opts.points, 4) });
}

export function starFill(...args) {
  const opts = optsFrom(['R', 'r', 'n', 'N'], args);
  return flower({ ...opts, points: num(opts.points, 4), fill: true });
}

export function starsFill(...args) {
  const opts = optsFrom(['R', 'r', 'n', 'ratio', 'M', 'N'], args);
  return flowers({ ...opts, points: num(opts.points, 4), fill: true });
}