# 固定三个及以上锚点的最小布局

这个 toy 的价格仍是 `f2toy.tensor_graph.TensorGraph` 的半周长价格。设布局为 \(p_v\in\mathbb R^2\)，指标 \(e\) 的参加者集合为 \(P_e\)，位宽 \(b_e\ge 0\)，并记

\[
h(S)=\tfrac12\operatorname{perim}\big(\operatorname{conv}\{p_v:v\in S\}\big),\qquad
P(p)=\sum_e b_e\,h(P_e).
\]

两个固定锚点和「不预选锚点、只固定直径」的情形已经在 [最小布局：割、超图割与直径归一化](layout.md) 中化成了割。固定三个及以上锚点后，问题成为凸的连续几何优化，一般不再有割公式。本文只记录在这个 toy 价格泛函上能严格证明的特例、下界和反例，并给出一个明确标注为近似的数值 toy。实现位于 `f2toy/layout_anchors.py`，不修改既有的 `layout.py` 与 `polar.py`。

本页不涉及 ATG 一般定理或公开大猜想。

## 0. 结论速览

| 问题 | 结论 | API |
|---|---|---|
| 三个锚点，一个自由点连三条单位权二方边（Fermat–Weber 问题） | 最大角 \(\ge120^\circ\)（含共线）时取该顶点，值等于两邻边之和；否则取 Fermat 点，闭式见 §2 | `three_anchor_star_min_price`, `three_anchor_star_minimizer` |
| 四个锚点，一个自由点连四条单位权二方边，四锚点严格凸 | 最小值等于两条对角线长度之和，在对角线交点取到 | `four_anchor_star_min_price`, `four_anchor_star_minimizer` |
| 任意图、任意锚点集，其余顶点自由 | 只看每个指标里固定锚点的凸包，得到一个一般下界；详见 §3 | `anchor_hull_lower_bound` |
| 任意锚点配置、只有一个自由点 | 价格关于自由点坐标是凸函数；最小值一定在其余顶点的凸包内 | 结构性定理（§1） |
| 只有一个自由点的数值 toy | 嵌套三分搜索，返回一个具体布局的价格（真实最小值的上界） | `numeric_single_free_min_price` |

三个需要特别记住的反例/更正：

1. **\(K_4\) 的等边三锚点最小值是 \(3+\sqrt3\)，不是 \(\sqrt3\)。** 固定的三条边 \(ab,bc,ca\) 各长 1，已经固定贡献 \(3\)；另外三条边 \(xa,xb,xc\) 的和最小为 \(\sqrt3\)（在重心取到）。\(\sqrt3\) 是星形 \(K_{1,3}\) 的最小值，也是 \(K_4\) 中依赖自由点的那部分的最小值。两者不要混。
2. **多锚点最小值不是任何割值。** 星形 \(K_{1,3}\) 三叶锚点为边长 1 的等边三角形时，最小值是 \(\sqrt3\)；它的所有非平凡割值都是整数 \(1,2,3\)。
3. **自由点不能限制在锚点位置上。** 同一个星形在自由点取任一锚点时价格是 \(2\)，在重心是 \(\sqrt3<2\)。

## 1. 一般结构：凸性、存在性、单个自由点的位置

### 1.1 Cauchy 宽度公式与凸性

对有限点集 \(S\subset\mathbb R^2\) 和单位向量 \(u_\theta=(\cos\theta,\sin\theta)\)，记宽度

\[
w_S(\theta)=\max_{v\in S}\langle p_v,u_\theta\rangle-\min_{v\in S}\langle p_v,u_\theta\rangle .
\]

平面凸集（包括退化成线段和点的情形）满足 Cauchy 周长公式

\[
\frac12\operatorname{perim}(\operatorname{conv}S)
=\frac12\int_0^\pi w_S(\theta)\,d\theta .
\tag{1}
\]

线段 \(\{u,v\}\) 时左边是 \(|u-v|\)，右边是 \(\frac12\int_0^\pi |\langle p_u-p_v,u_\theta\rangle|\,d\theta=|u-v|\)，所以退化情形也成立。

**定理 1（凸性）** 固定锚点坐标、视所有自由顶点的坐标为变量，总价 \(P\) 是自由坐标的凸函数。

