# 唯一代价语义：确定性步进的集合像语义

## 定义

一个**步进代价系统**是二元组 \((U,T)\)，其中 \(T:U\to U\) 是确定性一步函数。对有限集合 \(S\subseteq U\)，定义

\[
\operatorname{Cost}_T(S)=\{T(s):s\in S\}=T[S].
\]

这就是集合的代价。再对这个代价集合求代价，得到

\[
\operatorname{Cost}_T(\operatorname{Cost}_T(S))=T[T[S]],
\]

归纳地，

\[
\operatorname{Cost}_T^{\,n}(S)=\{T^n(s):s\in S\}.
\]

这个语义由 \(T\) **唯一确定**：没有额外选择任意集合值算子的余地。它正是 `f2toy.cost_semantics.StepCost` 的定义，也是 `TuringMachine.parallel_operator()` 的语义。

## 代码对应

- `step_cost(step, S)`：一次像代价；
- `step_cost_iterate(step, S, n)`：\(n\) 次像代价；
- `StepCost(step).cost(S)`：一次代价；
- `StepCost(step).cost_n(S, n)`：\(n\) 次代价；
- `StepCost(step).operator()`：把这个确定性语义包装成通用 `CostOperator`；
- `StepCost(step).orbit(S)`：确定性轨道。

对 `TuringMachine` 的编码配置，`parallel_operator()` 满足：

```python
cost = StepCost(lambda encoded: machine.encode(machine.step(machine.decode(encoded))))
assert cost.cost(S) == machine.parallel_operator().apply(S)
```

## 与一般 `CostOperator` 的关系

- `CostOperator` 仍是通用框架，允许任意集合值规则、误差、非确定性等；
- 本文件的像语义是其中**唯一确定的确定性特例**：给定一步 \(T\)，集合的代价就是其像集；
- 这固定了“代价的代价”的含义：反复取像，即 \(T^n[S]\)；
- 如果以后研究一般集合值算子、非确定性关系、超限迭代或不可判定问题，那些属于新项目的高阶语义研究，不再修改这个确定性定义。

## 边界

- 这里只定义确定性一步 \(T:U\to U\) 的有限集合像；
- 不声称一般集合值代价算子也有唯一语义；
- 不处理无限集合、超限迭代或停机问题；这些是下一项目的主题。
