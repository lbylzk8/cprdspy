# cprdspy/CPR_js — 早期纯 JS 原型（CPRSP.js + CPRSJ.html）

> 定位：把 Python 原型 `CPRSP.py` 的绘图函数直接翻译成浏览器里的 Plotly.js 调用，**没有构建、没有 npm、没有模块系统**。
> 相关：[仓库根 README](../../README.md) · [Python 原型 CPR_Dashborad](../CPR_Dashborad/README.md) · 现代 JS 版：[cprds-js](../../cprds-js/README.md)

## 这个目录提供什么

这是 2025 年春的浏览器实验，两个入口文件各管一件事：

| 文件 | 作用 | 依赖 |
|---|---|---|
| `CPRSP.js` | 定义 15 个全局绘图/取点函数，直接调用 `Plotly.newPlot('plot', ...)` 画到固定 id 的 div | 页面里必须有 `#plot`、Plotly.js；`arc*` 还需要 `numeric.js` |
| `CPRSJ.html` | 模仿 Dash 版式的单页 UI：左侧 8 个文本框 + 绘制/清除按钮，右侧 Plotly 图 | Plotly.js CDN；**不加载 `CPRSP.js`**，图形是 `generateMockData()` 造的正弦曲线 |
| `test.html` | `CPRSP.js` 的试玩页：引入 Plotly + numeric + CPRSP.js，调用 `arc(...)` | Plotly.js、numeric.js CDN |
| `Arcs/arc.ipynb` | 0 字节空文件 | — |
| `Circles/` `Dots/` `Flowers/` `Lines/` `Spirals/` `Stars/` `Waves/` | 空目录，早期按模块拆分的占位 | — |

关键事实：`CPRSJ.html` 不引用 `CPRSP.js`，它只是「像 Dash 一样有输入框和按钮」的界面原型；真正调用数学函数的是 `test.html` 里的 `CPRSP.js`。两个页面都不需要 Python，但都依赖 CDN，离线打不开。

## 怎么在浏览器里打开

没有 `package.json`、没有 `npm install`，直接双击即可（ES module 也没有，`file://` 不会被 CORS 拦）：

1. **试玩绘图函数**：打开 `test.html`。它加载 Plotly 与 numeric，执行 `arc([0,0],[1,0],[0,1],'#0f0')`。注意 `arc` 只**返回**数据、不画图，所以当前页面实际是空白的（见「常见坑」）。
2. **看界面原型**：打开 `CPRSJ.html`，填 8 个输入框后点「绘制图表」。它把输入 `eval()` 后交给 `generateMockData()`，画出的不是 CPR 图形。

如果不想依赖 `file://`，也可以在 `CPR_js` 目录起一个静态服务器（会常驻，标 `# doc-skip`）：

```bash
# doc-skip  # 需要常驻服务，校验器跳过
cd cprdspy/CPR_js
..\..\.venv\Scripts\python.exe -m http.server 8000
# http://127.0.0.1:8000/test.html
```

## CPRSP.js 的函数一览

签名与 `CPR_Dashborad/CPRSP.py` 基本逐行对应（同名、同参数、同默认值），但 JS 版不是统一返回 `(x, y)`：`circle` / `circle_p` / `ConcentricCircles_*` 直接画到 `#plot`，`arc*` 返回 `{data, layout}` 由调用方画，波函数本来想返回 fig 但当前实现会抛错。

| 函数 | 作用 | 返回 / 副作用 | 当前可用性 |
|---|---|---|---|
| `circle(center, radius, color='blue')` | 圆，10 万个采样点 | `Plotly.newPlot('plot', ...)` | 可用 |
| `circle_p(center, point, color='blue')` | 圆心 + 圆上一点定圆 | 画图 | 可用 |
| `ConcentricCircles_o(center, n, d, radius, color='blue')` | 等差**向外** n 圈 + 中心点 | 画图 | 可用 |
| `ConcentricCircles_i(center, n, d, radius, color='blue')` | 等差**向内** n 圈 | 画图 | 可用 |
| `ConcentricCircles_Pro_o(center, n, q, radius, color='blue')` | 等比向外，半径 `radius * q^i` | 画图 | 可用 |
| `ConcentricCircles_Pro_i(center, n, q, radius, color='blue')` | 等比向内，半径 `radius / q^i` | 画图 | 可用 |
| `wave_circle_ari_o(A, F, P, color, theta=0, R=1)` | 等差向外波形圆 | 本应画图 | **抛 `TypeError`** |
| `wave_circle_ari_i(A, F, P, color, theta=0, R=1)` | 等差向内波形圆 | 本应返回 fig | **抛 `TypeError`** |
| `wave_circle_pro_o(A, F, P, color, theta=0, R=1)` | 等比向外波形圆 | 本应返回 fig | **抛 `TypeError`** |
| `wave_circle_pro_i(A, F, P, color, theta=0, R=1)` | 等比向内波形圆 | 本应返回 fig | **抛 `TypeError`** |
| `wave_circle_ari(A, F, P, color, theta=0, R=1)` | 等差双向波形圆 | — | **`ReferenceError`** |
| `wave_circle_pro(A, F, P, color, theta=0, R=1)` | 等比双向波形圆 | — | **`ReferenceError`** |
| `arc(center, point1, point2, color='blue')` | 由三点定弧（顺时针） | 返回 `{data, layout}`，**不画图** | 可用（需 numeric） |
| `arc_inverse(center, point1, point2, color='blue')` | 反向弧 | 返回 `{data, layout}` | 可用（需 numeric） |
| `arc_degree(center, radius, angle1, angle2, color='b')` | 由起止角画弧 | `angle1 < angle2` 时返回对象，否则 `undefined` | 可用（需 numeric） |

