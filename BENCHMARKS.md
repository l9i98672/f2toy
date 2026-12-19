# Benchmarks

f2toy 0.25.0 的标准库微基准基线：只依赖 `timeit` 和 `time.perf_counter`，对每个覆盖点用固定输入测“每次公开 API 操作”的耗时。这里的数字是**单机、单次采集的相对基线**，用来发现回归和定位下一步优化热点，不是绝对性能保证。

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

脚本见 [`benchmarks/bench.py`](benchmarks/bench.py)，原始数据见 [`benchmarks/baseline.json`](benchmarks/baseline.json)（环境、sanity checks、7 轮样本与统计量）。

## 基线环境

| 项目 | 值 |
| --- | --- |
| 采集时间 | 2026-12-19 18:01:46 +08:00 |
| f2toy | 0.24.0，含本轮 period/field 性能优化的工作树 |
| Python | CPython 3.12.14（MSC v.1944，64-bit AMD64，build `main Sep  1 2026 14:17:39`） |
| 操作系统 | Windows 11（`Windows-11-10.0.26300-SP0`，AMD64） |
| CPU | Intel(R) Core(TM) Ultra 5 338H（12 个逻辑核） |
| 计时器 | `timeit` + `time.perf_counter` |
| 重复 | 每项 7 轮；每轮迭代数由 `autorange()` 标定（100 ~ 10,000,000 次，记在 JSON 里） |
| 其他 | 未关 GC、未绑定 CPU 亲和性、未做频率/功耗控制；采集期间同机还有其它进程在跑 |

> 本轮优化包括：period 环的内部已规范化构造路径、去掉 `TruncatedBdRPlus.inverse` 的重复 `mul` 自检、`GF2Field` 在 x 本原时使用 log/antilog 表。下表为优化后的重新采集结果；`baseline.json` 已同步更新。

## 结果

所有时间都是“每次操作”的耗时：`最佳` 取 7 轮中的最小值，`均值` 是 7 轮算术平均，`相对标准差` = 样本标准差 / 均值。`归一化单位` 是换算口径。

### 主要覆盖点（9 项）

| 基准 | 工作负载（每次计时调用执行的内容） | 归一化单位 | 最佳 | 均值 | 相对标准差 |
| --- | --- | --- | ---: | ---: | ---: |
| `gf2field6_mul` | `GF2Field(6).mul(a, b)` 遍历全部 64×64 对 | 1 次 mul | 102.0 ns | 103.8 ns | 1.1% |
| `gf2field6_inv_warm` | `GF2Field(6).inv(a)` 遍历 63 个非零元，逆元缓存已预热 | 1 次 inv（缓存命中） | 59.4 ns | 59.7 ns | 0.4% |
| `bdr8_mul` | `TruncatedBdRPlus(8).mul(a, b)`，两个 8 项稠密 `Fraction` 元素 | 1 次 mul | 25.591 µs | 26.295 µs | 3.6% |
| `bdr8_inverse` | `TruncatedBdRPlus(8).inverse(a)`，8 项稠密、常数项非零 | 1 次 inverse | 23.605 µs | 23.856 µs | 0.7% |
| `laurent_mul` | `LaurentPeriodRing().mul(a, b)`（p=2），两个 5 项 Laurent 多项式 | 1 次 mul | 21.311 µs | 21.640 µs | 1.9% |
| `laurent_sign_action` | `LaurentPeriodRing().sign_action(a)`，5 项 Laurent 多项式 | 1 次 sign_action | 0.7036 µs | 0.7105 µs | 0.6% |
| `unitgroup60_characters` | `UnitGroup(60).characters()`：新建 group + 生成全部 16 个特征 | 1 次冷调用 | 26.380 µs | 26.604 µs | 0.5% |
| `selfref_degree_cold` | `make_reference_graph().degree()`：12 节点/13 边图，构图 + 未缓存 degree | 1 次冷调用 | 147.919 µs | 148.561 µs | 0.4% |
| `truth_kleene_fixed_point` | `kleene_fixed_point(defs)`：5 变量混合系统，报告 3 步迭代 | 1 次求解 | 3.080 µs | 3.102 µs | 0.4% |

