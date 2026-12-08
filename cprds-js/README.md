# cprds-js — 与 Python 形态学对齐的浏览器绘图库

> 包名 `cprds`，版本 `0.1.0`，MIT。二维 Canvas / SVG、傅里叶本轮、动画、WebAudio，可选 three.js 适配。
> 相关：[仓库根 README](../README.md) · [cprdspy 包说明](../cprdspy/README.md) · 早期 JS 原型：[cprdspy/CPR_js](../cprdspy/CPR_js/README.md) · 动画选型：[docs/ANIMATION.md](docs/ANIMATION.md)

## 这个目录是什么

`cprds-js` 是 CPR 几何的**现代 JavaScript 重写**：同样画花、弧、点阵、连线、螺线、波形，但返回值不是 matplotlib 的 `(x, y)` 或 Plotly 的 trace 列表，而是一棵**与渲染器无关的场景图**（`Scene` / `Group` / `Shape`），再由 `CanvasViewer`、`toSVG()` 或 three.js 适配层消费。

它和 Python 端的关系是「几何逐点对齐、API 形态相近」：`scripts/gen_fixtures.py` 用 `cprdspy.CPR_matplotlib` 生成 20 组参考数据，`test/smoke.mjs` 在 JS 侧按 1e-7 容差逐点比对；`src/compat.js` 另外导出 `snake_case` 别名，方便把 Python 代码近乎逐行搬过来。

## 环境要求

- Node.js **18+**（`build.mjs` / 测试用 ESM；本检出用 Node 25.2.1 + npm 11.6.2 验证）。
- 构建需要 `esbuild`，测试需要 `three`（都在 `devDependencies`）。
- 运行时不强制安装 `three`：只有调用 `toThreeObject` / `toThreeLineSegments` 时才由调用方把 `THREE` 命名空间传进来。

## 安装 / 构建 / 测试 / 演示

当前工作区**已经包含** `node_modules/` 与 `dist/`，可以直接跑测试和演示；但 `.gitignore` 把这两者都忽略了，新克隆的仓库需要先安装、构建。命令如下：

```bash
cd cprds-js
npm install          # 首次需要网络；安装 esbuild 与 three
npm run build        # esbuild -> dist/cprds.js（IIFE）、dist/cprds.esm.js、dist/cprds.min.js
npm test             # node test/smoke.mjs（47 项，含与 Python 参考数据的逐点比对）
npm run serve        # 静态服务 http://127.0.0.1:5173/examples/index.html
npm run demo         # 先 build 再 serve
```

说明：

- `npm install` 需要网络，本次文档工作没有执行它；`npm test` 已实际跑过，最后一行是 `47 passed, 0 failed`。
- `npm run serve` 的端口取 `PORT` 环境变量或第一个命令行参数，默认 `5173`，只监听 `127.0.0.1`。
- `npm run fixtures` 调用 `python scripts/gen_fixtures.py`，需要 Python 环境里能 `import cprdspy`；Windows 上如果 `python` 不在 PATH，可直接用 `.venv\Scripts\python.exe scripts/gen_fixtures.py`。

`npm run serve` 起来后的页面：

| 页面 | 地址 | 内容 |
|---|---|---|
| 首页 | `http://127.0.0.1:5173/examples/index.html` | 库的定位与 Hero 动画 |
| 画廊 | `http://127.0.0.1:5173/examples/gallery.html` | 12 幅作品，可逐卡导出 SVG |
| 傅里叶花 | `http://127.0.0.1:5173/examples/fourier-flower.html` | 花瓣轮廓 DFT、本轮动画、频谱声音 |
| 3D 花园 | `http://127.0.0.1:5173/examples/three-garden.html` | `toThreeObject` + `fourier3D` 空间曲线 |
| 单文件 | `http://127.0.0.1:5173/examples/standalone.html` | 只用 `dist/cprds.js` 的零构建示例 |

## 目录结构

