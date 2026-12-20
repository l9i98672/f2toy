# 证明生产式的有限计算流水线：`f2toy.certify`

## 结论

`f2toy.certify` 是一个小而完整、真的可用的 Python → Lean 证书流水线。它在 Python 里运行真实的 `f2toy.finite` 有限计算，生成一份 Lean 源码；Lean 内核只用普通的 `decide` / `rfl` 检查这份源码。

流水线现在是**参数化**的：检查器 `lean/CertificateChecker.lean` 对任意有限维 `d`（`d ≥ 1`）和任意线性生成元列表 `gens : List (LM d)` 都成立；Python 端的 `build_certificate(generators, ...)` 接受任意同维的 `LinearMap` 列表（包括空列表和多于两个生成元）。具体结论：

- **默认六维问题（兼容保留）**：由 `rho`、`mu` 生成的线性半群 `L ⊆ End(F₂⁶)` 恰有 **6** 个元素（`linearClosure_card`、`linearClosure_iff`）；由所有平移 `(1, b)`（`b ∈ F₂⁶`）以及 `(rho, 0)`、`(mu, 0)` 生成的仿射半群恰是 `L × F₂⁶`，共有 **`6 × 64 = 384`** 个元素（`affineClosure_card`、`affineClosure_iff`）。
- **第二例子（非 d=6，已入库并随 Lean 文件检查）**：三维 `F₂³` 上 `rho : (x1,x2,x3) ↦ (x3,x2,x1)`（`LinearMap.reversal(3)`）与 `shift : (x1,x2,x3) ↦ (0,x1,x2)`（`LinearMap((2, 4, 0))`）生成的线性半群有 **20** 个元素（`F2ToyCertificates.ThreeDim.linearClosure_card`），仿射闭包为 `20 × 2³ = 160` 个元素（`F2ToyCertificates.ThreeDim.affineClosure_card`）。
- **任意参数**：`build_certificate(gens)` 对任意 `d` 和任意同维线性生成元列表计算证书并交叉核对；渲染出的 Lean 段把 `d`、生成元矩阵、`generators` 列表和证书实例化到通用检查器上，由 `by decide` 内核检查。
- **默认六维证书与旧版逐项一致**：`build_certificate()` 仍给出同样的 6 个矩阵、同样的见证词（按 `images` 排序），生成的默认段仍位于命名空间 `F2ToyCertificates`，五条定理名不变。

没有使用 `native_decide`，没有 `sorry`/`admit`，没有新增公理。`#print axioms` 对两个例子的十条定理（`linearCertificate_check`、`linearClosure_card`、`linearClosure_iff`、`affineClosure_card`、`affineClosure_iff`，根命名空间和 `ThreeDim` 各一套）都只列出 Lean/Mathlib 的标准公理 `propext`、`Classical.choice`、`Quot.sound`。

## 文件

| 文件 | 作用 |
|---|---|
| `f2toy/certify.py` | 生成证书（BFS + 见证词）、Python 端校验、交叉核对、渲染 Lean 源码、CLI、内置问题注册表 |
| `lean/CertificateChecker.lean` | 通用 Lean 检查器与可靠性定理（**参数化于 `d` 与 `gens`**，不含具体证书数据） |
| `lean/FiniteCertificates.lean` | **生成文件**：检查器原文 + `six-dim` 证书段 + `three-dim` 证书段；不要手改 |
| `f2toy/_certificate_checker.py` | `CHECKER_SOURCE`：`CertificateChecker.lean` 的内嵌回退（wheel 没有 `lean/` 时使用） |
| `tests/test_certificates.py` | 生成、校验、失败场景、第二例子、任意生成元、渲染同步、CLI、可选 Lean 集成测试 |
| `CERTIFICATES.md` | 本文件 |

## 证明生产式的检查器（`lean/CertificateChecker.lean`）

检查器本身**不再硬编码 6 或 `rho`/`mu`**。核心定义都在 `namespace F2ToyCertificates` 下，`d : Nat` 与 `gens : List (LM d)` 是参数：

