import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

import * as THREE from 'three';
import * as cprds from '../src/index.js';
import { toSVG, toThreeObject, toThreeLineSegments, sceneLineSegments, curve3DToObject } from '../src/index.js';

const HERE = dirname(fileURLToPath(import.meta.url));
const fixtures = JSON.parse(readFileSync(join(HERE, 'fixtures', 'python-reference.json'), 'utf8'));

let passed = 0;
const failures = [];

function test(name, fn) {
  try {
    fn();
    passed += 1;
    console.log(`  ok  ${name}`);
  } catch (err) {
    failures.push({ name, err });
    console.error(`FAIL  ${name}\n      ${err.message}`);
  }
}

function close(actual, expected, tol = 1e-6, label = 'value') {
  assert.ok(Number.isFinite(actual), `${label} 不是有限数: ${actual}`);
  assert.ok(
    Math.abs(actual - expected) <= tol,
    `${label}: 期望 ${expected}，实际 ${actual}（容差 ${tol}）`
  );
}

function closePoints(actual, expected, tol = 1e-6, label = 'points') {
  assert.equal(actual.length, expected.length, `${label}: 点数不一致`);
  for (let i = 0; i < actual.length; i++) {
    close(actual[i][0], expected[i][0], tol, `${label}[${i}].x`);
    close(actual[i][1], expected[i][1], tol, `${label}[${i}].y`);
  }
}

const py = (name) => fixtures.cases[name].points;

console.log('== 导出与版本 ==');
test('flat API 导出充分', () => {
  assert.ok(Object.keys(cprds).length > 380, `导出数量过少: ${Object.keys(cprds).length}`);
  for (const name of ['flower', 'flowerPetal', 'petalAny', 'fourierComplexFlower', 'dft', 'CanvasViewer', 'toThreeObject', 'toSVG', 'tween']) {
    assert.equal(typeof cprds[name], 'function', `缺少导出 ${name}`);
  }
  assert.equal(typeof cprds.version, 'string');
  assert.equal(cprds.modules.fourier.dft, cprds.dft);
});

console.log('== 与 Python CPR_matplotlib 参考数据对比 ==');
test('arc 基本', () => {
  const pts = cprds.arcPoints({ r: 1.3, angle1: 20, angle2: 200, rotation: 15, center: [0.5, -0.2], points: 17 });
  closePoints(pts, py('arc_basic'), 1e-7, 'arc_basic');
});

test('arc 跨 0 度回绕', () => {
  const pts = cprds.arcPoints({ r: 0.8, angle1: 300, angle2: 60, rotation: -25, center: [-0.3, 0.4], points: 15 });
  closePoints(pts, py('arc_wrap'), 1e-7, 'arc_wrap');
});

test('arc 顺时针方向与点序', () => {
  const pts = cprds.arcPoints({ r: 1, angle1: 20, angle2: 200, points: 13, direction: 'cw' });
  closePoints(pts, py('arc_cw'), 1e-7, 'arc_cw');
});

test('arc_point（两点定弧）', () => {
  const pts = cprds.arcPointPoints({ center: [0.2, 0.1], point1: [1.4, 0.3], point2: [-0.6, 1.0], points: 13 });
  closePoints(pts, py('arc_point'), 1e-7, 'arc_point');
});

test('oval_arc（椭圆弧）', () => {
  const pts = cprds.ovalArcPoints({ a: 2.2, b: 1.1, angle1: 10, angle2: 250, angle: 30, center: [0.3, -0.4], points: 15 });
  closePoints(pts, py('oval_arc'), 1e-7, 'oval_arc');
});

