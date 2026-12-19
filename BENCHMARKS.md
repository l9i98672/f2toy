# Benchmarks

f2toy 0.38.0 的标准库微基准基线：只依赖 `timeit` 和 `time.perf_counter`，对每个覆盖点用固定输入测“每次公开 API 操作”的耗时。本轮共 44 项（原有 28 项 + 为 0.36.0 新增的 `layout_anchors` / `price_profile` 补的 16 项），全部重新采集。这里的数字是**单机、单次采集的相对基线**，用来发现回归和定位下一步优化热点，不是绝对性能保证。覆盖率缺口审计见 [`COVERAGE_GAPS.md`](COVERAGE_GAPS.md)。

## 如何运行

在仓库根目录（无需安装、无第三方依赖）：

```powershell
python benchmarks/bench.py
python benchmarks/bench.py --repeat 7 --json benchmarks/baseline.json
python benchmarks/bench.py --repeat 7 --sanitize-paths --json benchmarks/baseline.json
python benchmarks/bench.py --filter anchor,profile
python benchmarks/bench.py --filter gf2
python benchmarks/bench.py --list
```

- `--repeat N`：每个基准重复 N 轮（默认 5）。每轮迭代次数由 `timeit.Timer.autorange()` 自动标定（单轮约 ≥ 0.2 s）。
- `--json PATH`：把环境、sanity checks、每轮原始秒数、迭代数和统计量写入 JSON。
- `--sanitize-paths`：只影响 `--json` 输出的 `environment.python_executable`，把它写成 `<runtime-python>`，避免把本机绝对路径提交进版本库；不传时行为与旧版一致（保留解释器真实路径）。
- `--filter SUBSTR[,SUBSTR...]`：只跑名字包含子串的基准；`--list` 列出全部基准及工作负载。本轮新增的 16 项可先用 `--filter anchor,profile` 单独重跑（注意两者也会匹配到旧项 `layout_anchored_*`）。
- 脚本会把仓库根目录插到 `sys.path` 前面，直接导入当前 checkout 的 `f2toy`，所以测的是工作树代码，不是 PyPI 上的版本。
- 要求 Python ≥ 3.10（与 `pyproject.toml` 一致）。本文数字在 CPython 3.12.14 上测得；其它实现（如 PyPy）的冷热路径比例会明显不同。

本次实测命令（PATH 上的 `python` 是 Microsoft Store 占位符，故使用任务指定的独立校验 venv 里的 CPython；本轮同时还有文档/审计任务在跑，机器并非空闲）：

```powershell
& "$env:TEMP\f2toy-build-validate\venv\Scripts\python.exe" `
    benchmarks/bench.py --repeat 7 --sanitize-paths --json benchmarks/baseline.json
