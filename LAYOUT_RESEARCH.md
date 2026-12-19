# 布局最小化的下一步：研究笔记

日期：2026-12-19。范围：`f2toy/layout.py` 的玩具价格泛函
\(\operatorname{price}(e)=\tfrac12\operatorname{perim}(\operatorname{conv}\{p_v:v\in P_e\})\,b_e\)。
只使用本地代码与初等数学推理，没有联网，也不涉及 ATG 一般定理或公开猜想。

## 1. 结论摘要

两个候选方向都得到了干净、可证、可算的精确公式；不需要退回到「只有反例/障碍」的结论。

| 问题 | 约束 | 指标 | 最小值 | API |
|---|---|---|---|---|
| 两个固定锚点 | \(|p_s-p_t|=1\) | 仅二方 | 最小 \(s\)-\(t\) 边割 \(\lambda(s,t)\) | `anchored_min_cut`（既有，0.34.0） |
| 两个固定锚点 | \(|p_s-p_t|=1\) | 任意方（超边） | 超图最小 \(s\)-\(t\) 割 \(\lambda_H(s,t)\) | `anchored_hypergraph_min_cut`, `minimum_anchored_hypergraph_price` |
| 不预选锚点 | 点集直径 \(\operatorname{diam}(p)=1\) | 任意方（超边） | 全局最小割 \(\lambda(G)\) | `global_min_cut`, `minimum_diameter_price` |

所有最小值都由「把割的两侧分别塌缩到相距 1 的两个点」实现，因此最优布局总可以取成至多两个位置。

其中

\[
c(S)=\sum_{\substack{e:\,e\cap S\neq\varnothing\\ e\setminus S\neq\varnothing}}b_e,\qquad
\lambda_H(s,t)=\min_{s\in S,\ t\notin S}c(S),\qquad
\lambda(G)=\min_{\varnothing\neq S\subsetneq V}c(S).
\]

一个指标只要两边都有参加者就付一次 \(b_e\)；单点指标与零位宽指标不贡献。

## 2. 证明

### 2.1 几何引理

对任意有限点集 \(Q\subset\mathbb R^2\)，设 \(d=\max_{v,w\in Q}|p_v-p_w|\)，则

\[
\tfrac12\operatorname{perim}(\operatorname{conv}Q)\ge d .
\]

证明：若 \(d=0\) 显然。否则取达到距离 \(d\) 的两点 \(p,q\)。凸包边界是一条闭折线，从 \(p\) 到 \(q\) 有两条边界链，每条的长度由三角不等式至少为 \(|p-q|=d\)，而两条链的长度之和就是周长（重合、退化情形按线段周长 \(2d\) 理解）。所以周长 \(\ge 2d\)。

注意这里只用到「最远两点在凸包边界上」这一初等事实，绕开了对凸体周长的任何高级公式。

### 2.2 锚点情形（任意方指标）

固定 \(s,t\) 且 \(|p_s-p_t|=1\)。令 \(u=(p_t-p_s)/|p_t-p_s|\)，\(x_v=\langle p_v-p_s,u\rangle\)。对 \(\theta\in(0,1)\)，集合 \(S_\theta=\{v:x_v\ge\theta\}\) 含 \(t\)、不含 \(s\)，是一个 \(s\)-\(t\) 割。

对指标 \(e\)，记 \(x_e^{\max}=\max_{v\in P_e}x_v\)、\(x_e^{\min}=\min_{v\in P_e}x_v\)。由 2.1 与投影的 1-Lipschitz 性，

\[
\tfrac12\operatorname{perim}(\operatorname{conv}\{p_v:v\in P_e\})
\ge d_e
\ge \max_{v,w\in P_e}|\langle p_v-p_w,u\rangle|
= x_e^{\max}-x_e^{\min}.
\]

而区间长度可写成层饼积分

\[
x_e^{\max}-x_e^{\min}
=\int_0^1\mathbf 1\big[x_e^{\min}<\theta\le x_e^{\max}\big]\,d\theta
=\int_0^1\mathbf 1\big[e\cap S_\theta\neq\varnothing,\ e\setminus S_\theta\neq\varnothing\big]\,d\theta .
\]

乘以 \(b_e\)，对 \(e\) 求和并交换积分与有限和：

\[
P(p)\ge\int_0^1 c(S_\theta)\,d\theta\ge\int_0^1\lambda_H(s,t)\,d\theta=\lambda_H(s,t).
\]

上界：取最优割 \(S^\ast\)，把 \(S^\ast\) 的点放在 \(p_s\)，其余放在 \(p_t\)。不跨割的指标所有参加者重合于一点，价格 0；跨割的指标凸包是长度 1 的线段，周长 2、半周长 1，价格 \(b_e\)。总价 \(c(S^\ast)=\lambda_H(s,t)\)。证毕。

这就是候选 B 的答案：**是，存在精确公式**（不只是下界），并且它恰好是超图割函数。

### 2.3 直径情形（不预选锚点，任意方指标）

约束为 \(\operatorname{diam}(p)=\max_{u,v\in V}|p_u-p_v|=1\)，其中 \(|V|\ge2\)。

