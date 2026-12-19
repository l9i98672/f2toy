# 猜想、证明与工具优化记录

这五条都是 f2toy toy 框架里的明确命题，不是 abc/ERH 那类数论猜想。每条都给出证明，并顺手做了相应的工具优化；写第一批时测试 66 个（有限层核心另有 Lean 形式化）。第二至第八批见文末，当前 main 测试 211 个。

## 1. 自指图：SCC 分解定理

**猜想.** 设 \(G\) 是有限有向带权带极性图，\(S\) 遍历其强连通分量（SCC）。则每个有向简单环都完全落在某一个 SCC 内；因此
\[
\deg(G)=\max_{C\in S}\deg(G[C])
\]
（若任一 SCC 含奇负环，两边都是 \(+\infty\)；无环时为 0）。

**证明.** 若 \(u,v\) 在同一有向环上，则沿环的两个方向都能互相到达，故属于同一 SCC；于是环的所有顶点、边都在这个 SCC 的诱导子图中。所有简单环被 SCC 分割，取最大值即可。奇负性由环内边决定，故同样按 SCC 分割。∎

**工具优化.** 新增 `SelfReferenceGraph.strongly_connected_components()`（迭代 Kosaraju，缓存）。`cycles()` 现在只在各 SCC 内做 DFS，避免跨 SCC 探索大量不返回的路径；`degree()` 的奇负短路和无环快路径继续保留。

**测试.** `test_scc_decomposition_theorem` 在 30 个随机小图上核对“环都在某个 SCC 内”以及“总 degree = 各 SCC induced degree 的最大值”；`test_scc_restricts_cycle_enumeration` 用 16 个自环 + 完全单向 DAG 的图，若有旧版的全图 DFS 会指数爆炸，现在直接得到 16 个自环。

## 2. Hodge: Q_p filtered φ-模的 twist 不变性

**设定.** \(D\) 是 `QpFilteredPhiModule` 允许的对象：\(\varphi=\mathrm{diag}(c_i)\) 特征值互异，有任意有理滤过。对 \(\lambda\in\mathbb Q^\times\)，令 \(w=v_p(\lambda)\)，定义 twist：
\[
\varphi'=\lambda\varphi,\qquad \mathrm{Fil}'^i=\mathrm{Fil}^{i-w}.
\]

**猜想.** \(D\) 弱可容许当且仅当 \(D(\lambda)\) 弱可容许。

**证明.** 标量乘 \(\lambda\) 不改变特征空间，因此 \(\varphi\)-稳定子空间相同。对任一坐标子空间 \(W\)（维数 \(d\)），有
\[
t_N'(W)=t_N(W)+d\,w.
\]
滤过整体上移 \(w\) 使每个 Hodge 权重加 \(w\)，故
\[
t_H'(W)=t_H(W)+d\,w.
\]
于是所有子空间的不等式 \(t_H\le t_N\) 以及全空间的等式 \(t_H=t_N\) 都保持。∎

**工具优化.** 新增 `QpFilteredPhiModule.twist(lam)`：乘对角元并平移滤过层；校验 \(\lambda\ne0\)。

**测试.** `test_twist_invariance` 对好/坏两个模块分别用 \(\lambda=2,\frac14,3,-1\) 验证：可容许性不变，且全空间 \(t_H,t_N\) 都增加 \(2v_p(\lambda)\)。

## 3. 强 Kleene：无环系统必确定

**猜想.** 有限强 Kleene 方程组若：(a) 所有常量都是 TRUE/FALSE（无 UNKNOWN）；(b) 每个被引用变量都有定义；(c) 变量依赖图无环，则最小不动点没有 UNKNOWN，且等于唯一的经典二值解。

**证明.** 按拓扑序对变量归纳。每个变量定义只引用排在其前面的变量；归纳假设这些变量已有确定 T/F 值。强 Kleene 运算在确定输入上退化为经典布尔运算，因此当前变量得到确定值；这样得到定义方程组的确定解，也是不动点。经典解若存在，沿同一拓扑序逐变量被强制为相同值，所以唯一。∎

**工具优化.** 新增 `dependency_graph`、`is_acyclic_system`、`acyclic_solve`（拓扑序线性时间求值，拒绝缺失依赖、UNKNOWN 常量、环）；`solve_truth_system` 在无环有效系统上走快路径，否则回退 `kleene_fixed_point`。

**测试.** `test_acyclic_systems` 验证快路径与迭代结果一致、经典解唯一、环/缺失依赖/UNKNOWN 常量被正确拒绝；`test_fixed_point_iterations_at_most_number_of_variables` 继续验证迭代界的紧性。

## 4. 阿贝尔层：Dirichlet 特征群的对偶计数

**猜想.** 对每个 \(n\ge2\)，`UnitGroup(n)` 的循环因子模型给出 \(U(n)\cong\prod_j C_{m_j}\)，而 `characters()` 恰给出 \(\varphi(n)=|U(n)|\) 个互不相同的 Dirichlet 特征；主特征唯一，特征群（逐点乘法）同构于 \(U(n)\)（非典范）。

**证明.** 设 \(g_j\) 是阶 \(m_j\) 的生成元。任何特征 \(\chi\) 由各 \(\chi(g_j)\) 决定，且 \(\chi(g_j)\) 必须是 \(m_j\) 次单位根，至多 \(\prod m_j=|U(n)|=\varphi(n)\) 种选择；反过来每组 choice 唯一延拓为特征；在生成元上取值不同说明不同 choice 给出不同特征。故恰有 \(|U(n)|=\varphi(n)\) 个特征，乘法和指数相加对应，特征群同构于 \(U(n)\)。∎

