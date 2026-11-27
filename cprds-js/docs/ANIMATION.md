# 动画方案选型报告

本文回答两个问题：

1. cprds.js 的动画层为什么选择**自研的 Ticker / Tween / Timeline**；
2. 如果未来需要更复杂的时间线或 3D 动画，应该如何与现有库协作。

结论先行：**核心保持零依赖**，用与 Canvas 渲染共享的单一 `requestAnimationFrame` 驱动数据层动画；复杂 UI/滚动动画按需引入 GSAP / anime.js / Motion，3D 骨骼与关键帧交给 three.js 自带的 `AnimationMixer`。

---

## 1. 我们的约束

cprds.js 的动画需求与常见网页动画库并不完全重合：

| 约束 | 说明 |
| --- | --- |
| 动的是**数据**，不是 DOM | 花瓣、弧、傅里叶系数、相机参数都是普通数字/数组/对象，不需要 CSS 属性动画 |
| 与渲染**共享时钟** | Canvas 每帧重绘；独立 rAF 会造成掉帧与相位漂移。声音频谱也需要与画面同源 |
| 零依赖 | 2D 部分希望 `<script src="dist/cprds.js">` 即可运行 |
| 可组合 | 一个场景可能同时有花瓣旋转、本轮轨迹、参数补间、音频包络 |
| 可预测 | 时间驱动（time-based），而非帧数驱动；低帧率下保持相同持续时间 |
| 3D 可扩展 | 未来 3D 动画可能交给 three.js，不应与 2D 动画系统强行统一 |

因此“动画库”在本项目里有两类候选：

- **补间/时间线库**：anime.js、GSAP、Motion、@tweenjs/tween.js；
- **渲染运行时**：Two.js、PixiJS、p5.js（它们自带动画循环，但也会接管渲染）。

---

## 2. 候选对比

体积为公开资料与社区常见口径的**近似值**，随版本/构建方式变化；本项目没有对每个库做独立基准测试。

| 方案 | 定位 / 核心能力 | 体积（约） | 许可 | 与 cprds 的契合度 | 主要问题 |
| --- | --- | --- | --- | --- | --- |
| **原生 rAF** | 帧循环 + 手写缓动 | 0 KB | — | 高：完全可控，可与渲染共用 | 时间线、暂停/循环/交错需自建 |
| **anime.js v4** | 通用补间、timeline、stagger、SVG | 约 9–12 KB gzip | MIT | 较高：可对任意 JS 对象补间 | 需再引入一份 rAF；与我们的场景图无耦合，但可共存 |
| **GSAP** | 工业级 timeline、ScrollTrigger 等插件 | 核心约 25–35 KB gzip | 免费核心；商业/插件以官方许可为准 | 中：序列编排最强 | 额外体积与许可核对成本；对纯数据动画偏重 |
| **Motion（Motion One）** | WAAPI 封装、spring、timeline | 约 3–20 KB（按入口） | MIT | 中高：DOM/WAAPI 性能好 | 主要面向 DOM/CSS 与元素变换，Canvas 数据动画需桥接 |
| **@tweenjs/tween.js** | 数值/对象补间 + 缓动 | 约 7–10 KB | MIT | 高：与我们内置 Tween 能力接近 | 没有场景图、没有共享渲染循环 |
| **Two.js** | 2D 场景图 + Canvas/SVG/WebGL 渲染 | 约 90–120 KB | MIT | 低：会替代我们的渲染器 | 动画并非其强项；引入两套场景图 |
| **PixiJS** | WebGL/WebGPU 2D 渲染器 + ticker | 约 130–180 KB gzip | MIT | 低：适合精灵/粒子，不适合细线数学图形 | 体积大；着色器/批处理收益与本项目不匹配 |
| **p5.js** | 创意编程完整运行时 | 约 250 KB+ | LGPL-2.1 | 低：自带 draw 循环与画布管理 | 与现有 CanvasViewer 冲突；包体大 |
| **three.js AnimationMixer** | 关键帧、骨骼、morph、混合 | 随 three 一起 | MIT | 3D 专用 | 与 2D 数据动画是不同抽象，不应混用 |
| **WAAPI（Web Animations）** | 浏览器原生关键帧 | 0 KB | — | 低：作用于 DOM/元素 | Canvas 自定义绘制无法直接受益 |
| **Theatre.js** | 可视化时间线编辑器 | 较大 | 以官方为准 | 低：更适合手工编排的 3D/UI 序列 | 体积、许可、工具链都偏重 |

---

## 3. 决策

### 3.1 核心：自研最小动画层

已实现并测试：

- `Ticker`：单个 rAF 循环，`frame = { time, dt, elapsed, now, frames }`，`dt` 单位秒；`maxDelta` 默认 0.1s，避免切后台回来时“跳帧”。
- `Tween`：对数字 / 数组 / 对象递归插值；`duration` 与 `delay` 单位毫秒；支持 `loop`、`yoyo`、`easing`、`onUpdate(value, rawProgress, tween)`、`onComplete`。
- `Timeline`：按毫秒顺序执行 `[{ duration, onUpdate, easing }]`，支持循环。
- `ease`：30+ 常用缓动 + `cubicBezier(x1,y1,x2,y2)`。
- `CanvasViewer.play((time, dt) => scene)`：渲染器内部复用同一个 Ticker；没有动画时自动停止订阅。
- `EpicyclePlayer`：傅里叶本轮的数据层播放器，输出场景，不依赖渲染器。

