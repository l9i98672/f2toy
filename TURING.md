# 集合编码的图灵机 toy

`f2toy.turing` 把 `f2toy.set_cost.CostOperator` 用来模拟标准确定性图灵机：

- 状态、读写头位置、非空白带内容编码成一个 `frozenset`；
- 一步机器转移就是集合值算子的一次应用；
- `CostOperator.orbit` 的固定点对应停机状态；
- 重复配置对应循环；
- 超出步数预算对应 `limit_reached=True`。

## 编码

一个配置被编码为带标签的有限集合：

```text
("state", 当前状态) ("head", 读写头位置) ("tape", 位置, 符号) ...
```

空白带格不写入集合。`TuringMachine.encode/decode` 做双向转换；`cost_operator()` 返回把一步转移作用在这种编码上的 `CostOperator`。

## 示例

### 三状态 Busy Beaver

`busy_beaver_3()` 使用标准 3 状态 2 符号 Busy Beaver：

| 状态 | 读到 0 | 读到 1 |
|---|---|---|
| A | 写 1，右移，到 B | 写 1，右移，到 H |
| B | 写 0，右移，到 C | 写 1，右移，到 B |
| C | 写 1，左移，到 C | 写 1，左移，到 A |

从全空白带、状态 A、位置 0 出发，14 步后停机，留下 6 个 1。

```python
from f2toy.turing import busy_beaver_3

machine = busy_beaver_3()
result = machine.run("", max_steps=100)
assert result.halted and result.halt_step == 14
assert machine.tape_string(result.history[-1]).count("1") == 6
```

### 二进制加一

`binary_increment_machine()` 把读写头放在最后一位（大端输入），向左扫描进位：

- `1011 → 1100`
- `111 → 1000`
- `0 → 1`

## 边界

- 每个时刻的纸带只有有限多个非空白格，因此仍可用有限集合编码；
- `run(..., max_steps=...)` 只给有限观察窗口；
- 对任意图灵机判断是否最终停机仍是**不可判定**的；
- `limit_reached=True` 只表示在预算内没看到停机或重复，不表示永不停止；
- 这不是 Lean 形式化，而是 Python toy：用于验证“集合值算子可以表达图灵机”的具体例子。

## 与集合值代价的关系

`f2toy.set_cost` 研究的是“集合的代价还是集合，可以继续迭代”的抽象结构；本模块把这个结构具体化成图灵机：

\[
\text{配置集合}\xrightarrow{\text{一步转移}}\text{下一配置集合}.
\]

这验证了它可以表达图灵机，但也说明一旦规则允许任意计算，“集合值代价”就不再只是价格计算，而是一个一般计算模型。

## 压缩步数：宏步

`TuringMachine.accelerated_operator(k)` 会把 \(k\) 个原始转移合并成一次
`CostOperator` 调用。对三状态 Busy Beaver，`accelerated_operator(14)`
从初始配置只需一次宏步就到达停机配置（外层 orbit 只看到起点和终点），
但 `step_n` 仍然执行了 14 次原始转移。

这只压缩了**外层迭代/观察步数**，并没有减少机器实际执行的基本步数：

- 不能无损压缩任意图灵机的计算步数；
- 停机后宏步由吸收性 halt 状态截断；
- 若机器进入循环，`orbit` 会在第一次重复配置时报告 cycle。

## 运行历史作为代价集合

`TuringMachine.run_cost(...)` 把一次运行的完整历史编码成一个 `frozenset`：

```python
run_cost = busy_beaver_3().run_cost("", max_steps=100)
len(run_cost.cost_set)   # 起点 + 14 个停机前状态
run_cost.steps           # 14
```

这个集合本身就是一个集合值代价对象，可以继续交给任意 `CostOperator`：

```python
from f2toy.set_cost import CostOperator

cardinality = CostOperator(lambda state: {len(state)})
orbit = run_cost.cost_orbit(cardinality, max_steps=10)
```

对三状态 Busy Beaver，轨道是：

```text
历史集合（15 个配置） → {15} → {1} → {1}
```

`TuringMachine.parallel_operator()` 则把一步转移提升到**配置集合**上：

\[
S\mapsto\{T(s):s\in S\}.
\]

因此，运行历史集合既可以看作“计算的代价”，也可以继续作为集合值计算的输入。这里仍然是有限 toy：它验证了这种嵌套结构可执行，并没有声称所有高阶代价层级都能判定或停机。


## 规范语义

`StepCost` 把确定性一步的集合像固定为唯一代价语义：`Cost_T(S)=T[S]`，`Cost_T(Cost_T(S))=T[T[S]]`；`TuringMachine.parallel_operator()` 正是这个语义。详见 `COST_SEMANTICS.md`。