```

全量 44 项耗时约 119 秒，输出 `sanity checks: OK` 后逐项计时，退出码 0。

脚本见 [`benchmarks/bench.py`](benchmarks/bench.py)，原始数据见 [`benchmarks/baseline.json`](benchmarks/baseline.json)（环境、36 个 sanity 结果键、7 轮样本与统计量）。`baseline.json` 里的 `python_executable` 由 `--sanitize-paths` 脱敏为 `<runtime-python>`；旧字段集合与统计口径未变，旧 28 项的名称与顺序原样保留在前面。

## 基线环境

| 项目 | 值 |
| --- | --- |
| 采集时间 | 2026-12-19 22:46:57 +08:00 |
| f2toy | 0.38.0 |
| Python | CPython 3.12.14（MSC v.1944，64-bit AMD64，build `main Sep  1 2026 14:17:39`） |
| 操作系统 | Windows 11（`Windows-11-10.0.26300-SP0`，AMD64） |
| CPU | Intel(R) Core(TM) Ultra 5 338H（12 个逻辑核） |
| 计时器 | `timeit` + `time.perf_counter` |
| 重复 | 每项 7 轮；每轮迭代数由 `autorange()` 标定（5 ~ 10,000,000 次，记在 JSON 里） |
| 其他 | 未关 GC、未绑定 CPU 亲和性、未做频率/功耗控制；采集期间同机还有其它进程在跑 |

> 本轮（0.38.0）在原有 28 项之外新增 16 项，补齐 0.36.0 引入的 `layout_anchors` 与 `price_profile` 的全部 14 个公开函数：`layout_anchors` 8 项（三锚点等边/不等边/120° 宽角分支、三锚点 minimizer、四锚点星形 min price / minimizer、`anchor_hull_lower_bound`、数值单自由点 toy）与 `price_profile` 8 项（`price_multiset`、`subset_price_multiset`、`cut_capacity`、`cut_capacity_spectrum`、`induced_price`、`induced_price_profile`、`induced_price_multiset`、`connected_price_multiset`）。旧基准名称、旧 JSON 字段、旧 sanity 键与统计口径全部保留，44 项一起重新采集；`baseline.json` 与本文已同步更新。

## 结果

所有时间都是“每次操作”的耗时：`最佳` 取 7 轮中的最小值，`均值` 是 7 轮算术平均，`相对标准差` = 样本标准差 / 均值。`归一化单位` 是换算口径。

### 主要覆盖点（26 项）

| 基准 | 工作负载（每次计时调用执行的内容） | 归一化单位 | 最佳 | 均值 | 相对标准差 |
| --- | --- | --- | ---: | ---: | ---: |
| `gf2field6_mul` | `GF2Field(6).mul(a, b)` 遍历全部 64×64 对 | 1 次 mul | 110.7 ns | 112.6 ns | 1.9% |
| `gf2field6_inv_warm` | `GF2Field(6).inv(a)` 遍历 63 个非零元，逆元缓存已预热 | 1 次 inv（缓存命中） | 63.4 ns | 64.3 ns | 1.3% |
| `bdr8_mul` | `TruncatedBdRPlus(8).mul(a, b)`，两个 8 项稠密 `Fraction` 元素 | 1 次 mul | 26.344 µs | 27.023 µs | 1.5% |
| `bdr8_inverse` | `TruncatedBdRPlus(8).inverse(a)`，8 项稠密、常数项非零 | 1 次 inverse | 24.573 µs | 24.941 µs | 1.0% |
| `laurent_mul` | `LaurentPeriodRing().mul(a, b)`（p=2），两个 5 项 Laurent 多项式 | 1 次 mul | 21.557 µs | 22.093 µs | 2.8% |
| `laurent_sign_action` | `LaurentPeriodRing().sign_action(a)`，5 项 Laurent 多项式 | 1 次 sign_action | 720.3 ns | 736.4 ns | 1.7% |
| `unitgroup60_characters` | `UnitGroup(60).characters()`：新建 group + 生成全部 16 个特征 | 1 次冷调用 | 28.191 µs | 29.386 µs | 2.5% |
| `selfref_degree_cold` | `make_reference_graph().degree()`：12 节点/13 边图，构图 + 未缓存 degree | 1 次冷调用 | 161.599 µs | 164.305 µs | 1.5% |
| `truth_kleene_fixed_point` | `kleene_fixed_point(defs)`：5 变量混合系统，报告 3 步迭代 | 1 次求解 | 3.313 µs | 3.389 µs | 2.0% |
| `polar_point_total` | `PolarCostMeasure` 单位圆、1 bit：`point_total()`，默认角测度且归一化，1024 区间 Simpson | 1 次 point_total | 182.703 µs | 187.855 µs | 3.3% |
| `polar_vector_total` | 椭圆（e=0.6, a=1）、1 bit：`vector_total()`，默认角测度，全角区间、1024 区间 Simpson | 1 次 vector_total | 228.343 µs | 236.574 µs | 2.4% |
| `polar_arc_length_point_total` | `PolarCostMeasure(measure="arc_length")` 单位圆、1 bit、解析 `r'=0`：总弧长缓存已热的归一化 `point_total()`（1024 区间加权 Simpson） | 1 次 point_total | 468.915 µs | 475.160 µs | 1.1% |
| `polar_arc_length_vector_total` | 椭圆（e=0.6, a=1）、1 bit、`measure="arc_length"`、解析 `r'`：总弧长缓存已热的归一化 `vector_total()` | 1 次 vector_total | 627.852 µs | 646.136 µs | 2.4% |
| `tensorgraph_degseq_cold` | `make_tensor_graph().degree_sequence()`：8 顶点/12 指标图，构图 + 首次结构查询 | 1 次冷调用 | 27.161 µs | 27.678 µs | 1.4% |
| `tensorgraph_move_vertex` | 预构建图上 `move_vertex("v1", ...)` 在两位置间交替：只重算关联 v1 的 5 个指标价格 | 1 次 move_vertex | 6.822 µs | 6.909 µs | 0.7% |
| `layout_anchored_min_cut` | `anchored_min_cut(graph, "s", "t")`：6 顶点/10 条加权边，最小割 5.0（Edmonds–Karp） | 1 次 anchored_min_cut | 13.094 µs | 13.341 µs | 2.2% |
| `layout_anchored_hypergraph_min_cut` | `anchored_hypergraph_min_cut(graph, "a", "b")`：5 顶点/7 指标混合超图（2 个三方指标、3 个二方指标、1 个单点指标、1 个零 bit 三方指标），节点拆分小图 + Edmonds–Karp，最小割 2.0 | 1 次 anchored_hypergraph_min_cut | 18.395 µs | 18.633 µs | 1.3% |
| `layout_global_min_cut` | `global_min_cut(graph)`：同一 5 顶点混合超图，固定首顶点对其余 4 个顶点各跑一次锚点超图割，全局最小割 2.0 | 1 次 global_min_cut | 64.778 µs | 66.250 µs | 2.6% |
| `layout_minimum_diameter_price` | `minimum_diameter_price(graph)`：同一 5 顶点混合超图，包装 `global_min_cut`，直径 1 的最小总价 2.0 | 1 次 minimum_diameter_price | 65.196 µs | 65.804 µs | 0.9% |
| `anchor_three_star_equilateral` | `three_anchor_star_min_price(anchors)`：等边三角形（边长 1），Fermat 点分支；精确最小值为 √3 | 1 次 three_anchor_star_min_price | 1.672 µs | 1.677 µs | 0.3% |
| `anchor_three_star_scalene` | `three_anchor_star_min_price(anchors)`：不等边锐角三角形 `(0,0)-(1,0)-(0.2,0.7)`，Fermat 点分支 | 1 次 three_anchor_star_min_price | 1.654 µs | 1.721 µs | 2.5% |
| `anchor_four_star_min_price` | `four_anchor_star_min_price(anchors)`：凸四边形 `(0,0)-(2,0)-(1.5,1)-(0,2)`，最小值 = 两条对角线长度之和 | 1 次 four_anchor_star_min_price | 2.716 µs | 2.750 µs | 0.7% |
| `anchor_hull_lower_bound` | `anchor_hull_lower_bound(graph, ["a","b","c"])`：5 顶点/10 指标混合图，固定 a、b、c，x、d 自由 | 1 次 anchor_hull_lower_bound | 7.400 µs | 7.480 µs | 0.7% |
| `profile_price_multiset` | `price_multiset(graph)`：6 顶点/10 条加权边的布局图，逐指标价格排序 | 1 次 price_multiset | 309.0 ns | 312.5 ns | 1.3% |
| `profile_cut_capacity_spectrum` | `cut_capacity_spectrum(graph)`：同一 6 顶点图，全部 2⁵−1 = 31 个无序非平凡割的容量 | 1 次 cut_capacity_spectrum | 122.810 µs | 124.233 µs | 1.0% |
| `profile_induced_price_profile` | `induced_price_profile(graph)`：同一 6 顶点图，全部 2⁶ = 64 个顶点子集的带标签诱导价格剖面 | 1 次 induced_price_profile | 227.308 µs | 230.906 µs | 1.2% |

