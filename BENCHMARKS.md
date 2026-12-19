# Benchmarks

f2toy 0.23.0 的标准库微基准基线：只依赖 `timeit` 和 `time.perf_counter`，对每个覆盖点用固定输入测“每次公开 API 操作”的耗时。这里的数字是**单机、单次采集的相对基线**，用来发现回归和定位下一步优化热点，不是绝对性能保证。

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
| 采集时间 | 2026-12-19 17:43:46 +08:00 |
| f2toy | 0.23.0，基于 `main` 的 `f732a3d` 工作树 |
| Python | CPython 3.12.14（MSC v.1944，64-bit AMD64，build `main Sep  1 2026 14:17:39`） |
| 操作系统 | Windows 11（`Windows-11-10.0.26300-SP0`，AMD64） |
| CPU | Intel(R) Core(TM) Ultra 5 338H（12 个逻辑核） |
| 计时器 | `timeit` + `time.perf_counter` |
| 重复 | 每项 7 轮；每轮迭代数由 `autorange()` 标定（100 ~ 10,000,000 次，记在 JSON 里） |
| 其他 | 未关 GC、未绑定 CPU 亲和性、未做频率/功耗控制；采集期间同机还有其它进程在跑 |

> 采集时工作树里另有并行改动（`f2toy/field.py` 的 `add`/`sub`/`neg` 入参检查、`labels.py`、`lift2.py` 以及 `.github/` 文档），均不涉及本基线计时的 `mul`/`inv`/period/abelian/selfref/truth 路径。

## 结果

所有时间都是“每次操作”的耗时：`最佳` 取 7 轮中的最小值，`均值` 是 7 轮算术平均，`相对标准差` = 样本标准差 / 均值。`归一化单位` 是换算口径。

### 主要覆盖点（9 项）

| 基准 | 工作负载（每次计时调用执行的内容） | 归一化单位 | 最佳 | 均值 | 相对标准差 |
| --- | --- | --- | ---: | ---: | ---: |
| `gf2field6_mul` | `GF2Field(6).mul(a, b)` 遍历全部 64×64 对 | 1 次 mul | 512.4 ns | 530.6 ns | 5.4% |
| `gf2field6_inv_warm` | `GF2Field(6).inv(a)` 遍历 63 个非零元，逆元缓存已预热 | 1 次 inv（缓存命中） | 59.6 ns | 60.7 ns | 1.9% |
| `bdr8_mul` | `TruncatedBdRPlus(8).mul(a, b)`，两个 8 项稠密 `Fraction` 元素 | 1 次 mul | 29.630 µs | 30.508 µs | 2.0% |
| `bdr8_inverse` | `TruncatedBdRPlus(8).inverse(a)`，8 项稠密、常数项非零 | 1 次 inverse | 59.661 µs | 60.939 µs | 3.5% |
| `laurent_mul` | `LaurentPeriodRing().mul(a, b)`（p=2），两个 5 项 Laurent 多项式 | 1 次 mul | 25.139 µs | 25.698 µs | 1.6% |
| `laurent_sign_action` | `LaurentPeriodRing().sign_action(a)`，5 项 Laurent 多项式 | 1 次 sign_action | 2.764 µs | 2.788 µs | 0.8% |
| `unitgroup60_characters` | `UnitGroup(60).characters()`：新建 group + 生成全部 16 个特征 | 1 次冷调用 | 27.155 µs | 27.645 µs | 3.1% |
| `selfref_degree_cold` | `make_reference_graph().degree()`：12 节点/13 边图，构图 + 未缓存 degree | 1 次冷调用 | 150.976 µs | 155.406 µs | 3.1% |
| `truth_kleene_fixed_point` | `kleene_fixed_point(defs)`：5 变量混合系统，报告 3 步迭代 | 1 次求解 | 3.084 µs | 3.109 µs | 0.6% |

### 辅助对比（冷/热路径与构图拆解）

| 基准 | 测什么 | 归一化单位 | 最佳 | 均值 | 相对标准差 |
| --- | --- | --- | ---: | ---: | ---: |
| `gf2field6_inv_cold` | 每次调用先清空 `_inv_cache`，再对 63 个非零元求逆（未缓存路径） | 1 次 inv（缓存未命中） | 4.863 µs | 4.988 µs | 2.4% |
| `unitgroup60_characters_cached` | 预构建 group 后 `group.characters()` 命中懒缓存（返回 list 拷贝） | 1 次缓存命中调用 | 65.2 ns | 67.0 ns | 1.5% |
| `selfref_build` | 只做 `make_reference_graph()`（12 节点、13 条边） | 1 次构图 | 22.649 µs | 23.469 µs | 2.9% |
| `selfref_degree_cached` | 预构建图上的 `graph.degree()`（缓存已热） | 1 次缓存命中调用 | 27.9 ns | 28.1 ns | 0.6% |

> `gf2field6_inv_cold` 是诊断项：它直接清空 `GF2Field._inv_cache` 以测量未缓存路径；如果以后重命名了这个私有缓存，需要同步更新 `benchmarks/bench.py`。