```lean
abbrev F2 := ZMod 2
abbrev Vec (d : Nat) := Fin d → F2
abbrev LM (d : Nat) := Matrix (Fin d) (Fin d) F2

def matEq {d : Nat} (A B : LM d) : Bool := ...        -- 逐项比较 (A i j).val
def nodupLM {d : Nat} : List (LM d) → Bool := ...
def genLM {d : Nat} (gens : List (LM d)) (g : Fin gens.length) : LM d := gens.get g
def wordEval {d : Nat} (gens : List (LM d)) : List (Fin gens.length) → LM d
inductive LinClosure {d : Nat} (gens : List (LM d)) : LM d → Prop
  | one : LinClosure gens 1
  | step {g : Fin gens.length} {A : LM d} :
      LinClosure gens A → LinClosure gens (genLM gens g * A)

abbrev LinCert {d : Nat} (gens : List (LM d)) :=
  List (LM d × List (Fin gens.length))

def checkLin {d : Nat} (gens : List (LM d)) (c : LinCert gens) : Bool :=
  checkWords gens c && nodupLM (c.map Prod.fst) && checkOne c && checkClosed gens c
```

`checkLin gens c = true` 表示四条：

1. 每个列出的矩阵都等于其见证词的值（`checkWords`）；
2. 列出的矩阵两两不同（`nodupLM`）；
3. 单位矩阵出现（`checkOne`）；
4. 对 `List.finRange gens.length` 中的每个生成元下标，列表对左乘该生成元封闭（`checkClosed`）。

可靠性与推论（全部对参数 `d, gens` 一般成立）：

- `checkLin_sound`：`(∀ A : LM d, LinClosure gens A ↔ A ∈ c.map Prod.fst) ∧ (c.map Prod.fst).Nodup`。
- `linFinset {d} {β : Type} (c : List (LM d × β)) : Finset (LM d)` 只取第一分量；`linFinset_card`：`(linFinset c).card = c.length`。
- 仿射部分：`affSet {d} (L : Finset (LM d)) := L ×ˢ Finset.univ`，`compAff` 是仿射映射复合，生成集
  `genAff gens p := p.1 = 1 ∨ ∃ g : Fin gens.length, p = (genLM gens g, 0)`，
  `AffClosure gens` 是其归纳闭包；`affClosure_iff_mem` 证明
  `AffClosure gens p ↔ p ∈ affSet (linFinset c)`。
- `vec_card : Fintype.card (Vec d) = 2 ^ d`，于是
  `affSet_card : (affSet (linFinset c)).card = c.length * 2 ^ d`（旧版的 `* 64` 是 `d = 6` 的特例）。

生成文件中的每个具体问题段形如：

```lean
namespace F2ToyCertificates            -- 第二例子是 F2ToyCertificates.ThreeDim
abbrev D : Nat := 6
def rho : LM D := !![...]
def mu : LM D := !![...]
abbrev generators : List (LM D) := [rho, mu]
def linearCertificate : LinCert generators := [ (matrix, word), ... ]
theorem linearCertificate_check : checkLin generators linearCertificate = true := by decide
theorem linearClosure_card : (linFinset linearCertificate).card = 6 := ...
theorem linearClosure_iff (A : LM D) : LinClosure generators A ↔ A ∈ linFinset linearCertificate := ...
theorem affineClosure_card : (affSet (linFinset linearCertificate)).card = 384 := ...
theorem affineClosure_iff (p : LM D × Vec D) :
    AffClosure generators p ↔ p ∈ affSet (linFinset linearCertificate) := ...
end F2ToyCertificates
```

实现细节：`generators` 用 `abbrev` 声明，使得 `Fin generators.length` 这种下标类型的数字字面量能在 elaboration 时按定义展开；`linearCertificate_check` 里的 `decide` 是真正的内核归约（`List.finRange gens.length`、`List.get`、逐项 `ZMod.val` 比较），不是 `native_decide`。

## 证书格式与泛化范围

- **维度 `d`**：任意正整数 `d ≥ 1`（`d = 0` 不支持，Python 端抛 `CertificateError`）。矩阵是 `F₂` 上的 `d × d` 矩阵，列 `j` 是基向量 `eⱼ` 的像；`Vec d = Fin d → F2`。
- **线性生成元**：任意有限列表 `gens : List (LM d)`，要求所有生成元同维 `d`。支持 1 个、2 个、3 个及以上生成元，支持重复生成元（闭包不变），也支持**空列表**（线性闭包只有单位矩阵，仿射闭包只有平移）。
- **见证词**：`word : List (Fin gens.length)`，`0 = gens[0]`、`1 = gens[1]`、……，从左到右表示左乘：
  `word = [g₁, …, gₖ]` 表示 `genLM gens g₁ * (… * (genLM gens gₖ * 1))`。
