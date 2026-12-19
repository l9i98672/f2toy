# 最小布局：割、超图割与直径归一化

这个 toy 把 `TensorGraph` 在平面上的总价最小化与几个组合割量精确对应起来。先回顾价格：布局 \(p:V\to\mathbb R^2\)，指标 \(e\) 的参加者集合为 \(P_e\)，位宽 \(b_e\ge0\)，

\[
\operatorname{price}(e)=\tfrac12\operatorname{perim}\big(\operatorname{conv}\{p_v:v\in P_e\}\big)\,b_e .
\]

二方指标时凸包退化成线段，\(\operatorname{price}(e)=b_e|p_u-p_v|\)；单点指标恒为 0。总价 \(P(p)=\sum_e\operatorname{price}(e)\)。下面所有结论都只针对这个 toy 价格泛函。

## 1. 固定两点、二方指标 = 最小 s-t 割

设 `TensorGraph` 的非单点指标都是二方指标（普通边）。每条边 \(e=\{u,v\}\) 带 bit 权 \(b_e\ge0\)。固定两个不同顶点 \(s,t\)，要求它们在平面上的距离为 1：

\[
|p_s-p_t|=1.
\]

其余顶点位置自由。则

\[
\boxed{\min_{|p_s-p_t|=1}P(p)=\lambda(s,t)},
\]

其中 \(\lambda(s,t)\) 是分离 \(s,t\) 的最小边割容量，容量就是 bit 权；平行边容量相加。

**证明要点。** 任意布局投影到 \(s\to t\) 方向，得到标量 \(x_v\)，其中 \(x_s=0,x_t=1\)。每条边的长度不小于其投影变化：

\[
|p_u-p_v|\ge|x_u-x_v|.
\]

对 \(0<\theta<1\)，集合 \(S_\theta=\{v:x_v\ge\theta\}\) 总是分离 \(s,t\) 的割，容量至少为 \(\lambda(s,t)\)。由层饼公式，

\[
P(p)\ge\int_0^1 c(S_\theta)\,d\theta\ge\lambda(s,t).
\]

反过来，取一个最小割，把源点侧顶点全部放在 \(p_s\)、汇点侧全部放在 \(p_t\)；跨割边长度恰为 1，同侧边长度为 0，总价恰为 \(\lambda(s,t)\)。

## 2. 固定两点、任意方指标 = 超图最小 s-t 割

现在允许三方或更多方的指标（超边）。固定不同顶点 \(s,t\)，要求 \(|p_s-p_t|=1\)，其余顶点自由。定义**超图 s-t 割值**

\[
\lambda_H(s,t)=\min_{\substack{S\subseteq V\\ s\in S,\ t\notin S}} c(S),\qquad
c(S)=\sum_{\substack{e:\, e\cap S\neq\varnothing\\ e\setminus S\neq\varnothing}} b_e .
\]

也就是说，一个指标只要两边都有参加者就付一次 \(b_e\)，不按被切开的份数重复计费。则

\[
\boxed{\min_{|p_s-p_t|=1}P(p)=\lambda_H(s,t).}
\]

**下界。** 取单位向量 \(u=(p_t-p_s)/|p_t-p_s|\)，令 \(x_v=\langle p_v-p_s,u\rangle\)，则 \(x_s=0,x_t=1\)。对 \(\theta\in(0,1)\) 令 \(S_\theta=\{v:x_v\ge\theta\}\)，则 \(t\in S_\theta,\ s\notin S_\theta\)。

对每个指标 \(e\)，设 \(d_e=\max_{v,w\in P_e}|p_v-p_w|\)。凸包边界上连接一对最远点的两条链各自长度至少为 \(d_e\)（三角不等式），所以

\[
\tfrac12\operatorname{perim}(\operatorname{conv}\{p_v:v\in P_e\})\ge d_e
\ge \max_{v\in P_e}x_v-\min_{v\in P_e}x_v
=\int_0^1\mathbf 1\big[e\cap S_\theta\neq\varnothing,\ e\setminus S_\theta\neq\varnothing\big]\,d\theta .
\]

（最后一个等号：区间 \((\min x,\max x]\) 的长度。）乘以 \(b_e\) 并对 \(e\) 求和，交换求和与积分：

