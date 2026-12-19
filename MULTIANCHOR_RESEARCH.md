# 三个及以上固定锚点的布局：研究笔记

日期：2026-12-19。范围：`f2toy` 仓库 0.35.0 的 toy 价格泛函

\[
P(p)=\sum_e \frac{b_e}{2}\operatorname{perim}\!\big(\operatorname{conv}\{p_v:v\in P_e\}\big).
\]

只使用本地代码与初等数学推理，没有联网或代理，也不涉及 ATG 一般定理或公开大猜想。完整证明、用法与边界见 `docs/math/layout-multianchor.md`；实现与测试在 `f2toy/layout_anchors.py`、`tests/test_layout_anchors.py`。

## 1. 任务与边界

`f2toy/layout.py`（0.35.0）已经证明：

- 固定两个锚点、距离为 1：任意方指标的最小总价 = 超图最小 \(s\)-\(t\) 割；
- 不预选锚点、点集直径恰为 1：最小总价 = 全局最小割。

`LAYOUT_RESEARCH.md` 留下的问题是三个及以上固定锚点：这不再是割公式，而是 Fermat–Weber / Steiner 型连续凸优化。本次工作不改 `layout.py`、`polar.py`、版本号、`CHANGELOG.md`、`__init__.py`、`mkdocs.yml`，只新增四个文件：

- `f2toy/layout_anchors.py`
- `tests/test_layout_anchors.py`
- `docs/math/layout-multianchor.md`
- `MULTIANCHOR_RESEARCH.md`（本文件）

## 2. 结论摘要

| 结论 | 严格性 | API |
|---|---|---|
| 三个锚点、一个自由点、三条单位权二方边：最大角 \(\ge120^\circ\)（含共线）取该顶点，值为两邻边之和；否则取 Fermat 点，值为 \(\sqrt{(a^2+b^2+c^2+4\sqrt3\Delta)/2}\) | 解析证明 | `three_anchor_star_min_price`, `three_anchor_star_minimizer` |
| 四个严格凸锚点、一个自由点、四条单位权二方边：最小值为两条对角线长度之和，在对角线交点取到 | 解析证明 | `four_anchor_star_min_price`, `four_anchor_star_minimizer` |
| 任意 \(n\) 个正 \(n\) 边形锚点、等权星形：最小值为 \(nR\)，在圆心取到 | 解析证明（对称性 + 凸性） | 仅文档/测试 |
| 任意图、任意锚点集：只用每个指标中固定锚点的凸包，总价 \(\ge\) 锚点半周长和；落在锚点凸包内的布局取等 | 解析证明 | `anchor_hull_lower_bound` |
| 固定锚点后总价关于所有自由坐标为凸函数；最小值总存在；单自由点的最小值点在锚点凸包内 | 解析证明 | 结构性结论（数值 toy 依赖它） |
| 单个自由点的嵌套三分搜索 | **数值 toy**，返回可行布局价格（上界），不是解析全局证书 | `numeric_single_free_min_price` |

另外得到两个明确的「不可推广」反例/更正：

1. **\(K_4\) 等边三锚点的完整最小值是 \(3+\sqrt3\)，不是 \(\sqrt3\)。** 旧笔记写的 \(\sqrt3\) 只是依赖自由点的三条边的最小值，也就是星形 \(K_{1,3}\) 的值。固定三条边各贡献 1，共 3，不能省。
2. **多锚点问题没有割公式。** 星形 \(K_{1,3}\) 的等边三锚点最小值是 \(\sqrt3\)，它的割值全是整数 \(1,2,3\)；自由点也不能限制在锚点上（锚点处最好为 2）。

## 3. 数学要点（证明细节见 docs）

### 3.1 凸性与存在性

对有限点集 \(S\) 用 Cauchy 宽度公式

\[
\tfrac12\operatorname{perim}(\operatorname{conv}S)
=\tfrac12\int_0^\pi w_S(\theta)\,d\theta,\qquad
w_S(\theta)=\max_{v\in S}\langle p_v,u_\theta\rangle-\min_{v\in S}\langle p_v,u_\theta\rangle .
\]

每个 \(w_{P_e}(\theta)\) 是凹/凸仿射函数之差（最大减最小），对所有自由顶点联合凸；非负权和与积分保持凸性，所以总价凸。线段/点退化情形公式直接验证成立。

存在性：忽略零位宽和单点指标，用有效指标取连通分量。无锚点分量把所有顶点塌缩到一点，贡献 0；含锚点分量上，若自由点离锚点距离为 \(R\)，沿有效指标路径长度至多 \(k\)，某条边两个参加者距离至少 \(R/k\)，该指标半周长至少为这个直径，故总价至少 \(b_eR/k\to\infty\)，分量强制；连续函数在强制分量上取到最小值。