**工具优化.** 新增 `unit_group(n)` 缓存（`UnitGroup` 初始化后不再被修改）；新增 `UnitGroup.character_count`（不构造列表）；`characters()` 缓存字符列表并返回副本；`dirichlet_characters`、`cyclotomic_data` 改用缓存的 `unit_group`。

**测试.** `test_character_duality_and_cache` 对 \(n=5,8,16,60\) 验证 `unit_group(n)` 同一对象、`character_count == order == #units`、字符数等于 \(\varphi(n)\)、主特征唯一。

## 5. 有限层：\(L\) 的幂等元与可逆元

**猜想.** 六元幺半群 \(L=\{I,\rho,\mu,\mu\rho,\mu^2,\mu^3\}\) 中，幂等元恰为 \(I,\mu^2\)；可逆元恰为 \(I,\rho\)，且单位群为 \(C_2\)。

**证明.** 由正常形关系和交换性逐项平方：
\[
I^2=I,\quad \rho^2=I\ne\rho,\quad (\mu^2)^2=\mu^4=\mu^2,
\]
\[
(\mu^3)^2=\mu^6=\mu^4\mu^2=\mu^2\ne\mu^3,\quad
(\mu\rho)^2=\mu^2\rho^2=\mu^2\ne\mu\rho,
\]
且 \(\mu^2=\mu\) 不成立（正常形不同），故幂等元只有 \(I,\mu^2\)。有限维线性映射可逆当且仅当秩为 6；六个元素秩为 \(6,6,4,4,2,2\)，只有 \(I,\rho\) 秩 6，且 \(\rho^2=I\)，故单位群为 \(\{I,\rho\}\cong C_2\)。∎

**工具优化.** `LinearMap` 新增 `is_idempotent()`、`is_invertible()`；`describe_finite_layer(6)` 的输出新增 `idempotents`、`invertibles` 两个列表，旧字段保持不变。

**测试.** `test_idempotents_and_invertibles` 逐项验证平方、秩、API 与报告字段。

## 状态

- 五条均已写入代码/文档/测试；与之前已证的两条（奇负环二重覆盖判定、Kleene 迭代界）不同批，合计本会话已证 7 条 toy 命题。
- 这五条都是相对 f2toy 定义与有限计算成立的命题；没有涉及非分歧分歧扩张、admissible 表示、周期环或数论大猜想。

## 第二批：极坐标测度与张量图

以下四条是数学命题，最后一条是缓存算法的正确性引理。它们都只依赖 f2toy 里的定义，不涉及公开数论大猜想。

### 6. 极坐标平均半径与面积的不等式

**猜想.** 设 \(r(\theta)\ge0\) 连续且 \(2\pi\)-周期，对应星形区域面积为

\[
A=\frac12\int_0^{2\pi}r(\theta)^2\,d\theta.
\]

令平均半径

\[
\bar r=\frac1{2\pi}\int_0^{2\pi}r(\theta)\,d\theta.
\]

则

\[
\bar r^2\le\frac{A}{\pi},
\]

且等号成立当且仅当 \(r\) 为常数（以原点为圆心的圆）。

**证明.** 由 Cauchy–Schwarz：

\[
\left(\int_0^{2\pi}r(\theta)\cdot1\,d\theta\right)^2
\le
\left(\int_0^{2\pi}r(\theta)^2\,d\theta\right)
\left(\int_0^{2\pi}1\,d\theta\right)
=2A\cdot2\pi.
\]

两边除以 \((2\pi)^2\) 得 \(\bar r^2\le A/\pi\)。等号当且仅当 \(r\) 与常数函数线性相关，即 \(r\) 几乎处处为非负常数；连续性保证它是常数。∎

**测试.** `test_mean_radius_area_inequality` 对 \(r=1+\frac12\cos\theta\) 检查 \(\bar r=1\)、\(A=9\pi/8\)、\(\bar r^2\le A/\pi\)；对单位圆检查等号。

### 7. 焦点在原点椭圆的平均点代价

**猜想.** 设

\[
r(\theta)=\frac{a(1-e^2)}{1+e\cos\theta},\qquad 0<e<1,
\]

则归一化角测度下

\[
\bar p_O=\frac1{2\pi}\int_0^{2\pi}r(\theta)\,d\theta
=a\sqrt{1-e^2}=:b.
\]

**证明.** 用 \(t=\tan(\theta/2)\)，有

\[
\int_0^{2\pi}\frac{d\theta}{1+e\cos\theta}
=2\int_{-\infty}^{\infty}
\frac{dt}{(1+e)+(1-e)t^2}
=\frac{2\pi}{\sqrt{1-e^2}}.
\]

（最后一步对 \(t=\sqrt{(1+e)/(1-e)}\,u\) 用 \(\int_{-\infty}^{\infty}du/(1+u^2)=\pi\)。）
乘以 \(a(1-e^2)/(2\pi)\) 即得

\[
\bar p_O=a(1-e^2)\cdot\frac{1}{\sqrt{1-e^2}}
=a\sqrt{1-e^2}=b.
\]

∎

**测试.** `test_ellipse_focus_at_origin` 对 \(a=1,e=0.6\) 比较 \(\bar p_O\) 与 \(b=0.8\)，误差约 \(10^{-15}\)。

### 8. 抛物线截断积分公式

**猜想.** 对 \(\ell>0\) 和 \(0<\delta<\pi\)，

\[
\int_{-\pi+\delta}^{\pi-\delta}\frac{\ell\,d\theta}{1+\cos\theta}
=2\ell\cot\frac{\delta}{2},
\]

因此截断总代价按 \(2\ell\cot(\delta/2)\sim 4\ell/\delta\) 发散；整个无限分支没有有限平均点代价。

**证明.** 用 \(1+\cos\theta=2\cos^2(\theta/2)\)，故被积函数为

\[
\frac{\ell}{2}\sec^2(\theta/2)=\ell\frac{d}{d\theta}\tan(\theta/2).
\]

