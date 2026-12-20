# 集合值代价算子（Set-valued cost operators）

这个文件记录一个探索性想法：**对一个集合求代价，得到的代价本身还是一个集合；对这个代价集合继续求代价，可以无限迭代。**

它不是 ATG 定理，也不是 f2toy 原有数值价格模型的替代，而是一个独立的有限 toy。

## 形式化

把“代价”定义为一个集合上的自映射：

\[
C:\mathcal P(U)\to\mathcal P(U)
\]

或更一般地，任何把有限集合送回有限集合的规则。`f2toy.set_cost.CostOperator` 就是这个对象：

```python
from f2toy.set_cost import CostOperator

cost = CostOperator(lambda S: {(x + 1) % 3 for x in S}, universe=frozenset(range(3)))
print(cost.orbit({0}))
```

迭代序列是

\[
S_0=S,\qquad S_{n+1}=C(S_n).
\]

`CostOperator.orbit` 记录首次出现重复之前的全部状态，并报告：

- `cycle_start` / `cycle_length`：循环从哪里开始、长度多少；
- `fixed_point`：若循环长度为 1，给出不动点；
- `limit_reached`：若指定步数内没有重复，说明步数预算耗尽。

`CostOperator.iterate(S, n)` 则直接返回 \(C^n(S)\)，可用于显式研究“代价的代价”。

## 三个基本现象

1. **不动点**：如 `S ↦ S ∪ {0}` 从 `{2,3}` 出发最终到达 `{0,2,3}`；
2. **周期**：如 `S ↦ {x+1 mod 3 : x∈S}` 从 `{0}` 出发形成长度 3 的循环；
3. **无限上升链**：在无限集合宇宙中，`S ↦ {S}` 从空集出发得到
   \[
   \varnothing,\ \{\varnothing\},\ \{\{\varnothing\}\},\dots
   \]
   不发生重复；`orbit(..., max_steps=...)` 会报告 `limit_reached=True`。

有限状态空间（例如 `universe=range(n)`）中，任何迭代都必然最终重复；所以无限迭代不等于无限多不同状态，它也可能是周期。

## 与 ATG / f2toy 的关系

- 当前 f2toy 的 `TensorGraph.total_price()` 是标量价格：
  \[
  \sum_I \tfrac12\operatorname{perim}(\operatorname{conv} P_I)\log_2 d_I.
  \]
- 本模块把“代价”提升为**集合值算子**；`C(S)` 的元素由用户规则定义，可以是下一层代价项、状态、集合或编码后的数值。
- 它没有给出 ATG 误差下界，也没有把 BSD 证明的任何步骤形式化；真正的 ATG 需要欧氏平坦、谱泛函、两个误差和数论高度比较。
- 一个自然的后续方向是把 `CostOperator` 与 `TensorGraph` 的成本项集合结合：第一层返回 `CostTerm` 集合，第二层定义对代价项集合求代价的规则；但那需要先确定每一层元素的类型和比较方式。

## 边界

- 输出必须可迭代为 hashable 元素（自动转换为 `frozenset`）；
- 若声明 `universe`，每次输出都必须在 `universe` 内；
- 无限集合上的 `orbit` 只检查给定步数；没有自动求出无限极限或超限不动点；
- 这不是集合论意义上的全集/幂集迭代，也不声称存在“所有集合的集合”；它只是一个 Python 可执行的有限/有界 toy。
