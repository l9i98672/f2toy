# 五个新猜想：陈述、证明与工具优化

这五条都是 f2toy toy 框架里的明确命题，不是 abc/ERH 那类数论猜想。每条都给出证明，并顺手做了相应的工具优化；写这批时测试 66 个，当前 main 测试 116 个（有限层核心另有 Lean 形式化）。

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
