# FINAL_AUDIT — f2toy 0.38.0 最终一致性审计

> **lead 收尾记录（0.39.0）：** 下文“必须 lead 修”的 6 项已全部修复：layout 导出说明、multianchor 导出说明、COVERAGE_GAPS 0.38 快照表述、quickstart 99%、docs/index Lean/Frobenius 表述、MANIFEST.in 加入 Lean Lake 配置；并完成了 44 项基准与最终发布。

- 审计时间：2026-12-19（Asia/Shanghai）
- 仓库：`C:\Users\李\Documents\deepseek-harness\default-workspace\f2toy-model`
- 基线：`HEAD = 53fc4c4 Update release checklist for 0.38.0`，审计开始时 `git status --short` 为空
- 并行变更说明：审计期间（22:46:51）工作区里的 `benchmarks/bench.py` 被其他并行工作修改（+661 行，本次审计未触碰、也未运行它；不属于本审计范围）。除此之外没有其他 tracked 改动；详见证据节末尾。
- 方式：独立只读核对；不联网、不用代理、不发布、不改运行时/测试/文档；只新增本文件
- 证据解释器：`%TEMP%\f2toy-build-validate\venv\Scripts\python.exe`（所有命令均在仓库根执行）

## 结论

0.38.0 的**版本号、测试数（226）、顶层导出数（97）、toy 命题数（30）、Lean theorem 数（23）与“Lean 未进 CI”**均经独立实测/计数复核，一致；测试全绿，覆盖率 99%，sdist 可离线安装并导入 0.38.0。

发现 **6 项必须由 lead 修的事实性/打包不一致**（都不影响测试通过，但会在发布物或文档里留下错误陈述），以及若干次要建议。没有发现版本号不一致。

---

## 一、必须 lead 修

### M1. `docs/math/layout.md:156`：仍说 4 个 layout 函数“未从顶层导出”
- 原文：“这四个新函数目前位于 `f2toy.layout`，测试也从该模块导入；若要在顶层 `f2toy` 直接使用，在 `f2toy/__init__.py` 里导出 `anchored_hypergraph_min_cut`、`minimum_anchored_hypergraph_price`、`global_min_cut`、`minimum_diameter_price` 即可。”
- 事实：这 4 个名字已在 `f2toy/__init__.py:77-84` 导入，并在 `__all__` 中（`anchored_hypergraph_min_cut`、`global_min_cut`、`minimum_anchored_hypergraph_price`、`minimum_diameter_price`，实测 97 个导出全部可用）。`docs/math/index.md:26` 与 `docs/api.md:24` 也写明“已从顶层导出”。CHANGELOG 0.35.0 记录过“Exported four new layout functions at top level (83 names)”。
- 建议：把该句改成“这 4 个函数均可从顶层 `f2toy` 导入”，删掉“若要在 `__init__.py` 里导出”的过时指引。

### M2. `docs/math/layout-multianchor.md:353-364`：仍保留“待 lead 导出/加入导航”的任务过程说明
- 原文（§6“导出建议与边界”）：”本次任务没有修改 `f2toy/__init__.py`、版本号、`CHANGELOG.md`、`layout.py`、`polar.py` 和 `mkdocs.yml`；若要在顶层 `f2toy` 导出这些名字，或在文档导航加入本页，由 lead 在发布时统一处理。”
- 事实：6 个名字已在 `f2toy/__init__.py:85-92` 导入并在 `__all__` 中（`anchor_hull_lower_bound`、`four_anchor_star_min_price`、`four_anchor_star_minimizer`、`numeric_single_free_min_price`、`three_anchor_star_min_price`、`three_anchor_star_minimizer`）；`docs/api.md:22` 已列出；本页也已在 `mkdocs.yml:59` 导航中且文件存在。
- 建议：改为现状说明（6 个均已顶层导出，页面已入导航）；删除“本次任务没有修改……”这段历史说明。

