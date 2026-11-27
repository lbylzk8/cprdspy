# cprds.js

> [cprdspy](../) 的 JavaScript 实现：把 `CPR_matplotlib` 里的圆、弧、花瓣、星形、螺线、波形、傅里叶本轮写成可以在浏览器里直接调用的 API。

- **2D 零依赖**：原生 ES Module + Canvas 2D，无构建也能用。
- **与 Python 数值对齐**：内置 Python 参考夹具，几何结果逐点比对。
- **场景图架构**：几何函数只产出数据，渲染后端可替换（Canvas / SVG / three.js）。
- **动画内置**：`Ticker` / `Tween` / `Timeline` 与渲染共用帧循环，另有傅里叶本轮播放器。
- **3D 可选**：`toThreeObject(scene, THREE)` 把同一份场景图交给 three.js，库本身不依赖 three。
- **声音可选**：频谱合成器把傅里叶分量变成 WebAudio 的和声。

---

## 快速开始

### 方式一：单文件 `<script>`（零构建）

```html
<canvas id="cv" style="width: 640px; height: 640px"></canvas>
<script src="dist/cprds.js"></script>
<script>
  const scene = cprds.flower(1, 1, 4, { N: 12, color: '#ff6bcb', linewidth: 2 });
  const viewer = cprds.createViewer('#cv', { background: '#0a0a14', padding: 0.12 });
  viewer.render(scene, { fit: true });
</script>
```

`dist/cprds.js` 是 IIFE 构建，暴露全局 `cprds`；`dist/cprds.min.js` 为压缩版。

### 方式二：ES Module

```html
<script type="module">
  import * as cprds from './cprds-js/src/index.js';

  const scene = cprds.flowers(1, 1, 4, Math.SQRT2, 3, 12, {
    colors: ['#ff6bcb', '#7b2ff7', '#00d4ff'],
  });
  cprds.createViewer('#cv').render(scene, { fit: true });
</script>
```

### 方式三：在项目内构建

```bash
cd cprds-js
npm install
npm run build   # dist/cprds.js · dist/cprds.esm.js · dist/cprds.min.js
npm run demo    # 启动本地演示服务器
```

---

## 运行演示

```bash
cd cprds-js
npm install      # 需要 three.js 的 3D 示例会用到 devDependency
npm run demo     # 先自动构建 dist，再启动本地服务器
```

也可以分步执行：`npm run build` 后 `npm run serve`。

| 页面 | 地址 | 内容 |
| --- | --- | --- |
| 首页 | `http://127.0.0.1:5173/examples/index.html` | 库的定位与实时 Hero 动画 |
| 画廊 | `http://127.0.0.1:5173/examples/gallery.html` | 12 幅作品，可逐卡导出 SVG |
| 傅里叶花 | `http://127.0.0.1:5173/examples/fourier-flower.html` | 花瓣轮廓 DFT、本轮动画、频谱声音 |
| 3D 花园 | `http://127.0.0.1:5173/examples/three-garden.html` | `toThreeObject` + `fourier3D` 空间曲线 |
| 单文件 | `http://127.0.0.1:5173/examples/standalone.html` | 只用 `dist/cprds.js` 的零构建示例 |

---

## 30 秒了解 API

### 几何函数 → 场景图

```js
const flower = cprds.flower(1, 1, 4, { N: 12 });         // Group
const arcs = cprds.arcPoints({ r: 1, angle1: 20, angle2: 200, points: 64 }); // [[x,y], ...]
const complex = cprds.fourierComplexFlower({
  n_petals: 8,
  coeffs: cprds.complexFlowerPreset('lotus', 8),
});
```

调用约定是统一的：**位置参数**与**选项对象**都行。

```js
cprds.flowerPetal(1, 1, 4, { rotation: 30, points: 128 });
cprds.flowerPetal({ R: 1, r: 1, n: 4, rotation: 30, points: 128 }); // 等价
```

### 渲染

```js
const viewer = cprds.createViewer('#cv', {
  background: '#0a0a14',
  padding: 0.12,      // 画面四周留白比例
  interaction: true,  // 滚轮缩放 / 拖拽平移 / 双击复位
});

viewer.render(scene, { fit: true });
viewer.play((time, dt) => {           // 每帧重建并绘制
  scene.rotate(dt * 0.3);
  return scene;
}, { fit: false });
viewer.stop();
```