- **仿射生成元**：固定为“`F₂^d` 的全部平移 `(1, b)` + 每个线性生成元的零平移提升 `(g, 0)`”。这不是任意仿射生成元列表的检查器；任意仿射生成元需要另加定义/检查器。
- **默认六维问题**：`linear_generators()` 仍是 `(LinearMap.reversal(6), LinearMap.mu(6))`，`affine_generators()` 仍返回 64 个平移 + `(rho,0)` + `(mu,0)`（共 66 个）；`EXPECTED_LINEAR_SIZE = 6`、`EXPECTED_AFFINE_SIZE = 384` 保留为默认值。

### Python API

```python
from f2toy.certify import (
    build_certificate, render_lean, render_examples_lean, verify_certificate,
    three_dim_generators, affine_generators, get_problem,
)
from f2toy.finite import LinearMap

# 1) 默认六维 rho/mu（旧接口，行为不变）
cert6 = build_certificate()
verify_certificate(cert6)                 # 幂等；坏证书抛 CertificateError
source6 = render_lean(cert6)              # 自包含 Lean（检查器 + 六维段）

# 2) 内置三维例子 rho/shift（20 个线性、160 个仿射）
cert3 = build_certificate(three_dim_generators())
source3 = render_lean(cert3)              # 命名空间 F2ToyCertificates.ThreeDim
# 或者 get_problem("three-dim").build()

# 3) 任意有限维 d、任意线性生成元列表
companion = LinearMap((2, 3))             # F₂² 上 x ↦ A x，A = [[0,1],[1,1]]（3 阶）
cert = build_certificate(
    [companion],
    generator_names=("companion",),       # 默认 g0, g1, ...；需为合法 Lean 标识符且互异
    namespace="F2ToyCertificates.CyclicTwo",  # 默认 F2ToyCertificates；追加到已有文件时用独立命名空间
)
verify_certificate(cert, [companion])     # 显式生成元覆盖证书里存的生成元
source = render_lean(cert)                # 3 个线性、12 个仿射，by decide 内核检查

# 4) 空生成元列表：必须显式给维度
empty = build_certificate([], dimension=2)   # 1 个线性（单位阵）、4 个仿射
```

`LinearCertificate` 现在额外保存 `generators`、`generator_names`、`namespace`，并提供 `dimension` 属性；只传 `entries` 的旧构造方式仍然可用（见“兼容性”）。`build_certificate` 关键字参数：`dimension`（空列表必需；非空时校验与生成元一致）、`generator_names`、`namespace`、`expected_linear_size`、`expected_affine_size`（不给时不做大小断言；默认六维问题仍默认 6/384）。

## 流水线

1. **参数校验**（`_validate_generators`）：`d` 为正整数；非空生成元列表必须全部同维；空列表必须显式给 `dimension`。
2. **Python 计算与交叉核对**（`build_certificate`）
   - 从 `LinearMap.identity(d)` 出发对生成元列表做 BFS，记录每个新元素的见证词（`(index,) + words[current]`）；
   - 要求 BFS 结果（按 `images` 排序）等于 `generated_linear_monoid(generators)`；空列表时按数学约定闭包是 `[identity]`（`f2toy.finite.generated_linear_monoid([])` 返回 `[]`，所以这里单独处理）；
   - 若提供 `expected_linear_size`，核对线性闭包大小；
   - 构造 `LinearCertificate` 并立即 `verify_certificate`，同时校验生成元名字与命名空间；
   - 仿射交叉核对：`affine_monoid(d, closure)` 与 `generated_affine_monoid(affine_generators(generators, d=d))` 都必须是 `|L| * 2^d` 个元素且集合相等；若提供 `expected_affine_size`，核对大小。
3. **Python 端校验**（`verify_certificate`）：与 Lean 的 `checkLin` 逐条对应，另加维度检查——
   每条词从 `identity(d)` 出发求值必须等于对应矩阵；所有条目与生成元同维；矩阵两两不同；必须列出单位矩阵；列表必须对每个生成元的左乘封闭。失败抛 `CertificateError`。