### M3. `COVERAGE_GAPS.md:10`（0.38 节内）与同节第 5、7 行：自相矛盾 / 重复计数
- 第 9 行已写“当前已满覆盖模块：`__init__`、`__main__`、`adelic`、`demo`、`labels`、`layout`、`price_profile`、`soft`、`tensor_graph` 等”，第 10 行却说“仍缺的主要是……`adelic.py` 的未用辅助/错误分支……`soft.py` 的未用 `words_up_to` 和输入校验……”。本次实测 `adelic.py` 与 `soft.py` 均为 **100%**（0 漏语句、0 部分分支），第 10 行是旧快照残留。当前实际有缺口的模块是：`abelian.py` 98%、`cost.py` 98%、`field.py` 98%、`finite.py` 98%、`hodge.py` 99%、`layout_anchors.py` 99%、`lift2.py` 97%、`period.py` 99%、`polar.py` 96%、`selfref.py` 99%、`truth.py` 99%。
- 第 5 行“新增 `tests/test_coverage_gaps.py`（15 个测试方法）”与第 7 行“（+15，另加 soft/adelic/selfref 行为测试）”把 0.37 的 11 个 + 0.38 的 4 个混在一起，且“另加”属重复计数。CHANGELOG 0.38.0 明确写的是 0.38 **新增 4 个**（soft/adelic/selfref/abelian），其中 soft/adelic/selfref 的 3 个就在这 15 个里；0.37 新增 11 个。
- 建议：把第 10 行改成按本次实测的 11 个缺口模块描述；把第 5、7 行改成“0.37 新增 11 个、0.38 再增 4 个，现共 15 个（其中 0.38 的 4 个覆盖 soft/adelic/selfref/abelian）”。

### M4. `docs/quickstart.md:217`：覆盖率数字过期
- 原文：“`pyproject.toml` 配置了 branch coverage 和 `fail_under = 90`（当前本地覆盖率为 95%）；当前实际覆盖率以本地或 CI 输出为准。”
- 实测：0.38.0 套件为 **99%**（见下方命令证据），CHANGELOG 0.38.0、PROOF_LEDGER:48、COVERAGE_GAPS:8 也都写 99%。
- 建议：把 95% 改为 99%，或删掉具体数字只保留 `fail_under = 90`。

### M5. `docs/index.md:78`：形式化状态漏了 `Frobenius.lean`
- 原文：“形式化状态：Lean 4 + Mathlib 的 `lean/F2Toy.lean` **只**覆盖有限层核心；其余各层目前是手写证明 + 测试，尚未进入 Lean。”
- 事实：`lean/Frobenius.lean` 已形式化域层 Frobenius 阶为 d、固定子域大小 $2^{\gcd(d,k)}$（CONJECTURES 第 19 条，3 个 theorem）；`lean/README.md:18-22`、`docs/math/index.md:39`、`PROOF_LEDGER.md:12,30,49` 均已这样写。
- 建议：改为“`F2Toy.lean` 覆盖有限层核心，`Frobenius.lean` 覆盖域层 Frobenius 阶/固定子域（共 23 个 theorem）；其余各层目前是手写证明 + 测试，尚未进入 Lean”。

### M6. `MANIFEST.in:11`：sdist 里的 Lean 包缺 Lake 配置，无法按 `lean/README.md` 构建
- 现状：`recursive-include lean *.lean *.md` 只把 `lean/F2Toy.lean`、`lean/Frobenius.lean`、`lean/README.md` 放进 sdist；**没有** `lean/lakefile.toml`、`lean/lean-toolchain`、`lean/lake-manifest.json`（以及 `.lake/` 不需要）。实际构建出的 `f2toy-0.38.0.tar.gz` 已确认缺少这三项。
- 影响：`lean/README.md:26-31` 推荐的构建入口是 `cd lean; lake build`，从 sdist 解包后该命令无法工作（Lake 包配置缺失）；README 结构树（116 行）和 CHANGELOG 0.36.0 都把这三个文件作为 Lean 包的一部分。
- 建议：在 `MANIFEST.in` 增加 `include lean/lakefile.toml`、`include lean/lean-toolchain`、`include lean/lake-manifest.json`（或 `recursive-include lean lakefile.toml lean-toolchain lake-manifest.json` 不合语法时逐条 include），再重打 sdist 确认包含。若刻意不带，则需在 `lean/README.md` 注明 sdist 只含源码、需另取配置。