于是积分为

\[
\ell\left[\tan(\theta/2)\right]_{-\pi+\delta}^{\pi-\delta}
=\ell\left(\cot\frac{\delta}{2}+\cot\frac{\delta}{2}\right)
=2\ell\cot\frac{\delta}{2}.
\]

当 \(\delta\to0^+\) 时 \(\cot(\delta/2)\sim2/\delta\)，故发散。∎

**测试.** `test_truncated_parabola_integral_formula` 对 \(\delta=0.1,\ell=1\) 比较数值与 \(2\cot(0.05)\)，使用 4096 点 Simpson，误差约 \(2.6\times10^{-7}\)。

### 9. 路径图-星形图的同价族与细分不变性

**猜想.** 对每个整数 \(m\ge3\)：

1. 由 \(m\) 条单位长度二方指标组成的路径图 \(P_{m+1}\) 与星形图 \(K_{1,m}\)，在所有边共享 1 bit 时总价都等于 \(m\)，但二者不同构。
2. 若把一条二方指标 \(\{u,v\}\) 替换为 \(\{u,w\},\{w,v\}\)，其中 \(w\) 在线段 \(uv\) 上，则总价不变，但图结构通常改变。

**证明.**

1. 路径图的边长为 1，总价为 \(\sum_{i=1}^m1=m\)；星形图每条边也是 1，总价同样为 \(m\)。路径图度序列为
   \[
   (1,1,\underbrace{2,\dots,2}_{m-1}),
   \]
   星形图度序列为
   \[
   (\underbrace{1,\dots,1}_{m},m).
   \]
   当 \(m\ge3\) 时二者不同，故非同构。
2. 边 \(\{u,v\}\) 的 1 bit 价格是 \(|uv|\)。若 \(w\) 在线段 \(uv\) 上，则
   \[
   |uw|+|wv|=|uv|.
   \]
   新图的两条边总价与原来相等；顶点数和度序列通常改变。∎

**测试.** `test_path_star_family_and_subdivision` 对 \(m=3,4,5\) 检查总价、度序列和不同构；并检查把长度 2 的一条边在单位点细分后总价仍为 2、度序列从 \((1,1)\) 变为 \((1,1,2)\)。

### 10. TensorGraph 增量缓存一致性

**引理.** 对 `TensorGraph` 的任意合法更新序列（`add_index`、`remove_index`、`add_vertex`、`move_vertex`、`remove_vertex`），缓存满足：

\[
\texttt{index\_price(e)}
=\operatorname{price}(\text{当前 }\texttt{layout},\text{当前 }e),
\]

且

\[
\texttt{total\_price()}
=\operatorname{fsum}_e\texttt{index\_price(e)}.
\]

**证明.** 初始化时对全部指标计算并缓存，总价用 `math.fsum` 计算。归纳假设当前缓存正确，逐项检查更新：

- `add_index`：布局不变，旧指标价格不变；只计算新指标价格，然后由全部缓存重算总价；
- `remove_index`：只删除对应缓存项，重算总价；
- `add_vertex`：新顶点不参与任何现有指标，旧价格不变；
- `move_vertex`：只改变包含该顶点的指标价格，逐个重算这些指标；其他指标不受影响，然后重算总价；
- `remove_vertex`：仅允许孤立点，因此不影响任何指标价格。∎

**测试.** `test_cache_and_incremental_updates` 检查每步更新后的单指标价格与总价；`test_cache_matches_rebuild_after_mutations` 在一串混合更新后与重新构造的 `TensorGraph` 比较 `prices()`、`total_price()` 和 `adjacency()`。

## 第三批：路径、环与凸包

### 11. 路径价格的下界

**命题.** 设 \(v_0,\dots,v_m\in\mathbb R^2\)，每条路径边共享 1 bit。则路径总价

\[
L=\sum_{i=1}^m|v_i-v_{i-1}|
\]

满足

\[
L\ge |v_m-v_0|.
\]

等号成立当且仅当非零位移向量都沿着同一个方向（顶点按顺序落在一条直线上）。

**证明.** 由三角不等式，

\[
|v_m-v_0|
=\left|\sum_{i=1}^m(v_i-v_{i-1})\right|
\le \sum_{i=1}^m|v_i-v_{i-1}|=L.
\]

欧氏空间中三角不等式取等当且仅当所有非零位移向量是非负倍数关系；也就是路径不回头地沿一条直线走。∎

**测试.** `test_path_triangle_inequality_and_cycle_diameter` 检查直线单调路径取等，以及回头路径严格大于端点距离。

### 12. 闭合环价格至少是直径的两倍

**命题.** 设 \(v_0,v_1,\dots,v_m=v_0\) 是平面上的闭合多边形环，每条边 1 bit，边长为 \(|v_i-v_{i-1}|\)。令

\[
D=\max_{0\le i,j\le m}|v_i-v_j|
\]

为顶点集直径，则总价 \(L=\sum_i|v_i-v_{i-1}|\) 满足

\[
L\ge 2D.
\]

**证明.** 取达到直径的两个顶点 \(p,q\)，令 \(u\) 为从 \(p\) 指向 \(q\) 的单位向量，并令

\[
x_i=u\cdot v_i.
\]

因为环闭合，\(x_0=x_m\)。标量序列沿环从 \(x_0\) 到最小值再回到最大值再回到 \(x_0\)，总变差至少为

\[
2(\max_i x_i-\min_i x_i)\ge 2(x_q-x_p)=2D.
\]

而总变差不超过边的欧氏长度之和：

\[
2D
\le \sum_i |x_i-x_{i-1}|
\le \sum_i |u\cdot(v_i-v_{i-1})|
\le \sum_i|v_i-v_{i-1}|=L.
\]