下界：有限点集达到最大距离的一对顶点 \(s,t\)（直径对）满足 \(|p_s-p_t|=1\)。对这一个锚点对应用 2.2，得 \(P(p)\ge\lambda_H(s,t)\ge\lambda(G)\)。

上界：任取达到 \(\lambda(G)\) 的非平凡割 \(S^\ast\)（存在且两侧非空，因为 \(|V|\ge2\)）。把 \(S^\ast\) 塌缩到 \((0,0)\)、补集塌缩到 \((1,0)\)。所有点对距离为 0 或 1，且至少有一对距离 1（两侧都非空），故直径恰为 1；由 2.2 的塌缩计算，总价等于 \(c(S^\ast)=\lambda(G)\)。证毕。

候选 A 的答案：**最小值就是全局最小割值**。对二方指标即经典的无向带权全局最小割；图不连通时该值为 0。需要注意最优割不要求均衡（\(K_4\) 的最优是 1–3 割，值 3，而不是 2–2 割的值 4）。

### 2.4 超图割的网络表示（Lawler 点分裂）

对每个满足 \(|P_e|\ge2\)、\(b_e>0\) 的指标 \(e\)，新建节点 \(e_{\mathrm{in}},e_{\mathrm{out}}\)，加有向弧

- \(e_{\mathrm{in}}\to e_{\mathrm{out}}\)，容量 \(b_e\)；
- \(v\to e_{\mathrm{in}}\) 与 \(e_{\mathrm{out}}\to v\)，容量 \(\infty\)，对每个 \(v\in P_e\)。

正确性要点：

1. 任意顶点二分割 \((S,V\setminus S)\) 都可以放置门节点使割只切跨割指标的有限弧：若 \(e\) 只在一侧，就把 \(e_{\mathrm{in}},e_{\mathrm{out}}\) 都放在那一侧；若 \(e\) 跨割，则 \(e_{\mathrm{in}}\in S\)、\(e_{\mathrm{out}}\notin S\)，恰付 \(b_e\)。所以网络最小割 \(\le\lambda_H(s,t)\)。
2. 反过来，容量有限的网络割必满足：\(e\) 有参加者在 \(S\) 侧 \(\Rightarrow e_{\mathrm{in}}\) 在 \(S\) 侧；\(e\) 有参加者在补侧 \(\Rightarrow e_{\mathrm{out}}\) 在补侧。于是 \(e\) 跨割时有限弧 \(e_{\mathrm{in}}\to e_{\mathrm{out}}\) 必被切、必付 \(b_e\)。网络割容量 \(\ge\) 其诱导顶点割的 \(c(S)\ge\lambda_H(s,t)\)。两边夹住，最小割值相等；最大流得到的残量可达集诱导出一个达到该值的超图割。
3. 容量 \(\infty\) 在实现里取 `math.inf`。每条 \(s\)–\(t\) 路径都必须从某个 \(e_{\mathrm{in}}\) 经有限弧走到 \(e_{\mathrm{out}}\)（原顶点只连向门弧，门弧之间只有那条有限弧），所以最大流恒有限；`inf - 有限数 = inf` 的浮点行为也符合「永不饱和」的意图。若担心实现差异，也可改成「总 bits + 1」，但要注意总 bits 很大时加 1 会失效。

### 2.5 全局最小割的 \(n-1\) 次流

固定第一个顶点 \(r\)。任意非平凡割必把 \(r\) 与某个 \(t\neq r\) 分开；反之每个 \(r\)-\(t\) 最小割都是非平凡割。所以

\[
\lambda(G)=\min_{t\neq r}\lambda_H(r,t).
\]

对每个 \(t\neq r\) 跑一次 2.4 的网络即可；对二方指标这就是在无向图上跑 \(n-1\) 次最大流求全局最小割的标准做法。

## 3. 实现说明

- `f2toy/layout.py` 里把原来的 Edmonds–Karp 抽成私有函数 `_max_flow(nodes, arcs, source, sink)`，有向弧表输入，返回 `(flow, 残量可达集)`。既有的 `anchored_min_cut` 改为把每条无向边展开成两条相反方向、同容量的弧再调用它，输出与原实现一致（既有测试全过）。
- `anchored_hypergraph_min_cut` 用整数编号区分原顶点与门节点，避免与任意 Hashable 顶点名冲突；返回的 `side` 只保留原顶点。
- `global_min_cut` 对 `layout` 的第一个顶点之外的每个顶点调用一次 `anchored_hypergraph_min_cut`；返回的 `side` 含第一个顶点且补集非空。
- 复杂度：设 \(n\) 个顶点、\(m\) 个有效指标、总出现次数 \(L=\sum_e|P_e|\)。每次最大流的网络有 \(n+2m\) 个节点、至多 \(L+3m\) 条弧；Edmonds–Karp 最坏 \(O(VE^2)\)。全局割最坏跑 \(n-1\) 次。toy 规模下足够；如需更快，二方指标可用 Stoer–Wagner（\(O(n^3)\)），对称次模函数的全局最小割可用 Queyranne 算法，均未实现。
- 舍入：bits 允许任意非负浮点数，结论对所有非负实数成立；测试用 `assertAlmostEqual`。平行指标分别计入、容量相加。`bits=0` 与单点指标被跳过（不影响任何割值）。