---

## 二、次要建议（不阻塞，但建议顺手改）

1. **README 结构树（`README.md:72-143`）漏了实际文件**：根目录 `SECURITY.md`、`COVERAGE_GAPS.md`；`.github/` 下 `dependabot.yml`、`PULL_REQUEST_TEMPLATE.md`、`ISSUE_TEMPLATE/{bug_report.md,config.yml,feature_request.md}`。README 全文也没有指向 `SECURITY.md` 的入口（`COVERAGE_GAPS` 只作为 `test_coverage_gaps.py` 的一部分出现在 105 行）。建议补上行，并在“贡献/安全”处链接安全政策。
2. **`docs/math/index.md:55-99`“逐层阅读”卡片没跟上新页面**：总览表（27-28 行）已有 `layout_anchors.py` 与 `price_profile.py` 两行，`mkdocs.yml:59-60` 也已收录两页，但卡片区只链接了 `polar-measure.md`、`tensor-graph.md`、`layout.md`，没有 `layout-multianchor.md` 与 `price-profile.md`。建议补两张卡片，让总览与导航对齐。
3. **`docs/contributing.md:62` 与 `docs/install.md:85-87` 对“文档是否随包分发”的说法不准确**：两处说文档/文档依赖“不进 PyPI 包 / 不随 PyPI 包分发 / `MANIFEST.in` 未因文档站改动”。实际 `MANIFEST.in` 有 `recursive-include docs *`，sdist 里包含 18 个 `docs/` 文件（含 `docs/requirements.txt`），而 publish 流程会上传 sdist。准确说法应为：文档站源和构建依赖不是运行时/开发依赖、不进 wheel；sdist 仍带上文档源和 `docs/requirements.txt`。
4. **`LEAN_NEXT_STEPS.md:102-105` 的“文档同步（需 lead 处理）”TODO 已全部完成但仍像待办**：PROOF_LEDGER 已加入幂等元/可逆元/仿射闭包与 Frobenius 的 Lean 说明，README/CHANGELOG 也不再是“9 个 theorem”。建议标注为“已完成（0.36.0 起）”或删除该段，避免下一个人重复核对。
5. **`COVERAGE_GAPS.md:1` 标题仍是“Coverage gaps（0.35.0 审计快照）”**：正文已加 0.38.0 更新，旧表也注明是历史快照。建议标题改成“Coverage gaps（0.38.0 更新；含 0.35.0 历史快照）”。
6. **其他可选**：`docs/index.md:20-29` 的“它是什么”列表没提极坐标、张量图、两类最小布局和价格族（属概述，可补可不补）；`README.md:8` 英文摘要只提 `F2Toy.lean`，可顺手加一句 `Frobenius.lean`；`docs/contributing.md:67` 的 PyPI 链接仍指 `0.23.0`（若那确是最后已发布版本则无需动，本次未联网核实）。

---

## 三、已通过项

### 1. 版本号（全部 0.38.0）
| 文件 | 位置与内容 |
|---|---|
| `pyproject.toml` | 7: `version = "0.38.0"` |
| `f2toy/__init__.py` | 18: `__version__ = "0.38.0"`；实测 `f2toy.__version__ == "0.38.0"` |
| `CITATION.cff` | 4: `version: 0.38.0`；5: `date-released: 2026-12-19` |
| `SECURITY.md` | 16: `latest 0.x (currently 0.38.0)` |
| `CHANGELOG.md` | 3: 最新条目 `## 0.38.0`（其下 0.37.0 / 0.36.0 为历史） |
| `docs/api.md` | 3、9、31、177 行均为 0.38.0 |
| `docs/index.md` | 67: 当前版本 **0.38.0** |
| `docs/install.md` | 16、19、53、74 行均为 0.38.0 |
| `docs/quickstart.md` | 182: “`--text` 输出 0.38.0 的摘要” |
| `docs/contributing.md` | 66: 当前 0.38.0 |
| `README.md` | 10、14（PyPI 0.38.0）、18（Release v0.38.0）均一致 |

