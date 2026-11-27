import * as core from './core/index.js';
import * as geometry from './geometry/index.js';
import * as fourierApi from './fourier/index.js';
import * as render2d from './render2d/index.js';
import * as animation from './animation/index.js';
import * as audio from './audio/index.js';
import * as three from './three/index.js';
import * as compat from './compat.js';

export * from './core/index.js';
export * from './geometry/index.js';
export * from './fourier/index.js';
export * from './render2d/index.js';
export * from './animation/index.js';
export * from './audio/index.js';
export * from './three/index.js';
export * from './compat.js';

export { core, geometry, fourierApi, render2d, animation, audio, three };

export const version = core.VERSION;

export const modules = {
  core,
  geometry,
  fourier: fourierApi,
  render2d,
  animation,
  audio,
  three,
};

const api = {
  ...core,
  ...geometry,
  ...fourierApi,
  ...render2d,
  ...animation,
  ...audio,
  ...three,
  ...compat,
  core,
  geometry,
  fourierApi,
  render2d,
  animation,
  audio,
  three,
  modules,
  version: core.VERSION,
};

export default api;