选择理由：

1. **统一时钟**：画面、补间、本轮、音频共用 `defaultTicker` 或默认共享节奏，不会出现多个 rAF 竞争。
2. **直接操作数据**：`scene.setTransform`、花瓣参数、颜色矩阵都是普通对象，Tween 的递归插值即可覆盖，无需 DOM。
3. **体积与可控性**：核心动画代码约数 KB，随库 tree-shaking；没有许可与版本升级风险。
4. **可替换**：`Tween` 接受自定义 `ticker`；以后若引入 GSAP/anime.js，可在 `onUpdate` 里把值写回场景，互不侵入。

### 3.2 可选协作

| 场景 | 建议 |
| --- | --- |
| 营销页 / 滚动驱动 / 复杂序列 | 引入 **GSAP + ScrollTrigger**，只把它当作时间线；每帧把数值映射到 cprds 参数 |
| SVG 路径变形、DOM UI 交错 | **anime.js v4** 或 **Motion**；几何仍由 cprds 生成 |
| 更高的 DOM 动画性能与弹簧 | **Motion**（WAAPI / spring） |
| 只要对象补间、想复用现成库 | **@tweenjs/tween.js**；能力与内置 Tween 接近，替换成本低 |
| 3D 骨骼 / 关键帧 / 动画混合 | **three.js `AnimationMixer` + `AnimationClip`** |
| 粒子/精灵规模渲染 | **PixiJS**；但会接管渲染后端，建议独立页面或独立图层 |

不推荐把 Two.js / p5.js 引入核心：它们提供的是另一套渲染运行时与场景图，和 `CanvasViewer` 的定位重叠，收益主要是“换一种画法”，代价是双份依赖与心智负担。

### 3.3 与音频同步

`SpectrumSynth` 以傅里叶分量的频率与振幅驱动 WebAudio 振荡器，UI 侧使用同一条 `dt` 推进本轮角度。若需要严格音画同步，建议：

- 以 `Ticker` 的 `time` 作为唯一时间源；
- 音频只做包络与音高映射，不用音频时钟反向驱动画面；
- 页面隐藏时调用 `viewer.stop()` 与 `synth.stop()`，回来后重置相位或续播。

---

## 4. 使用示例

### 4.1 补间场景参数

```js
import * as cprds from '../src/index.js';

const scene = cprds.fourierComplexFlower({ n_petals: 8, points: 512 });
const viewer = cprds.createViewer('#cv').render(scene, { fit: true });

cprds.tween({
  from: 0,
  to: Math.PI * 2,
  duration: 6000,
  loop: true,
  easing: cprds.ease.sineInOut,
  onUpdate: (v) => {
    scene.setTransform({ rotation: v });
    viewer.render(scene);
  },
});
```

### 4.2 时间线编排

```js
const tl = cprds.timeline();
tl.add(400, (p) => { title.style.opacity = p; })
  .add(800, (p) => { scene.scale(1 + p * 0.2); viewer.render(scene, { fit: false }); }, { easing: cprds.ease.backOut })
  .add(600, (p) => { bloom.style.opacity = p; });
tl.start();
```

### 4.3 本轮播放器

```js
const player = new cprds.EpicyclePlayer({
  coeffs: cprds.dft(outline),
  speed: 0.008,
  maxCircles: 60,
  trailLimit: 3000,
});

viewer.play((time, dt) => {
  player.step(dt);
  return player.group();
});
```

### 4.4 3D：交给 three.js

```js
const group = cprds.toThreeObject(cprds.flower(1, 1, 4), THREE);
scene3.add(group);

// 对象级动画用 three 自己的系统
const q0 = group.quaternion.clone();
const q1 = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI / 2, 0));
const clock = new THREE.Clock();

function loop3D() {
  const t = (clock.getElapsedTime() % 6) / 6;
  group.quaternion.slerpQuaternions(q0, q1, cprds.ease.sineInOut(t));
  renderer.render(scene3, camera);
  requestAnimationFrame(loop3D);
}
```

---

## 5. 性能建议

- 画面与补间共用一个 Ticker；不要为每个对象创建 rAF。
- 大规模静态线条优先用 `toThreeLineSegments` / `sceneLineSegments` 合并绘制。
- 本轮的 `trailLimit`、`maxCircles`、DFT 采样点数是最直接的性能旋钮。
- 复杂场景每帧只重建“发生变化的部分”，静态背景可缓存为离屏 Canvas（后续可加 `Layer` 支持）。
- `Ticker.maxDelta` 防止页面切回时出现巨大的 `dt`；对物理类动画应自行做子步进。

---

## 6. 参考链接

- anime.js：<https://animejs.com/>
- GSAP：<https://gsap.com/>
- Motion：<https://motion.dev/>
- @tweenjs/tween.js：<https://github.com/tweenjs/tween.js/>
- Three.js AnimationMixer：<https://threejs.org/docs/#api/en/animation/AnimationMixer>
- Web Animations API：<https://developer.mozilla.org/docs/Web/API/Web_Animations_API>
- Two.js：<https://two.js.org/>
- PixiJS：<https://pixijs.com/>
- p5.js：<https://p5js.org/>

> 体积、许可与功能以各项目官方文档为准；本文的取舍基于 cprds.js 的场景图 + Canvas 数据动画场景。