4. **渲染**（`render_lean` / `render_examples_lean`）：把 `lean/CertificateChecker.lean` 原文与一个或多个具体证书段拼成自包含 Lean 文件。`render_examples_lean()` 默认渲染全部内置问题（`six-dim`、`three-dim`），也就是 `lean/FiniteCertificates.lean` 的内容。
5. **Lean 内核检查**：用 `lake env lean` 编译；`decide` 在内核里归约整个 `checkLin generators linearCertificate` 布尔表达式，不经过 `native_decide`。

### 为什么证书检查足以证明结论

- **可靠性（`checkLin_sound`）**：词检查保证每个列出的矩阵都属于归纳闭包 `LinClosure gens`；再加上列出单位元、对每个生成元（`Fin gens.length`）左乘封闭，任何 `LinClosure gens` 中的元素都必须在列表里（对归纳定义做归纳）。于是 `LinClosure gens A ↔ A ∈ linFinset c`，且列表无重复。
- **仿射部分（`affClosure_iff_mem`）**：`affSet (linFinset c) = linFinset c ×ˢ Finset.univ`。每个仿射生成元都保持这个集合：平移 `(1,b)` 只改平移分量；`(genLM gens g, 0)` 对第一分量用线性闭包的封闭性（由 `checkLin_sound` 得到 `LinClosure gens` 对每个生成元左乘封闭）。反过来任意 `(A,b)` 等于 `(1,b) ∘ (A,0)`，而 `(A,0)` 可由 `A` 的见证词提升得到。
- **基数（`affSet_card`）**：`Finset.card_product` 给出 `|L| * |F₂^d| = c.length * 2^d`（`vec_card : Fintype.card (Vec d) = 2 ^ d`）；对具体问题就是这个数，比如 `6 * 2^6 = 384`、`20 * 2^3 = 160`。

**信任边界**：Python 只提供“候选列表 + 见证词 + 具体生成元矩阵与维度”；数学结论由 Lean 一般定理 `checkLin_sound`、`affClosure_iff_mem`、`affSet_card` 和具体的 `by decide` 检查共同给出，不依赖 Python 的 BFS 正确性。若候选列表或词不对，`decide` 会失败（或类型检查不通过）。仿射部分除线性证书与生成元列表外没有其他 Python 数据。

## 用法

在仓库根目录（`f2toy-model/`）：

```powershell
# 生成并覆盖 lean/FiniteCertificates.lean（检查器 + six-dim + three-dim；内容确定性，无时间戳）
python -m f2toy.certify --out lean/FiniteCertificates.lean

# 输出全部内置例子到 stdout（UTF-8）
python -m f2toy.certify

# 只渲染某一个内置问题
python -m f2toy.certify --problem six-dim
python -m f2toy.certify --problem three-dim

# 只输出具体证书段（不带动检查器；默认两个问题的段都输出）
python -m f2toy.certify --certificate-only
```

CLI 只负责内置问题（`six-dim` / `three-dim` / `all`）；任意 `d` 与任意生成元列表通过上面的 Python API（`build_certificate` + `render_lean`）生成专门的自包含 Lean 文件。追加证书段到已有检查器文件时，请给自定义证书传一个不与已有定义冲突的 `namespace`（`render_lean(cert, include_checker=False)` 只输出证书段）。

Lean 编译（本机实测方式；仓库 `lean/` 自身没有 `.lake`，所以用 mathlib4 目录的 `lake env`）：

```powershell
$env:PATH = "C:\Users\李\AppData\Local\lean\4.36.0\bin;$env:PATH"
cd C:\Users\李\Documents\deepseek-harness\default-workspace\lean\mathlib4
lake env lean C:\Users\李\Documents\deepseek-harness\default-workspace\f2toy-model\lean\CertificateChecker.lean
lake env lean C:\Users\李\Documents\deepseek-harness\default-workspace\f2toy-model\lean\FiniteCertificates.lean
```

重新生成后必须重跑 Lean 编译；也可以先改 `lean/CertificateChecker.lean` 再执行
`python -m f2toy.certify --out lean/FiniteCertificates.lean`。测试
`test_checked_in_lean_files_are_generated_and_in_sync` 保证 `lean/FiniteCertificates.lean`
与 `render_examples_lean()` 逐字节一致，且 `f2toy/_certificate_checker.py` 的 `CHECKER_SOURCE` 与 `lean/CertificateChecker.lean` 逐字符一致。