\[
P(p)\ge\int_0^1 c(S_\theta)\,d\theta\ge\int_0^1\lambda_H(s,t)\,d\theta=\lambda_H(s,t).
\]

**上界。** 取达到 \(\lambda_H(s,t)\) 的割 \(S^\ast\)。把所有 \(S^\ast\) 中的顶点放在 \(p_s\)，其余放在 \(p_t\)。每个指标的点集要么全在同一点（凸包退化成一个点，价格 0），要么同时落在相距 1 的两个点上（凸包是长度 1 的线段，半周长为 1，价格恰为 \(b_e\)）。总价正好是 \(c(S^\ast)=\lambda_H(s,t)\)。

**算法。** 用标准的「点分裂」网络（Lawler 构造）。每个满足 \(|P_e|\ge2\)、\(b_e>0\) 的指标 \(e\) 新建两个节点 \(e_{\mathrm{in}},e_{\mathrm{out}}\)，加有向弧

- \(e_{\mathrm{in}}\to e_{\mathrm{out}}\)，容量 \(b_e\)；
- \(v\to e_{\mathrm{in}}\) 与 \(e_{\mathrm{out}}\to v\)，容量 \(\infty\)（对每个参加者 \(v\in P_e\)）。

任何有限容量的 \(s\)-\(t\) 割都不会切 \(\infty\) 弧；当且仅当 \(e\) 两边都有参加者时，弧 \(e_{\mathrm{in}}\to e_{\mathrm{out}}\) 被切并贡献 \(b_e\)。所以有向网络的最小 \(s\)-\(t\) 割恰等于 \(\lambda_H(s,t)\)，可用 Edmonds–Karp 最大流求解。实现里 \(\infty\) 直接取 `math.inf`：每条 \(s\)–\(t\) 路径必经一条有限容量的门弧 \(e_{\mathrm{in}}\to e_{\mathrm{out}}\)，故最大流始终有限，割值不会被「无穷」污染。单点指标和零位宽指标在构造中被忽略。

函数 `anchored_hypergraph_min_cut(g, s, t)` 返回 `(value, side)`，`minimum_anchored_hypergraph_price(g, s, t)` 只返回值；把 `side` 的顶点放在同一锚点、其余放在另一锚点即可实现该值。二方指标时它与第 1 节的 `anchored_min_cut` 数值一致；旧的 `anchored_min_cut` / `minimum_anchored_price` 仍然拒绝三方以上指标，行为不变。

**例子。** 等边三角形 \(a,b,c\)（边长 1）上放一条三方指标 `abc`，位宽 2：该布局总价为 \(\tfrac12\cdot3\cdot2=3\)。若固定 \(a,b\) 距离为 1，则最小总价是 2：把 \(c\) 放在线段 \(ab\) 上任意位置（例如 \(a\) 处），半周长为 1，价格 \(1\times2=2\)；它也正好等于该超边跨过 \(a\)-\(b\) 割的位宽。

## 3. 不预选锚点：只固定点集直径为 1 = 全局最小割

现在没有任何锚点。约束是**点集直径**（不是图的最短路直径）

\[
\operatorname{diam}(p)=\max_{u,v\in V}|p_u-p_v|=1 .
\]

设 \(|V|\ge2\)，指标可以是任意方（价格同上）。定义**全局最小割**

\[
\lambda(G)=\min_{\varnothing\neq S\subsetneq V} c(S),\qquad
c(S)=\sum_{\substack{e:\, e\cap S\neq\varnothing\\ e\setminus S\neq\varnothing}} b_e .
\]

则

\[
\boxed{\min_{\operatorname{diam}(p)=1}P(p)=\lambda(G).}
\]

**下界。** 因为直径等于 1，存在一对顶点 \(s,t\) 使 \(|p_s-p_t|=1\)（直径对）。由第 2 节的锚点结果（二方指标也可直接用第 1 节），\(P(p)\ge\lambda_H(s,t)\ge\lambda(G)\)。

**上界。** 取达到 \(\lambda(G)\) 的非平凡割 \(S^\ast\)，把 \(S^\ast\) 塌缩到 \((0,0)\)，把补集塌缩到 \((1,0)\)。两边都非空，所以点集直径为 1；价格按第 2 节末尾的计算等于 \(c(S^\ast)=\lambda(G)\)。