```text
cprds-js/
├─ package.json          # name cprds, type module, exports: import -> src/index.js, default -> dist/cprds.js
├─ build.mjs             # esbuild 三段构建（IIFE / ESM / min）
├─ src/
│  ├─ index.js           # 汇总导出 + default api + modules + version
│  ├─ compat.js          # camelCase -> snake_case 别名（Python 风格）
│  ├─ core/              # 颜色、色图、配色矩阵、公式解析、场景节点、视口
│  ├─ geometry/          # 弧、圆、点阵、连线、花、螺线、波、星、摆线
│  ├─ fourier/           # 复数运算、DFT、傅里叶花瓣/整花、轮廓与本轮
│  ├─ render2d/          # CanvasViewer / painter / toSVG
│  ├─ animation/         # Ticker / Tween / Timeline / easing
│  ├─ audio/             # SpectrumSynth（WebAudio，浏览器）
│  └─ three/             # 场景 -> three.js Line/LineSegments 适配
├─ dist/                 # 本地构建产物（.gitignore 忽略，需 npm run build 生成）
├─ examples/             # index / gallery / standalone / fourier-flower / three-garden
├─ test/smoke.mjs        # 冒烟 + Python 参考数据比对
├─ test/fixtures/python-reference.json
├─ scripts/              # gen_fixtures.py、serve.mjs
└─ docs/ANIMATION.md     # 动画方案选型
```

构建产物：

| 文件 | 格式 | 用途 |
|---|---|---|
| `dist/cprds.js` | IIFE（全局 `cprds`） | `<script>` 直接引入，带 sourcemap |
| `dist/cprds.esm.js` | ESM | 打包器 / `<script type="module">` |
| `dist/cprds.min.js` | IIFE 压缩 | 生产环境零构建引入 |

`src/index.js` 导出 476 个名字（`test/smoke.mjs` 断言 `>380`），并提供 `core` / `geometry` / `fourierApi` / `render2d` / `animation` / `audio` / `three` 这些命名空间对象，以及 `version`。

> 命名空间有个坑：顶层的 `fourier` 是 `geometry/cycloid.js` 里的**摆线函数** `fourier()`，不是傅里叶模块；傅里叶模块要用 `cprds.fourierApi` 或 `cprds.modules.fourier` 访问。

### 模块地图

| 命名空间 | 说明 | 代表 API |
|---|---|---|
| `core` | 数学、颜色、色图、样式、场景图节点、公式解析 | `Shape`、`Group`、`Scene`、`flattenShapes`、`normalizeColor`、`colorAt`、`compileFormula` |
| `geometry` | 弧、圆、花瓣、花、星形、点阵、连线、螺线、波形、摆线 | `arc`、`arcDot`、`flower`、`flowers`、`petalAny`、`stars`、`nDots`、`connectAll`、`metatronCube`、`logSpiral`、`waveGeo`、`fourier3D` |
| `fourierApi`（`modules.fourier`） | DFT、极坐标/直角坐标/复数花瓣、整花、本轮与轮廓 | `dft`、`reconstructAt`、`fourierPolarPetal`、`fourierComplexPetal`、`fourierComplexFlower`、`EpicyclePlayer`、`petalTraceOutline` |
| `render2d` | Canvas 2D 渲染、SVG 导出 | `CanvasViewer`、`createViewer`、`paintScene`、`toSVG`、`downloadSVG` |
| `animation` | 共享帧循环、补间、时间线、缓动 | `Ticker`、`tween`、`Tween`、`timeline`、`Timeline`、`ease`、`cubicBezier` |
| `audio` | WebAudio 频谱合成 | `SpectrumSynth`、`createSynth` |
| `three` | three.js 适配与几何转换 | `toThreeObject`、`toThreeLineSegments`、`curve3DToObject`、`sceneLineSegments` |

顶层同时平铺了这些 API；几何与傅里叶模块的大部分函数还有 `snake_case` 别名。

## 30 秒跑通（浏览器，零构建）

```html
<div id="cv" style="width:600px;height:600px;background:#0b0b12"></div>
<script src="./dist/cprds.js"></script>
<script>
  // 几何函数只返回场景，不画
  const scene = cprds.flower(1, 1, { n: 4, N: 12, color: '#ff6bcb' });
  const viewer = new cprds.CanvasViewer('#cv', { background: '#0b0b12' });
  viewer.render(scene, { fit: true });
</script>
```

`dist/cprds.js` 是 IIFE 构建，暴露全局 `cprds`；`dist/cprds.min.js` 是压缩版。`examples/standalone.html` 就是这种用法。

## 30 秒跑通（ESM / Node）

