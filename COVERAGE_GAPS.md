# Coverage gaps（0.35.0 审计快照）

## 0.38.0 补测后更新

新增 `tests/test_coverage_gaps.py`（15 个测试方法），补了真实行为路径：`affine_fixed_points` 非空解、`from_rows`/`__matmul__`/`is_equal`/`AffineMap.apply`、空生成元和 limit、非本原模多项式的 GF(2^d) 回退、`_rational_roots` 边界、`_fil_dim`、Hodge 校验、非互素 CRT 退化分支、Dirichlet 特征负幂/求逆、`PriceModel.total` 等。

- 测试：**226 个**通过（+15，另加 soft/adelic/selfref 行为测试）；
- 总覆盖率：**99%**（语句/分支综合；`fail_under=90` 通过）；
- 当前已满覆盖模块：`__init__`、`__main__`、`adelic`、`demo`、`labels`、`layout`、`price_profile`、`soft`、`tensor_graph` 等；
- 仍缺的主要是防御性/不可达分支：`abelian.py` 的构造校验和回退、`adelic.py` 的未用辅助/错误分支、`field.py` 的防御性 RuntimeError/建表末端、`finite.py` 的线性映射无解防御、`hodge.py` 的特征向量不唯一等、`polar.py` 的溢出防线、`soft.py` 的未用 words_up_to 和输入校验、`truth.py` 的 UNKNOWN 防御；这些没有算法主路径。
- 旧的 0.35.0 审计表保留在下方作为历史快照。


本文件是一次**只读审计**的记录：没有为拉高覆盖率改动 `f2toy/`、`tests/` 或 `docs/`，只重新跑了覆盖率并把缺口分类。覆盖率数字是测试套件的快照（161 个测试），不是长期承诺。

## 复现命令与结果

在仓库根目录，用校验用 venv 的解释器：

```powershell
& "$env:TEMP\f2toy-build-validate\venv\Scripts\python.exe" -m coverage run -m unittest discover -s tests -q
& "$env:TEMP\f2toy-build-validate\venv\Scripts\python.exe" -m coverage report -m
```

- 单元测试：`Ran 161 tests in 2.125s`，`OK`。
- 覆盖率报告（配置来自 `pyproject.toml`：`source = ["f2toy"]`、`branch = true`、`show_missing = true`、`skip_covered = true`、`fail_under = 90`）：
  - 总计：2642 条语句，漏 94 条（语句覆盖 96.44%）；1140 个分支，66 个部分覆盖（分支覆盖 92.98%，80 个分支方向未走到）；综合覆盖率 **95.40%**（报告显示 `95%`），`fail_under = 90` 通过。
  - 默认 `coverage report -m` 因 `skip_covered = true` 只列出 12 个有缺口的模块，另有 6 个模块 100% 被跳过。
- 为看清完整模块列表，审计时另外跑了只读的 `coverage report -m --no-skip-covered` 和 `coverage json -o <临时文件>`（临时 JSON 写到 `%TEMP%`，未进仓库）。

## 按模块汇总（`--no-skip-covered`）