对二方指标，\(\lambda(G)\) 就是经典的无向带权全局最小割：连通无权图时等于边连通度；不连通时为 0（把不同连通分量放在不同点即可，完全不花钱）。对超图，它就是全局最小超图割。注意最优割不需要均衡：例如 \(K_4\) 的 1–3 割值 3 小于 2–2 割值 4，所以直径 1 的最小总价是 3，由「一个点在 \((0,0)\)、三个点在 \((1,0)\)」实现。

**算法。** 取 `layout` 里的第一个顶点 \(r\)。任意非平凡割都会把 \(r\) 与某个 \(t\neq r\) 分开，而每个 \(r\)-\(t\) 割都是非平凡割，所以

\[
\lambda(G)=\min_{t\neq r}\lambda_H(r,t).
\]

对每个 \(t\neq r\) 调用一次 `anchored_hypergraph_min_cut(g, r, t)` 并取最小即可；\(n\) 个点只需 \(n-1\) 次最大流。`global_min_cut(g)` 返回 `(value, side)`（`side` 含 \(r\)，是某个最小割的一侧），`minimum_diameter_price(g)` 只返回最小值。点数少于 2 时直径为 1 不可行，抛 `ValueError`。

**退化情形。** 不连通的图、或存在零容量割的图，\(\lambda(G)=0\)；按割塌缩后直径仍为 1、总价 0。若只要求直径 \(\le1\) 而不要求恰好为 1，把所有顶点塌缩到一点就得到 0，所以「恰好为 1」是必要的归一化。

## 用法

```python
from f2toy import SharedIndex, TensorGraph
from f2toy.layout import (
    anchored_hypergraph_min_cut,
    global_min_cut,
    minimum_diameter_price,
)

# 一条三方超边 + 一条二方边
g = TensorGraph(
    layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (0.5, 0.8), "d": (0.5, 0.0)},
    indices={
        "abc": SharedIndex(("a", "b", "c"), bits=2.0),
        "ad": SharedIndex(("a", "d"), bits=1.0),
    },
)
anchored_hypergraph_min_cut(g, "a", "b")  # value = 2.0（把 a, d 放同侧、b, c 放另一侧）

# 不预选锚点：K4 的直径 1 最小总价
vertices = ("a", "b", "c", "d")
complete = TensorGraph(
    layout={v: (0.0, 0.0) for v in vertices},
    indices={
        f"{u}{v}": SharedIndex((u, v))
        for i, u in enumerate(vertices)
        for v in vertices[i + 1 :]
    },
)
value, side = global_min_cut(complete)  # value = 3.0，side 是可塌缩的一侧（这里是 {'a'}）
minimum_diameter_price(complete)         # 3.0
```

这四个新函数目前位于 `f2toy.layout`，测试也从该模块导入；若要在顶层 `f2toy` 直接使用，在 `f2toy/__init__.py` 里导出 `anchored_hypergraph_min_cut`、`minimum_anchored_hypergraph_price`、`global_min_cut`、`minimum_diameter_price` 即可。

## 边界与未解问题

- 只处理 `SharedIndex.bits` 形式的价格（半周长 × bits）；`values` 形式只差一个 \(\log_2(\text{num\_values})\) 因子，结论逐条照搬，但本模块没有为它单独设函数。
- 结论只给出最小值和一个由割塌缩得到的**两位置**最优布局，不刻画全部最优布局。最优布局可以不唯一，甚至不是塌缩的：例如固定 \(s,t\) 距离 1，指标 \(\{s,t,x\}\)（位宽 1）在 \(x\) 位于线段 \(st\) 上任意位置时半周长都是 1，整条线段都是最优解。
- 固定三个或更多锚点不再是割公式，而是连续几何优化。例如在 \(K_4\) 中把 \(a,b,c\) 固定在边长 1 的等边三角形顶点、让 \(x\) 自由，目标为 \(|x-a|+|x-b|+|x-c|\)，最小值为 \(\sqrt3\)（在重心 / Fermat 点取到），不是任何割值。详见 `LAYOUT_RESEARCH.md`。
- 其他变体（多对距离同时固定、距离上下界、离散格点、其他维数或范数）没有处理。
- 这些是本 toy 价格泛函上的初等命题，不涉及 ATG 一般定理或公开大猜想。