test('flower_petal（圆花瓣）', () => {
  const fixture = fixtures.cases.flower_petal;
  const g = cprds.flowerPetal(1.2, 0.9, 5, { rotation: 10, center: [0.1, 0.2], points: 21 });
  const [c1, c2] = g.meta.centers;
  close(c1[0], fixture.center1[0], 1e-7, 'center1.x');
  close(c1[1], fixture.center1[1], 1e-7, 'center1.y');
  close(c2[0], fixture.center2[0], 1e-7, 'center2.x');
  close(c2[1], fixture.center2[1], 1e-7, 'center2.y');
  const shape = g.children[0];
  closePoints(shape.polylines[0].points, fixture.arc1, 1e-7, 'arc1');
  closePoints(shape.polylines[1].points, fixture.arc2, 1e-7, 'arc2');
});

test('petal_any（任意宽度花瓣）', () => {
  const fixture = fixtures.cases.petal_any;
  const g = cprds.petalAny(1.1, 0.7, { rotation: 25, center: [-0.2, 0.3], points: 19 });
  const [c1, c2] = g.meta.centers;
  close(c1[0], fixture.center1[0], 1e-7, 'center1.x');
  close(c1[1], fixture.center1[1], 1e-7, 'center1.y');
  close(c2[0], fixture.center2[0], 1e-7, 'center2.x');
  close(c2[1], fixture.center2[1], 1e-7, 'center2.y');
  const shape = g.children[0];
  closePoints(shape.polylines[0].points, fixture.arc1, 1e-7, 'arc1');
  closePoints(shape.polylines[1].points, fixture.arc2, 1e-7, 'arc2');
});

test('fourier_polar_petal（极坐标傅里叶花瓣）', () => {
  const g = cprds.fourierPolarPetal({
    coeffs: [1.0, 0.3, 0.12],
    n: 6,
    rotation: 30,
    center: [0.1, -0.1],
    points: 23,
  });
  closePoints(g.meta.points, py('fourier_polar_petal'), 1e-7, 'polar petal');
});

test('fourier_complex_flower（复数傅里叶整花）', () => {
  const g = cprds.fourierComplexFlower({
    n_petals: 6,
    num_harmonics: 4,
    rotation: 12,
    center: [0.1, 0.05],
    points: 29,
    scale: 1.2,
  });
  closePoints(g.meta.points, py('fourier_complex_flower'), 1e-7, 'complex flower');
});

test('n_dots 椭圆点阵', () => {
  const pts = cprds.nDotsPoints({ n: 7, R: 1.5, a: 1.3, b: 0.8, rotation: 15, shape: 'ellipse', center: [0.2, 0.1] });
  closePoints(pts, py('n_dots_ellipse'), 1e-7, 'n_dots');
});

test('arc 位置参数与选项对象等价', () => {
  const pts = cprds.arcPoints(1.3, 20, 200, 15, { center: [0.5, -0.2], points: 17 });
  closePoints(pts, py('arc_basic'), 1e-7, 'arc positional');
});

test('arc_dot / arc_dot_inverse（不绘制取点）', () => {
  closePoints(cprds.arcDot(1.2, 20, 200, 30, { points: 7 }), py('arc_dot'), 1e-7, 'arc_dot');
  closePoints(cprds.arcDotInverse(1.2, 20, 200, 30, { points: 7 }), py('arc_dot_cw'), 1e-7, 'arc_dot_cw');
});

test('n_points 旧别名', () => {
  closePoints(cprds.nPoints(7, 1.5, 15), py('n_points'), 1e-7, 'n_points');
});

test('点阵旋转旧别名', () => {
  closePoints(cprds.nDotsArrayInnerRotate(6, 3, 10, 5), py('n_dots_array_inner_rotate'), 1e-7, 'inner_rotate');
  closePoints(cprds.nDotsArrayOuterRotate(6, 3, 0, 10), py('n_dots_array_outer_rotate'), 1e-7, 'outer_rotate');
  closePoints(cprds.nDotsArrayInner(6, 3, 10, 5), py('n_dots_array_inner_rotate'), 1e-7, 'inner');
  closePoints(cprds.nDotsArrayOuter(6, 3, 0, 10), py('n_dots_array_outer_rotate'), 1e-7, 'outer');
});

test('swastika 点集', () => {
  const g = cprds.swastika(4, 1.3, 0.2);
  closePoints(g.meta.points, py('swastika_points'), 1e-7, 'swastika');
});