| 模块 | 语句 | 漏语句 | 分支 | 部分分支 | 覆盖率 | 缺失行 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `__init__.py` | 17 | 0 | 0 | 0 | 100% | — |
| `__main__.py` | 2 | 0 | 0 | 0 | 100% | — |
| `abelian.py` | 225 | 14 | 96 | 11 | 92% | 50, 52, 63, 75, 109, 136, 179, 184, 189, 278, 297, 304, 319, 325 |
| `adelic.py` | 55 | 6 | 20 | 2 | 87% | 24, 26, 92, 94, 95, 96 |
| `cost.py` | 75 | 4 | 28 | 3 | 93% | 56, 63, 99, 117 |
| `demo.py` | 90 | 0 | 14 | 0 | 100% | — |
| `field.py` | 200 | 5 | 114 | 6 | 96% | 127, 132, 204, 229, 241 |
| `finite.py` | 255 | 28 | 114 | 11 | 87% | 43, 47, 77–86, 117, 125, 133, 151, 160, 198, 209, 259–263, 281, 294, 320, 333 |
| `hodge.py` | 292 | 15 | 148 | 14 | 93% | 100, 115, 133, 172, 173, 195, 197, 208, 222, 247, 255, 317, 325, 345, 407 |
| `labels.py` | 63 | 0 | 12 | 0 | 100% | — |
| `layout.py` | 116 | 0 | 52 | 0 | 100% | — |
| `lift2.py` | 214 | 4 | 98 | 5 | 97% | 206, 254, 256, 285 |
| `period.py` | 287 | 1 | 98 | 1 | 99% | 175 |
| `polar.py` | 148 | 4 | 58 | 4 | 96% | 167, 193, 234, 241 |
| `selfref.py` | 214 | 5 | 108 | 5 | 97% | 67, 71, 79, 257, 276 |
| `soft.py` | 56 | 7 | 26 | 3 | 85% | 44, 73, 79, 105–108 |
| `tensor_graph.py` | 152 | 0 | 48 | 0 | 100% | — |
| `truth.py` | 181 | 1 | 106 | 1 | 99% | 223 |
| **合计** | **2642** | **94** | **1140** | **66** | **95%** | |

6 个满覆盖模块：`__init__.py`、`__main__.py`、`demo.py`、`labels.py`、`layout.py`、`tensor_graph.py`。12 个有缺口；最低是 `soft.py` 85% 与 `finite.py`/`adelic.py` 87%。

## 0.35.0 新 API 的覆盖情况

- **`layout.py`：100%（116/116 语句、52/52 分支全部覆盖）**。`anchored_hypergraph_min_cut`、`global_min_cut`、`minimum_diameter_price`、`minimum_anchored_hypergraph_price` 的主路径以及校验/退化路径（单点、零 bit、断连、非法锚点、单顶点图、重复锚点）都被 `tests/test_layout.py` 走到。这是本次新 API 里覆盖最扎实的一块。
- **`tensor_graph.py`：100%**，`TensorGraph` 与 `SharedIndex` 的新增/修改辅助路径没有覆盖缺口。
- **`polar.py`：96%（缺 4 条语句、4 个分支方向）**。`measure="arc_length"` 的主路径（解析导数、默认有限差分、`radial_prime` 校验、归一化/非归一化、全区间与子区间、零长度曲线、参数校验）都有测试；4 个缺口全是**错误/防御分支**，不是主算法：
  - `167`：`arc_length_density()` 中 `sqrt(r² + r'²)` 非有限时抛 `ValueError` 的分支；
  - `193`：`_simpson()` 内部 `a == b` 的早退（公开入口 `_integrate()` 与 `arc_length()` 已经先处理零长度区间，这条目前走不到）；
  - `234`：弧长加权积分结果为非有限时抛 `ValueError`；
  - `241`：归一化时总弧长非有限时抛 `ValueError`。
  也就是说，新测度的**行为逻辑**覆盖是完整的，未覆盖的是极端数值/不可达防线。

## 缺口分类与判断

### A. 真实风险：行为分支未覆盖，值得后续补测

1. **`finite.py`（87%，28 条未覆盖，11 个部分分支，最大的缺口）**
   - `affine_fixed_points` 的**非空解路径**（259–263）完全未执行：现有测试只用无固定点的平移（返回 `[]`）调它，有解时按基向量枚举解集合的循环没有被验证。这是最容易藏实现错误的缺口。
   - 一批公开/半公开辅助 API 整段或成段没被调用：`LinearMap.from_rows`（77–86）、`LinearMap.__matmul__`（47）、`LinearMap.is_equal`（133）、`AffineMap.apply`（151）、`AffineMap.__matmul__`（160）、`solve_linear` 的 `d=None` 默认（209）、`generated_linear_monoid([])` / `generated_affine_monoid([])`（281、320）、两者的 `limit` 超限 `RuntimeError`（294、333）、`affine_monoid` 里 `d != 6` 分支（305->307）。
   - `LinearMap.compose` 的维度不匹配检查（43）、`_nullspace_from_rows` 主元/自由列同时命中的分支（197->198）也没走到。
   - 低价值项：`LinearMap.fixed_point_count` 的 `117` 与 `fixed_points` 的 `125`（线性映射的 0 永远是解，`solve_linear` 返回 `None` 在该调用里不可达，属于防御分支）。
   - 建议：优先补 `affine_fixed_points` 有解用例，再补 `from_rows`/`__matmul__`/`compose` 与空生成元用例。