`CanvasViewer` 会自动处理 DPR、窗口尺寸变化与场景取景。

### 导出 SVG

```js
const svg = cprds.toSVG(scene, { width: 1200, background: '#0a0a14' });
cprds.downloadSVG(scene, 'flower.svg', { width: 1200 });
```

### 动画

```js
const tw = cprds.tween({
  from: 0,
  to: Math.PI * 2,
  duration: 3000,          // 毫秒
  loop: true,
  easing: cprds.ease.sineInOut,
  onUpdate: (v) => scene.setTransform({ rotation: v }),
});
```

所有 `CanvasViewer`、`Tween`、`Timeline` 默认共享同一个 `Ticker`（单个 `requestAnimationFrame`）。

### 傅里叶

```js
const outline = cprds.petalTraceOutline(arcs, 72); // 花瓣轮廓采样
const coeffs = cprds.dft(outline);                 // 振幅降序的本轮系数
const player = new cprds.EpicyclePlayer({ coeffs, speed: 0.01, maxCircles: 60 });
viewer.play(() => (player.step(), player.group()));
```

### three.js（可选）

```html
<script type="importmap">
{
  "imports": {
    "three": "./node_modules/three/build/three.module.js",
    "three/addons/": "./node_modules/three/examples/jsm/"
  }
}
</script>
```

```js
import * as THREE from 'three';
import * as cprds from './src/index.js';

const group = cprds.toThreeObject(cprds.flower(1, 1, 4), THREE, { z: 0 });
scene3.add(group);

const ribbon = cprds.curve3DToObject(
  cprds.fourier3D({ R: [2, 0.8, 0.35], A: [1, 3, -5], delta: [0, 0.4, 1.1], points: 800 }),
  THREE,
);
```

大数据量可改用 `toThreeLineSegments(scene, THREE)`（合并为单个 `LineSegments`，颜色写入顶点）。

---

## 模块地图

| 命名空间 | 说明 | 代表 API |
| --- | --- | --- |
| `core` | 数学、颜色、色图、样式、场景图节点、公式解析 | `Shape` `Group` `Scene` `flattenShapes` `normalizeColor` `colorAt` `compileFormula` |
| `geometry` | 弧、圆、花瓣、花、星形、点阵、连线、螺线、波形、摆线 | `arc` `arcDot` `flower` `flowers` `petalAny` `stars` `nDots` `nDotsArray` `connectAll` `swastikas` `metatronCube` `logSpiral` `waveGeo` `func` `fourier3D` |
| `fourier` | DFT、极坐标/直角坐标/复数花瓣、整花、本轮可视化 | `dft` `reconstructAt` `fourierPolarPetal` `fourierComplexPetal` `fourierComplexFlower` `EpicyclePlayer` `genAllArcs` `petalTraceOutline` |
| `render2d` | Canvas 2D 渲染器、SVG 导出 | `CanvasViewer` `createViewer` `paintScene` `toSVG` `downloadSVG` |
| `animation` | 共享帧循环、补间、时间线、缓动 | `Ticker` `tween` `Tween` `timeline` `Timeline` `ease` `cubicBezier` |
| `audio` | WebAudio 频谱合成 | `SpectrumSynth` `createSynth` |
| `three` | three.js 适配与几何转换 | `toThreeObject` `toThreeLineSegments` `curve3DToObject` `sceneLineSegments` |

命名空间之外，所有导出同时平铺在包顶层；几何与 Fourier 模块的主要 API 还提供 Python 风格的 `snake_case` 别名：

```js
cprds.fourierPolarPetal === cprds.fourier_polar_petal;
cprds.toSVG === cprds.to_svg; // 兼容别名
```

傅里叶模块本身是一个命名空间，因此顶层 `fourier` 保留给摆线模块中的 `fourier()` 函数；命名空间通过 `cprds.fourierApi` 或 `cprds.modules.fourier` 访问。

### 坐标与样式

- 世界坐标 y 轴向上，与数学/Matplotlib 一致；`CanvasViewer` 内部完成翻转。
- 颜色接受 CSS 字符串、`#rgb` / `#rrggbb`、`rgb()/rgba()`、`{r,g,b}`、`[r,g,b(,a)]`，以及 Matplotlib 短码 `b g r c m y k w`。
- 常用样式键：`color` `alpha` `linewidth` `linestyle` `marker` `markersize` `fill` `fill_color` `fill_alpha` `glow` `glowBlur`。
- 多边形填充使用默认的 non-zero 规则（非 `evenodd`）；多层花填充会自动“大层先画”。