function closeSegments(actual, expected, tol = 1e-7, label = 'segments') {
  assert.equal(actual.length, expected.length, `${label}: 段数不一致`);
  for (let i = 0; i < actual.length; i++) {
    for (let k = 0; k < 4; k++) close(actual[i][k], expected[i][k], tol, `${label}[${i}][${k}]`);
  }
}

test('swastika_lines 线段', () => {
  const g = cprds.swastikaLines(5, 1.2, 0.3);
  closeSegments(g.meta.segments, fixtures.cases.swastika_lines.segments);
});

test('multi_polygon 线段', () => {
  const g = cprds.multiPolygon(6, 3, { R: 1.2, rotation: 10, d_rotation: 5, center: [0.2, -0.1] });
  closeSegments(g.meta.segments, fixtures.cases.multi_polygon.segments);
});

test('metatron_cube 线段', () => {
  const g = cprds.metatronCube(4, 2);
  closeSegments(g.meta.segments, fixtures.cases.metatron_cube.segments);
});

test('connect 辅助函数', () => {
  const pts = [[0, 0], [1, 0], [1, 1]];
  assert.equal(cprds.connectInOrder(pts).meta.segments.length, 2);
  assert.equal(cprds.connectAll(pts).meta.segments.length, 3);
  const both = cprds.connectWithPoints(pts);
  assert.equal(both.children.length, 2);
  assert.equal(both.children[0].kind, 'points');
  assert.equal(both.children[1].kind, 'paths');
  const all = cprds.connectAllWithPoints(pts);
  assert.equal(all.children[1].meta.segments.length, 3);
  assert.equal(cprds.connectLikeMetatron(4, 2).meta.segments.length, 28);
});

test('draw_* 包装与几何函数一致', () => {
  assert.equal(cprds.drawMultiPolygon(6, 2).meta.segments.length, 24);
  assert.equal(cprds.drawSwastikas(4, 1, 3).meta.segments.length, 60);
  assert.equal(typeof cprds.drawMetatronCube, 'function');
  assert.equal(typeof cprds.drawKrystalCube, 'function');
  assert.equal(typeof cprds.drawNDotsArray, 'function');
});

test('func 公式求值', () => {
  const values = [0, 1, 2, 3].map((i) => cprds.func(i, 1.5, 'i + 1'));
  closePoints(values.map((v) => [v, 0]), fixtures.cases.func.values.map((v) => [v, 0]), 1e-12, 'func');
  close(cprds.func(2, 1.1, 'r**i'), fixtures.cases.func.power, 1e-12, 'func power');
});

test('复数坐标转换', () => {
  assert.deepEqual(cprds.complexToCartesian({ re: 1.5, im: -2 }), [1.5, -2]);
  assert.deepEqual(cprds.cartesianToComplex(0.5, 0.25), { re: 0.5, im: 0.25 });
  assert.deepEqual(cprds.complex_to_cartesian(cprds.cartesian_to_complex(3, 4)), [3, 4]);
});

console.log('== 几何不变量 ==');
test('flower 外接尺寸 = 2R·sin(π/n)·2', () => {
  const g = cprds.flower(1, 1, 4, { N: 4 });
  const b = g.worldBounds();
  const expected = 2 * Math.SQRT2;
  close(b.maxX - b.minX, expected, 1e-6, 'width');
  close(b.maxY - b.minY, expected, 1e-6, 'height');
});

test('flowerPetal 参数非法时返回空组并带 error', () => {
  const g = cprds.flowerPetal(1, 0.1, 4);
  assert.equal(g.children.length, 0);
  assert.match(g.meta.error, /无法形成花瓣/);
});

test('petalAny 参数非法时返回空组并带 error', () => {
  const g = cprds.petalAny(1, 2.5);
  assert.equal(g.children.length, 0);
  assert.match(g.meta.error, /无法形成花瓣/);
});