2. **`field.py`（96%，5 条未覆盖，6 个部分分支）**
   - `_build_tables` 的 127、132（模多项式非本原/建表失败时提前返回，走回退实现）与 `inv` 的 204（`_exp is None` 时走 `_raw_pow` 求逆）都没有测试覆盖；`_raw_pow` 的循环分支 143->145 也只走了一侧。这是公开承诺的**回退路径**（非本原多项式或次数 > 12），正确性风险高于纯防御分支。
   - `frobenius_order` 的 229 与 `multiplicative_order` 的 241 是“找不到阶”的 `RuntimeError`，对有限域上的合法输入是防御性不可达。
   - 建议：用非本原模多项式（或次数 13+）补一条 `mul`/`inv`/`pow` 往返测试。

3. **`hodge.py`（93%，15 条未覆盖，14 个部分分支）**
   - `_rational_roots` 的 195、197（零系数全部剥离后次数 ≤ 1 的早退）、208（首项为负时整体变号）、222（候选分数约分后 `gcd(p, q) != 1` 跳过）是**算法分支**，现有测试只覆盖了简单情形，根查找在这些边界上的行为未被验证。
   - `_fil_dim` 的 345 整条 `return` 未被执行（该方法没被测试调用；`_fil_dims` 的直接填充走了别处）。
   - 其余是校验/防御：`_mat_inv` 奇异（100）、`_nullspace` 空矩阵与满列秩提前退出（115、133）、`_integer` 非整数（172–173）、`QpFilteredPhiModule.__init__` 空/含零 phi 与空 filtration（247、255）、`from_matrix` 特征向量不唯一与行长度错（317、325）、`RankOneUnramifiedFilteredPhiModule` 跨环（407）。
   - 建议：先补 `_rational_roots` 的符号/首一化与“整系数多项式只有有理根”用例；`_fil_dim` 可直接调用一次。

4. **`abelian.py`（92%，14 条未覆盖，11 个部分分支）**
   - `crt` 的 63（`n1 == 1`，即后一个模数整除当前累积模数的退化情形）是**正常返回值分支**，不是报错；现有测试只覆盖了互素/一般非互素合并路径。非互素 CRT 的边界未验证。
   - `DirichletCharacter.conductor` 的 319（遍历所有真因子都不满足时回退 `return n`）没有覆盖；`__pow__` 负指数（297）、`__invert__`（304）、`__mul__` 跨模数报错（278）也没覆盖。
   - 其余为输入校验/不变量：`crt` 50/52、`divisors` 75、`primitive_character_count` 109、`_local_unit_data` 136 与 `UnitGroup.__init__` 179/184 的 `RuntimeError`、两个 `__repr__`（189、325）。
   - 建议：补 `crt([a, b], [4, 2])` 一类退化模数、负指数幂与 `~chi`。

5. **`cost.py`（93%，4 条未覆盖）**
   - `PriceModel.total` 的 99 **整个方法未被调用**（`total_mixed` 有测试，`total` 没有）；`price_values` 56、`price_bits` 63、`total_mixed` 117 是前置条件校验。建议至少给 `total` 一个等价的求和断言。

6. **`truth.py`（99%，1 条未覆盖）**
   - `acyclic_solve` 的 223：某个变量求值为 `UNKNOWN` 时抛 `ValueError` 的契约没有测试；这是错误处理分支，风险中低但容易在重构时改坏。

7. **`selfref.py`（97%，5 条未覆盖）**
   - `degree` 的 257：`is_acyclic()` 返回假但 `cycles()` 为空时的 0 兜底（可能只在环被 `cycle_limit` 过滤等边界出现）；`odd_negative_cycle_exists` 的 276 缓存命中返回；`__init__` 的 67/71/79 是 `cycle_limit < 0`、重名节点、非 `Reference` 边的校验。整体风险低。