### 辅助对比（冷/热路径与增量拆解，18 项）

| 基准 | 测什么 | 归一化单位 | 最佳 | 均值 | 相对标准差 |
| --- | --- | --- | ---: | ---: | ---: |
| `gf2field6_inv_cold` | 每次调用先清空 `_inv_cache`，再对 63 个非零元求逆（未缓存路径） | 1 次 inv（缓存未命中） | 124.1 ns | 124.7 ns | 0.5% |
| `unitgroup60_characters_cached` | 预构建 group 后 `group.characters()` 命中懒缓存（返回 list 拷贝） | 1 次缓存命中调用 | 89.9 ns | 91.1 ns | 1.1% |
| `selfref_build` | 只做 `make_reference_graph()`（12 节点、13 条边） | 1 次构图 | 24.283 µs | 25.190 µs | 3.1% |
| `selfref_degree_cached` | 预构建图上的 `graph.degree()`（缓存已热） | 1 次缓存命中调用 | 31.6 ns | 31.9 ns | 0.6% |
| `polar_arc_length_vector_cold` | 同一椭圆、`measure="arc_length"`、解析 `r'`：每次新建 measure 再 `vector_total()`，含首次总弧长缓存填充（多跑一趟加权 Simpson） | 1 次冷调用 | 1.059 ms | 1.100 ms | 3.4% |
| `polar_arc_length_numeric_cold` | 同一椭圆、`measure="arc_length"`、不传 `radial_prime`：每次新建 measure 再 `vector_total()`，导数走默认四阶有限差分（每个采样点 5 次半径求值）+ 总弧长缓存填充 | 1 次冷调用（数值导数） | 2.293 ms | 2.376 ms | 2.8% |
| `tensorgraph_build` | 只做 `make_tensor_graph()`：8 顶点、12 指标（含 1 条超边、1 个单点指标、1 对平行边），构图时算好逐指标价格与总价 | 1 次构图 | 21.816 µs | 22.240 µs | 1.2% |
| `tensorgraph_total_price` | 预构建图上的 `graph.total_price()`，读缓存的标量总价 | 1 次缓存命中调用 | 31.8 ns | 32.3 ns | 1.8% |
| `tensorgraph_degseq_cached` | 预构建图上的 `graph.degree_sequence()`（结构缓存已热） | 1 次缓存命中调用 | 53.8 ns | 54.5 ns | 1.2% |
| `anchor_three_star_wide` | `three_anchor_star_min_price(anchors)`：原点处 120° 的三角形，宽角顶点分支（最小值 2.0） | 1 次 three_anchor_star_min_price | 1.588 µs | 1.601 µs | 0.7% |
| `anchor_three_star_minimizer` | `three_anchor_star_minimizer(anchors)`：不等边锐角三角形，用重心坐标求 Fermat 点 | 1 次 three_anchor_star_minimizer | 2.250 µs | 2.301 µs | 3.0% |
| `anchor_four_star_minimizer` | `four_anchor_star_minimizer(anchors)`：同一凸四边形，凸包排序 + 对角线交点 | 1 次 four_anchor_star_minimizer | 2.826 µs | 2.889 µs | 1.9% |
| `anchor_numeric_single_free` | `numeric_single_free_min_price(star, "x")`：等边三锚点星形图，默认 60×60 嵌套三分搜索（数值 toy） | 1 次 numeric_single_free_min_price（默认迭代） | 51.227 ms | 52.487 ms | 2.4% |
| `profile_subset_price_multiset` | `subset_price_multiset(graph)`：同一 6 顶点图的全部 2¹⁰ = 1024 个指标子集的总价 | 1 次 subset_price_multiset | 130.442 µs | 132.807 µs | 1.8% |
| `profile_cut_capacity` | `cut_capacity(graph, ["s","a","b"])`：同一 6 顶点图单个非平凡割的容量（7.0） | 1 次 cut_capacity | 3.552 µs | 3.583 µs | 0.8% |
| `profile_induced_price` | `induced_price(graph, ["s","a","b"])`：三点诱导子图的总价（5 + √2） | 1 次 induced_price | 3.361 µs | 3.416 µs | 1.9% |
| `profile_induced_price_multiset` | `induced_price_multiset(graph)`：同一 6 顶点图全部 64 个顶点子集诱导价格的排序多重集 | 1 次 induced_price_multiset | 233.182 µs | 234.635 µs | 0.5% |
| `profile_connected_price_multiset` | `connected_price_multiset(graph)`：同一 6 顶点图 50 个非空连通顶点子集的诱导价格（63 个非空子集中） | 1 次 connected_price_multiset | 200.597 µs | 202.595 µs | 0.6% |