为什么波函数全坏：`ConcentricCircles_*` 只调用 `Plotly.newPlot(...)`，**没有 `return`**；波函数却写 `ConcentricCircles_o(...).data` 或 `let fig = ConcentricCircles_o(...); fig.data.push(...)`，对 `undefined` 取属性直接抛错。`wave_circle_ari` / `wave_circle_pro` 依赖的 `ConcentricCircles` / `ConcentricCircles_Pro` 在文件里被整段注释掉了，所以是未定义引用。

## 示例

试玩 `CPRSP.js` 的正确姿势（HTML 片段，不是完整页面；`numeric` 只有 `arc*` 需要）：

```html
<script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/numeric/1.2.6/numeric.min.js"></script>
<script src="CPRSP.js"></script>

<div id="plot" style="width:800px;height:800px"></div>

<script>
  // 1) 这些函数自己会 newPlot，直接调用即可
  circle([0, 0], 1, '#0f0');
  ConcentricCircles_o([0, 0], 4, 0.5, 1, '#00d4ff');

  // 2) arc / arc_inverse / arc_degree 只返回数据，必须自己画
  const r = arc([0, 0], [1, 0], [0, 1], '#ff6bcb');
  Plotly.newPlot('plot', r.data, r.layout);
</script>
```

在 Node/控制台里验证函数只返回数据、不碰 DOM：

```javascript
// 需要先提供 numeric 与 Plotly 桩；浏览器里由 <script> 提供
const r = arc([0, 0], [1, 0], [0, 1]);
console.log(r.data[0].x.length);   // 10000
```

`CPRSJ.html` 的核心逻辑是「输入 → eval → 造数据 → addTraces」，与 CPR 数学无关：

```javascript
const convertedValues = inputs.map((value) => {
  try { return eval(value); } catch { return value; }
});
const newTrace = generateMockData(convertedValues);
Plotly.addTraces('plot', newTrace);
```

## 与 Python 端的关系

- `CPRSP.js` 的签名与 `CPR_Dashborad/CPRSP.py` 一致，例如 `wave_circle_ari_o(A, F, P, color, theta=0, R=1)`、`ConcentricCircles_o(center, n, d, radius, color='blue')`，可以把它看成一个**手工翻译的浏览器分支**。
- `CPRSJ.html` 对应 `CPR_Dashborad/app.py` 的「文本框 + 绘制/清除」交互，但 Python 版真的调用 `flowers_flower_by_petal_multi`，JS 版只造 mock 数据。
- 这条分支后来被两条线取代：Python 端演进为 `CPR_Dashborad/APP` → `Web_App`；JS 端重写为有构建、有测试、与 Python 几何逐点对齐的 `cprds-js`。新代码不要基于 `CPR_js` 扩展。

## 常见坑

1. **`arc()` 不会自动画图。** 它返回 `{data, layout}`；`test.html` 只写了 `arc(...)`，没有 `Plotly.newPlot`，所以页面空白。要么补一行 newPlot，要么改用 `circle` 这类会自绘的函数。
2. **`numeric` 是隐藏依赖。** `arc` / `arc_inverse` / `arc_degree` 内部用 `numeric.linspace`，页面忘了引 numeric.js 就报 `numeric is not defined`；`circle` 系列不需要它。
3. **所有函数写死 `#plot`。** 一个页面只能有一个图；要并排画多个图必须改源码里的 id。
4. **函数被重复定义。** `wave_circle_ari_o`、`wave_circle_ari_i` 等在文件里出现 2–3 次，JS 后定义覆盖前定义；读代码时以最后一次为准（文件后半段）。
5. **`arc_degree` 在 `angle1 >= angle2` 时静默返回 `undefined`。** 不会报错，调用方要自己判断。
6. **采样点极多。** 每个圆 100000 点，同心圆 6 圈就是 60 万点；即使修好波函数，浏览器也会很卡。现代版 `cprds-js` 默认点数已大幅降低。
7. **CDN 版本老旧且需联网。** `plotly-latest.min.js` 锁的是旧版 Plotly；离线或 CDN 被墙时页面全白。
8. **没有模块化。** 所有函数是全局变量，不能 `import`/`export`；与 `cprds-js` 的 ESM/IIFE 不是一回事。

## 相关文档

- Python 原型：[cprdspy/CPR_Dashborad](../CPR_Dashborad/README.md)
- 现行 Dash 画廊：[cprdspy/Web_App](../Web_App/README.md)
- 现代 JS 库（推荐）：[cprds-js](../../cprds-js/README.md)