∎

**测试.** `test_path_triangle_inequality_and_cycle_diameter` 对边长 \(3,4,5\) 的三角形检查 \(12\ge2\cdot5\)，并验证路径下界。

### 13. 超边价格的包含单调性

**命题.** 设 \(S\subseteq T\) 是有限点集，标签 bit 数 \(b\ge0\) 相同。则

\[
\operatorname{price}(S,b)\le\operatorname{price}(T,b).
\]

若新点都在 \(\operatorname{conv}(S)\) 内，则等号成立。

**证明.** 记 \(K_S=\operatorname{conv}(S)\subseteq\operatorname{conv}(T)=K_T\)。对平面凸体 \(K\)，Cauchy 周长公式给出

\[
P(K)=\int_0^\pi w_K(\theta)\,d\theta,
\qquad
w_K(\theta)=\max_{x,y\in K}u_\theta\cdot(x-y).
\]

包含关系使每个方向的宽度 \(w_{K_S}(\theta)\le w_{K_T}(\theta)\)，故 \(P(K_S)\le P(K_T)\)。乘以 \(b/2\ge0\) 得价格单调性。若 \(T\subseteq K_S\)，则 \(K_T=K_S\)，周长相同，等号成立。∎

**测试.** `test_hyperedge_price_monotonicity` 检查：单位等边三角形加入内部重心后价格不变；加入外部点后价格严格增大。

### 14. 过原点圆环的平均代价

**命题.** 对圆

\[
r(\theta)=2a\cos\theta,\qquad a>0,\qquad -\frac{\pi}{2}\le\theta\le\frac{\pi}{2},
\]

归一化角测度下（1 bit）

\[
\bar p_O=\frac{4a}{\pi},\qquad
\bar p_C=4a.
\]

**证明.** 定义域长度为 \(\pi\)，且

\[
\int_{-\pi/2}^{\pi/2}2a\cos\theta\,d\theta=4a.
\]

所以 \(\bar p_O=4a/\pi\)。又 \(p_C=\pi p_O\)，故 \(\bar p_C=4a\)。∎

**测试.** `test_shifted_circle_average` 对 \(a=1.5\) 验证 \(\bar p_O=4a/\pi\)、\(\bar p_C=4a\) 及 \(p_C=\pi p_O\)。

## 第四批：代价公式、查表与环的逆

### 15. 正多边形与共线点的价格公式

**命题.** 边长 \(s>0\) 的正 \(n\) 边形，其全体顶点共享 \(b\) bits 时：

\[
\operatorname{price}=\frac{nsb}{2}.
\]

特别地，正六边形 \(n=6,s=1,b=6\) 给出 \(18\)；正六边形一对对顶点价格是 \(2sb=12\)。

若 \(N\) 个点等距共线，步长 \(s>0\)，共享 \(b\) bits，则

\[
\operatorname{price}=(N-1)sb.
\]

特别地 \(N=6,s=1,b=6\) 给出 \(30\)。

**证明.** 正 \(n\) 边形的凸包就是它自身，周长 \(ns\)，半周长为 \(ns/2\)。一对对顶点的凸包是长度 \(2s\) 的退化线段，周长为 \(4s\)，半周长为 \(2s\)。共线 \(N\) 点的凸包是最外两点之间的线段，长度 \((N-1)s\)，退化周长为 \(2(N-1)s\)，半周长为 \((N-1)s\)。代入价格公式

\[
\operatorname{price}(S,b)=\frac12P(\operatorname{conv}S)\,b
\]

即得。∎

### 16. 有限域 log/antilog 表的正确性

**命题.** 设 \(f\) 是 \(\mathbb F_2\) 上 \(d\) 次不可约多项式，令 \(q=2^d\)，\(\alpha\) 是有限域

\[
\mathbb F_q\cong\mathbb F_2[x]/(f)
\]

中的元素 \(x\)。若 \(\alpha\) 的乘法阶是 \(q-1\)，即 \(1=\alpha^0,\alpha,\dots,\alpha^{q-2}\) 遍历全部非零元素，则 `GF2Field` 建立的表满足：

\[
\operatorname{log}(\alpha^i)=i,\qquad
\operatorname{exp}(i)=\alpha^i,
\]

对 \(i\equiv j\pmod{q-1}\) 有 \(\alpha^i=\alpha^j\)，并且对任意非零 \(a,b\)：

\[
\operatorname{mul}(a,b)=\operatorname{exp}\bigl(\operatorname{log}(a)+\operatorname{log}(b)\bigr),
\qquad
\operatorname{pow}(a,n)=\operatorname{exp}\bigl(n\,\operatorname{log}(a)\bigr),
\]

下标按模 \(q-1\) 取。

**证明.** 由阶为 \(q-1\) 与乘法群阶为 \(q-1\)，取幂映射 \(i\mapsto\alpha^i\) 是 \(\mathbb Z/(q-1)\mathbb Z\to\mathbb F_q^\times\) 的群同构。故每个非零元素有唯一对数；乘法、幂和逆的指数运算与域中运算一致。代码只在表长度 \(q-1\) 完整且回到 \(1\) 时启用表；若 \(\alpha\) 非本原或次数超范围，则回退到多项式乘法再模 \(f\)，那正是 \(\mathbb F_q\) 中的乘法定义。∎

### 17. 截断环与 Laurent 环的逆

**命题.**

1. 在 \(R_N=\mathbb Q[t]/(t^N)\) 中，\(a=a_0+t u\) 可逆当且仅当 \(a_0\ne0\)；此时
   \[
   a^{-1}
   =a_0^{-1}\sum_{k=0}^{N-1}\left(-a_0^{-1}tu\right)^k.
   \]