```javascript
import * as cprds from './src/index.js';

// 1) 位置参数 + 选项对象混用：R=1, r=1，n/N 放在对象里
const scene = cprds.flower(1, 1, { n: 4, N: 12, color: '#ff6bcb' });
console.log(scene.children.length, scene.bounds());

// 2) 只取点列（与 Python arc 的 x/y 对齐）
const pts = cprds.arcPoints({ r: 1.3, angle1: 20, angle2: 200, points: 17 });
console.log(pts.length, pts[0]);

// 3) 傅里叶整花 + SVG（Node 里也能跑，不需要 DOM）
const fourier = cprds.fourierComplexFlower({ n_petals: 8, points: 1024 });
const svg = cprds.toSVG(fourier, { width: 800, background: '#0b0b12' });
console.log(svg.startsWith('<svg'), cprds.version);
```

`examples/gallery.html`、`examples/fourier-flower.html` 用 `import * as cprds from '../src/index.js'`，所以必须经 HTTP 打开（`npm run serve`），不能直接双击 `file://`。

## 调用约定

几何函数统一走 `optsFrom(names, args)`，因此**位置参数和选项对象两种写法都支持**：

```javascript
cprds.flower(1, 1, 4, 12);                       // R, r, n, N
cprds.flower(1, 1, { n: 4, N: 12 });             // R, r + 对象
cprds.flower({ R: 1, r: 1, n: 4, N: 12 });       // 全对象
```

各族的「位置参数顺序」：

| 函数族 | 位置参数顺序 |
|---|---|
| `flower` / `flowerFill` | `R, r, n, N` |
| `flowerPetal` / `flowerPetalFill` | `R, r, n` |
| `flowers` / `stars` | `R, r, n, ratio, M, N` |
| `star` | `R, r, n, N` |
| `wave*` | `A, F, P, rotation` |
| `logSpiral` | `n, a, b, cyc` |
| `nSpiral` / `nSpirals` | `n, a, N, cyc` / `n, N, cyc` |
| `callaPetal` | `n, a, cyc, theta` |
| `calla` | `n, a, cyc, N` |
| `nDots` | `n, R` |
| `nDotsArray` | `n, m` |

角度单位按家族有不同的**默认值**，与 Python 对齐：`flower`、`arc`、`dots`、`wave`、`spiral` 默认 `use_degree=true`；`flowers` 默认 `use_degree=false`（`theta` 按弧度）。需要覆盖时传 `use_degree: true/false`（或 `useDegree`）。

## 返回什么

所有不带 `Points` 后缀的绘图函数都返回 **`Group`（继承自 `Node`）**，不是 Figure、不是 trace 列表；`arcPoints` / `arcPointPoints` / `nDotsPoints` 这类 `*Points` 函数返回 `[[x, y], ...]` 点列：

- `scene.bounds()` 返回 `{minX, minY, maxX, maxY}`，供渲染器自动取景；
- `scene.children` 是子节点；`Shape` 里是 `kind: 'paths' | 'points'` 与 `points`/`polylines`；
- 样式（`color`、`linewidth`、`alpha`、`fill_color`、`fillAlpha`、`glow` 等）挂在节点上；
- 参数不合法时通常**不抛异常**，而是返回空 `Group`，原因写在 `group.meta.error`，例如：

```javascript
const bad = cprds.flowerPetal(1, 0.1, 4);   // r 太小，拼不出花瓣
console.log(bad.children.length, bad.meta.error);
```

### 坐标、颜色与样式

- 世界坐标 **y 轴向上**，与数学/Matplotlib 一致；`CanvasViewer` 内部完成屏幕坐标翻转。
- 颜色接受 CSS 字符串、`#rgb` / `#rrggbb`、`rgb()/rgba()`、`{r,g,b}`、`[r,g,b(,a)]`，以及 Matplotlib 短码 `b g r c m y k w`。
- 常用样式键：`color`、`alpha`、`linewidth`、`linestyle`、`marker`、`markersize`、`fill`、`fill_color`、`fill_alpha`、`glow`、`glowBlur`。
- 多边形填充默认 non-zero 规则；多层花填充会自动「大层先画」。

## 与 Python 端的 API 对应