---

## 与 Python 版的一致性

几何语义对齐 `CPR_matplotlib`，包括花瓣角度偏移、多层花 `(j-1)π/N` 错位、`use_degree` 默认值、颜色矩阵循环与顺时针圆弧点序。

```bash
npm test           # Node 冒烟测试（47 项）
npm run fixtures   # 用 Python 重新生成参考夹具（需激活含 cprdspy 依赖的环境）
```

夹具生成脚本为 `scripts/gen_fixtures.py`，调用 Python 版 `plot=False` 接口，输出 `test/fixtures/python-reference.json`，覆盖：

`arc`（基本 / 跨 0° / 顺时针）、`arc_dot`（正反两向）、`arc_point`、`oval_arc`、`flower_petal`、`petal_any`、`fourier_polar_petal`、`fourier_complex_flower`、`n_dots`、`n_points`、点阵旋转旧别名、`swastika`、`swastika_lines`、`multi_polygon`、`metatron_cube`、`func`。

`CPR_matplotlib` 顶层公开 API 已全部覆盖；各模块内部的旧版别名（`n_points`、`connect_in_order`、`draw_n_dots_array*`、`draw_swastikas` 等）也保持可用，并接受 Python 风格的位置参数。

> 两个有意差异：Web 端采样默认 `points = 256`（Python 为 1000），以降低实时绘制开销；`metatronCube` 的 `rotation` 按 Python 文档语义使用弧度（Python 实现因传给 `n_dots` 而实际按角度解释）。

---

## 动画与 3D 选型

关于动画库的完整比较与取舍（原生 rAF、anime.js、GSAP、Motion One、Two.js、PixiJS、p5.js、three.js AnimationMixer 等），见 **[docs/ANIMATION.md](./docs/ANIMATION.md)**。

结论：库内实现零依赖的 `Ticker` / `Tween` / `Timeline`，与 Canvas 渲染共享帧循环；复杂时间线可与 GSAP / anime.js 共存，3D 复杂骨骼动画交给 `THREE.AnimationMixer`。

---

## 目录结构

```text
cprds-js/
├─ src/
│  ├─ core/        # 数学、颜色、样式、场景图、公式
│  ├─ geometry/    # 弧、圆、花、星、点阵、线、螺线、波形、摆线
│  ├─ fourier/     # DFT、花瓣、整花、本轮、轮廓追踪
│  ├─ render2d/    # Canvas 2D 渲染器、SVG 导出
│  ├─ animation/   # Ticker / Tween / Timeline / easing
│  ├─ audio/       # WebAudio 频谱合成
│  ├─ three/       # three.js 适配（不静态依赖 three）
│  ├─ compat.js    # camelCase ↔ snake_case 别名
│  └─ index.js     # 平铺导出 + 命名空间
├─ examples/       # 首页、画廊、傅里叶花、3D 花园、单文件示例
├─ scripts/        # 本地静态服务器、Python 夹具生成
├─ test/           # 冒烟测试与 Python 参考数据
├─ build.mjs       # esbuild 打包（IIFE / ESM / min）
└─ dist/           # 构建产物
```

---

## 构建产物

| 文件 | 格式 | 用途 |
| --- | --- | --- |
| `dist/cprds.js` | IIFE（全局 `cprds`） | `<script>` 直接引入，含 sourcemap |
| `dist/cprds.esm.js` | ESM | 打包器 / `<script type="module">` |
| `dist/cprds.min.js` | IIFE 压缩 | 生产环境零构建引入 |

当前体积约：IIFE 200 KB（未压缩）、ESM 183 KB、压缩版 105 KB（不含 three.js）。

---

## 浏览器要求

- 支持 ES2020 的现代浏览器；`CanvasViewer` 需要 Canvas 2D。
- 声音功能需要用户手势后启动的 WebAudio（`SpectrumSynth.init()`）。
- 3D 适配需要页面自行提供 three.js（建议 r150+）。
- 渲染器与 `Ticker` 面向浏览器；Node 端只保证数据/几何/导出逻辑可用。

## License

MIT