test('填充花瓣先填后描', () => {
  const g = cprds.flowerPetalFill(1, 1, 4, { points: 8 });
  assert.equal(g.children.length, 2);
  assert.equal(g.children[0].style.color, 'none');
  assert.ok(g.children[0].style.fill);
  assert.ok(g.children[0].polylines[0].closed);
  assert.equal(g.children[1].polylines.length, 2);
});

test('autoFlowerCoeffs 满足 n 重旋转对称 k ≡ 1 (mod n)', () => {
  const coeffs = cprds.autoFlowerCoeffs(7, 5);
  for (const key of Object.keys(coeffs)) {
    const k = Number(key);
    assert.equal(((k - 1) % 7 + 7) % 7, 0, `频率 ${k} 不满足对称约束`);
  }
});

test('复数整花旋转对称性 z(t + 2π/n) = e^{i2π/n} z(t)', () => {
  const coeffs = cprds.sortByAmp(cprds.normalizeCoeffs(cprds.autoFlowerCoeffs(6, 5)));
  const step = (2 * Math.PI) / 6;
  for (const t of [0, 0.37, 1.1, 2.9]) {
    const z1 = cprds.reconstructAt(coeffs, t);
    const z2 = cprds.reconstructAt(coeffs, t + step);
    const ex = z1[0] * Math.cos(step) - z1[1] * Math.sin(step);
    const ey = z1[0] * Math.sin(step) + z1[1] * Math.cos(step);
    close(z2[0], ex, 1e-9, 'symmetry.x');
    close(z2[1], ey, 1e-9, 'symmetry.y');
  }
});

console.log('== Fourier 核心 ==');
test('DFT 全频重建无误差', () => {
  const N = 64;
  const samples = [];
  for (let i = 0; i < N; i++) {
    const t = (2 * Math.PI * i) / N;
    samples.push([1.5 * Math.cos(t) + 0.4 * Math.cos(7 * t) + 0.2, 1.2 * Math.sin(t) + 0.4 * Math.sin(7 * t) - 0.3]);
  }
  const coeffs = cprds.dft(samples);
  assert.equal(coeffs.length, N);
  for (let i = 0; i < N; i++) {
    const t = (2 * Math.PI * i) / N;
    const z = cprds.reconstructAt(coeffs, t);
    close(z[0], samples[i][0], 1e-9, `reconstruct[${i}].x`);
    close(z[1], samples[i][1], 1e-9, `reconstruct[${i}].y`);
  }
});

test('DFT 主频与振幅排序', () => {
  const N = 48;
  const samples = [];
  for (let i = 0; i < N; i++) {
    const t = (2 * Math.PI * i) / N;
    samples.push([2 * Math.cos(t), 2 * Math.sin(t)]);
  }
  const coeffs = cprds.dft(samples);
  assert.equal(coeffs[0].freq, 1);
  close(coeffs[0].amp, 2, 1e-9, 'main amp');
  assert.ok(coeffs[0].amp >= coeffs[1].amp);
});

test('epicycleState 链式终点与重建一致', () => {
  const coeffs = cprds.dft(Array.from({ length: 32 }, (_, i) => {
    const t = (2 * Math.PI * i) / 32;
    return [Math.cos(t) + 0.3 * Math.cos(5 * t), Math.sin(t) + 0.3 * Math.sin(5 * t)];
  }));
  const t = 1.234;
  const state = cprds.epicycleState(coeffs, t, 100);
  const z = cprds.reconstructAt(coeffs, t);
  close(state.end[0], z[0], 1e-9, 'epicycle.end.x');
  close(state.end[1], z[1], 1e-9, 'epicycle.end.y');
});

console.log('== 调色板 / 工具 ==');
test('resolveColorMatrix 循环规则', () => {
  const m = cprds.resolveColorMatrix(['#f00', '#0f0'], 2, 3);
  assert.deepEqual(m, [
    ['#f00', '#f00', '#f00'],
    ['#0f0', '#0f0', '#0f0'],
  ]);
  const single = cprds.resolveColorMatrix('r', 2, 2);
  assert.deepEqual(single, [
    ['r', 'r'],
    ['r', 'r'],
  ]);
});