| Python（`cprdspy.CPR_matplotlib`） | cprds-js | 差异 |
|---|---|---|
| `Flowers/flower.py: flower(R=1, r=1, n=4, N=12, ...)` | `flower(1, 1, { n: 4, N: 12 })` | Python 画到 `ax` 并返回 `x, y`；JS 返回场景 |
| `flower_petal` / `flowers` / `oval_petal` / `oval_flower` / `oval_flower_a` | `flowerPetal` / `flowers` / `ovalPetal` / `ovalFlower` / `ovalFlowerA` | 同名逻辑，JS 多了 `*Fill` 填充版 |
| `Flowers/flower_any.py: petal_any` | `petalAny` | 任意宽度花瓣 |
| `Flowers/flowers_reg.py` / `flowers_rot.py` | `flowersReg` / `flowersRot`（及 `*Fill`） | 规则/旋转变体 |
| `Arcs/arc.py: arc(...)` | `arcPoints({...})` / `arc({...})` | 前者返回点列，后者返回场景 |
| `arc_point` / `arc_dot` / `oval_arc` | `arcPoint` / `arcDot` / `ovalArc` | 另有 `*Points` 取点版本 |
| `Circles/circle.py: circle` / `circle_fill` / `concentric_circles` | `circle` / `circleFill` / `concentricCircles` | 支持 `ellipse`、`concentricEllipse` |
| `Dots/dot.py: n_dots` / `n_dots_array_*` | `nDots` / `nDotsArray*` | 另有 `nDotsPoints` 取点 |
| `Lines/line.py: metatron_cube` / `multi_polygon` / `swastika` | `metatronCube` / `multiPolygon` / `swastika` | 连线类返回 `segments` |
| `Spirals/spiral.py: logSpiral` / `nSpiral` / `calla` | `logSpiral` / `nSpiral` / `calla` | 同名 |
| `Waves/wave.py: wave_ari` / `wave_geo` / `wave_wave` | `waveAri` / `waveGeo` / `waveWave` | 另有 `*Fill` |
| `Stars/star.py: star` / `stars` | `star` / `stars` | 同名 |
| `Cycloid/cycloid.py: func` | `func` | JS 侧有独立公式解析器 |
| `Flowers/todo/fourier_flower.py` | `fourierComplexFlower` / `fourierPolarPetal` / `fourierFlower` | Python 参考实现在 `todo/` 下 |

### snake_case 别名（`src/compat.js`）

想直接搬 Python 名字时用别名，避免手改大小写：

```javascript
import { flowerFill, flower_fill, nDots, n_dots } from './src/index.js';

// 别名与 camelCase 指向同一个函数对象
console.log(flower_fill === flowerFill, n_dots === nDots); // true true
```

`compat.js` 覆盖了弧、圆、点、线、花、螺线、波、星、摆线、颜色/色图、公式、节点、傅里叶等大部分公开函数；没有全覆盖的少数函数仍用 camelCase。

## 渲染与导出

### CanvasViewer

```javascript
const viewer = new cprds.CanvasViewer('#cv', {
  background: '#0b0b12',
  padding: 0.08,
  autoFit: true,
  interaction: true,     // 滚轮缩放 + 拖拽平移 + 双击复位
});
viewer.render(scene, { fit: true });
viewer.play((time, dt) => cprds.epicycleGroup(/* ... */));  // 每帧返回新场景
viewer.stop();
viewer.destroy();
```

`createViewer(target, opts)` 是等价的工厂函数。`play()` 与 `Tween` 共享 `defaultTicker`（单个 `requestAnimationFrame`），时间单位：`play` 的 `time/dt` 是秒，`Tween` 的 `duration/delay` 是毫秒。

### SVG

```javascript
const svg = cprds.toSVG(scene, { width: 800, height: 800, padding: 0.06, background: '#0b0b12' });
// 浏览器里还可以 cprds.downloadSVG(scene, 'flower.svg', { width: 800 });
```

SVG 导出无外部依赖，Node 里也能跑；`downloadSVG` 需要 DOM。

### three.js

```javascript
import * as THREE from 'three';
import * as cprds from 'cprds';

const cprScene = cprds.flower(1, 1, { n: 4, N: 12 });
const threeScene = new THREE.Scene();
threeScene.add(cprds.toThreeObject(cprScene, THREE));
```

大数据量时用 `toThreeLineSegments(scene, THREE)` 合并成单个 `LineSegments`；`curve3DToObject` 把 `[[x,y,z]]` 转成 `THREE.Line`。`three` 是可选的 peer dependency，只有用到这些函数才需要装。

## 傅里叶 / 动画 / 音频