单自由点位置：设其余锚点凸包为 \(H\)。若 \(x\notin H\)，向 \(H\) 的投影方向，每个依赖 \(x\) 的指标 \(e\) 的目标 \(\frac{b_e}{2}\operatorname{perim}(\operatorname{conv}(K_e\cup\{x\}))\) 的梯度（切点单位向量之和的一半）与指向 \(H\) 的方向内积严格为正（投影不等式），所以向 \(H\) 移动会降价，最小值点必在 \(H\) 内。这给数值搜索限定包围盒提供了严格依据。

### 3.2 三锚点 Fermat–Weber 定理

目标 \(F(x)=\sum_i|x-a_i|\) 凸。在非锚点处 \(\nabla F=\sum_i (x-a_i)/|x-a_i|\)。若三单位向量和为零，两两点积需为 \(-1/2\)，即夹角 \(120^\circ\)。

在顶点 \(A\) 处，次微分是 \(\frac{A-B}{|A-B|}+\frac{A-C}{|A-C|}\) 加单位圆盘。它含 0 当且仅当该二向量和的模 \(2\cos(A/2)\le1\)，即 \(A\ge120^\circ\)。由凸性，此时顶点就是全局最小值点，值为两邻边之和。共线时中间点角为 \(180^\circ\)，归入此情形，值为两端距离。

若所有角 \(<120^\circ\)，极小点不在顶点，梯度为零，三个单位向量两两成 \(120^\circ\)。设极小点到三顶点距离为 \(x,y,z\)，三边平方为

\[
a^2=y^2+z^2+yz,\quad b^2=z^2+x^2+zx,\quad c^2=x^2+y^2+xy,
\]

三块面积之和给出 \(4\sqrt3\Delta=3(xy+yz+zx)\)，从而

\[
a^2+b^2+c^2+4\sqrt3\Delta=2(x+y+z)^2,
\]

开方就是公式。最大边 \(L\) 与另两边 \(p,q\) 满足 \(L^2\ge p^2+q^2+pq\) 等价于最大角 \(\ge120^\circ\)，也涵盖共线情形。

Fermat 点坐标用重心坐标 \(a/\sin(A+60^\circ):b/\sin(B+60^\circ):c/\sin(C+60^\circ)\) 返回；实现里在 120° 边界用相对容差 \(10^{-12}\) 判分支（两分支在边界连续同值）。

### 3.3 四锚点凸四边形

循环顺序 \(A,B,C,D\)，对角线交于 \(Q\)。三角不等式：

\[
|x-A|+|x-C|\ge|AC|,\quad |x-B|+|x-D|\ge|BD|.
\]

相加得下界，\(x=Q\) 同时取等，且只有 \(Q\) 同时在两条线段上，故唯一。非凸或共线四点抛 `ValueError`（对任意四点配对下界仍成立，但一般不能同时取等）。

### 3.4 锚点凸包下界

对每个指标 \(e\)，固定锚点集 \(A_e=P_e\cap A\)，凸包 \(H_e=\operatorname{conv}p(A_e)\)。因为 \(H_e\subseteq\operatorname{conv}p(P_e)\)，半周长对凸集包含单调，所以 \(h(P_e)\ge h(A_e)\)。求和

\[
P(p)\ge \sum_e b_e h(A_e).
\]

实现 `anchor_hull_lower_bound(graph, fixed)` 用 `graph.layout` 里的固定点坐标计算，逐指标用 `price_bits`，支持任意方指标、平行指标、零位宽和单点。若某布局让每个指标的自由参加者都落在该指标的锚点凸包里（无锚点的指标则自由参加者全部重合），则凸包不变，下界可达，该布局即最优。这是充分条件不是必要条件；位宽 0 的指标自动等号。

已知不紧的例子：星形 \(K_{1,3}\) 下界 0、真值 \(\sqrt3\)；\(K_4\) 下界 3、真值 \(3+\sqrt3\)。已知紧的例子：\(\{a,b,x\}\) 的 \(x\) 在线段 \(ab\) 上任意点；四参加者超边 \(\{a,b,c,x\}\) 的 \(x\) 在锚点三角形内。

### 3.5 数值 toy 的定位

`numeric_single_free_min_price(graph, free, iterations=60)`：固定其余顶点，在锚点包围盒内做嵌套三分搜索（内层 \(y\)、外层 \(x\)）。它依赖凸性，输出的是某个具体可行点的真实价格，因此是**真实最小值的上界近似**；它没有解析证书、没有严格误差界，不能当成下界或全局最优证明。真正严格的下界来自 `anchor_hull_lower_bound`。