2. 在 \(\mathbb Q[t,t^{-1}]\) 中，单位恰为非零单项式 \(c\,t^m\)（\(c\in\mathbb Q^\times,m\in\mathbb Z\)）。
3. 若 \(v(a)\) 是非零 Laurent 多项式的最低指数，则
   \[
   v(ab)=v(a)+v(b).
   \]

**证明.**

1. 若 \(a_0=0\)，则 \(a^N=t^N u^N=0\)，\(a\) 是幂零元，不可能有逆。若 \(a_0\ne0\)，令 \(V=-a_0^{-1}tu\)。因为 \(t^N=0\)，\(V^N=0\)，于是
   \[
   (1-V)(1+V+\cdots+V^{N-1})=1-V^N=1.
   \]
   而 \(a=a_0(1-V)\)，故逆为 \(a_0^{-1}\sum_{k=0}^{N-1}V^k\)。
2. 设 \(a=t^m A(t)\)、\(b=t^n B(t)\)，其中 \(A,B\in\mathbb Q[t]\) 且常数项非零。若 \(ab=1\)，则 \(A B=1\)，故 \(A,B\) 都是 \(\mathbb Q[t]\) 中的单位，只能是非零常数；于是 \(a\) 是非零单项式。反过来，\(c\,t^m\) 的逆是 \(c^{-1}t^{-m}\)。
3. 写 \(a=t^{m}A(t)\)、\(b=t^{n}B(t)\)，其中 \(A(0),B(0)\ne0\)。则 \(ab=t^{m+n}A(t)B(t)\) 且 \(A(0)B(0)\ne0\)，所以最低指数是 \(m+n\)。∎

**测试.** 现有 `test_filtration_and_inverse` 与 `test_laurent_ring` 覆盖了这些逆和单位判定。

### 18. TensorGraph 结构缓存的一致性

**引理.** 对 `TensorGraph` 的任意合法更新序列：

- 若 `_structure_dirty` 为假，则 `adjacency()`、`degree_sequence()`、`incidence()`、`binary_edges()`、`hyperedges()` 的缓存值与当前布局、当前指标的真实值一致；
- 若发生拓扑变化（`add_index`、`remove_index`、`add_vertex`、`remove_vertex`），缓存会被标脏，下一次查询重建；
- `move_vertex` 不改变拓扑，不标脏；返回可变字典的查询返回副本，防止外部修改缓存。

**证明.** 初始时 `_structure_dirty=True`，第一次查询调用 `_ensure_structure`，从当前 `_layout` 和 `_indices` 重建所有结构缓存并清脏。归纳地，若当前缓存正确：

- `add_index`/`remove_index` 和 `add_vertex`/`remove_vertex` 之后立即标脏；下一次查询重新按当前状态计算；
- `move_vertex` 只改变坐标，不改变顶点集合、指标集合或关联关系，因此缓存的邻接、度序列、关联、边和超边列表仍正确；
- `adjacency()` 和 `incidence()` 返回 `dict(...)` 副本，外部修改副本不影响内部缓存。

因此任意合法更新序列后，下一次查询都满足一致性。∎

## 第五批：有限域、本原特征与周期环作用

### 19. Frobenius 的阶与固定子域大小

**命题.** 在 \(\mathbb F_q\)，\(q=2^d\) 中，Frobenius 自同构

\[
\sigma(x)=x^2
\]

的阶恰为 \(d\)；对 \(k\ge0\)，\(\sigma^k\) 的固定点集大小是

\[
2^{\gcd(d,k)}.
\]

**证明.** 特征为 2 时 \((x+y)^2=x^2+y^2\)、\((xy)^2=x^2y^2\)，故 \(\sigma\) 是域自同构；且 \(\sigma^k(x)=x^{2^k}\)。因为 \(\mathbb F_q^\times\) 的阶为 \(q-1\)，每个非零元满足 \(x^{q-1}=1\)，加上 \(0\) 得 \(x^q=x\)，所以 \(\sigma^d=\mathrm{id}\)。若存在 \(1\le m<d\) 使 \(\sigma^m=\mathrm{id}\)，则全部 \(q\) 个元素都是多项式 \(X^{2^m}-X\) 的根，但该多项式次数 \(2^m<q\)，矛盾；故阶为 \(d\)。

固定点满足 \(x^{2^k}=x\)。非零固定点满足 \(x^{2^k-1}=1\)；循环群 \(\mathbb F_q^\times\) 中解的个数为

\[
\gcd(q-1,2^k-1)
=\gcd(2^d-1,2^k-1)
=2^{\gcd(d,k)}-1.
\]

再加上零元，固定点集大小为 \(2^{\gcd(d,k)}\)。∎

### 20. 本原 Dirichlet 特征计数公式

**命题.** 对 \(n\ge2\)，

\[
\#\{\text{本原特征模 }n\}
=\sum_{d\mid n}\mu(n/d)\varphi(d).
\]

**证明.** 每个模 \(n\) 的 Dirichlet 特征都有唯一的导子 \(d\mid n\)，并且是某个本原模 \(d\) 特征的提升。于是模 \(n\) 特征总数满足

\[
\varphi(n)=\sum_{d\mid n}P(d),
\]

其中 \(P(d)\) 是本原模 \(d\) 特征的数目。由 Möbius 反演，

\[
P(n)=\sum_{d\mid n}\mu(n/d)\varphi(d).
\]

∎

### 21. 周期环的符号作用与 toy Frobenius

**命题.** 在 \(R_N=\mathbb Q[t]/(t^N)\) 和 \(\mathbb Q[t,t^{-1}]\) 中：

1. \(\sigma(t^e)=(-1)^e t^e\) 是 \(\mathbb Q\)-代数自同构，且 \(\sigma^2=\mathrm{id}\)；
2. \(\phi(t^e)=p^e t^e\)（\(p\ge2\) 为整数）是 \(\mathbb Q\)-代数自同构，逆为 \(t^e\mapsto p^{-e} t^e\)。