### 辅助对比（冷/热路径与构图拆解）

| 基准 | 测什么 | 归一化单位 | 最佳 | 均值 | 相对标准差 |
| --- | --- | --- | ---: | ---: | ---: |
| `gf2field6_inv_cold` | 每次调用先清空 `_inv_cache`，再对 63 个非零元求逆（未缓存路径） | 1 次 inv（缓存未命中） | 0.1113 µs | 0.1134 µs | 1.6% |
| `unitgroup60_characters_cached` | 预构建 group 后 `group.characters()` 命中懒缓存（返回 list 拷贝） | 1 次缓存命中调用 | 67.3 ns | 67.7 ns | 0.6% |
| `selfref_build` | 只做 `make_reference_graph()`（12 节点、13 条边） | 1 次构图 | 22.315 µs | 22.667 µs | 1.1% |
| `selfref_degree_cached` | 预构建图上的 `graph.degree()`（缓存已热） | 1 次缓存命中调用 | 25.8 ns | 26.0 ns | 0.4% |

> `gf2field6_inv_cold` 是诊断项：它直接清空 `GF2Field._inv_cache` 以测量未缓存路径；如果以后重命名了这个私有缓存，需要同步更新 `benchmarks/bench.py`。

冷热对比小结：

- GF(64) 求逆：未缓存路径 111.3 ns/次，缓存命中 59.4 ns/次，差约 **1.9×**（log/antilog 表已把冷路径从 4.86 µs 降到约 0.11 µs）。
- `UnitGroup(60).characters()`：冷调用 26.380 µs，缓存命中 67.3 ns，差约 **392×**。
- `SelfReferenceGraph.degree()`：冷调用 147.919 µs；其中构图 22.315 µs，纯 degree 约 125.6 µs（约占冷调用的 84.9%）；缓存命中 25.8 ns，冷/热差约 **5700×**。
- `bdr8_inverse` 约是 `bdr8_mul` 的 **0.92×**（移除重复自检并走快速构造后，求逆已不再比乘法贵）；`laurent_mul` 约是 `laurent_sign_action` 的 **30×**。

### 正确性守卫（sanity checks）

计时前脚本先校验夹具本身，任一项不过直接抛 `AssertionError` 退出（用的是显式检查，`python -O` 下同样生效）。本次全部通过：

- GF(64)：63 个非零元的 `a * inv(a) == 1` 全部成立；
- BdR(8)：`a * inverse(a) == 1`；
- Laurent：`sign_action` 是对合，`t * t⁻¹ == 1`；
- U(60)：阶为 16，生成 16 个特征，第一个是主特征；
- 参考图：恰有 4 个简单环，`degree() == 55/3`（有限）；
- 真值系统：不动点 `a = b = c = TRUE`、`liar = teller = UNKNOWN`，报告 3 步迭代。

## 如何解读

1. **口径是“每次操作”**。`gf2field6_mul` 一次计时调用做 4096 次 `mul`（64×64 全组合，含 0 元与入参检查），再除以 4096；`gf2field6_inv_*` 一次调用做 63 次 `inv`，再除以 63；其余基准一次调用就是 1 次公开 API 调用。冷路径本身包含构图/构建 group 的工作，已在“测什么”里写明。
2. **`最佳` vs `均值`**。`最佳`（7 轮中的最小值）对偶发调度噪声更稳，适合横向比较；`均值` 和 `相对标准差` 用来看抖动。本次相对标准差 0.6%–5.4%，同一台机器复测通常在个位数百分比内波动；跨机器、跨 Python 小版本、跨负载时不要直接比绝对值。
3. **冷路径 = 包含初始化/构建，热路径 = 复用已构建好的对象**。`GF2Field.inv` 的缓存是实例级的按需缓存（`_inv_cache`）；`UnitGroup.characters()` 的缓存挂在实例上（每次 `UnitGroup(60)` 新建实例不会共享，只有复用同一实例或走模块级 `unit_group(60)` 才命中）；`SelfReferenceGraph.degree()` 把结果和图结构缓存在实例上，所以 `selfref_degree_cold` 每次新建一张图。
4. **这些是微基准，不是端到端吞吐**。它们不测内存占用、不测大参数下的渐近行为、不做多进程/多线程；只回答“在固定小输入上，当前实现一次调用大概多贵”，用于回归观察和定位值得进一步 profile 的热点。仓库没有把具体数字设成 CI 断言或性能门槛。
5. **相对比较优先**。同一次采集内比较“冷/热”“inverse 比 mul 贵多少”“哪个层更贵”是可靠的；把本次数字当绝对承诺则不合适。
6. **复现**：`--repeat 7` 下全量跑一遍约 20–30 秒；`--filter` 可只跑关心的项。若在 CI 或更安静的机器上重跑，建议把结果与 `benchmarks/baseline.json` 里的 `best_per_op_s` 对比，关注超出噪声的显著变化。