冷热对比小结：

- GF(64) 求逆：未缓存路径 4.863 µs/次，缓存命中 59.6 ns/次，差约 **82×**。
- `UnitGroup(60).characters()`：冷调用 27.155 µs，缓存命中 65.2 ns，差约 **416×**。
- `SelfReferenceGraph.degree()`：冷调用 150.976 µs；其中构图 22.649 µs，纯 degree 约 128.3 µs（约占冷调用的 85.0%）；缓存命中 27.9 ns，冷/热差约 **5400×**。
- `bdr8_inverse` 约是 `bdr8_mul` 的 **2.0×**；`laurent_mul` 约是 `laurent_sign_action` 的 **9.1×**。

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

## 后续性能热点

按“实测成本 × 可改进空间”排序（热点归因来自本次数字 + 代码走读；动手改之前建议先用标准库 `cProfile` 对相应冷路径确认一次）：

1. **`TruncatedBdRPlus(8).mul` / `inverse`（约 30 µs / 60 µs）** —— 当前最贵的纯代数操作之一。`inverse` 约是 `mul` 的 2.0×：除了 O(N²) 的级数求逆，返回前还会做一次完整 `mul` 验证（`if self.mul(a, out) != self.one`），这是有意的正确性检查。`mul` 每次建 `[Fraction(0)] * n`、逐对 `ai * bj` 并 `+=`，最后 `element()` 又把每个系数 `Fraction(...)` 包一遍并补齐长度。可尝试：让已规范化的 `Fraction` 系数跳过重复包装、减少 `element()` 的列表重建、把验证放到可选调试开关。分数 `gcd` 归约是主要成本，任何改动都要靠现有测试和 `sanity_checks` 守住精确性。
2. **`LaurentPeriodRing.mul`（约 25 µs）与 `sign_action`（约 2.8 µs）** —— `mul` 是 25 对项乘加 + `element()` 规范化；`sign_action` 只做 5 个系数取负却要 2.8 µs，说明大头在 `LaurentPeriodElement.__init__`：每个系数都 `Fraction(coeff)` 重包装、每个指数做 `int(exp)` 校验、重建 dict。若加“内部已规范化”的快速构造路径，两处都能直接受益；`mul` 还可以缓存零常量、减少 `out.get(e, Fraction(0))` 的临时对象。
3. **`GF2Field(6).mul`（约 512 ns/次）与冷 `inv`（约 4.86 µs/次）** —— `mul` 走 `poly_mul` 逐位循环 + `poly_mod` 每次重算 `bit_length()`；对小域可按实例建 64×64 乘法表（仅 4096 个 int）或 log/antilog 表，把 `mul` 降到一次查表，代价是实例内存与构造时间。`inv` 冷路径做 `a^(2^d−2)` 的二进制幂再写缓存，热路径只是 dict 查表（59.6 ns）；若负载中大量是首次求逆，可考虑扩展欧几里得或一次预计算逆元表。
4. **`SelfReferenceGraph.degree()`（冷 151 µs，其中纯 degree 约 128 µs）** —— 本夹具 12 节点 13 边、4 个简单环，构图占 22.6 µs。`degree()` 先做 Kahn 判无环和奇负环检测，再枚举每个 SCC 内的全部简单环，逐环累加 `Fraction` 权重；最坏情况下简单环数量指数增长（代码有 `cycle_limit` 保护，默认 10,000）。更稠密的图会先撞到环枚举成本；保持 `cycle_limit`/SCC 剪枝，若未来要支持更大图，可考虑降低环枚举中的对象分配，或研究不物化全部环的求最大环权方案（一般图上该问题本身很难，需谨慎）。缓存命中路径 28 ns，复用图对象的调用几乎零成本。
5. **`UnitGroup(60).characters()`（冷 27.2 µs vs 缓存 65 ns）** —— 冷路径包含 `UnitGroup` 构造（因数分解、局部生成元枚举 `range(2, mod)`、CRT 提升、枚举笛卡尔积建 `index` 并核对覆盖所有单位）和 16 个 frozen dataclass 特征的创建与规范化。反复取特征表时请复用实例或走模块级 `unit_group(60)`；n 更大时生成元搜索与 `index` 构造会随 φ(n) 增长，是需要关注的方向。
6. **TruthSystem 不动点（约 3.1 µs/次）** —— `kleene_fixed_point` 每轮对全部定义递归求值并重建 `env`，示例 5 变量 3 步收敛，规模小所以很便宜。若系统变大或表达式变深，优先考虑 `solve_truth_system` 的无环拓扑快路（`acyclic_solve`）或按依赖图做增量更新；`classical_truth_solutions` 是 2ⁿ 穷举（有 `max_variables` 护栏），刻意不在本基线里跑大参数。
7. **方法的下一步** —— 本次只做 `timeit` 黑盒计时，没有做函数级 profile。真要动手优化前，先用标准库 `cProfile` 对对应冷路径跑一次，确认比例后再改；改完重跑本脚本并与 `benchmarks/baseline.json` 的 `best_per_op_s` 对照。
