# f2toy：有限 F₂ 张量层 + 2 进算术 + 凸包代价

[![PyPI](https://img.shields.io/pypi/v/f2toy.svg)](https://pypi.org/project/f2toy/)
[![Python](https://img.shields.io/pypi/pyversions/f2toy.svg)](https://pypi.org/project/f2toy/)
[![tests](https://github.com/l9i98672/f2toy/actions/workflows/tests.yml/badge.svg)](https://github.com/l9i98672/f2toy/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/l9i98672/f2toy/blob/main/LICENSE)

**English summary:** f2toy is a dependency-free Python toy toolkit for finite F₂ layers, truncated 2-adic arithmetic, restricted filtered φ-module checks, truncated period-ring toys, cyclic/Dirichlet character tables, rational height toys, a finite soft rulebook, self-reference cost graphs, finite truth-equation experiments and convex-hull label costs. It is exploratory mathematics, not an implementation of arithmetic tensor geometry and not a claim about number-theoretic conjectures. See [AXIOMS.md](https://github.com/l9i98672/f2toy/blob/main/AXIOMS.md) and [lean/F2Toy.lean](https://github.com/l9i98672/f2toy/blob/main/lean/F2Toy.lean) for axiomatization/formalization; the Lean file covers the finite layer core only.

**状态：** 版本 0.63.0 · MIT 许可 · Python ≥ 3.10 · 无第三方运行依赖 · 发布前检查清单见 [RELEASE_CHECKLIST.md](https://github.com/l9i98672/f2toy/blob/main/RELEASE_CHECKLIST.md)。

仓库：https://github.com/l9i98672/f2toy

PyPI：https://pypi.org/project/f2toy/0.63.0/

文档站：https://l9i98672.github.io/f2toy/

GitHub Release：https://github.com/l9i98672/f2toy/releases/tag/v0.63.0

视频介绍（B站）：https://www.bilibili.com/video/BV16pUozeE8x

> 更名说明：项目原名 `f2net`；因 GitHub 上已有多个同名 F2Net 项目（公开名称撞车），自 0.23.0 起改名为 `f2toy`。名称/内容检查记录见 [PROVENANCE.md](https://github.com/l9i98672/f2toy/blob/main/PROVENANCE.md)。

这是一个自包含的 toy model 工具包，把前几轮讨论的纯数学核心做成可运行的库：

- **有限层**：\(V=\mathbb F_2^d\)，线性/仿射映射，`ρ`（反序）、`μ`（复制映射）生成的幺半群；
- **域层**：\(\mathbb F_{2^d}\)，含 Frobenius 与子域；
- **2 进层**：\((\mathbb Z/2^k)[x]/(f)\)（= 非分歧扩张的整数环截模 \(2^k\)），含 Frobenius 自同构；
- **Hodge toy 层**：弱可容许性判定的最小内核（Q_p 上对角、互异特征值的 filtered φ-模，支持从矩阵转成特征基；非分歧 2 进扩张上的 rank-one filtered φ-模）；
- **周期环 toy 层**：截断 de Rham 正环 \(R_N=\mathbb Q[t]/(t^N)\)、Laurent toy \(\mathbb Q[t,t^{-1}]\)（含负幂侧）、t 进滤过、C2 作用、toy Frobenius \(t\mapsto pt\)（见 [PERIOD.md](https://github.com/l9i98672/f2toy/blob/main/PERIOD.md)）；
- **阿贝尔/分圆层**：\(\mathbb Z/n\mathbb Z\) 的单位群分解、CRT、Dirichlet 特征表、导子（conductor）与本原特征、\(\mathbb Q(\zeta_n)\) 的基本数据；
- **有理 adéle/高度 toy 层**：局部绝对值、乘积公式、标准高度 \(H(x)=\max(|a|,|b|)\) 与局部高度公式；
- **软规则簿层**：有限词 `{r,m}`、六元正常形、有限状态观测；对象层不预设 ZFC/PA 公理（见 [SOFT.md](https://github.com/l9i98672/f2toy/blob/main/SOFT.md)，这是有限核心的软呈现，不是“无任何元语言假设”的声明）；
- **自指代价层**：有限参考图的环代价、正负极性、自指程度 `degree` 与阈值接受判定（见 [SELFREF.md](https://github.com/l9i98672/f2toy/blob/main/SELFREF.md)）；
- **语义自指实验**：经典二值真值方程的不可满足性与强 Kleene 三值最小不动点（见 [TRUTH.md](https://github.com/l9i98672/f2toy/blob/main/TRUTH.md)）；
- **标签层**：\(\mathbb Z/n\mathbb Z\) 与仿射映射（五行循环等）；
- **代价层**：平面布局上共享标签的凸包定价泛函；**极坐标代价测度** toy：向量值测度 `PolarCostMeasure`（点-原点代价与同心圆代价），支持角测度与弧长测度；**带价格的张量图** toy：`TensorGraph` / `SharedIndex`，保留关联结构与按指标价格，并缓存/增量更新指标价格与结构查询；**最小布局**：固定两点/超图/直径归一化下的最小总价等于相应最小割；**多锚点**：三/四锚点 Fermat–Weber 特例、锚点凸包下界与数值 toy；**图的价格族**：逐指标/子集/割谱/诱导价格剖面及不可区分树反例。

> 范围声明：这是数学 toy。它不声称与算术张量几何（ATG）、任何数论猜想或卜卦有实质关系；Hodge 层只有受限制的最小内核（见末尾）。所有结论都可用测试复算。
>
> 声明：本项目与 OpenAI、任何“算术张量几何”官方实现或任何占卜实践无关联；也不声称能证明 abc、ERH、Schanuel 等猜想。`f2toy` 是独立的教学/探索工具。

## 安装与运行

无需第三方依赖，Python ≥ 3.10。推荐在虚拟环境里以可编辑模式安装：

Windows（PowerShell）：

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m unittest discover -s tests -v
.venv\Scripts\python -m f2toy --text
.venv\Scripts\f2toy.exe --version
```

Linux / macOS：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m f2toy --text
.venv/bin/f2toy --version
```

- **安装**：`pip install -e .` 只装运行库（无第三方运行依赖）；`pip install -e ".[dev]"` 额外装 `hypothesis`、`coverage`、`ruff`、`mypy`，用于属性测试、覆盖率、lint 和类型检查（元数据见 [pyproject.toml](https://github.com/l9i98672/f2toy/blob/main/pyproject.toml)）。
- **测试**：在仓库根目录执行 `python -m unittest discover -s tests -v`。安装 dev extra 时当前共 408 个测试（含 5 个 Hypothesis 属性测试、4 个外部参考测试、23 个覆盖加固测试、20 个极坐标测度测试、11 个张量图测试、14 个最小布局测试、19 个多锚点布局测试、31 个价格族测试、15 个缺口回归测试、160 个证书测试；默认跳过 6 个需要 Lean 的集成测试）。未安装 dev extra 时 Hypothesis 属性模块整体跳过，测试发现器报告 404 个测试、7 个 skipped（6 个 Lean 集成测试 + 1 个属性测试模块）。
- **命令行**：安装后可用 `f2toy`，也可用 `python -m f2toy`；`--version` 打印版本。
- **输出**：默认输出完整报告的 JSON；`--text` 输出简短人类可读摘要；`--d` 默认 6，`--precision` 默认 8（2 进环模 \(2^8\)）。

## 结构

```
f2toy/
  __init__.py  公共导出与 `__version__`
  __main__.py  `python -m f2toy` 入口
  py.typed     PEP 561 类型标记
  finite.py    状态、LinearMap、AffineMap、幺半群、不动点、线性方程
  field.py     F2 多项式、不可约判定、GF(2^d)、Frobenius
  lift2.py     Z2Extension = (Z/2^k)[x]/(f)，逆、Frobenius、线性映射提升
  hodge.py     QpFilteredPhiModule、RankOneUnramifiedFilteredPhiModule、弱可容许判定
  period.py    TruncatedBdRPlus = Q[t]/(t^N)、LaurentPeriodRing、PeriodElement、滤过与 C2 作用
  polar.py     PolarCostMeasure：极坐标径向代价向量值测度
  tensor_graph.py  TensorGraph、SharedIndex：保留关联结构的带价格张量图
  layout.py     anchored_min_cut、超图最小割、全局/直径归一化最小布局
  layout_anchors.py  三/四锚点 Fermat–Weber 特例、锚点凸包下界、数值 toy
  price_profile.py   价格多重集、割容量谱、诱导价格剖面
  abelian.py   factorint、crt、UnitGroup、DirichletCharacter、cyclotomic_data
  adelic.py    有理局部绝对值、乘积公式、高度与局部高度公式
  soft.py      有限词重写、正常形与状态观测（软基础试验）
  selfref.py   有限自指图、环代价、degree 与阈值接受
  truth.py     经典二值真值方程与强 Kleene 部分语义实验
  labels.py    CyclicRing、ZNAffine、五行循环、60 环
  cost.py      凸包、周长、price_bits / price_values、PriceModel
  demo.py      生成并打印标准报告
  certify.py   证明生产式有限计算证书生成/校验
  atg.py       有限 ATG wire 成本/扰动包络 toy
  cost_semantics.py  确定性步进像代价语义
  set_cost.py  集合值代价算子与迭代轨道玩具
  turing.py    集合编码的图灵机 toy
tests/
  test_f2toy.py  84 个主测试（含审计回归）
  test_external_reference.py  4 个外部参考测试
  test_properties.py  5 个 Hypothesis 属性测试
  test_coverage_hardening.py  23 个覆盖加固/回归测试
  test_polar_measure.py  20 个极坐标测度测试
  test_tensor_graph.py  11 个张量图测试
  test_layout.py  14 个最小布局测试
  test_layout_anchors.py  19 个多锚点布局测试
  test_price_profile.py  31 个价格族测试
  test_coverage_gaps.py  15 个缺口回归测试
  test_certificates.py  160 个证书测试
LAYOUT_RESEARCH.md 布局最小化研究笔记（证明、边界、未解问题）
MULTIANCHOR_RESEARCH.md 多锚点最小布局研究笔记
PRICE_PROFILE_RESEARCH.md 价格族研究笔记
PRICE_FAMILY_EXHAUSTIVE.md 价格族穷举证据（n≤7 全图、树到 n=11）
PRICE_FAMILY_MIN_EDGES.md n=8 全部 12346 个图的最小边数穷举（11 边）
PRICE_FAMILY_STRUCTURE.md 价格族结构、加强族与加权/超边推广
PRICE_FAMILY_RESEARCH_TOOL.py 价格族穷举复现与断言脚本（临时需要 networkx）
docs/            MkDocs 文档站源
benchmarks/      bench.py + baseline.json
mkdocs.yml       MkDocs 站点配置
BENCHMARKS.md    benchmark 基线记录
lean/
  F2Toy.lean   Lean 4 + Mathlib 有限层核心（含幂等元/可逆元/仿射闭包）
  Frobenius.lean  Frobenius 阶与固定子域定理
  NumberTheory.lean  数论入口（Fermat/Euler/Wilson/Euler criterion，5 个 Mathlib 包装 + 平方单位计数）
  FrobeniusFixedField.lean  Frobenius 固定子域
  QuadraticResidues.lean  含 0 的平方剩余计数与 -1 判别
  WilsonGeneral.lean  奇素数幂广义 Wilson 定理
  WilsonTwo.lean  模 2^k 单位群乘积（广义 Wilson 的 p=2 情形）
  WilsonComposite.lean  一般合数模的广义 Wilson 全分类
  FrobeniusFixedFieldK.lean  一般 k 的 Frobenius 固定子域
  FrobeniusLift.lean  2 进提升 Frobenius 的阶为 6
  FrobeniusLiftMembership.lean  提升 Frobenius 不属于提升的 rho,mu 幺半群
  GenericCertificates.lean  任意有限状态机/有限群证书检查器
  PrimitiveRoots.lean  单位群阶分布/本原根计数（ZMod p、GaloisField）
  QuadraticCharacterSums.lean  二次特征和、平方根计数
  PermutationCertificates.lean  置换生成元有限群证书（示例）
  SetCost.lean  集合值代价轨道/图灵机提升
  TuringCost.lean  有限纸带配置编码/编码步进
  F2ToyAll.lean  统一 import 入口
  CertificateChecker.lean / FiniteCertificates.lean  证书检查器与生成证书
  FrobeniusNotInL.lean  Frobenius 不属于有限层 L
  lakefile.toml / lean-toolchain / lake-manifest.json  Lake 包配置
  README.md    Lean 编译说明与范围
LEAN_NEXT_STEPS.md  Lean CI 可行性、草案与风险
README.md        本文件
NOTES.md        一个小猜想的猜想—计算—证明记录
SOFT.md         软基础：规则簿 + 正常形 + 有限观测
SELFREF.md      自指程度作为代价：有限图模型与阈值
AXIOMS.md       两次公理化尝试：等式理论、二阶/固定点图理论、语义边界
TRUTH.md        语义自指实验：经典矛盾 vs 强 Kleene 部分模型
CONJECTURES.md  猜想、证明与工具优化记录（八批，30 条）
PROOF_LEDGER.md 证明台账：证明位置、验证方式与范围边界
PERIOD.md       截断周期环 toy Q[t]/(t^N) 的范围与边界
CHANGELOG.md    版本变更记录
PROVENANCE.md   名称/内容原创性检查记录与边界
RELEASE_CHECKLIST.md  发布前检查清单、本地验证与未决项
PUBLIC_CHECK.md 公开名称与内容复查记录（审计过程文件）
BUILD_REPORT.md 打包/安装/Lean 构建验证记录（审计过程文件，pyproject 升级前快照）
LICENSE         MIT
CONTRIBUTING.md 参与开发、测试与发布说明
CITATION.cff    软件引用元数据
MANIFEST.in     控制 sdist 包含的文档/Lean/测试文件
pyproject.toml  可安装包与 `f2toy` 命令行入口
.gitignore      忽略构建/缓存产物
.github/
  workflows/tests.yml    GitHub Actions：Python 3.10–3.14 测试 + 安装/CLI 冒烟
  workflows/publish.yml  tag 触发：构建并用 PyPI Trusted Publishing 上传
  workflows/pages.yml    main 文档变更触发：构建并部署 MkDocs 到 GitHub Pages
```

## 测试与覆盖率

```bash
python -m ruff check f2toy tests
python -m mypy f2toy
python -m coverage run -m unittest discover -s tests
python -m coverage report
```

`pyproject.toml` 配置了 Ruff（E4/E7/E9/F/I）、mypy、branch coverage 和 `fail_under = 90`；当前本地基线为 **97%**（测试含 Hypothesis 属性测试）。核心测试不依赖 Hypothesis；没有 dev extra 时属性测试模块会跳过。

## 外部参考测试

[tests/test_external_reference.py](https://github.com/l9i98672/f2toy/blob/main/tests/test_external_reference.py) 把 2026-12-17 查到的公开参考值嵌入为离线测试；测试不联网、不执行外部代码：

- OEIS [A000010](https://oeis.org/A000010)（Euler φ）前 60 项；
- OEIS [A008683](https://oeis.org/A008683)（Möbius μ）前 60 项；
- OEIS [A007431](https://oeis.org/A007431)（模 n 本原 Dirichlet 特征个数）n=2..60；
- [UNB ECE4253 GF(64) 乘法表](http://www.ee.unb.ca/cgi-bin/tervo/galois3.pl?p=12&A=0) 中的若干乘法向量与外层多项式 \(x^6+x+1\)。

这些是外部正确性对照；参考数据只是期望值，不构成对本项目数学主张的背书。

## 快速用法

```python
from fractions import Fraction
from f2toy import LinearMap, describe_finite_layer, GF2Field, Z2Extension, PriceModel
from f2toy.cost import regular_hexagon

# 有限层
info = describe_finite_layer(6)
mu = LinearMap.mu(6)
mu.rank(), mu.kernel_basis(), mu.fixed_point_count()

# 域层
F = GF2Field(6)              # x^6 + x + 1
F.mul(0b101101, 0b110011)
F.frobenius_order()          # 6
F.fixed_field_size(3)        # 8 (F8)

# 2 进层
R = Z2Extension(6, precision=8)
a = R.lift_residue(0b101101)
b = R.frobenius(a)           # 提升的 Frobenius
R.reduce_mod2(a * R.inverse(a))

# Hodge toy 层
from f2toy import QpFilteredPhiModule, RankOneUnramifiedFilteredPhiModule
QpFilteredPhiModule.rank_one(2, 1).weakly_admissible()          # True
QpFilteredPhiModule.rank_one(2, 0).weakly_admissible()          # False
# 从非对角矩阵转特征基（要求特征值互异且都在 Q 中）
QpFilteredPhiModule.from_matrix(
    [[2, -1], [0, 1]], {0: [[1, 0], [0, 1]], 1: [[1, 0]]}
).weakly_admissible()                                           # True
RankOneUnramifiedFilteredPhiModule(
    R, R.constant(2), 1
).weakly_admissible()                                        # True

# 阿贝尔/分圆层与有理 adéle toy
from f2toy import UnitGroup, dirichlet_characters, primitive_characters, height_via_places
u60 = UnitGroup(60)                         # order 16, cyclic factors C2 x C2 x C4
len(dirichlet_characters(60))               # 16
len(primitive_characters(60))               # 3 (conductors of all 16 include 1,3,4,5,12,15,20,60)
height_via_places(Fraction(12, 25))         # 25

# 软规则簿
from f2toy import normal_form, apply_word
normal_form("rmmmmmm")                      # "mmm"
apply_word("001011", "rm")                  # 先 r 后 m

# 自指代价
from f2toy import Reference, SelfReferenceGraph
g = SelfReferenceGraph(["x"], {"x": [Reference("x", 1)]})
g.degree(), g.acceptable(2)                 # (1, True)

# 语义自指小实验
from f2toy import Value, kleene_fixed_point, neg_expr, var
env, _ = kleene_fixed_point({"x": neg_expr(var("x"))})
env["x"] is Value.UNKNOWN                   # True（说谎者的最小部分模型）

# 代价层
hexa = regular_hexagon(1.0)
m = PriceModel(hexa)
m.shared(hexa.keys(), 6)         # 18.0：六方共享整卦（6 bit）
m.shared(["p0", "p3"], 6)        # 12.0：对立两方
m.shared(["p0"], 6)              # 0.0
m.price(["p0", "p1"], values=4)  # 2.0：非二值标签
m.total_mixed({                  # 混合宽度访问结构
    "one_bit": (["p0", "p1"], 1, None),
    "four_values": (["p0", "p1"], None, 4),
})                               # 3.0
```

## d=6 报告要点（测试覆盖）

| 项 | 值 |
|---|---|
| 状态数、线性幺半群大小、仿射幺半群大小 | 64、6、384 |
| `μ` 的秩、核维、核基、像大小、不动点数 | 4、2、`{e₁, e₆}`（整数 1、32）、16、2 |
| `ρ`（反序）的固定点数 | 8（回文态） |
| 取反、取反后再反序的固定点数 | 0、8 |
| 𝔽₆₄ 的模多项式 | \(x^6+x+1\)，`0b1000011` |
| \(\alpha=x\) 的乘法阶，Frobenius 阶 | 63（本原）、6 |
| Frobenius 固定的子域大小 | \(k=1,2,3,6\)：2、4、8、64 |
| Frobenius 是否属于线性幺半群 | 否 |
| 2 进环模 \(2^8\) 的 Frobenius 阶 | 6 |
| 单位正三角形、1 bit 的 price | 1.5 |
| 正六边形六方共享 6 bit | 18.0 |
| 对顶点两方共享 6 bit | 12.0 |
| 六点重合、共线六层共享 6 bit | 0、30.0 |

## 约定

- 坐标 \(x_1,\ldots,x_6\) 对应整数的 bit 0..5；`μ(x)` 按坐标顺序定义。
- 默认域是多项式基（`1, α, …, α⁵`），不是正规基；`α` 本原（阶 63）。
- 2 进环 \(R_k=(\mathbb Z/2^k)[x]/(f)\)，其中 \(f\) 是同一个 0/1 系数多项式；`Z2Extension.frobenius_alpha()` 用 Hensel/Newton 提升得到 \(\alpha\) 的 Frobenius 像（唯一一根模 2 等于 \(\alpha^2\)）。
- 代价层：\(\pi(S,A)=\tfrac12\operatorname{per}(\operatorname{conv}S)\log_2|A|\)；二值标签每 bit 的 `log₂|A|=1`；对共线点、重合点按凸包退化情形处理（周长分别为 2×距离、0）。

## 尚未实现 / 可扩展

1. **Hodge 层**：已有受限制的最小内核——`QpFilteredPhiModule`（Q_p 上对角 φ、互异特征值、任意有理滤过；φ-稳定子空间恰为坐标子空间，故可穷举判定）与
   `RankOneUnramifiedFilteredPhiModule`（非分歧 K/Q₂ 上 rank-one，φ(x)=cσ(x)，一步滤过；弱可容许 ⇔ 滤过权重 = v₂(c)）。
   `QpFilteredPhiModule.from_matrix` 进一步支持在 Q 上可对角化、特征值互异且为有理数的非对角矩阵（自动找特征基并变换滤过）。
   仍缺：一般半线性 φ（尤其分歧 K）、一般 K-滤过、admissible 表示、真正的周期环（目前只有 toy）、weak admissibility 的一般理论。
2. **标签/分圆层**：`UnitGroup`、`dirichlet_characters(n)`、`cyclotomic_data(n)` 已实现有限单位群、Dirichlet 特征和 \(\mathbb Q(\zeta_n)\) 的基本组合数据；仍缺分圆域的实际数域/素理想运算与更高层的 adéle 结构。
3. **代价优化**：给约束求最小布局、访问结构下的价格下界、与高度语言的对接。
4. **一般 \(d\)**：有限层 `μ` 只对 \(d=6\) 定义；其他 \(d\) 下 `describe_finite_layer` 诚实返回 `mu_available=False`、`mu_*=None`，并不伪造；域与 2 进层对 \(d\ge2\) 可用。仿射幺半群对 \(d\ne6\) 只用反序生成。
5. **Adéle**：`adelic.py` 给的是有理数在有限素位加无穷位上的局部数据/乘积公式/高度 toy，不是完整 adele 环；p 进数域上的高精度局部运算与 height–price 的对接仍未做。
6. **软基础**：`soft.py` 只覆盖有限核心（词重写 + 状态观测）；无穷对象（实数、Hodge、完整 adele）仍需要另加理论。SOFT.md 明确这一点。
7. **自指代价**：`selfref.py` 是一种可调模型；权重、极性、阈值政策不是唯一选择，也没有宣称捕获语义真理。SELFREF.md 明确这一点。
8. **语义自指**：`truth.py` 只做有限系统的经典/强 Kleene 对比；不构成完整真理理论或 Tarski/Gödel 障碍的绕行。
9. **周期环**：`period.py` 实现正侧截断、有限 Laurent 多项式、C2 作用 \(t\mapsto-t\) 和玩具 Frobenius \(t\mapsto pt\)；没有 \(\mathbb C_p\)、拓扑/完备化、真正 Galois 作用、真正 Frobenius、\(B_{\mathrm{cris}}/B_{\mathrm{st}}\)、一般 Laurent 多项式求逆或比较同构。

这些是明确的扩展点；先有可复算的内核，再往上加，不把未定义的东西说成定理。

## 公理化 / 形式化状态

- [AXIOMS.md](https://github.com/l9i98672/f2toy/blob/main/AXIOMS.md)：等式理论（六元幺半群）、二阶/最小固定点图理论、语义自指的经典不可能性/部分语义实验。
- [lean/F2Toy.lean](https://github.com/l9i98672/f2toy/blob/main/lean/F2Toy.lean)：Lean 4 + Mathlib 形式化了有限层核心，另含幂等元、可逆元、仿射闭包与参数唯一性；[lean/Frobenius.lean](https://github.com/l9i98672/f2toy/blob/main/lean/Frobenius.lean) 形式化了 Frobenius 阶、固定子域定理和固定点恰为 0/1 的结论；[lean/NumberTheory.lean](https://github.com/l9i98672/f2toy/blob/main/lean/NumberTheory.lean) 提供 Fermat 小定理、Euler totient、Wilson 定理和 Euler 判据 5 个 Mathlib 包装入口、平方剩余计数，以及 `FrobeniusFixedField.lean`/`FrobeniusFixedFieldK.lean`/`QuadraticResidues.lean`/`WilsonGeneral.lean`/`WilsonTwo.lean`/`WilsonComposite.lean`/`FrobeniusNotInL.lean`/`FrobeniusLift.lean`（共 499 个 theorem/lemma 声明（含辅助引理与证书检查器））。
- 其余未覆盖部分（Hodge、abelian、adelic、soft、selfref、truth、period、polar、tensor_graph、layout）目前只有手写证明 + 测试；域层已形式化 Frobenius 阶、固定子域及 Frobenius 不属于 L，2 进提升 Frobenius 的阶与提升非成员性均已形式化。Lean 已进入独立 `lean.yml` CI（运行成功，见 [LEAN_NEXT_STEPS.md](https://github.com/l9i98672/f2toy/blob/main/LEAN_NEXT_STEPS.md)）。

## 小定理

[NOTES.md](https://github.com/l9i98672/f2toy/blob/main/NOTES.md) 记了一个由工具先发现、再给出证明的小结论：
\(\langle\rho,\mu\rangle\) 是 6 元交换幺半群
\(\{I,\rho,\mu,\mu\rho,\mu^2,\mu^3\}\)，满足
\(\rho^2=I,\ \rho\mu=\mu\rho,\ \mu^4=\mu^2,\ \rho\mu^2=\mu^3\)；
\(\mathbb F_{64}\) 的 Frobenius 不属于它；2 进提升后的 Frobenius 在任意截断精度 \(k\) 下阶恰为 6。
证明见该文件；相应测试在 `TestSmallTheorem`。