> `gf2field6_inv_cold` 是诊断项：它直接清空 `GF2Field._inv_cache` 以测量未缓存路径；如果以后重命名了这个私有缓存，需要同步更新 `benchmarks/bench.py`。`polar_arc_length_vector_cold` / `polar_arc_length_numeric_cold` 每次调用都新建 measure，因此计时包含 `_total_arc_length_cache` 的首次填充；`polar_arc_length_vector_total` / `polar_arc_length_point_total` 在计时前已预热同一个缓存。`anchor_numeric_single_free` 是数值 toy（迭代次数可调），不是解析证书；`anchor_three_star_wide`、两个 `*_minimizer` 与 `profile_*` 的单次查询项属于分支/不变量覆盖的辅助项，主要代表值在“主要覆盖点”表里。

冷热对比小结：

- GF(64) 求逆：未缓存路径 124.1 ns/次，缓存命中 63.4 ns/次，差约 **2.0×**。
- `UnitGroup(60).characters()`：冷调用 28.191 µs，缓存命中 89.9 ns，差约 **313×**。
- `SelfReferenceGraph.degree()`：冷调用 161.599 µs；其中构图 24.283 µs，纯 degree 约 137.3 µs（约占冷调用的 85.0%）；缓存命中 31.6 ns，冷/热差约 **5115×**。
- `bdr8_inverse` 约是 `bdr8_mul` 的 **0.93×**；`laurent_mul` 约是 `laurent_sign_action` 的 **29.9×**。
- `TensorGraph`：构图 21.816 µs；`degree_sequence()` 冷调用 27.161 µs，首次结构查询（重建邻接、关联表、边列表与度序列）约 **5.345 µs**（占冷调用约 19.7%）；缓存命中 53.8 ns，冷/热差约 **505×**。`move_vertex("v1")` 只重算 5 个关联指标，约 **6.822 µs**，约为“构图+首次结构查询”冷调用的 **0.25×**（比冷调用快约 4.0×）；`total_price()` 读缓存仅 31.8 ns。
- `PolarCostMeasure` 角度测度：`point_total()` 182.703 µs、`vector_total()` 228.343 µs（约 1.25×），两者都由 1024 区间 Simpson 的 1025 次径向求值主导；`vector_total()` 只跑一遍积分、返回成比例的 `(point, π·point)`。切到 `measure="arc_length"` 后每个采样点多了弧长密度 `sqrt(r²+r'²)`，单位圆解析导数 `point_total()` 468.915 µs（约为角度模式的 **2.57×**），椭圆解析导数 `vector_total()` 627.852 µs（约为角度模式的 **2.75×**）；椭圆冷路径 1.059 ms 比预热的 627.852 µs 多约 **431.5 µs**（首次总弧长积分）；不传 `radial_prime` 的默认有限差分（每点 5 次半径求值）冷路径 2.293 ms，约为解析冷路径的 **2.16×**。
- 布局三类割：`anchored_min_cut`（仅二方指标）13.094 µs；`anchored_hypergraph_min_cut`（5 顶点混合超图，节点拆分 gadget）18.395 µs，约为普通锚点割的 **1.41×**；`global_min_cut` 64.778 µs，即固定首顶点做 4 次锚点超图割，约为单次锚点超图割的 **3.52×**；`minimum_diameter_price` 65.196 µs，与 `global_min_cut` 在噪声内相等（约 1.01×，它只是取 `[0]` 的薄包装）。
- 多锚点与锚点下界（新增）：三锚点 Fermat 公式等边 1.672 µs、不等边 1.654 µs、120° 宽角分支 1.588 µs，三者同量级（只是边长/面积/根式运算）；`three_anchor_star_minimizer` 2.250 µs；四锚点 `four_anchor_star_min_price` 2.716 µs（凸包校验 + 对角线距离），`four_anchor_star_minimizer` 2.826 µs；`anchor_hull_lower_bound` 7.400 µs，约为三锚点公式的 **4.4×**（遍历 10 个指标并逐指标过滤固定锚点）。数值单自由点 `numeric_single_free_min_price` 51.227 ms/次，是本轮最贵的一项：约是次贵的 `polar_arc_length_numeric_cold`（2.293 ms）的 **22×**、三锚点闭式的约 **3 万倍**，默认 60×60 嵌套三分搜索每调用约 14,520 次 `value_at`（每次遍历 3 个指标做 `price_bits`）。
- 价格族（新增）：`price_multiset` 309.0 ns（读取缓存价格后排序，是最便宜的新项）；单次查询 `cut_capacity` 3.552 µs、`induced_price` 3.361 µs（参数校验 + 遍历指标）；枚举项 `subset_price_multiset` 130.442 µs（2¹⁰ 个子集）、`cut_capacity_spectrum` 122.810 µs（31 个割）、`induced_price_profile` 227.308 µs（64 个顶点子集）、`induced_price_multiset` 233.182 µs（重建并排序 64 项，约为 `induced_price_profile` 的 **1.03×**）、`connected_price_multiset` 200.597 µs（63 个非空子集做连通判定 + 50 个诱导价格）。`cut_capacity_spectrum` 约为单次 `cut_capacity` 的 **34.6×**，`induced_price_profile` 约为 `cut_capacity_spectrum` 的 **1.85×**。这些枚举都随顶点数 n 或指标数 m 指数增长，基准只固定在小图（n=6，m=10）上，不能外推到更大图。