- **傅里叶**：`dft`、`reconstructCurve`、`epicycleState`、`normalizeCoeffs`、`sortByAmp`、`autoFlowerCoeffs`、`fourierComplexFlower`、`fourierPolarPetal`、`fourierFlower(petalFn, opts)`；预设 `complexFlowerPreset('lotus', 6)`。`EpicyclePlayer` 是数据层播放器，不依赖渲染器。
- **动画**：`Tween`、`Timeline`、`Ticker`、`tween()`、`timeline()`、`ease.*`（30+ 缓动 + `cubicBezier`）。设计取舍见 [docs/ANIMATION.md](docs/ANIMATION.md)。
- **音频**：`SpectrumSynth` / `createSynth` 用 WebAudio 把傅里叶分量的频率/振幅映射成振荡器；只能在浏览器里用，示例见 `examples/fourier-flower.html`。

## 测试与 Python 对齐

```bash
npm test
```

- `test/smoke.mjs` 共 47 项，覆盖导出数量、几何、颜色、公式、场景图、SVG、three 适配、动画、别名。
- 对齐范围包括花瓣角度偏移、多层花的 `(j-1)π/N` 错位、`use_degree` 默认值、颜色矩阵循环与顺时针圆弧点序。
- 其中 20 组数据来自 `test/fixtures/python-reference.json`（由 `scripts/gen_fixtures.py` 调 `CPR_matplotlib` 生成），容差 `1e-7`，包括 `arc`（基本/跨 0 度/顺时针）、`arc_point`、`oval_arc`、`flower_petal`、`petal_any`、`fourier_*`、`n_dots`、`swastika`、`multi_polygon`、`metatron_cube` 等。
- 已知语义差异：Python 的 `metatron_cube` 把 `rotation` 当角度传给 `n_dots`，与其自身文档（弧度）不一致；JS 按文档语义实现，所以 fixture 里该项用 `rotation=0` 对比。

## 常见坑

1. **几何函数不画图。** 返回 `Group`；必须交给 `CanvasViewer`、`toSVG` 或 three 适配层。`viewer.render(scene)` 不会自动 `fit`，首次显示建议 `{ fit: true }`。
2. **`points` 是采样点数，不是像素。** Web 端默认 `DEFAULT_POINTS = 256`（Python 几何默认 1000），多层花/波形会成倍放大；先调小再调样式。
3. **`use_degree` 默认值按家族不同。** `flowers` 的 `theta` 默认弧度，`flower` 的 `rotation` 默认角度；混用会出现「转了几十圈」的错觉。
4. **非法参数不抛错。** 返回空组 + `meta.error`；如果画面空白，先打印 `scene.meta.error` 与 `scene.children.length`。
5. **`toThreeObject` 必须传 `THREE`。** 第一个参数是场景，第二个是命名空间（`import * as THREE from 'three'`），漏传会抛 `需要传入 THREE 命名空间`。
6. **改 `src/` 后要重新构建。** 浏览器引入的是 `dist/cprds.js`；`examples/` 里部分页面直接 import `src/`，不构建也能跑，但发布产物需要 `npm run build`。
7. **`examples/` 不能 `file://` 打开。** 带 `type="module"` 的页面受 CORS 限制，用 `npm run serve`。
8. **包是纯 ESM。** `package.json` 里 `"type": "module"`，Node 里用 `import`，不要 `require('cprds')`。
9. **`three` 是可选依赖。** 不装 `three` 也能用几何/Canvas/SVG/动画；测试因为覆盖适配层才把它列进 devDependencies。

## 浏览器要求

- 支持 ES2020 的现代浏览器；`CanvasViewer` 需要 Canvas 2D。
- 声音功能需要用户手势后启动的 WebAudio（`SpectrumSynth` / `createSynth`）。
- 3D 适配需要页面自行提供 three.js（建议 r150+），并把 `THREE` 传给适配函数。
- 渲染器与 `Ticker` 面向浏览器；Node 端只保证数据、几何与 SVG/three 转换逻辑可用。

## 相关文档

- 动画选型与时间线建议：[docs/ANIMATION.md](docs/ANIMATION.md)
- 演示页面：`examples/index.html`、`examples/gallery.html`、`examples/fourier-flower.html`、`examples/three-garden.html`、`examples/standalone.html`
- 早期 JS 原型：[cprdspy/CPR_js](../cprdspy/CPR_js/README.md)
- Python 几何参考：[cprdspy/CPR_matplotlib](../cprdspy/CPR_matplotlib/README.md)