test('largeFirst 大层优先', () => {
  assert.deepEqual(cprds.largeFirst([1, 2, 4]), [2, 1, 0]);
});

test('颜色与色图', () => {
  assert.equal(cprds.normalizeColor('r'), '#d62728');
  assert.equal(cprds.normalizeColor('#abc'), '#aabbcc');
  assert.equal(cprds.withAlpha('#ff0000', 0.5), 'rgba(255,0,0,0.5)');
  assert.equal(cprds.colorAt('viridis', 0), 'rgb(68,1,84)');
  assert.ok(cprds.COLORMAPS.includes('plasma'));
});

test('公式解析器', () => {
  const f = cprds.compileFormula('cos(pi/2) + r * 2');
  close(f({ r: 3 }), 6, 1e-12);
  assert.throws(() => cprds.compileFormula('alert(1)'), /未知函数/);
});

console.log('== 场景图 ==');
test('flattenShapes 变换与透明度继承', () => {
  const s = cprds.shapePolyline([[1, 0], [2, 0]], { style: { color: '#f00' } });
  const g = cprds.groupOf(s);
  g.setTransform({ rotation: Math.PI / 2 });
  g.opacity = 0.5;
  s.opacity = 0.5;
  const flat = cprds.flattenShapes(g);
  assert.equal(flat.length, 1);
  close(flat[0].polylines[0].points[0][0], 0, 1e-12, 'x');
  close(flat[0].polylines[0].points[0][1], 1, 1e-12, 'y');
  close(flat[0].opacity, 0.25, 1e-12, 'opacity');
});

test('invisible 节点被跳过', () => {
  const g = cprds.groupOf(cprds.flower(1, 1, 4));
  g.visible = false;
  assert.equal(cprds.flattenShapes(g).length, 0);
});

console.log('== 渲染与 three.js 适配 ==');
test('toSVG 输出有效路径', () => {
  const svg = toSVG(cprds.flower(1, 1, 4), { width: 240, height: 240, background: '#000' });
  assert.ok(svg.startsWith('<svg'));
  assert.ok(svg.includes('<path'));
  assert.ok(svg.includes('stroke='));
  assert.ok(svg.includes('width="240"'));
});

test('toThreeObject 生成 Line/LineLoop 层次', () => {
  const group = toThreeObject(cprds.flower(1, 1, 4, { N: 8 }), THREE);
  assert.ok(group.children.length >= 8, `子对象过少: ${group.children.length}`);
  assert.ok(group.children.every((c) => c.isLine || c.isLineLoop));
  const closed = toThreeObject(cprds.fourierComplexFlower({ n_petals: 4, points: 40 }), THREE);
  assert.ok(closed.children[0].isLineLoop);
});

test('toThreeLineSegments 顶点颜色与段数一致', () => {
  const scene = cprds.flower(1, 1, 4, { N: 6 });
  const merged = toThreeLineSegments(scene, THREE);
  const { segmentCount } = merged.userData;
  const pos = merged.geometry.getAttribute('position');
  const col = merged.geometry.getAttribute('color');
  assert.ok(segmentCount > 0);
  assert.equal(pos.count, segmentCount * 2);
  assert.equal(col.count, segmentCount * 2);
  assert.equal(col.itemSize, 4);
});

test('sceneLineSegments 原始数据', () => {
  const { positions, colors, segmentCount } = sceneLineSegments(cprds.flower(1, 1, 4));
  assert.equal(positions.length, segmentCount * 6);
  assert.equal(colors.length, segmentCount * 8);
  assert.ok(positions instanceof Float32Array);
  assert.ok(colors instanceof Float32Array);
});

test('curve3DToObject', () => {
  const line = curve3DToObject({ points: [[0, 0, 0], [1, 2, 3], [2, 0, 4]] }, THREE);
  assert.ok(line.isLine);
  const pos = line.geometry.getAttribute('position');
  assert.equal(pos.count, 3);
  close(pos.getZ(1), 3, 1e-6, 'z');
});