证明：对每个固定 \(\theta\)，\(w_{P_e}(\theta)=\max_{v\in P_e}\langle p_v,u_\theta\rangle-\min_{v\in P_e}\langle p_v,u_\theta\rangle\) 是若干仿射函数的最大值减去最小值，因此对所有自由坐标是凸的。乘以 \(b_e\ge0\)、对 \(e\) 求和、再对 \(\theta\) 积分，由 (1) 得 \(P\) 凸。∎

直接推论：

- 只有一个自由点时，\(F(x)=P(\dots,x,\dots)\) 是 \(\mathbb R^2\) 上的凸函数；任何满足 \(0\in\partial F(x)\) 的点都是全局最小值点，不存在非全局的局部极小。
- 两个非共线锚点以上的等权星形，其目标 \(\sum_i|x-a_i|\) 是严格凸的（任意两个不同点 \(x,y\) 的中点等号成立要求每个锚点都在直线 \(xy\) 上，与非共线矛盾），因此 Fermat 点唯一。

### 1.2 最小值的存在性

称位宽 \(b_e>0\) 且至少有两方的指标为**有效指标**；用有效指标把共享参加者的顶点连起来，得到若干连通分量。零位宽指标和单点指标恒为 0，可以忽略。

- **不含锚点的分量**：把该分量所有自由顶点放到同一个点，分量内每个有效指标的参加者全部重合，价格 0。不同分量之间没有有效指标相连，所以这些分量对总价的贡献恰为 0。
- **含锚点的分量**：若某自由顶点 \(v\) 到某锚点 \(a\) 的距离为 \(R\)，沿分量内一条连接 \(v\) 与 \(a\) 的有效指标路径
  \[
  v=v_0\mathrel{-}_{e_1}v_1\mathrel{-}_{e_2}\cdots\mathrel{-}_{e_k}v_k=a
  \]
  有 \(R\le\sum_{i=1}^k |p_{v_{i-1}}-p_{v_i}|\)，故某一项 \(|p_{v_{i-1}}-p_{v_i}|\ge R/k\)。该指标 \(e_i\) 的凸包直径至少是这个距离，而半周长不小于直径，于是
  \[
  P(p)\ge b_{e_i}\frac{R}{k}.
  \]
  路径长度 \(k\) 有与布局无关的上界（分量有限），所以 \(P\to\infty\) 当自由顶点远离锚点。分量上的目标是连续且强制的，最小值存在。

综上，**任意锚点配置、任意自由顶点集合，最小值都存在**（在含锚点分量上取到最小值，在不含锚点分量上把顶点塌缩到一点即可）。

### 1.3 单个自由点位于锚点凸包内

设只有一个自由顶点 \(x\)，其余顶点是固定在锚点位置上的锚点集 \(A\)，\(H=\operatorname{conv}\{p_a:a\in A\}\)。则存在一个最小值点 \(x^\ast\in H\)。

证明要点：若 \(x\notin H\)，令 \(h\) 为 \(x\) 在 \(H\) 上的投影，方向 \(d=x-h\)。对每个包含 \(x\) 且含固定参加者的指标 \(e\)，令 \(S_e\subseteq A\) 是它的固定参加者，\(K_e=\operatorname{conv}p(S_e)\subseteq H\)，则 \(x\notin K_e\)。标准切线计算给出

\[
\nabla_x\Big(\tfrac12\operatorname{perim}(\operatorname{conv}(K_e\cup\{x\}))\Big)
=\frac12\left(\frac{x-u_e}{|x-u_e|}+\frac{x-v_e}{|x-v_e|}\right),
\]

其中 \(u_e,v_e\in K_e\subseteq H\) 是从 \(x\) 看 \(K_e\) 的两个切点（\(|S_e|=1\) 时两点重合，右端仍给出单位向量）。投影性质给出 \(\langle h-w,x-h\rangle\le0\) 对所有 \(w\in H\)，于是对 \(w=u_e,v_e\) 有

\[
\langle x-w,d\rangle=|d|^2+\langle h-w,d\rangle\ge |d|^2>0 .
\]

所以每个依赖 \(x\) 的非零项沿方向 \(d\) 的方向导数都严格为正；向 \(h\) 移动到足够小的距离会严格降低总价。故最小值点不可能在 \(H\) 外。只含 \(x\) 的单点指标价格为 0，不影响结论。∎

这条结论是下方数值 toy 只在锚点包围盒内搜索的依据。

### 1.4 为什么不再有割公式

