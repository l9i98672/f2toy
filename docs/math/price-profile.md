# 价格族：价格还能保留多少图结构

`TensorGraph` 已经保存了完整关联，同时提供逐指标价格、总价和邻接。本页问一个更窄的问题：**如果只保留某一族价格，能恢复多少图结构？** 这里实现并证明了几个自然的候选：逐指标价格多重集、边（指标）子集价格多重集、所有非平凡二分割的割容量谱、诱导子图价格族（带标签与不带标签）、以及只取连通顶点集的诱导子图价格多重集。

结论先说：这些价格族比单个总价强，但**都不是完整的图同构不变量**。路径 \(P_4\) 与三叶星 \(K_{1,3}\) 会让前三种族和“非诱导”的边子集族全部碰撞，只有诱导子图价格族能分开它们；而诱导子图价格多重集与连通版本又在一对 10 个顶点的非同构树上碰撞。带标签的诱导价格族是个例外：它足够强，可以用 Möbius 反演恢复每个参与者集合上的总价（从而在价格为正时恢复邻接），但它仍然丢失平行指标的拆分。

本页只讨论这个 toy 的价格泛函。详细证明、反例边表和穷举记录在仓库根目录的 [PRICE_PROFILE_RESEARCH.md](https://github.com/l9i98672/f2toy/blob/main/PRICE_PROFILE_RESEARCH.md)；割函数与布局最小化的关系见 [最小布局](layout.md)。

## 1. 记号与语义

设图 \(G\) 有顶点集 \(V\)（\(|V|=n\)）、指标集 \(I\)。指标 \(e\in I\) 有参与者集合 \(P_e\subseteq V\) 和位宽 \(b_e\ge 0\)，价格是缓存的

\[
p_e=\operatorname{price}(e)=\tfrac12\operatorname{perim}\big(\operatorname{conv}\{p_v:v\in P_e\}\big)\,b_e\ge 0 .
\]

二方指标 \(P_e=\{u,v\}\) 的价格就是 \(b_e|p_u-p_v|\)；单点指标价格恒为 0。记

\[
g(T)=\sum_{\substack{e\in I\\ P_e=T}}p_e\qquad(T\subseteq V)
\]

为“参与者集合恰为 \(T\) 的所有指标的价格总和”。

两个语义要分清：

- **带标签的族**：键是具体的顶点子集（`frozenset`）。重命名顶点 \(\pi\) 后，键 \(S\) 变成 \(\pi(S)\)，值不变；它携带“哪个顶点和哪个顶点在一起”的信息。
- **不带标签的族**：把各子集的值收集成**排序后的多重集**（重数保留）。它重命名不变，也是本页比较“能否区分非同构图”时用的对象。

`f2toy.price_profile` 的所有函数都只读 `TensorGraph` 已有的公开数据，不修改它，也不改布局。浮点求和用 `math.fsum`；多重集按精确的浮点值排序比较，不设容差。

## 2. 各类价格族

### 2.1 逐指标价格多重集 `price_multiset`

返回所有指标的缓存价格的排序元组（单点、超边、零位宽指标都算）。它确定：指标个数、价格之和（总价）、零价格指标个数、价格分布。它**完全不看关联**：路径 \(P_4\) 与星 \(K_{1,3}\) 在单位边长布局下都给出 `(1.0, 1.0, 1.0)`，但度序列分别为 `(1, 1, 2, 2)` 和 `(1, 1, 1, 3)`。

进一步，若允许给每条边单独选位宽，任意两棵有 \(m\) 条边的树都可以在任意互异顶点位置上取 \(b_e=1/|p_u-p_v|\)，把每条边的价格做成 1；实数模型中它们的价格多重集都是 \(\{1\}^m\)。所以这个族连树的形状都无法普遍区分。它依赖布局：把 \(P_4\) 的顶点间距整体放大两倍，多重集变成 `(2.0, 2.0, 2.0)`。

### 2.2 边（指标）子集价格多重集 `subset_price_multiset`

对每个指标子集 \(A\subseteq I\) 取 \(\sum_{e\in A}p_e\)，返回全部 \(2^{|I|}\) 个值（含空集 0.0）的排序元组。它的生成函数是

\[
\sum_{A\subseteq I}x^{\sum_{e\in A}p_e}=\prod_{e\in I}\bigl(1+x^{p_e}\bigr),
\]

所以它**只由逐指标价格多重集决定**，不含任何关联信息。\(P_4\) 与 \(K_{1,3}\) 的该族都是 `(0.0, 1.0, 1.0, 1.0, 2.0, 2.0, 2.0, 3.0)`。实现按 `graph.indices` 的全部指标取子集（超边也算指标），不是只取二方边。

### 2.3 割容量与割容量谱 `cut_capacity`、`cut_capacity_spectrum`

对非空真子集 \(S\subsetneq V\)，定义超图割容量

\[
c(S)=\sum_{\substack{e\in I:\ P_e\cap S\neq\varnothing\\ P_e\setminus S\neq\varnothing}} b_e .
\]

一个指标只要两边都有参与者就贡献一次 `bits`；单点指标、零位宽指标不贡献，平行指标相加。`cut_capacity(graph, side)` 计算一个二分割的容量，`cut_capacity_spectrum(graph)` 枚举所有**无序**非平凡二分割并返回排序后的多重集。代表元取“包含 `layout` 中第一个顶点”的那一侧，所以条目数是 \(2^{n-1}-1\)（\(n<2\) 时为空）。注意这里用的是 `bits`，不是几何价格。

这个谱是布局无关的：它只依赖每个指标的参与者集合和 `bits`。基本事实：

- 条目数确定顶点数 \(n\)；
- 最小条目就是 `f2toy.layout.global_min_cut` 的全局最小割；最大条目是最大割容量；
- 对每个 arity \(k\ge 2\) 的指标 \(e\)，它恰好跨过 \(2^{n-1}-2^{n-k}\) 个无序非平凡割，所以
  \[
  \sum_{[S]}c(S)=\sum_{\substack{e\in I\\ |P_e|\ge2}} b_e\bigl(2^{n-1}-2^{n-|P_e|}\bigr).
  \]
  全部是二方指标时（普通带权图），这给出总位宽 \(W=\sum_e b_e=\frac{1}{2^{n-2}}\sum_{[S]}c(S)\)。无权简单图时也就是边数。

但它也远非完备。关键定理：**对任何带权树，割容量谱就是边权多重集的所有非空子集和多重集**：

\[
\{c(S):\varnothing\neq S\subsetneq V\}_{\text{multiset}}
=\{ \textstyle\sum_{e\in F}w_e : \varnothing\neq F\subseteq E\}_{\text{multiset}} .
\]

理由是去掉边子集 \(F\) 后得到 \(|F|+1\) 个分支，缩点后的图是一棵树；要把它的每条边都切开只有两种二染色，且交换两侧给出同一个无序割。因此每个非空 \(F\) 恰好对应一个无序割。于是**割谱只看见边权的多重集，看不见树的形状**：任意两棵边权多重集相同的树都有相同谱。特别地，所有 \(n\) 个顶点的无权树（所有边权为 1）都有同一个谱：值 \(k\) 出现 \(\binom{n-1}{k}\) 次（\(k=1,\dots,n-1\)）。所以 \(P_4\) 和 \(K_{1,3}\) 的谱都是 `(1.0, 1.0, 1.0, 2.0, 2.0, 2.0, 3.0)`，虽然它们的度序列不同。

### 2.4 诱导子图价格 `induced_price`、`induced_price_profile`

对顶点子集 \(S\subseteq V\)，定义诱导子图的价格为所有参与者都在 \(S\) 内的指标的价格之和：

\[
F(S)=\sum_{\substack{e\in I\\ P_e\subseteq S}}p_e ,
\]

空集价格为 0，全集价格就是总价。`induced_price(graph, vertices)` 计算一个 \(S\)；`induced_price_profile(graph)` 返回带标签的字典 \(\{S\mapsto F(S)\}\)，键是 `frozenset`，含全部 \(2^n\) 个子集。

**带标签的族很强。** 由 \(F(S)=\sum_{T\subseteq S}g(T)\)，对子集格做 Möbius 反演：

\[
g(T)=\sum_{S\subseteq T}(-1)^{|T|-|S|}F(S).
\]

所以带标签的诱导价格族恰好等价于函数 \(T\mapsto g(T)\)。由于单点指标价格为 0，对不同的 \(u,v\) 有 \(F(\{u,v\})=g(\{u,v\})=\sum_{\text{二方 }e\text{ 在 }\{u,v\}\text{ 上}}p_e\)。因此：**若每个二方指标的价格都为正**（例如顶点位置互异且位宽为正），则

\[
F(\{u,v\})>0\quad\Longleftrightarrow\quad u,v\text{ 相邻}.
\]

带标签的族也仍然不是完整不变量：它把同一参与者集合上的平行指标合并成总和 \(g(T)\)。例如单位距离的一对顶点上，一个 `bits=2` 的指标与两个 `bits=1` 的指标给出完全相同的 `induced_price_profile`，但 `price_multiset` 分别是 `(2.0,)` 与 `(1.0, 1.0)`。价格为 0 的指标（零位宽或端点重合）在诱导价格里完全不可见。

### 2.5 诱导子图价格多重集 `induced_price_multiset` 与连通版本 `connected_price_multiset`

`induced_price_multiset(graph)` 把带标签 profile 的值排序，丢掉“哪个子集对应哪个价格”。它有 \(2^n\) 个条目，确定顶点数；因为价格非负，最大值就是总价。`connected_price_multiset(graph)` 只保留**非空且诱导连通**的顶点子集的价格；连通性按 `TensorGraph.adjacency()`，即只用二方指标，超边不连边；单个顶点算连通；价格仍按 `induced_price` 计（包含完全落在 \(S\) 内的超边）。

这两个多重集确实比逐指标价格多重集强：对 \(P_4\) 与 \(K_{1,3}\)，

| 族 | \(P_4\) | \(K_{1,3}\) |
|---|---|---|
| `induced_price_multiset` | `(0.0,)*8 + (1.0,)*5 + (2.0,)*2 + (3.0,)` | `(0.0,)*9 + (1.0,)*3 + (2.0,)*3 + (3.0,)` |
| `connected_price_multiset` | `(0.0,)*4 + (1.0,)*3 + (2.0,)*2 + (3.0,)` | `(0.0,)*4 + (1.0,)*3 + (2.0,)*3 + (3.0,)` |

它们并不完备。存在两个 10 顶点的非同构树 \(A,B\)（边表见下），让每条边价格都是 1，则两者的两个多重集都完全相同：

- `induced_price_multiset`：值 \(k\) 的重数为 \(0^160,1^233,2^232,3^172,4^116,5^62,6^32,7^12,8^4,9^1\)（共 \(2^{10}=1024\) 项）；
- `connected_price_multiset`：值 \(k\) 的重数为 \(0^{10},1^9,2^{10},3^{12},4^{14},5^{14},6^{12},7^8,8^4,9^1\)（共 94 项，按连通子集顶点数计）。

两棵树的边表（顶点 \(0,\dots,9\)）：

```
A: (0,1) (1,2) (1,3) (3,4) (3,6) (4,5) (6,7) (7,8) (8,9)
B: (0,1) (0,2) (2,3) (3,4) (3,5) (5,6) (5,7) (7,8) (8,9)
```

它们不是同构的：两者度序列都是 `(1, 1, 1, 1, 2, 2, 2, 2, 3, 3)`，但 \(A\) 中顶点 1 有两个叶子邻居，而 \(B\) 中没有顶点有两个叶子邻居。要让每条边价格恰为 1.0，可把顶点 \(k\) 放在 \((k,0)\)，对边 \(\{i,j\}\) 取 `bits = 1.0 / abs(j - i)`；这些 1 到 9 的整数距离与倒数相乘在 IEEE 双精度下恰好舍入到 1.0（测试里显式断言了所有价格都是 1.0）。

对单位价格的树，连通诱导子图价格为（顶点数 \(-1\)），所以 `connected_price_multiset` 等价于“各阶连通诱导子图（子树）的计数”。穷举所有自由树（见研究笔记）显示：顶点数 \(n\le 9\) 时两个多重集都能区分所有树；\(n=10\) 时 106 棵树只有 105 个不同 profile，唯一的碰撞正是上面这一对；\(n=11\) 时 235 棵树分别有 232 个不同的诱导多重集和 231 个不同的连通多重集。

## 3. 怎么用

```python
from f2toy import SharedIndex, TensorGraph
from f2toy.price_profile import (
    connected_price_multiset,
    cut_capacity,
    cut_capacity_spectrum,
    induced_price,
    induced_price_multiset,
    induced_price_profile,
    price_multiset,
    subset_price_multiset,
)

path = TensorGraph(
    layout={"v0": (0.0, 0.0), "v1": (1.0, 0.0), "v2": (2.0, 0.0), "v3": (3.0, 0.0)},
    indices={
        "e01": SharedIndex(("v0", "v1")),
        "e12": SharedIndex(("v1", "v2")),
        "e23": SharedIndex(("v2", "v3")),
    },
)
star = TensorGraph(
    layout={"c": (0.0, 0.0), "a": (1.0, 0.0), "b": (0.0, 1.0), "d": (-1.0, 0.0)},
    indices={
        "ca": SharedIndex(("c", "a")),
        "cb": SharedIndex(("c", "b")),
        "cd": SharedIndex(("c", "d")),
    },
)

price_multiset(path)              # (1.0, 1.0, 1.0)
price_multiset(star)              # (1.0, 1.0, 1.0)  —— 碰撞
subset_price_multiset(path)       # (0.0, 1.0, 1.0, 1.0, 2.0, 2.0, 2.0, 3.0)
subset_price_multiset(star)       # 同上  —— 碰撞
cut_capacity_spectrum(path)       # (1.0, 1.0, 1.0, 2.0, 2.0, 2.0, 3.0)
cut_capacity_spectrum(star)       # 同上  —— 碰撞
cut_capacity(star, ["c"])         # 3.0
induced_price_multiset(path)      # (0.0,)*8 + (1.0,)*5 + (2.0,)*2 + (3.0,)
induced_price_multiset(star)      # (0.0,)*9 + (1.0,)*3 + (2.0,)*3 + (3.0,)
connected_price_multiset(path)    # (0.0,)*4 + (1.0,)*3 + (2.0,)*2 + (3.0,)
connected_price_multiset(star)    # (0.0,)*4 + (1.0,)*3 + (2.0,)*3 + (3.0,)

profile = induced_price_profile(path)
profile[frozenset({"v0", "v1"})]  # 1.0
profile[frozenset({"v0", "v2"})]  # 0.0
profile[frozenset({"v0", "v3"})]  # 0.0
profile[frozenset(path.layout)]   # 3.0 = 总价
induced_price(path, ["v0", "v1", "v2"])  # 2.0
```

超边也照常工作：三方指标 `abc` 在 `cut_capacity` / `cut_capacity_spectrum` 里按“两边都有参与者就付一次 `bits`”计；在 `induced_price` 里只有三个参与者全在所选顶点集内才计入；在 `connected_price_multiset` 里它不负责连通性（连通只看二方指标）。

## 4. 能力与局限一览

| 价格族 | 用到的数据 | 重命名不变？ | 能确定什么 | 明确不能做什么 |
|---|---|---|---|---|
| `price_multiset` | 几何价格，忽略关联 | 是 | 指标数、总价、零价指标数、价格分布 | 区分 \(P_4\) 与 \(K_{1,3}\)；区分任意两棵适当加权的同边数树 |
| `subset_price_multiset` | 上述价格的子集和 | 是 | 与 `price_multiset` 相同的信息（生成函数只依赖价格多重集） | 不增加任何关联信息；同上碰撞 |
| `cut_capacity_spectrum` | 参与者集合 + `bits`，不用布局/价格 | 是 | \(n\)、二方总位宽、最小割、最大割；树时等于边权非空子集和 | 区分任何两棵同边权多重集的树；所有 \(n\) 顶点无权树互相碰撞；不能从谱里读出度序列 |
| `induced_price_profile` | 价格 + 关联 + 标签 | 等变：键随顶点重命名置换 | 每个参与者集合的总价 \(g(T)\)（Möbius 反演）；正价格时确定普通邻接；确定总价 | 平行指标如何拆分；零价格指标的存在；位宽与距离各自的贡献；指标名 |
| `induced_price_multiset` | 去标签的诱导价 | 是 | \(n\)、总价（最大条目）；能分开 \(P_4\) 与 \(K_{1,3}\) | 区分上面的 10 顶点树对 \(A,B\)；\(n\ge10\) 的树不保证 |
| `connected_price_multiset` | 价格 + 二方邻接 | 是 | \(n\)、各连通块上的诱导价分布；单位价格树时等价于各阶子树计数 | 同一对 \(A,B\)；同样不能作为完整不变量 |

## 5. 边界

- **都不是完整同构不变量。** 没有任何一个多重集族被证明（或声称）能区分所有非同构的 `TensorGraph`；反例已给出。带标签的诱导价格族在其“每个参与者集合上的总价”这一层是完备的，但这一层本身已经丢掉了平行指标拆分与零价格指标。
- **几何价格依赖布局。** 除 `cut_capacity*` 外，所有族都随顶点移动而改变，因此它们不是抽象带权图的不变量，而是“带布局的 `TensorGraph`”的不变量。布局变了，碰撞也可能消失或出现。
- **`cut_capacity_spectrum` 用的是 `bits`，不是价格。** 它与 `global_min_cut` / `minimum_diameter_price` 是同一套割函数；不要把它和几何总价混为一谈。割谱对布局完全无感，所以端点重合或零位宽的二方指标只要 `bits` 有用，割谱仍看得见，而价格族看不见。
- **规模。** `cut_capacity_spectrum` 有 \(2^{n-1}-1\) 项，`induced_price_profile` / `induced_price_multiset` 有 \(2^n\) 项，`connected_price_multiset` 最多 \(2^n-1\) 项，`subset_price_multiset` 有 \(2^{|I|}\) 项：都是小图枚举 toy，只适合顶点数、指标数较小的图。
- **浮点。** 谱和多重集按精确浮点值排序比较；示例和测试特意选整数 / 二进制友好坐标，使期望值精确。若坐标来自一般浮点运算，跨布局、跨实现比较时应自行加容差。
- **不涉及** 图同构算法、规范标签、按规模压缩的哈希、近似谱或一般超图的完整分类；也不涉及 ATG 的一般定理。割谱的树定理是标准的初等事实，这里只是把它放进 toy 并核对实现。


## 6. 穷举证据（2026-12-19 研究补充）

在单位边价的简单图上，用 NetworkX 图册穷举所有顶点数 \(n\le7\) 的简单图（1+2+4+11+34+156+1044 个），induced_price_multiset 与 connected_price_multiset 都没有发现碰撞；割容量谱在 \(n=5\) 已经碰撞（三角形加悬挂边 vs 三角形加不相交边）。在 \(n=8\) 找到一对连通非同构反例（各 11 条边），两种诱导价格多重集都碰撞，因此 \(n=8\) 是一般简单图上的最小碰撞顶点数。

对树穷举到 \(n=11\)：\(n\le9\) 诱导/连通多重集都无碰撞；\(n=10\) 首次出现碰撞（106 棵树只有 105 个不同诱导多重集）；\(n=11\) 有 3 对/4 对碰撞。详见 [PRICE_FAMILY_EXHAUSTIVE.md](https://github.com/l9i98672/f2toy/blob/main/PRICE_FAMILY_EXHAUSTIVE.md)。

进一步穷举全部 **12346 个 8 顶点简单图**（其中连通图 11117 个）：两族同时碰撞的最小边数是 **11**，且 11 边时同时碰撞对恰好一对（即上面的 A/B）；结合 \(n\le7\) 无碰撞，\(n\le8\) 的同时碰撞最小边数为 11。注意 \(n=10\) 的两棵树只有 9 条边就已同时碰撞，所以 11 不是所有顶点数上的全局最小边数。详见 [PRICE_FAMILY_MIN_EDGES.md](https://github.com/l9i98672/f2toy/blob/main/PRICE_FAMILY_MIN_EDGES.md) 与复现脚本 [PRICE_FAMILY_RESEARCH_TOOL.py](https://github.com/l9i98672/f2toy/blob/main/PRICE_FAMILY_RESEARCH_TOOL.py)。

结构研究补充：A/B 的度序列、总三角形数、团数、独立数、围长、色数、匹配数等相同；按顶点数的联合分布 \(\{(|S|,F(S))\}\) 仍碰撞。顶点删除诱导价格 deck 能区分它们，但尚未证明完备。加权边下存在保持碰撞的两值权；在互异超递增权加顶点数分层的额外条件下加权诱导价格族可完备。平行指标/多重图碰撞可提前到 \(n=4\)，超边混合 arity 在 \(n=4\)、纯 3-均匀超边在 \(n=5\) 已有同时碰撞。详见 [PRICE_FAMILY_STRUCTURE.md](https://github.com/l9i98672/f2toy/blob/main/PRICE_FAMILY_STRUCTURE.md)。
