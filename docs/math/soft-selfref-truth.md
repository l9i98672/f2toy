# 软基础、自指与公理化

对应模块：`f2toy.soft`、`f2toy.selfref`、`f2toy.truth`；相关长文：
[SOFT.md](https://github.com/l9i98672/f2toy/blob/main/SOFT.md)、
[SELFREF.md](https://github.com/l9i98672/f2toy/blob/main/SELFREF.md)、
[TRUTH.md](https://github.com/l9i98672/f2toy/blob/main/TRUTH.md)、
[AXIOMS.md](https://github.com/l9i98672/f2toy/blob/main/AXIOMS.md)。

这一页的三个部分都是**有限的可运行模型**：它们借用了基础、自指、真值这些词，但都不宣称给出完整的基础理论或真理理论。

## 软规则簿：有限词与有限观测

`soft.py` 的对象语言只有有限词、有限重写规则、有限状态词与观测：

- 字母表 `{r, m}`，对应反序 $\rho$ 与复制映射 $\mu$（作用在六位状态词上）。
- 六个正常形 `NORMAL_FORMS = ("", "r", "m", "rm", "mm", "mmm")`；
  等式关系 `RELATIONS = (("rr", ""), ("rm", "mr"), ("mmmm", "mm"), ("rmm", "mmm"))`。
- `normal_form(word)`：对任意有限词 $r,m$ 总终止地归约到六个正常形之一（按字母计数，不盲目重写），其他字符抛 `ValueError`；带 4096 条 LRU 缓存。
- `multiply(u, v)`：拼接后取正常形；`soft_states()` 按字典序返回全部 64 个六位状态词；
  `apply_letter(state, letter)`（`r` 反转、`m` 做复制）；`apply_word(state, word)` 自左向右逐字母作用（即 README 所说的"先 r 后 m"）。
- 教学/校验辅助：`rewrite_once(word, lhs, rhs)` 给出单步重写的所有结果；`words_up_to(length)` 列出长度不超过 `length` 的全部词。

```python
from f2toy import apply_word, multiply, normal_form

normal_form("rmmmmmm")        # "mmm"
multiply("rm", "m")           # "mmm"（拼接后取正常形）
apply_word("001011", "rm")    # "101010"
```

"软"在哪里：这里的"真"就是**有限计算**——一个词落到六个正常形之一，或两个过程在全部 64 个状态词上给出同样输出。
对象层不预设 ZFC/PA 公理，这是有限核心的操作性呈现；但**不**声称"没有任何元语言假设"（见 SOFT.md）。

## 自指代价：有限参考图

`selfref.py` 定义了一个可调的有限模型，而不是语义真理论：

- `Reference(target, cost=Fraction(1), negative=False)`：一条引用边；`cost` 是非负有理数，`negative` 是极性。
- `Cycle(nodes, weight, odd_negative)`：有向简单环；`effective_cost` 在奇负环时为 `None`（表示 $\infty$），否则为 `weight`。
- `SelfReferenceGraph(nodes, edges, cycle_limit=10_000)`：`edges` 把节点映射到 `Reference` 列表；`cycle_limit` 防止简单环枚举爆炸；未知目标会报错。
- `cycles()`、`profile()`：简单环列表；`strongly_connected_components()`；`is_acyclic()`。
- `odd_negative_cycle_exists()`：用奇偶二重覆盖在线性时间内判定是否存在奇负环（不必枚举所有环）。
- `degree()`：自指程度 = 全部简单环有效代价的最大值；无环图取 0；存在奇负环时为 `None`（$\infty$）。
- `acceptable(threshold)`：当且仅当 `degree() < threshold`（严格小于）；$\infty$ 不接受。

```python
from fractions import Fraction
from f2toy import Reference, SelfReferenceGraph

g = SelfReferenceGraph(["x"], {"x": [Reference("x", 1)]})
g.degree()            # Fraction(1, 1)
g.acceptable(2)       # True
g.is_acyclic()        # False
```

代价可以编码任意建模者关心的东西（环长、嵌套深度、未守卫步数等）；守卫（递减递归）引用可给代价 0，未守卫默认 1。
权重、极性、阈值政策不是唯一选择，也没有宣称捕获语义真理。奇负环的奇偶二重覆盖判定证明见 SELFREF.md。

## 语义自指实验：经典二值与强 Kleene

`truth.py` 对有限系统的命名句子比较两种语义：

- 三值 `Value`：`FALSE`、`UNKNOWN`、`TRUE`；`neg`、`conj`、`disj`、`imp` 为强 Kleene 运算。
- 表达式是嵌套元组，由 `const`、`var`、`neg_expr`、`conj_expr`、`disj_expr`、`imp_expr` 构造；`evaluate_kleene(expr, env)` 求值。
- `kleene_fixed_point(definitions, max_iter=None)`：从全 `UNKNOWN` 出发迭代到最小不动点，返回 `(env, strict_updates)`；按 TRUTH.md 的小定理，$n$ 个变量至多需要 $n$ 次严格更新，默认上限 $n+1$ 不是启发式。
- `variables_in(expr)`、`dependency_graph(definitions)`、`is_acyclic_system(definitions)`、`acyclic_solve(definitions)`（无环系统的确定解）、`solve_truth_system(definitions)`（无环走拓扑路径，否则走不动点）。
- `evaluate_classical(expr, env)`、`classical_truth_solutions(definitions, max_variables=20)`：穷举所有二值赋值，返回满足每条定义方程的解；变量超过 20 个抛 `ValueError`。

```python
from f2toy import Value, classical_truth_solutions, kleene_fixed_point, neg_expr, var

liar = {"x": neg_expr(var("x"))}
env, rounds = kleene_fixed_point(liar)
env["x"] is Value.UNKNOWN               # True：说谎者的最小部分模型
rounds                                  # 0：UNKNOWN 一开始就是不动点
classical_truth_solutions(liar)         # []：经典二值没有一致解
```

**边界：** 这是有限语义实验，不是完整真理理论，也不能替代 Tarski 不可定义性或 Gödel 不完备性定理；它只把"经典矛盾"与"部分语义下的最小不动点"并排展示出来。

## 公理化与形式化状态

[AXIOMS.md](https://github.com/l9i98672/f2toy/blob/main/AXIOMS.md) 记了两次（后扩展到语义自指的）公理化尝试：

1. **规则簿的等式理论**：六元幺半群 $\langle\rho,\mu\rangle$ 可以公理化。
2. **有限参考图的代价理论**：用二阶/固定点逻辑刻画。
3. **语义自指**：经典真谓词不能公理化；非经典部分语义可以试（有限实验）。
4. **机器检查的有限层公理化**：Lean 4 + Mathlib。

Lean 文件 [lean/F2Toy.lean](https://github.com/l9i98672/f2toy/blob/main/lean/F2Toy.lean) 目前**只**形式化了有限层核心：

- `State = Fin 6 → Bool`；反序 `rho`、复制映射 `mu`；
- 六个正常形映射 `sixMap`，闭包 `six_closed`、互异 `six_distinct`；
- 任意由 `rho`、`mu` 组成的词都落到六个映射之一（`word_into_six`），六个映射都可由词得到（`six_into_word`）；
- 总结定理 `finite_layer_exactly_six`。

它不覆盖域层、2 进层、Hodge、abelian、truth、selfref 或公理系统全文；证明只使用 Lean/Mathlib 的定义与定理，没有新增公理。
本地验证环境为 Lean 4.36.0 + mathlib4 v4.36.0（`lake env lean .../lean/F2Toy.lean` 无输出通过）；
GitHub Actions 的 `tests.yml` 目前只跑 Python 测试/安装/CLI 冒烟，**不编译 Lean**，见 [lean/README.md](https://github.com/l9i98672/f2toy/blob/main/lean/README.md)。