割公式的本质是：固定两个距离为 1 的锚点后，把任意布局投影到它们的连线方向，用层饼公式逐层割。三个锚点固定在等边三角形上以后，没有单一方向可以同时把三个锚点的约束压成一条线；自由度变成一个真正的二维凸优化。星形 \(K_{1,3}\) 的最小值是 \(\sqrt3\approx1.732\)，而它的所有割值都是整数 \(1,2,3\)，已经说明任何「把割值当答案」的推广都不成立。

## 2. 可严格证明的特例

### 2.1 三个锚点的星形：Fermat–Weber 点

设三个锚点 \(A,B,C\) 固定且两两不同，一个自由顶点 \(x\) 分别与它们由位宽为 1 的二方指标相连：

\[
\min_{x\in\mathbb R^2}\Big(|x-A|+|x-B|+|x-C|\Big).
\tag{2}
\]

位宽为 \(b\) 时整体乘 \(b\)。记三边

\[
a=|B-C|,\qquad b=|C-A|,\qquad c=|A-B|,
\]

角 \(A,B,C\) 分别与 \(a,b,c\) 相对，面积为 \(\Delta\)。

**定理 2（三锚点 Fermat–Weber 值）**

1. 若某个角 \(\ge120^\circ\)（包括三点共线），则 (2) 的最小值在该角的顶点取到，等于该顶点两条邻边长度之和。等价地，若三边按 \(p\le q\le L\) 排列，条件是
   \[
   L^2\ge p^2+q^2+pq,
   \tag{3}
   \]
   最小值为 \(p+q\)。
2. 若三个角都 \(<120^\circ\)，则最小值在唯一的 Fermat 点 \(X\) 取到，该点满足
   \[
   \angle AXB=\angle BXC=\angle CXA=120^\circ,
   \]
   并且
   \[
   \boxed{\ \min_x\big(|x-A|+|x-B|+|x-C|\big)
   =\sqrt{\frac{a^2+b^2+c^2+4\sqrt3\,\Delta}{2}}\ }.
   \tag{4}
   \]

**证明。** 目标 \(F(x)=\sum_i|x-a_i|\) 凸且强制，最小值存在（也可由 §1.2）。在 \(x\notin\{A,B,C\}\) 处可微，梯度为

\[
\nabla F(x)=\frac{x-A}{|x-A|}+\frac{x-B}{|x-B|}+\frac{x-C}{|x-C|},
\tag{5}
\]
即三个从锚点指向 \(x\) 的单位向量之和。

*在顶点处*：在 \(x=A\) 处次微分是 \(\frac{A-B}{|A-B|}+\frac{A-C}{|A-C|}\) 加上闭单位圆盘。\(0\) 属于这个次微分当且仅当这两个单位向量之和的模不超过 1，即

\[
2\cos\frac{A}{2}\le1
\iff A\ge120^\circ .
\]

由凸性，此时 \(A\) 是全局最小值点，值为 \(|A-B|+|A-C|\)。若三点共线，中间点的角是 \(180^\circ\)，同样落在顶点情形，最小值为两端距离，即两邻边之和。

*三个角都 \(<120^\circ\)*：此时没有顶点满足次微分含 0，最小值点 \(X\) 不在顶点上。由 (5) 得三个单位向量之和为 0。三个单位向量和为零必有任意两者夹角 \(120^\circ\)：由 \(|u+v|=|-w|=1\) 得 \(2+2\cos\angle(u,v)=1\)，即 \(\cos\angle(u,v)=-\tfrac12\)。记

\[
x=|X-A|,\quad y=|X-B|,\quad z=|X-C| .
\]

由于 \(\angle BXC=\angle CXA=\angle AXB=120^\circ\)，余弦定理给出

\[
a^2=y^2+z^2+yz,\qquad
b^2=z^2+x^2+zx,\qquad
c^2=x^2+y^2+xy .
\]

相加得

\[
a^2+b^2+c^2=2(x^2+y^2+z^2)+(xy+yz+zx).
\]

另一方面三角形 \(ABC\) 被 \(X\) 分成三个顶角为 \(120^\circ\) 的三角形，

\[
\Delta=\tfrac12\sin120^\circ\,(xy+yz+zx)
=\tfrac{\sqrt3}{4}(xy+yz+zx),
\]

故 \(4\sqrt3\,\Delta=3(xy+yz+zx)\)，从而

\[
a^2+b^2+c^2+4\sqrt3\,\Delta
=2(x^2+y^2+z^2)+4(xy+yz+zx)
=2(x+y+z)^2.
\]

开方即得 (4)。非共线时 \(\sum_i|x-a_i|\) 严格凸，Fermat 点唯一。∎

