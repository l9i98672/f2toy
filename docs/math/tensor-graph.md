# 带价格的张量图

`TensorGraph` 是一个最小实验：把图论需要的**关联结构**和 ATG 风格的**价格**放在同一个对象里。

## 为什么不能只保存价格

对普通图，把每条边看作两个端点共享的 1 bit 指标，则总价是

\[
P(G)=\sum_{\{u,v\}\in E}|p_u-p_v|.
\]

价格只是边长度之和，不能确定图的邻接结构。例如 3 条单位边的路径图和 3 条单位边的星形图都有 \(P=3\)，但度数序列分别是 \((1,1,2,2)\) 和 \((1,1,1,3)\)，并不同构。只看价格无法区分它们。

因此 `TensorGraph` 同时保存：

- 顶点位置 `layout`；
- 共享指标 `indices`：每个指标包含哪些顶点（parties）和 bit 宽度；
- 由二方指标导出的邻接关系；
- 每个指标的价格，以及总价格。

价格是额外的几何/算术不变量，不是图结构的替代品。

对每条单位边的 1 bit 图，路径图 \(P_{m+1}\) 和星形图 \(K_{1,m}\) 的总价都为 \(m\)，但 \(m\ge3\) 时度序列不同。把一条边在直线上细分成两段，总价也不变；所以保留结构很重要。

## 用法

```python
from f2toy import SharedIndex, TensorGraph

path = TensorGraph(
    layout={"v0": (0.0, 0.0), "v1": (1.0, 0.0), "v2": (2.0, 0.0), "v3": (3.0, 0.0)},
    indices={
        "e01": SharedIndex(("v0", "v1")),
        "e12": SharedIndex(("v1", "v2")),
        "e23": SharedIndex(("v2", "v3")),
    },
)
path.total_price()        # 3.0
path.degree_sequence()    # (1, 1, 2, 2)
path.adjacency()          # 保留邻接结构
```

超边用含三个或多个 party 的 `SharedIndex` 表示：

```python
tri = TensorGraph(
    layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (0.5, 0.8660254)},
    indices={"tri": SharedIndex(("a", "b", "c"), bits=1.0)},
)
tri.total_price()         # 约 1.5；半周长 3/2
tri.binary_edges()        # ()，没有普通二方边
tri.hyperedges()          # 保留三方关联
```

## 方法

- `index_price(name)`：单个指标的价格；
- `prices()`：所有指标价格；
- `total_price()`：价格总和；
- `hyperedges()` / `binary_edges()`：保留超边/普通边；
- `adjacency()` / `neighbors(v)` / `degree(v)` / `degree_sequence()`：只由二方指标导出的普通邻接；
- `incidence()`：每个顶点附着于哪些指标。
- `add_index(name, spec)` / `remove_index(name)`：增删指标并更新缓存与总价；
- `add_vertex(name, point)` / `move_vertex(name, point)` / `remove_vertex(name)`：增删或移动顶点；移动顶点只重算与它关联的指标。

## 边界

- 这是**带几何/标签装饰的图对象**，不是“ATG 价格本身变成完备图不变量”；
- 只保存二方指标导出的普通邻接；三方以上指标保存在 `hyperedges()`，不自动展开成团；
- 多个指标可以连接同一对顶点（多重边）；`adjacency()` 会合并邻接，但 `prices()` 仍按指标分别保留；
- 价格按指标缓存；新增指标只算新指标，移动顶点只重算该顶点关联的指标。这是**按指标粒度的增量更新**，不是通用的动态凸包数据结构；被影响的指标仍会重新计算其凸包；
- 邻接、度序列、关联表、普通边和超边列表也按需缓存；拓扑变化时标记失效，下次查询时重建。`adjacency()` / `incidence()` 返回副本，防止外部修改缓存；
- 公开的 `layout` / `indices` 是只读映射；请通过上面的增删/移动方法维护对象，避免缓存失效问题；
- 这是 toy 实验，不声称与图同构、抽象图或一般张量网络有等价定理。
