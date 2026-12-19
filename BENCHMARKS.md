# Benchmarks

f2toy 0.34.0 工作树（功能等同 0.35.0，0.35.0 只改版本号/文档）的标准库微基准基线：只依赖 `timeit` 和 `time.perf_counter`，对每个覆盖点用固定输入测“每次公开 API 操作”的耗时。这里的数字是**单机、单次采集的相对基线**，用来发现回归和定位下一步优化热点，不是绝对性能保证。

## 如何运行

在仓库根目录（无需安装、无第三方依赖）：

```powershell
python benchmarks/bench.py
python benchmarks/bench.py --repeat 7 --json benchmarks/baseline.json
python benchmarks/bench.py --filter gf2
python benchmarks/bench.py --list
```

- `--repeat N`：每个基准重复 N 轮（默认 5）。每轮迭代次数由 `timeit.Timer.autorange()` 自动标定（单轮约 ≥ 0.2 s）。
- `--json PATH`：把环境、sanity checks、每轮原始秒数、迭代数和统计量写入 JSON。
- `--filter SUBSTR[,SUBSTR...]`：只跑名字包含子串的基准；`--list` 列出全部基准及工作负载。
- 脚本会把仓库根目录插到 `sys.path` 前面，直接导入当前 checkout 的 `f2toy`，所以测的是工作树代码，不是 PyPI 上的版本。
- 要求 Python ≥ 3.10（与 `pyproject.toml` 一致）。本文数字在 CPython 3.12.14 上测得；其它实现（如 PyPy）的冷热路径比例会明显不同。

本次实测命令（PATH 上的 `python` 是 Microsoft Store 占位符，故直接使用本机 DSH 自带的 CPython）：

```powershell
& "<runtime-python>" `
    benchmarks/bench.py --repeat 7 --json benchmarks/baseline.json