**角条件的代数形式。** 设 \(L\) 是最大边，\(p,q\) 是另外两边。最大角 \(C\) 满足

\[
\cos C=\frac{p^2+q^2-L^2}{2pq}\le-\frac12
\iff L^2\ge p^2+q^2+pq,
\]

这就是 (3)；共线时 \(L=p+q\) 自动满足严格不等式。实现里对这个比较使用相对容差 \(10^{-12}\)，避免恰为 \(120^\circ\) 时浮点舍入把情形判反（两分支在 \(120^\circ\) 处连续，值相同）。

**Fermat 点的坐标。** 三个角都 \(<120^\circ\) 时，Fermat 点的三线坐标是 \(\csc(A+60^\circ):\csc(B+60^\circ):\csc(C+60^\circ)\)，重心坐标正比于

\[
\frac{a}{\sin(A+60^\circ)}:\frac{b}{\sin(B+60^\circ)}:\frac{c}{\sin(C+60^\circ)}.
\]

`three_anchor_star_minimizer` 用这个表达式返回坐标；存在角 \(\ge120^\circ\) 时直接返回该角顶点。

**等边三角形。** \(a=b=c=s\)，\(\Delta=\sqrt3s^2/4\)，代入 (4)：

\[
\sqrt{\frac{3s^2+4\sqrt3\cdot\sqrt3s^2/4}{2}}
=\sqrt{\frac{3s^2+3s^2}{2}}=\sqrt3\,s .
\]

\(s=1\) 时是 \(\sqrt3\)，在重心 \((1/2,\sqrt3/6)\) 取到。

**\(K_4\) 等边三锚点的完整值。** 设 \(K_4\) 的六个二方指标位宽都是 1，顶点为 \(a,b,c,x\)，把 \(a,b,c\) 固定在边长 \(s=1\) 的等边三角形上，\(x\) 自由。三条固定边 \(ab,bc,ca\) 的贡献恒为 \(3\)，其余三条边的贡献由定理 2 最小为 \(\sqrt3\)，所以

\[
\min_x P_{K_4}(x)=3+\sqrt3\approx4.732.
\]

只含三条 \(xa,xb,xc\) 的星形 \(K_{1,3}\) 的最小值才是 \(\sqrt3\)。仓内旧笔记里「\(K_4\cdots\) 最小值为 \(\sqrt3\)」应理解为依赖自由点的那部分；完整 \(K_4\) 请用 \(3+\sqrt3\)。

### 2.2 四个锚点、一个自由点、凸四边形

设四个锚点 \(A,B,C,D\) 按循环顺序构成严格凸四边形（都在凸包上，无三点共线），一个自由点 \(x\) 与它们分别由位宽 1 的边相连。

**定理 3** 此时

\[
\boxed{\ \min_x\sum_{i\in\{A,B,C,D\}}|x-i|
=|AC|+|BD|\ },
\tag{6}
\]

最小值在两条对角线的交点 \(Q\) 唯一取到。位宽为 \(b\) 时乘 \(b\)。

证明：对角线 \(AC\) 与 \(BD\) 在凸四边形内部相交于 \(Q\)。对任意 \(x\)，三角不等式给出

\[
|x-A|+|x-C|\ge|AC|,\qquad
|x-B|+|x-D|\ge|BD|,
\]

相加得下界 (6)。在 \(x=Q\) 时 \(Q\) 同时位于线段 \(AC\) 和 \(BD\) 上，两处等号同时成立，故达到下界。若 \(x\ne Q\)，两处等号不能同时成立，所以唯一。∎

注意这里要求严格凸位置，非凸的四点（一点在另三点三角形内）或共线情形不在定理 3 内，代码抛 `ValueError`；对任意四点，三个完美匹配中任一个的边距之和仍是合法下界，但一般不能同时取等。

### 2.3 正则 \(n\) 边形（任意 \(n\ge3\)）的对称性结论

这一条不单独设 API，但值得记录：把 \(n\) 个锚点放在半径为 \(R\) 的正 \(n\) 边形顶点上，一个自由点连 \(n\) 条位宽 1 的边，则最小值是 \(nR\)，在圆心取到。

证明：目标 \(F\) 凸，且关于正 \(n\) 边形旋转群不变。对任意 \(x\)，它绕圆心的 \(n\) 个旋转像的平均是圆心 \(O\)，由凸性