## 4. 尝试过但没有做成闭式的方向

- **加权三点星形**：\(\sum_i w_i|x-a_i|\) 内点条件是 \(\sum_i w_i(x-a_i)/|x-a_i|=0\)，三个单位向量不再两两 \(120^\circ\)，若权重构成三角形则夹角由余弦定理决定，值没有初等闭式。位宽不同时会遇到。
- **四个以上一般锚点**：几何中位数没有初式；只有凸四边形（对角线和）和正则多边形（圆心，对称性 + 凸性）等特例。
- **多个自由点的任意图**：只有联合凸性、存在性和锚点凸包下界。K4 只有一个自由点所以精确；给两个自由点和一般超边时没有闭式，也没有实现多自由点的数值 solver。
- **三方超边含自由点**：\(\{x,a,b\}\) 的价格是 \(\frac{b_e}{2}(|x-a|+|x-b|+|a-b|)\)，依赖 \(x\) 的部分是加权星形；比二方边多出固定项和半权，但仍可归到加权几何中位数。四方及以上凸包周长依赖自由点的方式更复杂。
- **凸性之外的结构**：最优布局集合的完整刻画、退化最优布局、三维/其他范数/其他约束都未处理。

## 5. 实现与 API

`f2toy/layout_anchors.py` 只依赖标准库与仓内 `f2toy.cost`、`f2toy.tensor_graph`。`__all__`：

- `three_anchor_star_min_price(anchors, *, bits=1.0) -> float`
- `three_anchor_star_minimizer(anchors) -> Point`
- `four_anchor_star_min_price(anchors, *, bits=1.0) -> float`
- `four_anchor_star_minimizer(anchors) -> Point`
- `anchor_hull_lower_bound(graph, fixed) -> float`
- `numeric_single_free_min_price(graph, free, *, iterations=60) -> tuple[float, Point]`

**需 lead 在顶层导出的名字**：上面六个名字。`f2toy/__init__.py` 本次按约定没有修改。

参数校验：锚点坐标有限且长度 2；三点/四点锚点两两不同；bits 有限非负；`anchor_hull_lower_bound` 的固定点必须在图中（否则 `KeyError`）；数值 toy 的 `free` 必须在图中（`KeyError`），`iterations <= 0` 抛 `ValueError`。

## 6. 验证记录

- 新增 `tests/test_layout_anchors.py`，19 个测试，覆盖：
  - 等边、直角等腰、一般不等边三角形的 Fermat 值/点；直角等腰取值为 \(\sqrt{2+\sqrt3}\)、极小点为 \(((3-\sqrt3)/6,(3-\sqrt3)/6)\)；一般三角形处梯度为 0、三夹角 120°；
  - 恰好 120°、150°、共线三种顶点情形；bits 缩放、0 bits 与参数校验；
  - 单位正方形与不规则凸四边形（对角线交点 \((1.2,0.8)\)，值和）；非凸/共线/重复点拒绝；
  - 锚点凸包下界：嵌入自由点的超边、线段上任意点取等的三方超边、多自由点下界有效性、空固定集和未知固定点；
  - \(K_4\) 等边三锚点值 \(3+\sqrt3\)（并验证解析、数值、割值 3 的关系）；星形 \(K_{1,3}\) 值 \(\sqrt3\)、锚点处 2、下界 0、全局割值 1；
  - 凸性沿线段检验；正五边形数值回归（值 5，圆心在 1e-4 内）；孤立自由点/单顶点图与参数校验。
- 全量测试：
  `%TEMP%\f2toy-build-validate\venv\Scripts\python.exe -m unittest discover -s tests -q`
  结果 `Ran 180 tests ... OK`（原 161 + 新 19），耗时约 1 秒。
- `ruff check f2toy/layout_anchors.py tests/test_layout_anchors.py` 通过。
- `mypy f2toy/layout_anchors.py` 通过（仓内已有 `f2toy/hodge.py` 的无关 note 不影响）。
- 未修改任何被禁止的文件；`git status` 只应出现上述四个新增文件。

## 7. 新颖性与边界声明

三锚点 Fermat–Weber 公式、四锚点凸四边形对角线结论都是经典初等结果；本文做的是把它们逐条核对后放进本仓库的 toy 价格模型，给出自足证明、API、反例更正与测试记录。不声称任何文献意义上的新定理，更不声称 ATG 或公开猜想层面的结果。数值 toy 只是方便观察单自由点行为，不是全局优化证书。