### 正确性守卫（sanity checks）

计时前脚本先校验夹具本身，任一项不过直接抛 `AssertionError` 退出（用的是显式检查，`python -O` 下同样生效）。本次全部通过（共 36 个结果键，旧键全部保留）：

- GF(64)：63 个非零元的 `a * inv(a) == 1` 全部成立；
- BdR(8)：`a * inverse(a) == 1`；
- Laurent：`sign_action` 是对合，`t * t⁻¹ == 1`；
- U(60)：阶为 16，生成 16 个特征，第一个是主特征；
- 参考图：恰有 4 个简单环，`degree() == 55/3`（有限）；
- 真值系统：不动点 `a = b = c = TRUE`、`liar = teller = UNKNOWN`，报告 3 步迭代；
- 极坐标（角度测度）：单位圆 1 bit 的 `point_total() == 1.0`、圆分量为 `π`；e=0.6、a=1 的椭圆 `point_total() == 0.8`（半短轴），`vector_total()` 的两分量与 `(1, π)` 成比例（绝对/相对误差 < 1e-9）；
- 极坐标（`measure="arc_length"`）：单位圆（解析 `r'=0`）的 `point_total() == 1.0`、圆分量为 `π`、`arc_length() == 2π`；e=0.6、a=1 椭圆（解析 `r'`）的归一化 `vector_total() == (1, π)`，`arc_length() ≈ 5.672333577794901`，与独立的 4096 区间 Simpson 周长一致（相对误差 < 1e-8）；不传 `radial_prime` 的有限差分 `vector_total()` 与解析版一致（相对误差 < 1e-6）；
- `TensorGraph`：8 顶点、12 个索引；`total_price() == 12.5 + √2/2 ≈ 13.207106781`；度序列 `(1, 1, 2, 2, 3, 3, 3, 3)`；平行边在 `adjacency()` 中合并为一条，`binary_edges()` 10 条、`hyperedges()` 12 条；`move_vertex()` 后非关联指标价格不变，总价与按新布局重建的图一致；
- `anchored_min_cut`：6 顶点/10 条加权边夹具的最小割为 `5.0`；返回的源侧集合含 `s`、不含 `t`，按该集合算出的割容量等于返回值；把两侧顶点分别塌缩到两个锚点后 `TensorGraph.total_price()` 也等于 `5.0`；
- 混合超图布局（5 顶点/7 指标：三方 `abc` 1.5、`cde` 2.0、零 bit `ace`；二方 `ae` 1.0、`bd` 0.5、`ed` 3.0；单点 `single` 5.0）：`anchored_hypergraph_min_cut(graph, "a", "b") == 2.0`，与穷举所有“含 a 不含 b”的非平凡割的最小值一致，返回源侧含 a、不含 b 且其割容量等于返回值；`global_min_cut(graph) == 2.0`，与穷举所有非平凡割的最小值一致，返回侧含首顶点 `a` 且非平凡、其割容量等于返回值；`minimum_diameter_price(graph) == 2.0`；把 `global_min_cut` 的返回侧塌缩到两锚点后点集直径恰为 1、`TensorGraph.total_price() == 2.0`。
- 三锚点星形（新增）：等边三角形（边长 1）的 `three_anchor_star_min_price == √3 ≈ 1.7320508075688772`；不等边锐角三角形 `(0,0),(1,0),(0.2,0.7)` 的值 `≈ 1.5945016667593088` 与独立闭式 `sqrt((a²+b²+c²+4√3·Area)/2)` 一致，`three_anchor_star_minimizer` 返回点到三锚点的距离和等于该最小值；原点处 120° 的三角形最小值为 `2.0`，minimizer 恰为原点（宽角顶点分支）；
- 四锚点星形（新增）：凸四边形 `(0,0),(2,0),(1.5,1),(0,2)` 的 `four_anchor_star_min_price ≈ 4.631202762478185`，等于两条对角线 `(0,0)-(1.5,1)` 与 `(2,0)-(0,2)` 长度之和；反转锚点顺序结果不变；`four_anchor_star_minimizer` 返回点到四锚点的距离和等于该最小值（≈ 4.631202762478185）；
- 数值单自由点（新增）：等边三锚点星形图上 `numeric_single_free_min_price(star, "x")` 返回 `≈ 1.7320508075688774`，由返回点实际达到（与到三锚点距离和一致），并从上方逼近 `√3`（误差 < 1e-6）；
- `anchor_hull_lower_bound`（新增）：5 顶点/10 指标混合图（固定 a、b、c，自由 x、d）的返回值 `≈ 12.535533905932738`，与按 2 锚点线段（`距离 × bits`）和 3 锚点三角形（`半周长 × bits`）独立手算的期望一致；固定全部 5 个顶点时等于 `total_price() ≈ 16.48528137423857`；不超过当前布局总价；无固定锚点时为 `0.0`；
- `price_profile` 夹具（新增）：6 顶点/10 条二方指标的 `make_layout_graph()` 总价 `== 17 + 5√2 ≈ 24.071067811865476`；`price_multiset` 是 10 个逐指标价格的升序元组、和等于总价；`subset_price_multiset` 有 1024 项、首项 0、末项总价、与逐指标价格的所有组合子集和一致（逐项 isclose）、总和 `== 2⁹ × 总价`；`cut_capacity(graph, ["s","a","b"]) == 7.0` 且与独立割容量函数一致；`cut_capacity_spectrum` 有 31 项、升序、与穷举含首顶点 `s` 的 31 个非平凡割容量完全一致、最小值 `5.0 == global_min_cut(graph)[0]`、最大值 `17.0`、总和 `== 2⁴ × 19.0 = 304.0`（总 bit 权重 19），且把所有顶点移到 `(0,0)` 后谱不变；
- `induced_price` / `induced_price_profile` / 多重集（新增）：`induced_price(graph, ["s","a","b"]) ≈ 6.414213562373095 == 5 + √2`，空集为 `0.0`；剖面有 64 个 `frozenset` 键，空集为 `0.0`、全集等于总价、在 `{s,a,b}` 上与 `induced_price` 一致，满足 zeta 恒等式 `F(S) = Σ_{T⊆S} g(T)`（`g(T)` 为党内集合恰为 `T` 的指标价格之和）并对包含关系单调；`induced_price_multiset` 等于剖面值排序后的 64 元组；`connected_price_multiset` 等于按 `adjacency()` 对 63 个非空顶点子集逐一 BFS 判连通后独立算出的 50 个诱导价格的排序元组，首项 `0.0`、末项等于总价。