**证明.** 两映射在单项式基上的系数分别为 \((-1)^e\) 和 \(p^e\)，都是非零有理数，因此作为 \(\mathbb Q\)-线性映射可逆，逆映射分别为 \((-1)^e t^e\) 和 \(p^{-e} t^e\)。又

\[
\sigma(t^et^f)=\sigma(t^{e+f})
=(-1)^{e+f}t^{e+f}
=\sigma(t^e)\sigma(t^f),
\]

而

\[
\phi(t^et^f)
=p^{e+f}t^{e+f}
=\phi(t^e)\phi(t^f),
\]

常数固定，所以二者都是环同态；可逆环同态即环自同构。\(\sigma^2(t^e)=(-1)^{2e}t^e=t^e\)。∎

## 第六批：最小布局与最小割

### 22. 固定两点的最小总价等于最小割

**设定.** 设 \(G\) 是一个 `TensorGraph`，其非单点指标全部是二方指标（普通边）；每条边 \(e=\{u,v\}\) 带 bit 权 \(b_e\ge0\)。单点指标价格为 0，忽略。固定源点 \(s\) 和汇点 \(t\)，令 \(|p_s-p_t|=1\)，其余顶点位置自由。定义

\[
P(p)=\sum_{e=\{u,v\}}b_e|p_u-p_v|.
\]

**定理.** 在所有满足 \(|p_s-p_t|=1\) 的平面布局中，

\[
\boxed{\min_p P(p)=\lambda(s,t)},
\]

其中 \(\lambda(s,t)\) 是 \(G\) 中分离 \(s,t\) 的最小边割容量（容量为 \(b_e\)，平行边相加）。

**证明.**

**下界.** 设 \(p\) 是任意合法布局，令

\[
u=\frac{p_t-p_s}{|p_t-p_s|},\qquad
x_v=(p_v-p_s)\cdot u.
\]

则 \(x_s=0,x_t=1\)，并且对每条边

\[
|x_u-x_v|\le |p_u-p_v|.
\]

所以

\[
P(p)\ge \sum_{e=\{u,v\}} b_e|x_u-x_v|.
\]

对 \(\theta\in(0,1)\) 令 \(S_\theta=\{v:x_v\ge\theta\}\)。因为 \(x_s=0<θ\)、\(x_t=1\geθ\)，\(S_\theta\) 是分离 \(s,t\) 的割，故其容量

\[
c(S_\theta)=\sum_{e \text{ 跨 } S_\theta} b_e\ge \lambda(s,t).
\]

由一维总变差的层饼公式，

\[
\sum_e b_e|x_u-x_v|
=\int_0^1 c(S_\theta)\,d\theta
\ge \lambda(s,t).
\]

故 \(P(p)\ge\lambda(s,t)\)。

**上界.** 取一个达到 \(\lambda(s,t)\) 的最小割 \(S\)（\(s\in S,t\notin S\)）。把 \(S\) 中所有顶点放在 \(p_s\)，把补集中所有顶点放在 \(p_t\)。则同侧边长度为 0，跨割边长度为 1，故

\[
P(p)=\sum_{e\text{ 跨割}}b_e=\lambda(s,t).
\]

下界与上界相等，定理得证。∎

**算法.** `f2toy.layout.anchored_min_cut` 用 Edmonds–Karp 最大流求 \(\lambda(s,t)\)，并返回一个最小割的源点侧；`minimum_anchored_price` 只返回最小价格。平行二方指标按 bit 数相加；单点指标忽略；含三方或更多方的超边会抛出 `ValueError`，因为超边的半周长项不在这条定理的覆盖范围内。

**测试.** `test_weighted_path_and_parallel_edges`、`test_complete_graph_and_collapsed_layout`、`test_disconnected_and_singletons`、`test_validation` 验证加权路径、平行边、完全图、断开图和输入校验。

## 第七批：超图最小割与直径归一化

### 23. 固定两锚点的超图最小价格等于超图最小割

**设定.** `TensorGraph` 的指标可以有任意个参加者；每个指标 \(e\) 的价格为

\[
P_e(p)=\frac12\operatorname{perimeter}\bigl(\operatorname{conv}\{p_v:v\in e\}\bigr)b_e.
\]

固定两个不同顶点 \(s,t\)，要求 \(|p_s-p_t|=1\)。定义

\[
c(S)=\sum_{e:\,e\cap S\ne\varnothing,\ e\setminus S\ne\varnothing}b_e,
\qquad
\lambda_H(s,t)=\min_{s\in S,\ t\notin S}c(S).
\]

则

\[
\boxed{\min_{|p_s-p_t|=1}P(p)=\lambda_H(s,t)}.
\]

单点指标和零位宽指标不贡献。

**几何引理.** 对任意有限点集 \(Q\subset\mathbb R^2\)，

\[
\frac12\operatorname{perimeter}(\operatorname{conv}Q)\ge\operatorname{diam}(Q).
\]

证明：取直径两端 \(p,q\)；凸包边界从 \(p\) 到 \(q\) 的两条链各自长度至少为 \(|p-q|\)，故周长至少为 \(2|p-q|\)。退化线段按周长 \(2|p-q|\) 计。

**证明.**

**下界.** 令 \(u=(p_t-p_s)/|p_t-p_s|\)，\(x_v=(p_v-p_s)\cdot u\)，并令

\[
S_\theta=\{v:x_v\ge\theta\},\qquad 0<\theta<1.
\]

则 \(S_\theta\) 分离 \(s,t\)。对每个指标 \(e\)，设 \(x_e^{\max}=\max_{v\in e}x_v\)、\(x_e^{\min}=\min_{v\in e}x_v\)。由几何引理和投影的 1-Lipschitz 性，