## 本轮优化与后续热点

### 本轮已做的优化（best/op，优化前 → 优化后）

- **period 环快速构造**：新增 `_fast_period` / `_fast_laurent` 内部构造器，跳过已规范化系数/指数的重复校验与包装；`PeriodElement` / `LaurentPeriodElement` 的公开 `element()` 仍保留完整校验。
- **`TruncatedBdRPlus.inverse`**：移除返回前的重复 `mul` 自检（正确性由现有 116 个测试和 benchmark 的 sanity checks 守住），并由快速构造器直接返回。
- **`GF2Field`**：当 x=2 生成整个乘法群且次数 ≤ 12 时，构造 log/antilog 表，`mul` / `inv` / `pow` 走查表；不适合建表的域自动回退到原多项式算法。

| 基准 | 优化前 | 优化后 | 变化 |
| --- | ---: | ---: | ---: |
| `gf2field6_mul` | 512.4 ns | 102.0 ns | 约 5.0× 快 |
| `gf2field6_inv_cold` | 4.863 µs | 0.1113 µs | 约 44× 快 |
| `bdr8_mul` | 29.630 µs | 25.591 µs | 约 1.16× 快 |
| `bdr8_inverse` | 59.661 µs | 23.303 µs | 约 2.56× 快 |
| `laurent_mul` | 25.139 µs | 21.311 µs | 约 1.18× 快 |
| `laurent_sign_action` | 2.764 µs | 0.7036 µs | 约 3.93× 快 |

### 仍值得关注的热点

1. **`TruncatedBdRPlus(8).mul` / `inverse`（约 25.6 µs / 23.6 µs）** —— 仍是纯代数里最贵的部分；`Fraction` 的 `gcd` 归约是主要成本。若继续优化，可评估统一分母/整数缩放表示，但这会改变公开元素表示，风险较高，需保持全部精确性测试。
2. **`LaurentPeriodRing.mul`（约 21 µs）** —— 主要成本仍是 Laurent 项的乘加与 `Fraction` 运算；`sign_action` 已经降到约 0.7 µs。可继续减少 `out.get(e, Fraction(0))` 的临时对象，但收益有限。
3. **`SelfReferenceGraph.degree()`（冷约 148 µs，其中纯 degree 约 126 µs）** —— 构图占 22 µs；稠密图仍可能先撞简单环枚举的指数成本（已有 `cycle_limit`）。若要支持更大图，需要不物化全部环的算法或更强的剪枝。
4. **`UnitGroup(60).characters()`（冷约 26 µs vs 缓存约 67 ns）** —— 冷路径的 group 构造与特征生成仍受因数分解、生成元搜索和笛卡尔积影响；更大的 n 是后续瓶颈。
5. **`GF2Field` 的建表边界** —— log/antilog 表只在 x 本原且次数 ≤ 12 时启用；非本原模多项式、较大次数仍走原始算法。若未来扩大表范围，要考虑构造时间与内存。
6. **`TruthSystem` 不动点（约 3 µs）** —— 小系统很便宜；规模大时走 `solve_truth_system` 无环快路或增量更新。

下一步如继续优化：先用标准库 `cProfile` 对上述冷路径确认归因；改完重跑 `benchmarks/bench.py --repeat 7 --json benchmarks/baseline.json`，并与本文件的旧数字比较。性能数字不设 CI 硬门槛，只作回归观察。