```

脚本见 [`benchmarks/bench.py`](benchmarks/bench.py)，原始数据见 [`benchmarks/baseline.json`](benchmarks/baseline.json)（环境、sanity checks、7 轮样本与统计量）。`baseline.json` 里的 `python_executable` 已脱敏为 `<runtime-python>`。

## 基线环境

| 项目 | 值 |
| --- | --- |
| 采集时间 | 2026-12-19 21:54:47 +08:00 |
| f2toy | 0.34.0 |
| Python | CPython 3.12.14（MSC v.1944，64-bit AMD64，build `main Sep  1 2026 14:17:39`） |
| 操作系统 | Windows 11（`Windows-11-10.0.26300-SP0`，AMD64） |
| CPU | Intel(R) Core(TM) Ultra 5 338H（12 个逻辑核） |
| 计时器 | `timeit` + `time.perf_counter` |
| 重复 | 每项 7 轮；每轮迭代数由 `autorange()` 标定（500 ~ 10,000,000 次，记在 JSON 里） |
| 其他 | 未关 GC、未绑定 CPU 亲和性、未做频率/功耗控制；采集期间同机还有其它进程在跑 |

> 本轮（0.34.0）在原有 13 项之外新增 8 项：`polar_*` 2 项（极坐标代价测度）、`tensorgraph_*` 5 项（带价格张量图、结构查询缓存与增量调价）、`layout_anchored_min_cut` 1 项（固定两点最小布局 = 最小割）。旧基准名称、字段与统计口径全部保留，21 项一起重新采集；`baseline.json` 已同步更新。

## 结果

所有时间都是“每次操作”的耗时：`最佳` 取 7 轮中的最小值，`均值` 是 7 轮算术平均，`相对标准差` = 样本标准差 / 均值。`归一化单位` 是换算口径。

### 主要覆盖点（14 项）

| 基准 | 工作负载（每次计时调用执行的内容） | 归一化单位 | 最佳 | 均值 | 相对标准差 |
| --- | --- | --- | ---: | ---: | ---: |
| `gf2field6_mul` | `GF2Field(6).mul(a, b)` 遍历全部 64×64 对 | 1 次 mul | 110.1 ns | 113.8 ns | 3.5% |
| `gf2field6_inv_warm` | `GF2Field(6).inv(a)` 遍历 63 个非零元，逆元缓存已预热 | 1 次 inv（缓存命中） | 61.7 ns | 62.5 ns | 1.0% |
| `bdr8_mul` | `TruncatedBdRPlus(8).mul(a, b)`，两个 8 项稠密 `Fraction` 元素 | 1 次 mul | 28.199 µs | 28.937 µs | 2.3% |
| `bdr8_inverse` | `TruncatedBdRPlus(8).inverse(a)`，8 项稠密、常数项非零 | 1 次 inverse | 26.142 µs | 26.823 µs | 2.2% |
| `laurent_mul` | `LaurentPeriodRing().mul(a, b)`（p=2），两个 5 项 Laurent 多项式 | 1 次 mul | 23.436 µs | 23.885 µs | 1.3% |
| `laurent_sign_action` | `LaurentPeriodRing().sign_action(a)`，5 项 Laurent 多项式 | 1 次 sign_action | 756.0 ns | 785.8 ns | 3.7% |
| `unitgroup60_characters` | `UnitGroup(60).characters()`：新建 group + 生成全部 16 个特征 | 1 次冷调用 | 29.145 µs | 29.826 µs | 1.8% |
| `selfref_degree_cold` | `make_reference_graph().degree()`：12 节点/13 边图，构图 + 未缓存 degree | 1 次冷调用 | 163.131 µs | 166.733 µs | 1.5% |
| `truth_kleene_fixed_point` | `kleene_fixed_point(defs)`：5 变量混合系统，报告 3 步迭代 | 1 次求解 | 3.275 µs | 3.371 µs | 3.5% |
| `polar_point_total` | `PolarCostMeasure` 单位圆、1 bit：`point_total()`，默认角测度且归一化，1024 区间 Simpson | 1 次 point_total | 174.250 µs | 178.846 µs | 2.5% |
| `polar_vector_total` | 椭圆（e=0.6, a=1）、1 bit：`vector_total()`，默认角测度，全角区间、1024 区间 Simpson | 1 次 vector_total | 207.562 µs | 212.766 µs | 1.5% |
| `tensorgraph_degseq_cold` | `make_tensor_graph().degree_sequence()`：8 顶点/12 指标图，构图 + 首次结构查询 | 1 次冷调用 | 28.235 µs | 29.276 µs | 3.0% |
| `tensorgraph_move_vertex` | 预构建图上 `move_vertex("v1", ...)` 在两位置间交替：只重算关联 v1 的 5 个指标价格 | 1 次 move_vertex | 6.873 µs | 7.041 µs | 2.0% |
| `layout_anchored_min_cut` | `anchored_min_cut(graph, "s", "t")`：6 顶点/10 条加权边，最小割 5.0（Edmonds–Karp） | 1 次 anchored_min_cut | 12.831 µs | 13.077 µs | 2.7% |

### 辅助对比（冷/热路径与增量拆解，7 项）

| 基准 | 测什么 | 归一化单位 | 最佳 | 均值 | 相对标准差 |
| --- | --- | --- | ---: | ---: | ---: |
| `gf2field6_inv_cold` | 每次调用先清空 `_inv_cache`，再对 63 个非零元求逆（未缓存路径） | 1 次 inv（缓存未命中） | 119.1 ns | 122.4 ns | 3.3% |
| `unitgroup60_characters_cached` | 预构建 group 后 `group.characters()` 命中懒缓存（返回 list 拷贝） | 1 次缓存命中调用 | 69.4 ns | 71.4 ns | 2.6% |
| `selfref_build` | 只做 `make_reference_graph()`（12 节点、13 条边） | 1 次构图 | 24.863 µs | 25.342 µs | 1.1% |
| `selfref_degree_cached` | 预构建图上的 `graph.degree()`（缓存已热） | 1 次缓存命中调用 | 27.5 ns | 27.9 ns | 1.0% |
| `tensorgraph_build` | 只做 `make_tensor_graph()`：8 顶点、12 指标（含 1 条超边、1 个单点指标、1 对平行边），构图时算好逐指标价格与总价 | 1 次构图 | 22.224 µs | 23.422 µs | 5.6% |
| `tensorgraph_total_price` | 预构建图上的 `graph.total_price()`，读缓存的标量总价 | 1 次缓存命中调用 | 28.1 ns | 28.5 ns | 1.0% |
| `tensorgraph_degseq_cached` | 预构建图上的 `graph.degree_sequence()`（结构缓存已热） | 1 次缓存命中调用 | 47.4 ns | 48.7 ns | 4.0% |

> `gf2field6_inv_cold` 是诊断项：它直接清空 `GF2Field._inv_cache` 以测量未缓存路径；如果以后重命名了这个私有缓存，需要同步更新 `benchmarks/bench.py`。

冷热对比小结：

- GF(64) 求逆：未缓存路径 119.1 ns/次，缓存命中 61.7 ns/次，差约 **1.9×**。
- `UnitGroup(60).characters()`：冷调用 29.145 µs，缓存命中 69.4 ns，差约 **420×**。
- `SelfReferenceGraph.degree()`：冷调用 163.131 µs；其中构图 24.863 µs，纯 degree 约 138.3 µs（约占冷调用的 84.8%）；缓存命中 27.5 ns，冷/热差约 **5930×**。
- `bdr8_inverse` 约是 `bdr8_mul` 的 **0.93×**；`laurent_mul` 约是 `laurent_sign_action` 的 **31×**。
- `TensorGraph`：构图 22.224 µs；`degree_sequence()` 冷调用 28.235 µs，首次结构查询（重建邻接、关联表、边列表与度序列）约 **6.0 µs**（占冷调用约 21%）；缓存命中 47.4 ns，冷/热差约 **596×**。`move_vertex("v1")` 只重算 5 个关联指标，约 **6.873 µs**，约为整图重建的 **0.31×**（比冷调用快约 4.1×）；`total_price()` 读缓存仅 28.1 ns。
- `PolarCostMeasure`：`point_total()` 174.250 µs、`vector_total()` 207.562 µs，两者都由 1024 区间 Simpson 的 1025 次径向求值主导；`vector_total()` 只跑一遍积分、返回成比例的 `(point, π·point)`，椭圆夹具的径向函数含 `cos` 与除法所以略慢。
- `anchored_min_cut`：6 顶点/10 条加权边的小图（最小割 5.0）一次调用 12.831 µs，包含容量聚合和 Edmonds–Karp 最大流。

### 正确性守卫（sanity checks）

计时前脚本先校验夹具本身，任一项不过直接抛 `AssertionError` 退出（用的是显式检查，`python -O` 下同样生效）。本次全部通过：

- GF(64)：63 个非零元的 `a * inv(a) == 1` 全部成立；
- BdR(8)：`a * inverse(a) == 1`；
- Laurent：`sign_action` 是对合，`t * t⁻¹ == 1`；
- U(60)：阶为 16，生成 16 个特征，第一个是主特征；
- 参考图：恰有 4 个简单环，`degree() == 55/3`（有限）；
- 真值系统：不动点 `a = b = c = TRUE`、`liar = teller = UNKNOWN`，报告 3 步迭代；
- 极坐标：单位圆 1 bit 的 `point_total() == 1.0`、圆分量为 `π`；e=0.6、a=1 的椭圆 `point_total() == 0.8`（半短轴），`vector_total()` 的两分量与 `(1, π)` 成比例（绝对/相对误差 < 1e-9）；
- `TensorGraph`：8 顶点、12 个索引；`total_price() == 12.5 + √2/2 ≈ 13.207106781`；度序列 `(1, 1, 2, 2, 3, 3, 3, 3)`；平行边在 `adjacency()` 中合并为一条，`binary_edges()` 10 条、`hyperedges()` 12 条；`move_vertex()` 后非关联指标价格不变，总价与按新布局重建的图一致；
- `anchored_min_cut`：6 顶点/10 条加权边夹具的最小割为 `5.0`；返回的源侧集合含 `s`、不含 `t`，按该集合算出的割容量等于返回值；把两侧顶点分别塌缩到两个锚点后 `TensorGraph.total_price()` 也等于 `5.0`。

## 如何解读

1. **口径是“每次操作”**。`gf2field6_mul` 一次计时调用做 4096 次 `mul`（64×64 全组合，含 0 元与入参检查），再除以 4096；`gf2field6_inv_*` 一次调用做 63 次 `inv`，再除以 63；`polar_*` 一次调用做一次完整 Simpson 积分（1025 个径向采样点）；其余基准一次调用就是 1 次公开 API 调用（`tensorgraph_degseq_cold` 另外包含构图）。冷路径本身包含构图/构建 group 的工作，已在“测什么”里写明。
2. **`最佳` vs `均值`**。`最佳`（7 轮中的最小值）对偶发调度噪声更稳，适合横向比较；`均值` 和 `相对标准差` 用来看抖动。本次相对标准差 1.0%–5.6%，同一台机器复测通常在个位数百分比内波动；跨机器、跨 Python 小版本、跨负载时不要直接比绝对值。
3. **冷路径 = 包含初始化/构建，热路径 = 复用已构建好的对象**。`GF2Field.inv` 的缓存是实例级的按需缓存（`_inv_cache`）；`UnitGroup.characters()` 的缓存挂在实例上（每次 `UnitGroup(60)` 新建实例不会共享，只有复用同一实例或走模块级 `unit_group(60)` 才命中）；`SelfReferenceGraph.degree()` 把结果和图结构缓存在实例上；`TensorGraph` 在构图时缓存每个指标的价格和总价，`total_price()` 只读缓存，`add_index`/`remove_index`/`move_vertex` 按指标粒度更新价格，邻接/度序列/关联表/边列表则在下一次结构查询时按需重建。
4. **这些是微基准，不是端到端吞吐**。它们不测内存占用、不测大参数下的渐近行为、不做多进程/多线程；只回答“在固定小输入上，当前实现一次调用大概多贵”，用于回归观察和定位值得进一步 profile 的热点。仓库没有把具体数字设成 CI 断言或性能门槛。
5. **相对比较优先**。同一次采集内比较“冷/热”“inverse 比 mul 贵多少”“哪个层更贵”是可靠的；把本次数字当绝对承诺则不合适。
6. **复现**：`--repeat 7` 下全量 21 项跑一遍约半分钟到一分钟（视机器与背景负载）；`--filter polar,tensorgraph,layout` 可只跑本轮新增项。若在 CI 或更安静的机器上重跑，建议把结果与 `benchmarks/baseline.json` 里的 `best_per_op_s` 对比，关注超出噪声的显著变化。

## 历史优化记录（0.25.0）

0.25.0 时做过一轮 period 环、BdR 与 GF2Field 优化（内部快速构造器、去掉 `TruncatedBdRPlus.inverse` 的重复 `mul` 自检、`GF2Field` 在 x 本原且次数 ≤ 12 时改走 log/antilog 表）。当时的数字记录如下，**不与本次 0.34.0 采集直接横向比较**：

| 基准 | 优化前 | 优化后 | 变化 |
| --- | ---: | ---: | ---: |
| `gf2field6_mul` | 512.4 ns | 102.0 ns | 约 5.0× 快 |
| `gf2field6_inv_cold` | 4.863 µs | 0.1113 µs | 约 44× 快 |
| `bdr8_mul` | 29.630 µs | 25.591 µs | 约 1.16× 快 |
| `bdr8_inverse` | 59.661 µs | 23.303 µs | 约 2.56× 快 |
| `laurent_mul` | 25.139 µs | 21.311 µs | 约 1.18× 快 |
| `laurent_sign_action` | 2.764 µs | 0.7036 µs | 约 3.93× 快 |

## 当前值得关注的热点

1. **`TruncatedBdRPlus(8).mul` / `inverse`（约 28.2 µs / 26.1 µs）** —— 仍是纯代数里最贵的部分；`Fraction` 的 `gcd` 归约是主要成本。若继续优化，可评估统一分母/整数缩放表示，但这会改变公开元素表示，风险较高，需保持全部精确性测试。
2. **`LaurentPeriodRing.mul`（约 23.4 µs）** —— 主要成本仍是 Laurent 项的乘加与 `Fraction` 运算；`sign_action` 约 0.76 µs。可继续减少 `out.get(e, Fraction(0))` 的临时对象，但收益有限。
3. **`SelfReferenceGraph.degree()`（冷约 163 µs，其中纯 degree 约 138 µs）** —— 构图占 24.9 µs；稠密图仍可能先撞简单环枚举的指数成本（已有 `cycle_limit`）。若要支持更大图，需要不物化全部环的算法或更强的剪枝。
4. **`UnitGroup(60).characters()`（冷约 29.1 µs vs 缓存约 69 ns）** —— 冷路径的 group 构造与特征生成仍受因数分解、生成元搜索和笛卡尔积影响；更大的 n 是后续瓶颈。
5. **`GF2Field` 的建表边界** —— log/antilog 表只在 x 本原且次数 ≤ 12 时启用；非本原模多项式、较大次数仍走原始算法。若未来扩大表范围，要考虑构造时间与内存。
6. **`TruthSystem` 不动点（约 3.3 µs）** —— 小系统很便宜；规模大时走 `solve_truth_system` 无环快路或增量更新。
7. **`PolarCostMeasure` 的 Simpson 积分（约 174–208 µs/次）** —— 固定 1024 区间的纯 Python 循环主导耗时，且每次调用都重新求值、不缓存区间积分；若以后要提高精度或做重复查询，可考虑分层积分/缓存或向量化，但那会超出标准库微基准的范围。本次基准只覆盖默认的 `measure="angle"`；`measure="arc_length"` 模式未单独入基准。
8. **`TensorGraph` 的增量粒度** —— 构图要对 12 个指标各建一次 `PriceModel` 并求价格（约 22.2 µs）；`move_vertex` 只重算关联指标（5 个时约 6.9 µs），但仍会线性扫描全部指标并逐个新建 `PriceModel`，更大图上可考虑维护顶点→指标索引以及共享的 `PriceModel`。结构缓存失效后的首次查询约 6.0 µs。
9. **`anchored_min_cut`（约 12.8 µs）** —— 当前是 Edmonds–Karp（BFS 增广），小图足够；边数和权值规模上去后可能成为瓶颈，可考虑 Dinic 或 push-relabel，同时保持只处理二方指标的边界。本次只基准了二方锚点割；`anchored_hypergraph_min_cut` 与 `global_min_cut` / `minimum_diameter_price` 没有单独入基准。

下一步如继续优化：先用标准库 `cProfile` 对上述冷路径确认归因；改完重跑 `benchmarks/bench.py --repeat 7 --json benchmarks/baseline.json`，并与本文件的旧数字比较。性能数字不设 CI 硬门槛，只作回归观察。