\[
\frac12\operatorname{perimeter}(\operatorname{conv}\{p_v:v\in e\})
\ge\operatorname{diam}(e)
\ge x_e^{\max}-x_e^{\min}.
\]

区间长度可写为层饼积分

\[
x_e^{\max}-x_e^{\min}
=\int_0^1\mathbf1\bigl[e\cap S_\theta\ne\varnothing,\ e\setminus S_\theta\ne\varnothing\bigr]\,d\theta .
\]

乘以 \(b_e\) 并对有限个指标求和，得

\[
P(p)\ge\int_0^1c(S_\theta)\,d\theta\ge\lambda_H(s,t).
\]

**上界.** 取达到 \(\lambda_H(s,t)\) 的割 \(S^\ast\)。把 \(S^\ast\) 的所有顶点放在 \(p_s\)，补集所有顶点放在 \(p_t\)。不跨割的指标凸包退化为一点，价格 0；跨割指标凸包是长度 1 的线段，半周长 1，价格 \(b_e\)。总价 \(c(S^\ast)=\lambda_H(s,t)\)。

上下界相等。算法用 Lawler 点分裂网络：每个指标加两个门节点，有限弧容量 \(b_e\)，其余弧容量 \(\infty\)，再用最大流求最小割。∎

**API.** `anchored_hypergraph_min_cut`、`minimum_anchored_hypergraph_price`。`anchored_min_cut` 仍只处理二方指标。

### 24. 不预选锚点、固定直径 1 的最小总价等于全局最小割

**设定.** 顶点数 \(|V|\ge2\)，指标任意方。约束改为

\[
\operatorname{diam}(\{p_v:v\in V\})=1,
\]

不指定哪一对顶点是锚点。定义

\[
\lambda(G)=\min_{\varnothing\ne S\subsetneq V}c(S).
\]

则

\[
\boxed{\min_{\operatorname{diam}(p)=1}P(p)=\lambda(G)}.
\]

**证明.** 下界：取实现直径 1 的顶点对 \(s,t\)。它满足固定锚点条件，由定理 23，\(P(p)\ge\lambda_H(s,t)\ge\lambda(G)\)。

上界：取达到 \(\lambda(G)\) 的非平凡割 \(S^\ast\)（存在，因为 \(|V|\ge2\)）。把 \(S^\ast\) 放到 \((0,0)\)，补集放到 \((1,0)\)。所有点对距离为 0 或 1，且两侧非空所以至少一对距离 1，故直径恰为 1。跨割指标价格 \(b_e\)，不跨割价格 0，总价 \(c(S^\ast)=\lambda(G)\)。

对二方指标，\(\lambda(G)\) 就是无向带权图的全局最小割；连通无权图时等于边连通度，不连通时为 0。实现：固定首个顶点 \(r\)，\(\lambda(G)=\min_{t\ne r}\lambda_H(r,t)\)，用 \(n-1\) 次最大流。

**API.** `global_min_cut`、`minimum_diameter_price`。

**测试.** `tests/test_layout.py` 的 14 个测试覆盖加权二方图、任意方超图、所有有序锚点对的穷举割值对照、塌缩布局实现、全局最小割、直径归一化、退化输入和参数校验。

## 第八批：多锚点布局与价格族

### 25. 三锚点星形的 Fermat–Weber 公式

**命题.** 给定三个两两不同的平面点 \(a_1,a_2,a_3\)，一个自由点 \(x\)，三条单位权二方边连接到三个锚点。令三角形边长为 \(a,b,c\)，面积为 \(\Delta\)。

- 若某个角不小于 \(120^\circ\)（含三点共线），最小值在对应顶点取到，等于该顶点两邻边之和。
- 若所有角都小于 \(120^\circ\)，最小值在唯一 Fermat 点取到，且
  \[
  \boxed{\min_x\sum_{i=1}^3|x-a_i|
  =\sqrt{\frac{a^2+b^2+c^2+4\sqrt3\,\Delta}{2}}}.
  \]

等边边长 1 时值为 \(\sqrt3\)。乘以位宽 \(b_e\) 即得对应价格。

**证明要点.** \(F(x)=\sum_i|x-a_i|\) 是凸函数。内点时 \(\nabla F=0\) 给出三条单位方向两两成 \(120^\circ\)；若最大角 \(\ge120^\circ\)，顶点处次梯度含 0（两邻边单位向量和模长 \(2\cos(A/2)\le1\)），故顶点为全局最小值点。若在 Fermat 点，设到三顶点距离为 \(x,y,z\)，三条边的平方为

\[
a^2=y^2+z^2+yz,\quad b^2=z^2+x^2+zx,\quad c^2=x^2+y^2+xy.
\]

由三块 \(120^\circ\) 三角形面积和 \(4\sqrt3\Delta=3(xy+yz+zx)\)，相加得

\[
a^2+b^2+c^2+4\sqrt3\Delta=2(x+y+z)^2,
\]

开方即公式。∎

**API.** `three_anchor_star_min_price`, `three_anchor_star_minimizer`。

### 26. 四锚点凸四边形星形的最小值

**命题.** 四个锚点严格凸（四点在凸包上，无三点共线），一个自由点 \(x\) 以单位权边连到四个锚点。按循环顺序为 \(A,B,C,D\)，则

\[
\boxed{\min_x\sum_{v\in\{A,B,C,D\}}|x-v|
=|AC|+|BD|},
\]

在对角线交点唯一取到。

**证明.** 三角不等式给出

\[
|x-A|+|x-C|\ge|AC|,\qquad
|x-B|+|x-D|\ge|BD|.
\]

相加得下界；两条对角线都在线段 \(AC\)、\(BD\) 上，其交点同时取等。严格凸保证对角线交点在两条线段内部且唯一。∎