## 测试与实测结果（2026-12-20）

- `python -m unittest tests.test_certificates`：**50 个测试**；默认环境下 48 通过 + 2 跳过（两个需要 `F2TOY_RUN_LEAN=1` 的 Lean 集成测试）；打开 Lean 集成后 50 个全过（约 18.5 秒）。覆盖：
  - 默认六维 BFS 生成、独立词求值、命名词、仿射交叉核对 384；
  - 三维 `rho`/`shift` 例子：20 个线性映射、160 个仿射映射、词求值、仿射生成元列表、内置问题注册表；
  - 任意生成元：`d=2` 单生成元（3 线性 / 12 仿射）、`d=2` 两生成元（6 线性 / 24 仿射，默认名字 `g0`/`g1`）、空生成元列表 `d=2`（1 线性 / 4 仿射）、维度不匹配/非正维度/空列表缺维度、`expected_linear_size`/`expected_affine_size` 不符、生成元名字与命名空间校验、未知问题 key；
  - 校验失败场景：空证书、错词、越界与非整数下标、重复、缺单位元、不封闭、错的生成元、混合维度生成元、错维度条目、显式生成元覆盖证书内生成元、非默认维度但无生成元信息的旧式证书、空生成元证书配错矩阵；
  - 渲染内容与禁用构造检查、渲染拒绝坏证书、证书段与全文件同步、内嵌回退、CLI `--out`、`--problem six-dim` / `--problem three-dim`、`--certificate-only`、自定义证书渲染。
- 全量测试 `python -m unittest discover -s tests`：**276 tests, OK (skipped=2)**（约 2.4 秒；跳过的是默认关闭的 Lean 集成测试）。
- 打开 Lean 集成测试：`set F2TOY_RUN_LEAN=1` 且 `PATH` 含 Lean `bin` 后运行
  `python -m unittest tests.test_certificates.LeanIntegrationTests -v` → **OK**（临时目录里让 `lake env lean` 分别编译 `render_examples_lean()` 的输出和一份 `d=2` 单生成元自定义证书，约 18.5 秒）。
- `lake env lean lean/CertificateChecker.lean` → 退出码 0（约 7.8 秒，无输出）。
- `lake env lean lean/FiniteCertificates.lean` → 退出码 0（约 9.1 秒，无输出；同一文件内检查 `six-dim` 6/384 与 `three-dim` 20/160 两个例子，共 10 条新定理）。
- `#print axioms`（临时副本里对上述 10 条定理）：均只依赖 `[propext, Classical.choice, Quot.sound]`。
- 额外内核实测（未入库的临时文件，由 `build_certificate` + `render_lean` 生成后 `lake env lean`）：`d=2` 单生成元 `(2,3)`（3/12）、`d=2` 两生成元 `(2,1),(1,3)`（6/24）、`d=2` 空生成元列表（1/4）、`d=1` 单位阵（1/2）、`d=4` `rho+shift`（45/720）全部退出码 0，每次约 7–14 秒。
- `python -m ruff check f2toy/certify.py f2toy/_certificate_checker.py tests/test_certificates.py` → `All checks passed!`；
  `python -m mypy f2toy/certify.py` → `Success: no issues found in 1 source file`。

## 边界与未实现项

这是一个参数化原型，不是通用证明器：

