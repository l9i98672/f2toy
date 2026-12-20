# f2toy 与算术张量几何（ATG）的有限对应

## 参考对象

- OpenAI, *Arithmetic tensor geometry*（2026-12-11），[GitHub](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf)。论文把张量因子放在平面点集 \(S\) 上；若指标 \(I\) 由多个点共享，成本为
  \[
  \Delta(I)\log_2 d_I,\qquad \Delta(I)=\tfrac12\operatorname{perimeter}(\operatorname{conv}\{p_i:i\in I\}),
  \]
  其中 \(d_I\) 是指标取值数。对两个误差（欧氏小误差、被 \(2^q\) 整除的误差）给出 wire 成本下界；Theorem 5.8 为 *Euclidean flats for modular comparison*。
- BSD 手稿《On the Birch and Swinnerton-Dyer Conjecture for elliptic curves over \(\mathbb Q\)》（2026-12-19）在证明组织段说明：其使用的 restriction families 通过 [I]（对称幂 RH）和 [II]（Tate–Shafarevich 群）间接使用 ATG Theorem 5.8 与 SimAdelic Theorem 1.3。ATG 是上游技术输入，不是直接证明秩等式的最后一步。

## f2toy 现有的有限对应

`f2toy.tensor_graph` 已经有几乎同形的成本模型：

- `SharedIndex(parties, bits)` 的 `bits` 是 \(\log_2 d_I\)；
- `SharedIndex(parties, values=d)`（新增）会自动设置 `bits = log2(d)` 并保留 `values`；
- `TensorGraph.total_price()` 是各指标 `half_perimeter * bits` 之和；
- `atg.py` 的 `wire_length`、`wire_cost`、`wire_network_cost`、`dilate_layout` 直接封装半周长/取值数/伸缩；
- `finite_error_envelope` 是一个小规模暴力实验：在有限的小错误和 \(2^q\)-整除型位移集合中穷举组合，返回 wire 成本的最小/最大值。

例子：

```python
from f2toy import SharedIndex
from f2toy.atg import finite_error_envelope, wire_cost

points = [(0.0, 0.0), (2.0, 0.0), (1.0, 2.0)]
print(wire_cost(points, values=8))
indices = {"tri": SharedIndex(("a", "b", "c"), values=8)}
print(finite_error_envelope(
    {"a": points[0], "b": points[1], "c": points[2]},
    indices,
    small_radius=1, q=1, dyadic_steps=1,
))
```

## 边界

- `finite_error_envelope` 只是有限网格上的演示实验；它不是 ATG 的渐近定理，也不是 BSD 证明的一部分。
- 真正的 ATG 证明需要谱泛函、欧氏平坦、两个误差下的稳定性、指数级张量近似和高度比较；f2toy 没有这些分析/算术结构。
- f2toy 的有限布局/锚点下界（`layout_anchors.anchor_hull_lower_bound` 等）是 ATG 半周长规则的离散 toy 特例，可以帮助理解定义、检查小例子，但不能作为 BSD 或一般 ATG 证明的依据。

## 可能的下一步

1. 在 Lean 中形式化一个**不需要分析**的离散半周长下界/树状 wire 成本定理；
2. 把 `finite_error_envelope` 扩展成更明确的“小误差 + 2 进误差”有限模型，并记录哪些结论只是实验；
3. 为 `TensorGraph` 增加 `values` 相关的 `PriceModel`/`price_profile` 测试，保持二进制 API 兼容。