上述文件里没有残留的旧“当前版本”号（其余 `0.37.0` 等只出现在 CHANGELOG 历史或历史快照说明中，属正常）。

### 2. CLI 与测试
- `python -m f2toy --version` → `f2toy 0.38.0`，exit 0。
- `python -m unittest discover -s tests -q` → `Ran 226 tests in 0.980s` / `OK`，exit 0。
- 按文件拆分实测：`test_f2toy.py` 84、`test_external_reference.py` 4、`test_properties.py` 5、`test_coverage_hardening.py` 23、`test_polar_measure.py` 20、`test_tensor_graph.py` 11、`test_layout.py` 14、`test_layout_anchors.py` 19、`test_price_profile.py` 31、`test_coverage_gaps.py` 15，合计 **226**，与 `README.md:66` 和 96-105 行逐项一致。
- 覆盖率复跑（`COVERAGE_FILE` 指向 `%TEMP%`，不写仓库）：`TOTAL 2878 stmts, 24 miss, 1216 branches, 27 partial, 99%`；`fail_under = 90` 通过。100% 的模块恰为 `__init__`、`__main__`、`adelic`、`demo`、`labels`、`layout`、`price_profile`、`soft`、`tensor_graph` 共 9 个；`selfref.py` 99%，与 CHANGELOG 0.38.0 第 5 行一致。`docs/math/layout-multianchor.md:353-364` 的过时说明与 `COVERAGE_GAPS.md:10` 的过时缺口清单见 M2/M3。

### 3. 导出数（97）
- `len(f2toy.__all__) == 97`，去重后仍 97，`__all__` 中每个名字 `hasattr(f2toy, name)` 均为真。
- 解析 `docs/api.md` “顶层公共导出”表得到 97 个名字，与 `__all__` **集合完全相等**（无多、无少；表头里的 `` `f2toy` `` 是标题不计）。
- `docs/api.md:3-4,9` 的“97 个”表述一致；README 未写导出数，无冲突。

### 4. README 测试数 / 测试文件树
- 总数 226 与逐文件拆分均已对上（见上）；结构树里的 10 个测试文件全部真实存在且数量对应。
- 结构树本身有遗漏（SECURITY.md、COVERAGE_GAPS.md、.github 下部分文件），列为次要建议 1；其余列出的 `f2toy/*.py`、`layout_anchors.py`、`price_profile.py`、`lean/*`（含 Lake 配置，仓库里确实存在）、根文档均存在。

### 5. PROOF_LEDGER 30 条
- `PROOF_LEDGER.md:5` 写“目前 30 条”；`CONJECTURES.md` 实际有编号 **1–30** 的 30 条陈述（`## 1`–`## 5`、`### 6`–`### 30`）。
- 台账按层分组（不是 30 行逐条表），但各行引用的编号覆盖了 1–30 全部（如 1–5、6–8/14、9–13/18、15、16–17、19–21、22–24、25–27、28–30），没有漏号。
- `PROOF_LEDGER.md:47-49`：226 测试、99% 覆盖、23 个 theorem、尚未进 CI，均与实测一致。

### 6. Lean：23 theorem，未进 CI
- 静态计数：`lean/F2Toy.lean` 20 个 `theorem`，`lean/Frobenius.lean` 3 个（`frobenius_order`、`frobenius_iterate_apply`、`frobenius_fixed_card`），合计 **23**；两个文件没有 `lemma`/`example`/`sorry`/`admit`/`axiom` 声明。CHANGELOG 0.36.0 第 16 行的“23 Lean theorems total”一致。
- 未进 CI：`.github/workflows/tests.yml`、`publish.yml`、`pages.yml` 中检索 `lean`/`lake`/`elan` 均无命中；`tests.yml` 只做 3.10–3.14 的 ruff/mypy/unittest+coverage/CLI/compileall。`README.md:284`、`lean/README.md:52`、`docs/math/index.md:39`、`docs/contributing.md:69`、`PROOF_LEDGER.md:49` 均写“尚未进 CI / 未编译 Lean”，一致（`docs/index.md:78` 的遗漏见 M5）。
- 注：本次没有重新运行 `lake build`（只做静态计数），Lean 本地验证记录引用自仓库内 `lean/README.md` 与 `LEAN_NEXT_STEPS.md`。