## 如何解读

1. **口径是“每次操作”**。`gf2field6_mul` 一次计时调用做 4096 次 `mul`（64×64 全组合，含 0 元与入参检查），再除以 4096；`gf2field6_inv_*` 一次调用做 63 次 `inv`，再除以 63；`polar_*` 角度测度一次调用做一次完整 Simpson 积分（1025 个径向采样点）；`polar_arc_length_*` 一次调用做一次完整的加权 Simpson 积分（1025 个采样点，每点含半径与导数求值），冷路径项另外包含首次总弧长缓存填充；布局基准一次调用是 1 次公开 API 调用（`layout_global_min_cut` 内部含 4 次锚点超图割，`layout_minimum_diameter_price` 内部调用 `global_min_cut`）；新增的 `anchor_*` 基准每个计时调用是 1 次公开 API 调用（`anchor_numeric_single_free` 内部是默认 60×60 嵌套三分搜索）；`profile_*` 基准每个计时调用是 1 次公开 API 调用，其中 `profile_subset_price_multiset` 枚举 2¹⁰ = 1024 个指标子集，`profile_cut_capacity_spectrum` 枚举 2⁵−1 = 31 个割，`profile_induced_price_profile` 枚举 2⁶ = 64 个顶点子集，`profile_connected_price_multiset` 对 63 个非空子集做连通性检查并返回其中 50 个；其余基准一次调用就是 1 次公开 API 调用（`tensorgraph_degseq_cold` 另外包含构图）。冷路径本身包含构图/构建 group/新建 measure 的工作，已在“测什么”里写明。
2. **`最佳` vs `均值`**。`最佳`（7 轮中的最小值）对偶发调度噪声更稳，适合横向比较；`均值` 和 `相对标准差` 用来看抖动。本次相对标准差 0.3%–3.4%，同一台机器复测通常在个位数百分比内波动；跨机器、跨 Python 小版本、跨负载时不要直接比绝对值。
3. **冷路径 = 包含初始化/构建，热路径 = 复用已构建好的对象**。`GF2Field.inv` 的缓存是实例级的按需缓存（`_inv_cache`）；`UnitGroup.characters()` 的缓存挂在实例上（每次 `UnitGroup(60)` 新建实例不会共享，只有复用同一实例或走模块级 `unit_group(60)` 才命中）；`SelfReferenceGraph.degree()` 把结果和图结构缓存在实例上；`TensorGraph` 在构图时缓存每个指标的价格和总价，`total_price()` 只读缓存，`add_index`/`remove_index`/`move_vertex` 按指标粒度更新价格，邻接/度序列/关联表/边列表则在下一次结构查询时按需重建；`PolarCostMeasure` 在 `measure="arc_length"` 下把全区间总弧长缓存在实例上（`_total_arc_length_cache`），因此预热的同一条曲线不必在每次归一化时重算总弧长。新增的 `layout_anchors` / `price_profile` 函数没有实例缓存：三/四锚点公式每次重新做根式/凸包运算，`anchor_hull_lower_bound` 每次遍历指标，`profile_*` 每次重新排序/枚举（`induced_price_profile` 直接用缓存的逐指标价格，`price_multiset` 只多一次排序）。
4. **这些是微基准，不是端到端吞吐**。它们不测内存占用、不测大参数下的渐近行为、不做多进程/多线程；只回答“在固定小输入上，当前实现一次调用大概多贵”，用于回归观察和定位值得进一步 profile 的热点。仓库没有把具体数字设成 CI 断言或性能门槛。
5. **相对比较优先**。同一次采集内比较“冷/热”“inverse 比 mul 贵多少”“哪个层更贵”“三锚点闭式比四锚点便宜多少”“价格族枚举比单次查询贵多少”是可靠的；把本次数字当绝对承诺则不合适。跨版本比较时只对比 `best_per_op_s` 并接受个位数到十几个百分点的噪声。
6. **复现**：`--repeat 7` 下全量 44 项跑一遍约 119 秒（本次 119 秒，视机器与背景负载）；`--filter polar,tensorgraph,layout` 可只跑极坐标/张量图/布局项，`--filter anchor,profile` 可只跑本轮新增的 `layout_anchors` / `price_profile` 项（会同时匹配到旧的 `layout_anchored_*`），`--filter anchor_` 或 `--filter profile_` 则只跑新项。重采基线请带上 `--sanitize-paths`，否则 JSON 会写入本机解释器的绝对路径。若在 CI 或更安静的机器上重跑，建议把结果与 `benchmarks/baseline.json` 里的 `best_per_op_s` 对比，关注超出噪声的显著变化。

