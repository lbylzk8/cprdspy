import { build } from 'esbuild';
import { mkdir, readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const pkg = JSON.parse(await readFile(new URL('./package.json', import.meta.url), 'utf8'));
const banner = `/* cprds.js v${pkg.version} | ${pkg.license} | https://github.com/lbylzk8 */`;
const entry = fileURLToPath(new URL('./src/index.js', import.meta.url));
const dist = fileURLToPath(new URL('./dist/', import.meta.url));

await mkdir(dist, { recursive: true });

const common = {
  entryPoints: [entry],
  bundle: true,
  target: ['es2020'],
  legalComments: 'none',
  banner: { js: banner },
  logLevel: 'info',
};

await build({
  ...common,
  format: 'iife',
  globalName: 'cprds',
  outfile: `${dist}cprds.js`,
  sourcemap: true,
});

await build({
  ...common,
  format: 'esm',
  outfile: `${dist}cprds.esm.js`,
  sourcemap: true,
});

await build({
  ...common,
  format: 'iife',
  globalName: 'cprds',
  outfile: `${dist}cprds.min.js`,
  minify: true,
  sourcemap: false,
});

console.log(`\ncprds.js v${pkg.version} 构建完成 → dist/cprds.js · dist/cprds.esm.js · dist/cprds.min.js`);