## 4. 边界与退化情形

- \(|V|<2\)：点集直径只能是 0 或没有意义，直径 1 不可行，`global_min_cut` / `minimum_diameter_price` 抛 `ValueError`。
- 不连通图（或存在零容量割）：\(\lambda(G)=0\)，由割塌缩后的布局直径仍为 1、价格 0。
- 只要求直径 \(\le1\)：恒可全塌缩，最小值 0，没有内容；必须要求直径恰好为 1。
- 锚点相同或在图中不存在：`ValueError` / `KeyError`，与旧函数一致。
- 旧的 `anchored_min_cut` / `minimum_anchored_price` 仍只接受二方指标（遇到三方以上抛 `ValueError`），没有放宽也没有破坏向后兼容。
- 直径约束是**点集在平面上的欧氏直径**，不是图论最短路意义下的直径。

## 5. 验证记录

- `tests/test_layout.py` 新增 10 个测试（总计该文件 14 个）：
  - 在 5 点混合超图（三方指标、二方指标、单点指标、零位宽指标、平行边）上，对全部 \(5\times4=20\) 个有序锚点对与穷举所有二分割的割值比较；验证返回的 `side` 确实达到割值、塌缩后实现该价格、塌缩布局直径恰为 1。
  - 在纯二方带权图上对全部有序锚点对比较新旧两个锚点函数与穷举值；验证 `global_min_cut` 等于所有点对锚点最小割的最小值。
  - 直径情形：等边三角形（几何布局价 3，最小值 2）、\(K_4\)（3 而非 4）、不连通图（0）、超边例子、任意非塌缩布局缩放后价格不低于全局割。
  - 参数校验与退化输入。
- 另用临时脚本（在 `%TEMP%`，未入库）做了 Fuzz：120 个随机超图（\(n\in[2,6]\)，随机指标大小 1–\(n\)，bits 取自 \(\{0,\tfrac12,1,\tfrac32,2,\tfrac{13}4,\tfrac13\}\)），共 1852 组检查，包括与穷举割值比较、塌缩实现、`global_min_cut` 与穷举全局割比较、随机布局按锚点距离/直径缩放后的下界检查、二方图上新旧函数一致。全部通过。
- 运行：`python -m unittest discover -s tests -q` 当时 161 个测试全部通过（本任务新增布局测试 14 个）；`ruff check f2toy/layout.py tests/test_layout.py` 与 `mypy f2toy/layout.py` 通过。

## 6. 没解决的问题与障碍

1. **三个及以上固定锚点。** 只要固定两个点，问题就退化为割；固定三个点后约束是几何的，不再有割公式。最小例子：\(K_4\) 的四个顶点 \(a,b,c,x\)，把 \(a,b,c\) 固定在边长 1 的等边三角形的三个顶点，令 \(x\) 自由，则目标为
   \[
   \min_x\bigl(|x-a|+|x-b|+|x-c|\bigr)=\sqrt3,
   \]
   在重心（等边三角形的 Fermat 点）取到。这是 Fermat–Weber / Steiner 型连续优化；一般多个固定锚点的闭式或组合算法没有在这里得到。
2. **最优布局的分类。** 结论只确定最小值并给出一个两位置最优布局，不刻画全部最优布局。最优布局可以连续多：例如锚点 \(s,t\) 距离 1，指标 \(\{s,t,x\}\)（位宽 1），则 \(x\) 位于线段 \(st\) 上任意位置时半周长都为 1，整条线段都是最优解。什么条件下最优解可以取到非塌缩的、以及最优解集合的几何/组合结构，未解。
3. **别的约束和别的价格。** 例如同时固定多对距离、距离上下界、把顶点限制在整数格点、三维或别的范数、在价格里加入别的项（如面积、或带权凸包混合周长）——这些问题的割结构都可能被破坏，本文没有结论。二维性用在了「半周长 \(\ge\) 直径」上；模型本身也不提供高维的周长替代。
4. **一般超图全局割的更快算法。** 现有 \(n-1\) 次最大流对 toy 规模已足够且代码最短；是否/如何用 Queyranne 型对称次模函数最小化或超图版 Stoer–Wagner 加速，只是性能问题，未实现。
5. **`values` 形式。** `PriceModel` 也支持 `values`（价格乘 \(\log_2(\text{values})\)）；每个指标只多一个常数因子，定理逐条成立，但没有单独 API，也没有测试。

## 7. 新颖性说明

文中的两件事——把超边价格写成「跨割付一次」的割函数并用 Lawler 点分裂网络求解、以及用 \(n-1\) 次最大流求无向全局最小割——都是标准技术。这里的工作是把它们逐条核对后放进本仓库的 toy 价格模型，并给出初等自足的证明；不声称任何文献意义上的新定理，更不声称 ATG 或公开猜想层面的结果。所有结论都只是这个 toy 价格泛函的精确性质。
