# 固定两点的最小布局

这个 toy 把 `TensorGraph` 的布局优化和一个经典组合量连起来。

## 定理

设 `TensorGraph` 的非单点指标都是二方指标（普通边）。每条边 \(e=\{u,v\}\) 带 bit 权 \(b_e\ge0\)。固定两个不同顶点 \(s,t\)，要求它们在平面上的距离为 1：

\[
|p_s-p_t|=1.
\]

其余顶点位置自由。总价是

\[
P(p)=\sum_{e=\{u,v\}}b_e|p_u-p_v|.
\]

则

\[
\boxed{\min_{|p_s-p_t|=1}P(p)=\lambda(s,t)},
\]

其中 \(\lambda(s,t)\) 是分离 \(s,t\) 的最小边割容量，容量就是 bit 权；平行边容量相加。

## 证明要点

任意布局投影到 \(s\to t\) 方向，得到标量 \(x_v\)，其中 \(x_s=0,x_t=1\)。每条边的长度不小于其投影变化：

\[
|p_u-p_v|\ge|x_u-x_v|.
\]

对 \(0<\theta<1\)，集合 \(S_\theta=\{v:x_v\ge\theta\}\) 总是一个分离 \(s,t\) 的割，容量至少为 \(\lambda(s,t)\)。由层饼公式，

\[
P(p)\ge \int_0^1 c(S_\theta)\,d\theta\ge\lambda(s,t).
\]

反过来，取一个最小割，把源点侧顶点全部放在 \(p_s\)、汇点侧全部放在 \(p_t\)；跨割边长度恰为 1，同侧边长度为 0，总价恰为 \(\lambda(s,t)\)。上下界相等。

## 用法

```python
from f2toy import SharedIndex, TensorGraph, anchored_min_cut

g = TensorGraph(
    layout={"s": (0.0, 0.0), "t": (1.0, 0.0), "x": (0.0, 1.0)},
    indices={
        "st": SharedIndex(("s", "t")),
        "sx": SharedIndex(("s", "x")),
        "xt": SharedIndex(("x", "t")),
    },
)
value, side = anchored_min_cut(g, "s", "t")
# value = 2.0；把 side 放在 s 处、其余放在 t 处即可实现
```

`minimum_anchored_price(g, s, t)` 只返回最小值。实现使用 Edmonds–Karp 最大流。

## 边界

- 只处理二方指标；单点指标价格为 0，忽略；三方或更多方的超边半周长价格不在这条定理内，会报错。
- 图中两个点距离固定为 1 是归一化条件；如果不固定锚点，所有顶点塌缩到一点会让总价变成 0。
- 这是固定锚点的全局最小总价，不是图同构不变量；它等于最小割，因此会丢失割以外的结构信息。
- 平行边按容量相加；bit 权可以为任意非负有限数。
