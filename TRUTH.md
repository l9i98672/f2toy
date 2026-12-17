# 语义自指的有限实验：经典矛盾 vs 强 Kleene 部分模型

`f2toy/truth.py` 做了两个可复算的对比。它不是完整真理理论，只是把“试公理化语义自指会发生什么”变成小实验。

## 设定

句子用命名变量表示，每个变量有一条定义方程，例如 `x := ¬x`。支持常元、否定、合取、析取。

有两种求解方式：

1. **经典二值**：给每个变量赋 True/False，要求方程两边值相等；穷举全部二值赋值。
2. **强 Kleene 三值**：值域 {FALSE, UNKNOWN, TRUE}，从全部 UNKNOWN 开始同步迭代到最小不动点。

## 结果

| 定义 | 经典解 | 强 Kleene 最小不动点 |
|---|---|---|
| \(x\leftarrow \neg x\)（说谎者） | 无解 | \(x=\mathrm{U}\) |
| \(x\leftarrow x\)（真话者） | 2 个解（T 与 F） | \(x=\mathrm{U}\) |
| \(x\leftarrow \neg \top\) | \(x=F\) | \(x=F\) |
| \(x\leftarrow x\land \bot\) | \(x=F\) | \(x=F\) |
| \(x\leftarrow\neg y,\ y\leftarrow\neg x\)（互指说谎者） | 2 个解 | 两个都是 U |

代码：`classical_truth_solutions` 给出全部经典二值解；`kleene_fixed_point` 给出最小部分赋值。测试见 `TestTruthSemantics`。

## 解释

- 经典总真谓词把 T-schema 当作公理，会在说谎者上得到 `x = ¬x`，不存在二值解。这对应 Tarski 不可定义性：足够强且一致的理论不能拥有自己的完整真谓词；不是“我们再换一条公理”就能修好的问题。
- 强 Kleene 允许第三值 UNKNOWN：说谎者和真话者都得到未定的最小不动点，至少是一致的部分模型；但它不再是经典总真谓词，也不自动解决一般的形式化真理问题。
- 还想再软一点可以换更弱的逻辑（例如允许“既真又假”的次协调逻辑），但那是另一个语义选择，仍不是经典公理化。
- 自指代价模型（`selfref.py`）处理的是**语法图上的环代价/阈值接受**，不是上面的语义真值；两者刻意分开，避免把“cost 低于阈值”误说成“句子为真”。

## 已证的小猜想：不动点迭代至多 n 步

**定理.** 对含 \(n\) 个命名变量的有限强 Kleene 方程组，从“全部 UNKNOWN”开始同步迭代，至多 \(n\) 步到达最小不动点。代码 `kleene_fixed_point` 返回的迭代次数满足 \(\le n\)。

**证明.** 取信息序：\(\mathrm U\) 是最小元，\(\mathrm F,\mathrm T\) 不可比且都在 \(\mathrm U\) 之上。强 Kleene 的否定、合取、析取在这个序上都是单调的，因此整个更新算子 \(\Phi\) 单调。从全是 \(\mathrm U\) 的最小状态 \(s_0\) 出发，单调性给出 \(s_0\le s_1\le\cdots\)。每个坐标只能从 \(\mathrm U\) 变成一次 \(\mathrm F\) 或 \(\mathrm T\)，一旦确定不再改变；若一步后状态未稳定，则至少有一个坐标发生这样的改变。总共最多 \(n\) 次坐标改变，所以至多 \(n\) 次严格变化后到达不动点。测试中的长度为 \(n\) 的链 \(x_0=\top,\ x_i=x_{i-1}\) 恰好达到 \(n\) 步，界是紧的（见 `test_fixed_point_iterations_at_most_number_of_variables`）。证毕。

**工具优化（由该定理而来）**：`kleene_fixed_point` 的默认 `max_iter` 从硬编码的 1000 改为 `max(1, n+1)`（\(n\)=变量数）：\(n\) 次严格更新已足够，\(n+1\) 次循环用于检测稳定；若显式传入更小的 `max_iter`，会在无法确认不动点时抛 `RuntimeError`，不再靠猜大上界。