## 历史优化记录（0.25.0）

0.25.0 时做过一轮 period 环、BdR 与 GF2Field 优化（内部快速构造器、去掉 `TruncatedBdRPlus.inverse` 的重复 `mul` 自检、`GF2Field` 在 x 本原且次数 ≤ 12 时改走 log/antilog 表）。当时的数字记录如下，**不与本次 0.38.0 采集直接横向比较**：

| 基准 | 优化前 | 优化后 | 变化 |
| --- | ---: | ---: | ---: |
| `gf2field6_mul` | 512.4 ns | 102.0 ns | 约 5.0× 快 |
| `gf2field6_inv_cold` | 4.863 µs | 0.1113 µs | 约 44× 快 |
| `bdr8_mul` | 29.630 µs | 25.591 µs | 约 1.16× 快 |
| `bdr8_inverse` | 59.661 µs | 23.303 µs | 约 2.56× 快 |
| `laurent_mul` | 25.139 µs | 21.311 µs | 约 1.18× 快 |
| `laurent_sign_action` | 2.764 µs | 0.7036 µs | 约 3.93× 快 |

> 历史说明：0.34.0 起首次加入 `polar_*`、`tensorgraph_*` 与 `layout_anchored_min_cut` 共 8 项（当时采集 21 项，基线文件 `f2toy_version` 记为 0.34.0）；0.35.0 保留这些旧基准与字段，追加 7 项 `polar_arc_length_*` 与超图/全局/直径布局基准，共 28 项并全量重采（当时记录 `f2toy_version = 0.35.0`）。0.36.0 新增 `layout_anchors` 与 `price_profile` 两个模块（总导出 97 个）时，基准仍是 28 项、未重采；0.37.0 / 0.38.0 只补回归测试与覆盖率（当前 226 测试、99% 覆盖），无运行时 API 变更。本版 0.38.0 在 28 项基础上追加 16 项并全量重采至 44 项（26 主 + 18 辅）。

## 当前值得关注的热点