- **只处理 `F₂` 上的线性映射**：`d ≥ 1`、同一维度 `d` 的任意有限线性生成元列表；不支持任意有限域、非线性映射或混合维度生成元。
- **仿射部分仍固定形状**：只证明“全部平移 + 线性生成元的零平移提升”生成的仿射闭包等于 `L × F₂^d`；**不支持任意仿射生成元列表**（例如带非零平移分量的仿射生成元），那需要新的 `genAff`/`AffClosure` 与证书格式。
- **只证明闭包规模与成员刻画**：没有证书化 `affine_fixed_points` 计数、`GF2Field` 乘法表、`soft` 正常形、幂等元/可逆元枚举等其他有限计算；这些需要另外的 Lean 闭包定义与检查器。
- **内核归约的规模边界**：`by decide` 在内核里完整归约 `checkLin`，代价随 `|L|`、`d`、生成元个数、见证词长度增长；元数大或闭包大的问题会明显变慢甚至不实用（实测两个内置例子共享一次编译约 9.1 秒；`d=4` 的 45 元例子约 13.8 秒）。Python 端 `generated_linear_monoid` 默认上限 1,000,000 个元素，超出会抛错。
- **证书是 Lean 源码字面量**，不是外部 JSON/二进制格式；没有 Lean 端解析器、没有独立检查可执行文件，也没有证明搜索/自动构造词以外的自动化（词由 Python BFS 给出，Lean 只核验）。
- **CLI 只支持内置问题**（`six-dim`、`three-dim`、`all`）；任意 `d`/生成元需要走 Python API，没有 `--dimension`/`--generator` 一类命令行参数。
- `f2toy.finite.LinearMap.mu` 仍然只对 `d=6` 有定义（`finite.py` 未改动）；泛化位于 `f2toy/certify.py` 与 Lean 检查器。`LinearMap.reversal(d)` 对任意 `d` 可用。
- `render_lean` 优先从源码树的 `lean/CertificateChecker.lean` 读取通用检查器；若源码树缺失，则使用 `f2toy/_certificate_checker.py` 中内嵌的同一份源码，因此已安装的 wheel 也能渲染（测试会检查内嵌副本与源码树一致）。
- `FiniteCertificates.lean` 是自包含的：它没有 `import F2Toy`，在独立命名空间 `F2ToyCertificates`（及 `F2ToyCertificates.ThreeDim`）里重新给出了生成元矩阵定义；与 `lean/F2Toy.lean` 中已有的 384 证明没有交叉引用（两者互不影响，可后续再桥接）。
- 没有改动 `f2toy/__init__.py`、`f2toy/__main__.py`；入口是 `python -m f2toy.certify`。

## 兼容性说明

- `build_certificate()`（不传参数）仍构建默认六维 `rho`/`mu` 问题并断言 6/384；生成的六维证书条目与新旧顺序一致。
- 默认六维段仍在根命名空间 `F2ToyCertificates`，定理名仍为 `linearCertificate_check`、`linearClosure_card`、`linearClosure_iff`、`affineClosure_card`、`affineClosure_iff`。
- `LinearCertificate(entries=...)` 这种只带条目的旧构造仍可被 `verify_certificate` / `render_lean` 使用：当条目是 6 维时默认配 `rho`/`mu`；非 6 维的旧式证书需要把生成元写进 `generators` 或显式传给 `verify_certificate`。
- `verify_certificate(cert, generators)` 仍可用显式生成元覆盖证书里保存的生成元（用于检查“证书是否对另一组生成元成立”）。
- `render_lean(cert)` 只渲染一个证书（默认六维；旧行为）；`render_examples_lean()` 渲染全部内置例子（`FiniteCertificates.lean` 的同步目标）；CLI 默认 `--problem all` 与 `render_examples_lean()` 一致，`--problem six-dim` 等价于旧的单问题输出。

## 集成状态与交给 lead 的事项

- 已改文件（均在任务允许范围内）：`f2toy/certify.py`、`f2toy/_certificate_checker.py`、`lean/CertificateChecker.lean`、`lean/FiniteCertificates.lean`、`tests/test_certificates.py`、`CERTIFICATES.md`。未改版本号、`CHANGELOG.md`、`lean/lakefile.toml`、README 或其他文件。
- `lean/lakefile.toml` 无需新增 target：`FiniteCertificates.lean` 仍包含检查器 + 两个例子段，`CertificateChecker.lean` 仍是独立检查器文件；不要在同一模块同时 `import CertificateChecker` 和 `import FiniteCertificates`（会重复声明 `F2ToyCertificates` 下的名字）。
- 待 lead 合并文档：`README.md`、`lean/README.md`、`LEAN_MODULE_MAP.md` 中若写有“证书测试 25 个”“只支持 d=6/rho/mu”等旧描述，请更新为 50 个证书测试（其中 2 个默认跳过）与参数化范围；`CHANGELOG.md`、版本号、`AXIOMS.md` / `PROOF_LEDGER.md` / `FINAL_AUDIT.md` 由 lead 统一更新（新增 `ThreeDim` 五条定理，公理仍为 Lean 标准三公理）。
- 可选的后续集成：在 `f2toy/__init__.py` 导出 `certify` 的公共 API，或在 `pyproject.toml` 增加 `f2toy-certify` 脚本入口，并把 `lean/` 纳入 sdist/package data（当前未做）。