### B. 低价值：校验、错误分支或不可达防线（不强行改测试）

- **`adelic.py`（87%）**：`log_height` 的 92–96 整段未被调用（模块内辅助函数，未在顶层 `f2toy` 导出；含 `x == 0` 返回 0.0），`vp` 的 24、26 是 `x == 0` 与 `p < 2` 的错误分支。若要清理未用 API 可评估移除或补一个例子。
- **`soft.py`（85%，比例最低）**：`words_up_to`（105–108）整个函数未调用，`normal_form` 44 与 `apply_letter` 73/79 都是非法输入校验；核心的 `r`/`m` 动作路径已覆盖。低价值。
- **`lift2.py`（97%）**：206 `inverse` 提升失败、254/256 Frobenius 提升失败/残类不符、285 找不到 Frobenius 阶，四条都是 `ArithmeticError`/`RuntimeError` 不变量防线。
- **`period.py`（99%）**：175 `t_power` 对非整数参数抛 `ValueError`，单条输入校验。
- **`polar.py`（96%）**：167/193/234/241 全为数值溢出防线与内部不可达早退（见上文新 API 一节）。
- **`selfref.py` 的 67/71/79/276**：构造校验与缓存命中，无算法风险。
- **`finite.py` 的 117/125**：线性映射固定点求解的“无解”返回对线性映射不可达。

## 建议（按优先级）

1. **先补 `finite.py`**：`affine_fixed_points` 非空用例、`from_rows`/`compose`/`__matmul__`、空生成元与 `limit` 超限；这是唯一出现“整条有解路径未执行”的模块。
2. **再补两个算法回退**：`field.py` 的非本原/大次数 log 回退（127、132、204）与 `hodge.py` 的 `_rational_roots` 边界（195、197、208、222）+ `_fil_dim`。
3. **补低成本的行为分支**：`abelian.crt` 的 `n1 == 1` 退化模数、负指数/求逆/`conductor` 回退；`cost.PriceModel.total`；`truth.acyclic_solve` 的 `UNKNOWN` 报错。
4. **不强行改测试**：`lift2.py`、`period.py`、`polar.py` 的错误防线与 `soft.py` 的输入校验价值低；若以后确认真正不可达，再考虑在 `f2toy/` 侧加 `# pragma: no cover`（本次任务范围不改源码，未做此类标注）。
5. **别用总覆盖率当回归闸门**：95% 的总数把上述风险稀释了（`finite.py` 87% 仍过 90 的总线）；新增核心行为应以定向测试断言结果，而不是只看百分比。

## 附录：未覆盖的分支方向（来自 `coverage json` 的 `missing_branches`）

格式为 `源行->目标行`。同一分支的两个方向都未覆盖时会同时列出。

- `abelian.py`：49->50, 51->52, 60->63, 74->75, 108->109, 133->136, 178->179, 183->184, 277->278, 296->297, 311->319
- `adelic.py`：23->24, 25->26, 94->95, 94->96
- `cost.py`：55->56, 62->63, 116->117
- `field.py`：126->127, 131->132, 143->145, 199->204, 226->229, 238->241
- `finite.py`：42->43, 77->78, 77->79, 80->81, 80->86, 82->83, 82->85, 83->82, 83->84, 116->117, 124->125, 197->198, 208->209, 257->259, 261->262, 261->263, 280->281, 293->294, 305->307, 319->320, 332->333
- `hodge.py`：99->100, 114->115, 132->133, 183->187, 194->195, 196->197, 205->207, 207->208, 221->222, 246->247, 254->255, 316->317, 324->325, 406->407
- `lift2.py`：205->206, 247->253, 253->254, 255->256, 282->285
- `period.py`：174->175
- `polar.py`：166->167, 192->193, 233->234, 240->241
- `selfref.py`：66->67, 70->71, 78->79, 256->257, 275->276
- `soft.py`：43->44, 72->73, 76->79, 106->107, 106->108
- `truth.py`：222->223

未列出的 6 个模块（`__init__.py`、`__main__.py`、`demo.py`、`labels.py`、`layout.py`、`tensor_graph.py`）没有缺失语句或缺失分支方向。