\[
F(O)\le\frac1n\sum_{k=0}^{n-1}F(R_kx)=F(x),
\]

而 \(F(O)=nR\)。∎

这条覆盖任意多个锚点；测试里用正五边形和数值 toy 做过对照。对一般的非正则锚点配置，\(\sum_i|x-a_i|\) 没有初等闭式。

## 3. 任意图的一般下界：锚点凸包

现在允许任意个锚点和任意自由顶点，指标可以是任意方。

固定锚点集 \(A\subseteq V\)（其坐标固定在 `graph.layout` 中），其余顶点自由。对每个指标 \(e\)，记它参与的固定锚点为 \(A_e=P_e\cap A\)，固定锚点凸包为

\[
H_e=\operatorname{conv}\{p_a:a\in A_e\}
\]

（\(A_e=\varnothing\) 时约定贡献 0）。

**定理 4（锚点凸包下界）** 在固定 \(A\) 的所有布局中，

\[
\boxed{\ P(p)\ \ge\ L_A:=\sum_e b_e\,h(A_e)\ },
\tag{7}
\]

其中 \(h(A_e)=\frac12\operatorname{perim}(\operatorname{conv}\{p_a:a\in A_e\})\)，少于两个锚点时该项为 0。实现为 `anchor_hull_lower_bound(graph, fixed)`。

证明：对每个指标 \(e\)，\(\operatorname{conv}p(A_e)\subseteq\operatorname{conv}p(P_e)\)。由 (1)，宽度关于集合包含单调，所以半周长关于包含单调，\(h(A_e)\le h(P_e)\)。乘 \(b_e\ge0\) 求和即得。∎

**什么时候下界是可达的。** 如果存在一个布局，使得对每个指标 \(e\)，所有自由参加者都落进 \(H_e\)（若 \(A_e=\varnothing\)，则要求该指标所有自由参加者重合于一点），则每个指标的凸包不变，\(h(P_e)=h(A_e)\)，总价恰为 \(L_A\)，从而该布局就是固定锚点下的最优布局。注意这只是充分条件；位宽为 0 的指标、或者凸包变大但周长不变的退化情形，可以放宽。

例子：

- 指标 \(\{a,b,x\}\)（位宽 1），\(a=(0,0),b=(2,0)\) 固定，\(x\) 自由。下界是 \(h(\{a,b\})=2\)；\(x\) 落在线段 \(ab\) 上任意一点（不限于端点）都达到它。
- 指标 \(\{a,b,c,x\}\)（位宽 1.5），\(a,b,c\) 固定在边长 2 的等边三角形，\(x\) 自由。下界是 \(1.5\times3=4.5\)；\(x\) 落在三角形内任意一点都达到它。
- 星形 \(K_{1,3}\) 等边三锚点：每条边只有一个固定锚点，所以 \(L_A=0\)，但真实最小值是 \(\sqrt3\)。下界不紧。
- \(K_4\) 等边三锚点：\(L_A=3\)，真实最小值是 \(3+\sqrt3\)。下界不紧，缺口正好是 Fermat 项 \(\sqrt3\)。

下界是显式可算的，对多自由点也成立；它不依赖自由点坐标，所以可以在做任何数值搜索之前给出严格下界。

## 4. 数值 toy：单个自由点的嵌套三分搜索

`numeric_single_free_min_price(graph, free, *, iterations=60)` 在除 `free` 以外所有顶点都固定在 `graph.layout` 坐标的前提下，近似最小化 `free` 的位置。

- 由定理 1，目标关于 `free` 的坐标是凸的。
- 由 §1.3，最小值点在其余顶点（锚点）的凸包内，因此只需在锚点坐标的包围盒 \([x_{\min},x_{\max}]\times[y_{\min},y_{\max}]\) 里搜索。
- 对固定的 \(x\)，\(y\mapsto P(x,y)\) 是一维凸函数；三分搜索每次把区间缩为 \(2/3\)。外层对 \(x\mapsto\min_y P(x,y)\)（凸函数的部分最小化仍是凸函数）做同样的三分搜索。
- 返回 `(price, point)`，其中 `point` 是搜索得到的具体可行点，`price` 就是该点的真实价格（用原价格公式直接求和），因此它是真实最小值的**上界**。`iterations` 越大越接近，但这是固定步数的数值 toy：
  - 它不给出解析全局证书；
  - 不追踪严格的误差界；
  - 浮点舍入和三分搜索的近似都可能让返回的 `price` 比真实最小值略高（不会成为下界证书）。