console.log('== 动画 ==');
test('缓动函数端点', () => {
  for (const [name, fn] of Object.entries(cprds.ease)) {
    if (name === 'cubicBezier') continue;
    close(fn(0), 0, 1e-9, `${name}(0)`);
    close(fn(1), 1, 1e-9, `${name}(1)`);
    assert.ok(Number.isFinite(fn(0.5)), `${name}(0.5) 非有限`);
  }
  const cb = cprds.cubicBezier(0, 0, 1, 1);
  close(cb(0.3), 0.3, 2e-3, 'cubicBezier(0.3)');
});

test('Tween 手动步进 / delay / loop / yoyo', () => {
  const updates = [];
  const tw = new cprds.Tween({
    from: 0,
    to: 10,
    duration: 1000,
    delay: 200,
    easing: cprds.ease.linear,
    onUpdate: (v) => updates.push(v),
  });
  tw._step({ dt: 0.1 });
  assert.equal(updates.length, 0, 'delay 内不应触发');
  tw._step({ dt: 0.1 });
  close(tw.value, 0, 1e-9, '刚好走完 delay 仍应停在起点');
  tw._step({ dt: 0.5 });
  close(tw.value, 5, 1e-9, '半程');
  tw._step({ dt: 0.4 });
  close(tw.value, 9, 1e-9, '九成');
  tw._step({ dt: 0.6 });
  close(tw.value, 10, 1e-9, '结束');
  assert.ok(tw.done);

  const loops = new cprds.Tween({ from: 0, to: 1, duration: 100, loop: true, yoyo: true, easing: cprds.ease.linear });
  loops._step({ dt: 0.15 });
  close(loops.value, 0.5, 1e-9, 'yoyo 反向');
});

test('Timeline 顺序推进', () => {
  const log = [];
  const tl = new cprds.Timeline();
  tl.add(100, (p) => log.push(['a', p]));
  tl.add(200, (p) => log.push(['b', p]));
  tl._step({ dt: 0.05 });
  assert.equal(log.at(-1)[0], 'a');
  tl._step({ dt: 0.1 });
  assert.equal(log.at(-1)[0], 'b');
  tl._step({ dt: 0.2 });
  assert.ok(tl.done);
});

console.log('== 别名映射 ==');
test('camelCase / snake_case 别名', () => {
  assert.equal(typeof cprds.arc_points, 'function');
  assert.equal(cprds.arc_points, cprds.arcPoints);
  assert.equal(typeof cprds.fourier_flower, 'function');
  assert.equal(typeof cprds.n_dots, 'function');
  assert.equal(typeof cprds.epicycle_group, 'function');
  assert.equal(cprds.fourier_3d, cprds.fourier3D);
  assert.equal(cprds.arc_point_points, cprds.arcPointPoints);
  assert.equal(cprds.arc_dot, cprds.arcDot);
  assert.equal(cprds.arc_dot_inverse, cprds.arcDotInverse);
  assert.equal(cprds.n_dots_array_inner_rotate, cprds.nDotsArrayInnerRotate);
  assert.equal(cprds.draw_n_dots_array, cprds.drawNDotsArray);
  assert.equal(cprds.n_points, cprds.nPoints);
  assert.equal(cprds.connect_like_metatron, cprds.connectLikeMetatron);
  assert.equal(cprds.draw_swastikas, cprds.drawSwastikas);
  assert.equal(cprds.complex_to_cartesian, cprds.complexToCartesian);
  assert.equal(cprds.to_svg, cprds.toSVG);
  assert.equal(cprds.download_svg, cprds.downloadSVG);
});

console.log(`\n${passed} passed, ${failures.length} failed`);
if (failures.length) {
  for (const f of failures) console.error(`\n[${f.name}]\n${f.err.stack || f.err.message}`);
  process.exit(1);
}