### 7. docs/math/index 总览与 mkdocs 导航
- `mkdocs.yml` 的 `nav` 共 16 个 `.md` 目标，**全部存在**；`docs/` 下所有 `.md` 也**全部**在导航里（无漏挂页面）。
- 两个新页面 `docs/math/layout-multianchor.md`、`docs/math/price-profile.md` 都存在，分别在 `mkdocs.yml:59`、`:60`；`docs/math/index.md:27`、`:28` 的总览表也已列出这两层。
- 卡片区未链接这两页，见次要建议 2。
- 链接静态检查：`README.md` + `docs/**/*.md` 里的相对 Markdown 链接 **0 个失效**；本地 HTML href 也无失效。未执行 `mkdocs build --strict`（见“限制”）。

### 8. sdist（离线，仅到 `%TEMP%`）
- 从 `git archive HEAD` 的干净副本用 venv 构建：`python -m build --sdist --no-isolation --outdir <temp>\dist` → `Successfully built f2toy-0.38.0.tar.gz`（290,360 字节，89 个文件条目），未发布、未改仓库。
- `PKG-INFO`：`Name: f2toy`、`Version: 0.38.0`、`License-Expression: MIT`。
- 包含：`f2toy/` 全部 20 个 `.py` + `py.typed`；10 个 `tests/*.py`；`docs/` 18 个文件（含 `layout-multianchor.md`、`price-profile.md`、`docs/requirements.txt`）；`benchmarks/bench.py` + `baseline.json`；22 个根目录 `.md`（含 `SECURITY.md`、`COVERAGE_GAPS.md`、`CHANGELOG.md`）；`mkdocs.yml`、`pyproject.toml`、`CITATION.cff`、`LICENSE`、`MANIFEST.in`；`lean/F2Toy.lean`、`lean/Frobenius.lean`、`lean/README.md`。**缺** `lean/lakefile.toml`、`lean/lean-toolchain`、`lean/lake-manifest.json`（见 M6）；不含 `.github/`（sdist 不需要 workflow，正常）。
- 离线安装 sdist 到临时目录：`pip install --no-deps --no-build-isolation --no-index --target <temp>` → exit 0，wheel `f2toy-0.38.0-py3-none-any.whl`；导入得到 `f2toy.__version__ == "0.38.0"`、`len(__all__) == 97`、`py.typed` 存在，`python -m f2toy --version` → `f2toy 0.38.0`。

### 9. 其他抽查
- `SECURITY.md` 的流程性声称与仓库一致：`tests.yml` 顶层 `contents: read`、checkout `persist-credentials: false`、`timeout-minutes: 20`；`publish.yml` 仅 `v*` tag 触发、job 级 `contents: read` + `id-token: write`、action 钉到 40 位 SHA；`dependabot.yml` 同时检查 `github-actions` 与 `pip`，每周。SECURITY.md 的 MIT/无运行依赖描述与 `pyproject.toml` 一致。
- `docs/quickstart.md:182-195` 的 `--text` 摘要与实跑 `python -m f2toy --text` 输出逐行一致（除该处覆盖率一句过期，见 M4）。
- `git status --short`：审计前 0 行；写完本文件后为 ` M benchmarks/bench.py`（并行工作于 22:46:51 的修改，不是本次审计产生）+ `?? FINAL_AUDIT.md`（本文件）。本审计只写了 `FINAL_AUDIT.md`；测试/覆盖率/sdist 证据均基于审计前干净的 HEAD 53fc4c4（sdist 来自 `git archive HEAD`），`benchmarks/bench.py` 的并行改动不影响上述结论。

---

## 四、命令证据（均在仓库根运行，除特别说明）