1. **`TruncatedBdRPlus(8).mul` / `inverse`（约 26.3 µs / 24.6 µs）** —— 仍是纯代数里最贵的部分；`Fraction` 的 `gcd` 归约是主要成本。若继续优化，可评估统一分母/整数缩放表示，但这会改变公开元素表示，风险较高，需保持全部精确性测试。
2. **`LaurentPeriodRing.mul`（约 21.6 µs）** —— 主要成本仍是 Laurent 项的乘加与 `Fraction` 运算；`sign_action` 约 0.72 µs。可继续减少 `out.get(e, Fraction(0))` 的临时对象，但收益有限。
3. **`SelfReferenceGraph.degree()`（冷约 161.6 µs，其中纯 degree 约 137.3 µs）** —— 构图占 24.3 µs；稠密图仍可能先撞简单环枚举的指数成本（已有 `cycle_limit`）。若要支持更大图，需要不物化全部环的算法或更强的剪枝。
4. **`UnitGroup(60).characters()`（冷约 28.2 µs vs 缓存约 90 ns）** —— 冷路径的 group 构造与特征生成仍受因数分解、生成元搜索和笛卡尔积影响；更大的 n 是后续瓶颈。
5. **`GF2Field` 的建表边界** —— log/antilog 表只在 x 本原且次数 ≤ 12 时启用；非本原模多项式、较大次数仍走原始算法。这些回退/防错分支的覆盖情况见 `COVERAGE_GAPS.md`，扩大表范围前应先保证非本原/大次数的往返测试。
6. **`TruthSystem` 不动点（约 3.3 µs）** —— 小系统很便宜；规模大时走 `solve_truth_system` 无环快路或增量更新。
7. **`PolarCostMeasure` 的 Simpson 积分（角度测度约 183–228 µs/次，弧长测度约 469–628 µs/次，数值导数冷路径约 2.29 ms）** —— 固定 1024 区间的纯 Python 循环主导耗时，而且每次调用都重新求值；`measure="arc_length"` 下总弧长只在第一次归一化时算一次并缓存，但带权积分本身不复用。可考虑缓存区间积分/分层积分，或在同一 measure 上避免重复的半径求值；本次基准已分别覆盖解析/数值导数与冷/热路径。
8. **`TensorGraph` 的增量粒度** —— 构图要对 12 个指标各建一次 `PriceModel` 并求价格（约 21.8 µs）；`move_vertex` 只重算关联指标（5 个时约 6.8 µs），但仍会线性扫描全部指标并逐个新建 `PriceModel`，更大图上可考虑维护顶点→指标索引以及共享的 `PriceModel`。结构缓存失效后的首次查询约 5.3 µs。
9. **超图/全局/直径布局（约 18.4 µs / 64.8 µs / 65.2 µs）** —— `anchored_hypergraph_min_cut` 每次调用都为每个正 bit 指标重建节点拆分 gadget；`global_min_cut` 又对 `V-1` 个锚点逐一重跑，固定重建网络是当前小图上最大的可省开销。更大规模上可考虑只建一次 gadget/残量网络、跨根复用，或换用 Dinic / push-relabel；`minimum_diameter_price` 目前只是 `global_min_cut(graph)[0]`，两者耗时在噪声内相等。这些仍只处理二方/超图指标，不含一般几何布局的任意性。
10. **`numeric_single_free_min_price`（约 51.2 ms/次，默认 `iterations=60`）** —— 本轮新增项里遥遥领先的成本：60 次外层三分迭代，每次外层要跑两次内层 60 次三分，再加最后一次内层求值，约 14,520 次 `value_at`，每次都遍历全部指标做 `price_bits`。它是确定性的数值 toy/上界，不是解析证书；若要高频使用，可减小默认迭代数（参数可调）、对 `value_at` 做更多缓存，或对具体图使用对应的闭式公式（如三锚点星形直接用 `three_anchor_star_min_price`，约 1.7 µs，比默认数值搜索快约 3 万倍）。
11. **`price_profile` 的指数枚举** —— 6 顶点/10 指标图上：`induced_price_profile` 227.3 µs（2⁶ 个子集）、`induced_price_multiset` 233.2 µs（重新构建剖面再排序）、`connected_price_multiset` 200.6 µs（逐子集 BFS + 诱导价）、`subset_price_multiset` 130.4 µs（2¹⁰ 个子集）、`cut_capacity_spectrum` 122.8 µs（2⁵−1 个割）；而 `price_multiset` 只要 309 ns，单次 `cut_capacity` / `induced_price` 约 3.4–3.6 µs。`induced_price_profile` 为每个子集构造 `frozenset` 并扫描全部指标；`induced_price_multiset` 本可直接从剖面值排序、`connected_price_multiset` 可复用邻接。当前小图上无需优化，但这些量都随 n 或 m 指数增长，不要用于更大图。
12. **多锚点闭式与锚点下界（约 1.6–7.4 µs）** —— `three_anchor_star_min_price` 约 1.6 µs（等边/不等边/宽角同量级），`four_anchor_star_min_price` 约 2.7 µs，两个 minimizer 约 2.3–2.8 µs，主要开销是 `math.dist`/凸包/重心权重等 Python 层运算；`anchor_hull_lower_bound` 约 7.4 µs，按指标数线性遍历并逐指标过滤锚点列表。与毫秒级的数值 toy 或极坐标积分相比都不是热点；只有在大图上反复调用 `anchor_hull_lower_bound` 时才值得做索引级缓存或预存锚点集合。

下一步如继续优化：先用标准库 `cProfile` 对上述冷路径确认归因；改完重跑 `benchmarks/bench.py --repeat 7 --sanitize-paths --json benchmarks/baseline.json`，并与本文件的旧数字比较。性能数字不设 CI 硬门槛，只作回归观察。