**API.** `four_anchor_star_min_price`, `four_anchor_star_minimizer`。

### 27. 锚点凸包下界

**命题.** 给定 `TensorGraph` 和固定顶点集 \(A\)，其余顶点自由。对每个指标 \(e\)，令 \(A_e=P_e\cap A\) 为其固定参加者，\(H_e=\operatorname{conv}\{p_a:a\in A_e\}\)。则

\[
\boxed{P(p)\ge\sum_e b_e\cdot\frac12\operatorname{perimeter}(H_e)}.
\]

若存在布局使每个指标的全部参加者凸包等于 \(H_e\)（例如每个自由参加者都落在 \(H_e\) 中；无固定参加者的指标令其自由参加者重合），则等号成立，该布局最优。

**证明.** \(H_e\subseteq\operatorname{conv}\{p_v:v\in P_e\}\)；凸包周长对凸集包含单调（Cauchy 宽度公式），乘以 \(b_e/2\ge0\) 后求和。达到条件时每个凸包等于 \(H_e\)，逐项相等。∎

**API.** `anchor_hull_lower_bound`。一般下界不必紧：三锚点等边星形下界 0、真值 \(\sqrt3\)；完整 \(K_4\) 三锚点固定边贡献 3、自由点贡献 \(\sqrt3\)，总最小值 \(3+\sqrt3\)。

### 28. 树的割容量谱等于边权非空子集和

**命题.** 设 \(T\) 是一棵带非负边权 \(b_e\) 的树，\(n\ge2\)。所有非平凡二分割的割容量多重集，等于边权所有非空子集和的多重集：每个边子集 \(F\subseteq E\) 对应一个割，容量 \(\sum_{e\in F}b_e\)。特别地，所有 \(n\) 顶点无权树的割容量谱都相同：值 \(k\) 出现 \(\binom{n-1}{k}\) 次（\(1\le k\le n-1\)）。

**证明.** 给定非空边集 \(F\subseteq E\)，删去 \(F\) 后树分成 \(|F|+1\) 个连通分量，这些分量组成的商图是一棵以 \(F\) 为边的树。把商树二染色，两个颜色类给出一个无序二分割 \(S,V\setminus S\)，且恰好 \(F\) 中的边跨割；染色在交换两侧意义下唯一。反过来，任意非平凡二分割的跨割边集 \(F\) 必非空，且删去 \(F\) 后每个连通分量都在同一侧，因此该分割正来自上述商树的二染色。故 \(F\mapsto\) 分割是双射，容量为 \(\sum_{e\in F}b_e\)。无权时按 \(|F|=k\) 归并即得 \(\binom{n-1}{k}\)。∎

### 29. 带标签诱导价格剖面的 Möbius 反演

**命题.** 对图 \(G=(V,E)\) 和顶点子集 \(S\subseteq V\)，令
\[
F(S)=\sum_{\substack{e:\\P_e\subseteq S}}p_e
\]
为诱导子图总价（\(p_e\) 为指标 \(e\) 的价格），并令
\[
g(T)=\sum_{\substack{e:\\P_e=T}}p_e
\]
为参与者集合恰为 \(T\) 的指标价格总和。则
\[
F(S)=\sum_{T\subseteq S}g(T),\qquad
g(T)=\sum_{U\subseteq T}(-1)^{|T|-|U|}F(U).
\]
因此带标签诱导价格剖面完全恢复所有 \(g(T)\)。若每个二方指标价格为正，则 \(F(\{u,v\})>0\iff uv\) 相邻；但同一参与者集合上的多个平行指标只留下总和，端点重合或零位宽的零价指标不可见。

**证明.** 第一式按“指标的全部参加者是否包含于 \(S\)”分类即得；第二式是 Boole 格上的 Möbius 反演（\(\sum_{U\subseteq T\subseteq S}(-1)^{|T|-|U|}=\mathbf1_{S=\varnothing}\)）。二方指标：\(F(\{u,v\})=g(\{u,v\})+g(\{u\})+g(\{v\})+g(\varnothing)\)；在正价假设下只有二方项能正，故恢复邻接。∎

**API.** `induced_price`, `induced_price_profile`, `induced_price_multiset`, `connected_price_multiset`。

### 30. 诱导/连通价格多重集的 10 顶点树碰撞

**命题.** 下面两棵 10 顶点树非同构，但所有边价均为精确 1.0 时：
- 诱导价格多重集（\(2^{10}\) 项）完全相同；
- 连通诱导价格多重集（94 项）完全相同。

\[
\begin{aligned}
A:&\ (0,1)(1,2)(1,3)(3,4)(3,6)(4,5)(6,7)(7,8)(8,9),\\
B:&\ (0,1)(0,2)(2,3)(3,4)(3,5)(5,6)(5,7)(7,8)(8,9).
\end{aligned}
\]

**证明/核验.** 两个多重集相等由 `price_profile.py` 的精确浮点枚举（边价 1.0，整数和）核对：诱导多集计数
\[
0^{160}1^{233}2^{232}3^{172}4^{116}5^{62}6^{32}7^{12}8^{4}9^{1},
\]
连通多集计数
\[
0^{10}1^9 2^{10}3^{12}4^{14}5^{14}6^{12}7^{8}8^{4}9^{1}.
\]
非同构：A 中存在一个三度顶点，其两个邻点是叶子（顶点 1 邻接叶子 2 和 3）；B 的每个三度顶点至多有一个叶子邻点。两者度序列均为 \((1,1,1,1,2,2,2,2,3,3)\)。∎

**API.** `price_multiset`, `subset_price_multiset`, `cut_capacity`, `cut_capacity_spectrum`, `induced_price`, `induced_price_profile`, `induced_price_multiset`, `connected_price_multiset`。