对光滑的内点极小值，二分/三分区间长度约为 `range * (2/3) ** iterations`；默认 60 次在测试规模下足够得到 6 位以上小数，但请把它当近似工具，不要当成定理。需要严格下界时请用 §3 的 `anchor_hull_lower_bound`。

`free` 不在图中抛 `KeyError`；`iterations <= 0` 抛 `ValueError`；图中只有 `free` 一个顶点（没有锚点）时目标恒为 0，直接返回当前点和当前价格（当前点也是任意可行点）。

## 5. 用法

```python
import math
from f2toy import SharedIndex, TensorGraph
from f2toy.layout_anchors import (
    anchor_hull_lower_bound,
    four_anchor_star_min_price,
    numeric_single_free_min_price,
    three_anchor_star_min_price,
    three_anchor_star_minimizer,
)

# 等边三角形的 Fermat 点
anchors = [(0.0, 0.0), (1.0, 0.0), (0.5, math.sqrt(3.0) / 2.0)]
three_anchor_star_min_price(anchors)        # 1.7320508075688772 = sqrt(3)
three_anchor_star_minimizer(anchors)        # (0.5, 0.2886751345948128)

# 凸四边形的对角线公式
square = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
four_anchor_star_min_price(square)          # 2.8284271247461903 = 2*sqrt(2)

# K4：三锚点固定成等边三角形，x 自由
a, b, c = anchors
graph = TensorGraph(
    layout={"a": a, "b": b, "c": c, "x": (0.1, 0.2)},
    indices={
        f"{u}{v}": SharedIndex((u, v))
        for i, u in enumerate(("a", "b", "c", "x"))
        for v in ("a", "b", "c", "x")[i + 1 :]
    },
)
anchor_hull_lower_bound(graph, ["a", "b", "c"])   # 3.0（严格下界，不紧）
value, point = numeric_single_free_min_price(graph, "x")
# value ~= 3 + sqrt(3) ~= 4.732050807568877，point ~= 重心
```

## 6. 导出建议与边界

模块 `f2toy/layout_anchors.py` 的 `__all__` 是：

- `three_anchor_star_min_price`
- `three_anchor_star_minimizer`
- `four_anchor_star_min_price`
- `four_anchor_star_minimizer`
- `anchor_hull_lower_bound`
- `numeric_single_free_min_price`

本次任务没有修改 `f2toy/__init__.py`、版本号、`CHANGELOG.md`、`layout.py`、`polar.py` 和 `mkdocs.yml`；若要在顶层 `f2toy` 导出这些名字，或在文档导航加入本页，由 lead 在发布时统一处理。

边界与未解决的问题：

- **多个自由顶点、一般图**：目前只有凸性、存在性和锚点凸包下界 (7)；没有一般闭式或组合算法。变量更多时即使数值上也需要真正的凸优化求解器，本模块没有实现多自由点的数值 toy。
- **加权三锚点**：位宽不同时目标变成 \(\sum_i w_i|x-a_i|\)（加权 Fermat–Weber / 几何中位数），内点条件不再是简单的 \(120^\circ\)，没有初等闭式；本模块未实现。
- **四个及以上非凸/非正则锚点**：只有凸四边形（定理 3）和正则多边形（§2.3）有闭式；一般的几何中位数没有闭式。
- **含三个以上参加者且含自由顶点的指标**：除锚点凸包下界外没有闭式。一个可用的观察是：当只有一个自由点 \(x\)，三方指标 \(\{x,a,b\}\)（\(a,b\) 固定在锚点）的价格为
  \[
  \frac{b_e}{2}\big(|x-a|+|x-b|+|a-b|\big),
  \]
  其中依赖 \(x\) 的部分是权重 \(w_a=\frac12\sum_{e\ni a,x}b_e\) 的加权星形；这可以用于构造更精细的下界，但一般权重星形本身没有闭式，所以本模块没有单独 API。
- **最优布局不唯一**：例如 \(\{a,b,x\}\) 在 \(x\) 取线段 \(ab\) 上任意点时都最优；定理 2/3 的非共线情形最小值点唯一，但一般情形不刻画全部最优布局。
- **其他约束/价格**：同时固定多对距离、距离上下界、限制在格点、三维或别的范数都不在本文结论内；同一格的 `layout.py`、`polar.py` 结论也不变。

所有结论只针对这个 toy 半周长价格泛函，不声称 ATG 一般定理或公开猜想层面的结果。