```powershell
$py = "$env:TEMP\f2toy-build-validate\venv\Scripts\python.exe"

& $py -m f2toy --version
# f2toy 0.38.0   (exit 0)

& $py -m unittest discover -s tests -q
# Ran 226 tests in 0.980s
# OK             (exit 0)

$env:COVERAGE_FILE = "$env:TEMP\f2toy-final-audit.coverage"
& $py -m coverage run -m unittest discover -s tests -q
& $py -m coverage report -m --no-skip-covered
# Ran 226 tests ... OK
# TOTAL 2878 stmts, 24 miss, 1216 branches, 27 partial, 99%
# 100%: __init__, __main__, adelic, demo, labels, layout, price_profile, soft, tensor_graph
# selfref 99%, layout_anchors 99%, abelian/cost/field/finite 98%, hodge/period/truth 99%, lift2 97%, polar 96%

# 导出与测试拆分（临时脚本，sys.path 指向仓库根）
# TESTFILE test_f2toy 84; test_external_reference 4; test_properties 5;
#          test_coverage_hardening 23; test_polar_measure 20; test_tensor_graph 11;
#          test_layout 14; test_layout_anchors 19; test_price_profile 31; test_coverage_gaps 15
# TOTAL 226
# VERSION 0.38.0
# ALL 97 unique 97; missing_attrs []
# docs/api.md 表 97 个名字 与 __all__ 集合完全一致

# Lean / CI 静态计数
(Select-String -Path lean\*.lean -Pattern '^\s*theorem\b').Count          # 23
Select-String -Path .github\workflows\*.yml -Pattern 'lean|lake|elan'     # 无命中

# 链接与导航
# README.md + docs/**/*.md 相对 Markdown 链接：BROKEN_LINKS 0
# mkdocs nav：16 个目标全部 OK；DOCS_NOT_IN_NAV []
# CONJECTURES.md：编号 1..30 共 30 条

# sdist（干净 HEAD 副本，留在 %TEMP%）
git archive --format=zip -o "%TEMP%\f2toy-final-audit-build\head.zip" HEAD
# 解包到 %TEMP%\f2toy-final-audit-build\src 后：
& $py -m build --sdist --no-isolation --outdir "%TEMP%\f2toy-final-audit-build\dist" <src>
# Successfully built f2toy-0.38.0.tar.gz
# tar 列表：89 个文件；lean/ 仅 F2Toy.lean、Frobenius.lean、README.md（无 lakefile.toml/lean-toolchain/lake-manifest.json）
# sdist 离线安装到临时 target：exit 0；import -> 0.38.0, all 97, py.typed True; CLI -> f2toy 0.38.0

git status --short
# （审计前为空）
# 写完本文件后：
#  M benchmarks/bench.py     <- 其他并行工作在 22:46:51 写入（+661 行），非本次审计产生，未触碰
# ?? FINAL_AUDIT.md           <- 本次审计唯一新增文件
```

## 五、限制与说明

- 本审计**没有使用网络/代理，没有发布**，没有修改 `f2toy/`、`tests/`、`docs/`、打包配置或其他仓库文件；只在仓库根新增了 `FINAL_AUDIT.md`。sdist 构建/安装都在 `%TEMP%` 下的副本/目标目录进行，coverage 数据也写到 `%TEMP%`。
- `python -m f2toy --version` 的结果来自仓库根运行；该验证 venv 的 site-packages 里另装着一份旧的 f2toy 0.23.0，从仓库外运行会导入旧版。因此测试/CLI 证据都在仓库根采集（此时 `-m` 优先加载仓库内 0.38.0；上面的计数脚本也显式把仓库根放到 `sys.path[0]`）。这不是仓库 0.38.0 的缺陷，但换环境复跑时请先 `pip install -e .` 或确认 cwd 在仓库根。
- 未执行 `mkdocs build --strict`：文档站依赖未在离线环境验证，本次只做导航/页面存在性和相对链接静态检查。
- 未重新编译 Lean：23 theorem 与“未进 CI”来自源码静态计数和 workflow 文本检查；`lean/README.md` 中的本地编译记录未被本次复核。
