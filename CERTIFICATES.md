# 证明生产式的有限计算流水线：`f2toy.certify`

## 结论

`f2toy.certify` 是一个小而完整、真的可用的 Python → Lean 证书流水线。它在 Python 里运行真实的 `f2toy.finite` 有限计算，生成一份 Lean 源码；Lean 内核只用普通的 `decide` / `rfl` 检查这份源码。

流水线现在是**参数化**的：检查器 `lean/CertificateChecker.lean` 对任意有限维 `d`（`d ≥ 1`）和任意线性生成元列表 `gens : List (LM d)` 都成立；Python 端的 `build_certificate(generators, ...)` 接受任意同维的 `LinearMap` 列表（包括空列表和多于两个生成元）。具体结论：

- **默认六维问题（兼容保留）**：由 `rho`、`mu` 生成的线性半群 `L ⊆ End(F₂⁶)` 恰有 **6** 个元素（`linearClosure_card`、`linearClosure_iff`）；由所有平移 `(1, b)`（`b ∈ F₂⁶`）以及 `(rho, 0)`、`(mu, 0)` 生成的仿射半群恰是 `L × F₂⁶`，共有 **`6 × 64 = 384`** 个元素（`affineClosure_card`、`affineClosure_iff`）。
- **第二例子（非 d=6，已入库并随 Lean 文件检查）**：三维 `F₂³` 上 `rho : (x1,x2,x3) ↦ (x3,x2,x1)`（`LinearMap.reversal(3)`）与 `shift : (x1,x2,x3) ↦ (0,x1,x2)`（`LinearMap((2, 4, 0))`）生成的线性半群有 **20** 个元素（`F2ToyCertificates.ThreeDim.linearClosure_card`），仿射闭包为 `20 × 2³ = 160` 个元素（`F2ToyCertificates.ThreeDim.affineClosure_card`）。
- **任意参数**：`build_certificate(gens)` 对任意 `d` 和任意同维线性生成元列表计算证书并交叉核对；渲染出的 Lean 段把 `d`、生成元矩阵、`generators` 列表和证书实例化到通用检查器上，由 `by decide` 内核检查。
- **默认六维证书与旧版逐项一致**：`build_certificate()` 仍给出同样的 6 个矩阵、同样的见证词（按 `images` 排序），生成的默认段仍位于命名空间 `F2ToyCertificates`，五条定理名不变。
- **泛化证书（新增，独立命名空间 `F2ToyGenericCertificates`）**：同一套流水线现在还能证书化两类一般有限结构——(1) **任意有限状态机**：`Fin n` 状态、任意转移表列表、起点、BFS 可达集与见证词，Lean 证明列出状态恰是可达闭包且基数正确（`checkSM_sound`、`stateFinset_card`）；(2) **任意有限幺半群/群**：完整乘法表、单位元、生成元与生成闭包，Lean 先内核检查表的幺半群/群公理，再证明列出元素恰是生成子幺半群（群表情形下由 `groupCert_is_subgroup` 得到生成子群）。新增测试 `tests/test_certificates_generic.py`（83 个），既有线性证书与 50 个证书测试保持兼容。详见下文「泛化证书」一节。

没有使用 `native_decide`，没有 `sorry`/`admit`，没有新增公理。`#print axioms` 对两个例子的十条定理（`linearCertificate_check`、`linearClosure_card`、`linearClosure_iff`、`affineClosure_card`、`affineClosure_iff`，根命名空间和 `ThreeDim` 各一套）都只列出 Lean/Mathlib 的标准公理 `propext`、`Classical.choice`、`Quot.sound`。

## 文件

| 文件 | 作用 |
|---|---|
| `f2toy/certify.py` | 生成证书（BFS + 见证词）、Python 端校验、交叉核对、渲染 Lean 源码、CLI、内置问题注册表 |
| `lean/CertificateChecker.lean` | 通用 Lean 检查器与可靠性定理（**参数化于 `d` 与 `gens`**，不含具体证书数据） |
| `lean/FiniteCertificates.lean` | **生成文件**：检查器原文 + `six-dim` 证书段 + `three-dim` 证书段；不要手改 |
| `lean/GenericCertificates.lean` | **新增**：通用 Lean 检查器（有限状态机 + 有限幺半群/群；参数化于状态数/转移表/起点/乘法表/生成元，不含具体证书数据） |
| `f2toy/_certificate_checker.py` | `CHECKER_SOURCE`：`CertificateChecker.lean` 的内嵌回退；`GENERIC_CHECKER_SOURCE`：`GenericCertificates.lean` 的内嵌回退（wheel 没有 `lean/` 时使用） |
| `tests/test_certificates.py` | 生成、校验、失败场景、第二例子、任意生成元、渲染同步、CLI、可选 Lean 集成测试 |
| `tests/test_certificates_generic.py` | **新增**：有限状态机与有限幺半群/群的生成、校验、失败场景、渲染、CLI `--generic`、可选 Lean 集成测试（83 个） |
| `lean/PermutationCertificates.lean` | **新增（本次改动）**：生成文件 = 通用检查器原文 + 置换实现扩展（`PERMUTATION_CHECKER_SOURCE`）+ 3 个置换群例子；不要手改 |
| `tests/test_certificates_permutation.py` | **新增（本次改动）**：置换群证书的生成、校验、失败场景、渲染同步、CLI `--permutation`、可选 Lean 集成测试（27 个） |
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

## 泛化证书：一般有限状态机与有限幺半群/群

（新增，2026-12-20；线性/仿射管线 `CertificateChecker.lean` 与 `FiniteCertificates.lean` 未改动。）

0.54.0 的证书流水线只覆盖 `F₂` 上的线性闭包与一种固定形状的仿射闭包。本次把同一套「Python 计算候选集 + 见证词 → Lean 内核 `decide` 检查 → 一般可靠性定理给结论」扩展到两类一般有限结构，放在独立的通用检查器 `lean/GenericCertificates.lean`（命名空间 `F2ToyGenericCertificates`，与 `F2ToyCertificates` 互不冲突）：

### 1. 有限状态机（`Fin n` 状态、任意转移函数列表、起点、BFS 可达集 + 见证词）

- **结构**：状态空间为 `Fin n`（Python 端状态编号 `0..n-1`，`n ≥ 1`）；转移是任意列表 `transitions : List (Trans n)`，其中 `Trans n := Fin n → Fin n`；转移个数任意（可为空、可重复）；起点 `start : Fin n`。转移用表给出：`transitions[g][s]` 是状态 `s` 经第 `g` 个转移到达的状态，渲染成 Lean 向量字面量 `![1, 2, 0]`。
- **见证词**：`word : List (Fin transitions.length)`，`0 = transitions[0]`、`1 = transitions[1]`、…。约定与线性证书一致：`word = [g₁, …, gₖ]` 的**首字母最后作用**，`runWord ts s [g₁, …, gₖ] = ts[g₁](…(ts[gₖ](s))…)`。Python BFS 从 `start` 出发按下标顺序扩展：`nxt = transition[current]` 时记 `word = (index,) + words[current]`。
- **证书**：`StateCert transitions = List (Fin n × List (Fin transitions.length))`，每条是 `(s, w)`；Python 按状态编号升序排列条目，并与“朴素不动点可达集”交叉核对（`certify_state_machine`）。
- **检查**（`checkSM transitions start c = true`）四条，与线性 `checkLin` 同构：
  1. `checkStateWords`：每条 `runWord transitions start w = s`；
  2. `nodupFin (c.map Prod.fst)`：列出状态两两不同；
  3. `checkStateStart`：`start` 被列出；
  4. `checkStateClosed`：每个列出状态经每个转移后的状态仍在列表里。
- **Lean 结论**（均在 `namespace F2ToyGenericCertificates` 下、对参数 `n, transitions, start, c` 一般成立）：
  - `inductive Reach transitions start : Fin n → Prop`：`| start`（起点可达）与 `| step`（对转移封闭）生成的归纳可达谓词；
  - `checkSM_sound`：`checkSM transitions start c = true → (∀ s : Fin n, Reach transitions start s ↔ s ∈ c.map Prod.fst) ∧ (c.map Prod.fst).Nodup`；
  - `stateFinset c = (c.map Prod.fst).toFinset`；`stateFinset_card`：`(stateFinset c).card = c.length`；
  - 生成的证书段包含：`stateCertificate_check : checkSM transitions startState stateCertificate = true := by decide`、`reachableStates_card : (stateFinset stateCertificate).card = <k>`、`reachableStates_iff (s : Fin N)`。
- **边界**：只证书化「从 `start` 出发的可达状态集合及其基数」。不涉及接受状态/正则语言、最小化、概率或加权转移等。空转移列表时可达集只有起点，此时 `state_count` 必须显式给出。状态数、转移个数由具体问题定，内核 `decide` 成本随 `n` 与转移表总大小增长。

### 2. 有限幺半群与有限群（乘法表、单位元、生成元、词、闭包）

- **结构**：元素为 `Fin m`（Python 端 `0..m-1`，`m ≥ 1`）；乘法表 `mul : MulTable m = Fin m → Fin m → Fin m`（渲染为 Lean 矩阵字面量 `!![0, 1, 2; 1, 2, 2; 2, 2, 2]`）；单位元 `one : Fin m`；生成元列表 `gens : List (Fin m)`（可为空）。
- **见证词**：`word = [g₁, …, gₖ]` 求值为 `gen[g₁] * (… * (gen[gₖ] * one))`（首字母最后作用，与线性证书一致）。
- **证书**：`MonCert gens = List (Fin m × List (Fin gens.length))`；`checkMon mul one c = true` 的四个条件：`checkMonWords`（词求值等于元素）、`nodupFin`（互异）、`checkMonOne`（单位元在列）、`checkMonClosed`（对每个生成元左乘封闭）。
- **表闭包结论（不假设结合律/单位元也成立）**：`inductive MonClosure mul one gens : Fin m → Prop`；`checkMon_sound` 证明 `∀ x, MonClosure mul one gens x ↔ x ∈ c.map Prod.fst` 且列表无重复；`monFinset_card` 给出 `(monFinset c).card = c.length`。
- **表公理检查（内核 `decide`）**：
  - `isMonoidTable mul one = assocCheck mul && leftIdCheck mul one && rightIdCheck mul one`；
  - `isGroupTable mul one = isMonoidTable mul one && invCheck mul one`（每个元素存在双边逆）；
  - `isMonoidTable_sound`、`isGroupTable_sound` 把布尔检查转成结合律、左/右单位元与双边逆；`isMonoidTable_of_isGroupTable`。
- **幺半群/群证书段**：
  - `monoidCertificate_check`、`mulTable_monoid_check`；`kind="group"` 时另有 `mulTable_group_check : isGroupTable mulTable one = true := by decide`；
  - `generatedClosure_card`、`generatedClosure_iff`（`MonClosure ... x ↔ x ∈ monFinset monoidCertificate`）；
  - `generatedSubmonoid_mul_mem`：列出集合对乘法封闭（幺半群与群都有）；
  - `kind="group"` 时另有 `generatedSubgroup_inv_mem`：每个列出元素在列表内有双边逆，来自 `groupCert_is_subgroup`（列出集合对乘法与双边逆封闭）。因此群表情形下列出集合**恰是生成子群**：它是包含生成元的子群，而任何包含生成元的子群都包含生成子幺半群（后者正是 `monFinset` 的成员刻画）。证明只用表的群公理：乘法封闭由 `evalMul_append` 得到，逆封闭用有限集上左乘映射的单射性 + 基数相等 + 左消去。
- **Python API**：`certify_finite_monoid(mul_table, generators, *, identity=0, generator_names=None, namespace=..., expected_size=None)`（校验结合律 + 左/右单位元，`kind="monoid"`）；`certify_finite_group(...)`（再校验每个元素有双边逆，`kind="group"`）。两者先归一化/校验表与生成元，BFS 后与朴素闭包不动点交叉核对，再调用 `verify_finite_monoid_certificate`；后者按证书的 `kind` 重查表公理，并核对四个证书条件。`cyclic_group_table(order)` 生成 `Z/order` 的加法表。
- **边界**：只处理由完整乘法表给出的有限幺半群/群；Python 端公理检查 `O(m³)`（结合律）与 `O(m²)`（单位元、逆），Lean 端 `decide` 在内核里做同样的有界检查。不提供从群表示/置换/矩阵自动生成乘法表，不证书化同态、商、轨道、Sylow 定理等进一步结论；群证书的“子群”结论依赖 `mulTable_group_check` 通过内核检查。

### 3. 新增 Python API 与用法

```python
from f2toy.certify import (
    certify_state_machine, verify_state_machine_certificate,
    render_state_machine_lean,
    certify_finite_group, certify_finite_monoid,
    verify_finite_monoid_certificate, render_finite_monoid_lean,
    render_generic_examples_lean, cyclic_group_table,
)

# 1) 有限状态机：3 个状态；advance 是 3-循环，reset 全部回到 0
machine = certify_state_machine(
    ((1, 2, 0), (0, 0, 0)), 0,
    transition_names=("advance", "reset"),
    namespace="F2ToyGenericCertificates.ThreeStateCounter",
)
# machine.entries == ((0, ()), (1, (0,)), (2, (0, 0)))
verify_state_machine_certificate(machine)
source = render_state_machine_lean(machine)   # 自包含 Lean：检查器 + 证书段

# 2) 有不可达状态的四状态机：可达集只有 {0, 1, 2}（状态 3 是固定陷阱）
trap = certify_state_machine(
    ((1, 2, 0, 3), (0, 0, 0, 3)), 0, expected_reachable_size=3
)

# 3) 空转移列表：状态数必须显式给出，可达集只有起点
empty = certify_state_machine([], 2, state_count=5)   # entries == ((2, ()),)

# 4) 有限群：Z/6 加法表（元素 0..5），生成元 2 和 3，闭包大小 6
group = certify_finite_group(cyclic_group_table(6), (2, 3), identity=0)
verify_finite_monoid_certificate(group)
source = render_finite_monoid_lean(group)
# Z/4 中由 2 生成的子群：entries == ((0, ()), (2, (0,))) ，大小 2
sub = certify_finite_group(cyclic_group_table(4), (2,), identity=0)

# 5) 一般有限幺半群：{0,1,2} 上 a*b = min(a+b, 2)，单位元 0，生成元 1
monoid = certify_finite_monoid(((0, 1, 2), (1, 2, 2), (2, 2, 2)), (1,))
# kind == "monoid"，entries == ((0, ()), (1, (0,)), (2, (0, 0)))
```

- `StateMachineCertificate` 字段：`state_count`、`transitions`（转移表元组）、`start`、`entries`、`transition_names`、`namespace`；属性 `elements`、`words`。`transition_names` 省略时默认 `t0, t1, ...`（需为合法 Lean 标识符且互异）。
- `FiniteMonoidCertificate` 字段：`mul_table`、`identity`、`generators`、`entries`、`generator_names`、`namespace`、`kind`（`"monoid"` / `"group"`）；属性 `elements`、`words`、`size`。`generator_names` 省略时默认 `g0, g1, ...`。
- 校验函数 `verify_state_machine_certificate(cert, transitions=None, start=None)`、`verify_finite_monoid_certificate(cert, mul_table=None, identity=None, generators=None)` 都支持用显式数据覆盖证书内保存的结构；失败一律抛 `CertificateError`。
- 渲染函数 `render_state_machine_lean(cert=None, *, include_checker=True)`（默认渲染第一个内置 FSM 例子）、`render_finite_monoid_lean(cert=None, *, include_checker=True)`（默认渲染第一个内置幺半群例子）、`render_generic_examples_lean(*, include_checker=True)`（通用检查器 + 全部 5 个内置例子）。检查器优先读 `lean/GenericCertificates.lean`，源码树缺失时回退到 `f2toy/_certificate_checker.py` 的 `GENERIC_CHECKER_SOURCE`（测试保证二者逐字符一致）。
- 别名：`build_state_machine_certificate = certify_state_machine`、`build_finite_monoid_certificate = certify_finite_monoid`、`build_finite_group_certificate = certify_finite_group`。这些 API 只从 `f2toy.certify` 导出（未改 `f2toy/__init__.py`）。

### 4. 内置泛化例子（`--generic` / `render_generic_examples_lean()`）

| 命名空间（`F2ToyGenericCertificates.Examples.` 下） | 类型 | 结构 | 生成元/转移 | 证书大小 |
|---|---|---|---|---|
| `ThreeStateCounter` | FSM | `n=3, start=0` | `advance = ![1,2,0]`, `reset = ![0,0,0]` | 3（全部可达） |
| `ThreeOfFourStates` | FSM | `n=4, start=0` | `advance = ![1,2,0,3]`, `reset = ![0,0,0,3]` | 3（状态 3 不可达，被排除） |
| `TruncatedAddition` | 幺半群 `kind="monoid"` | `m=3`，`a*b = min(a+b, 2)`，`one=0` | `succ = 1` | 3（非群） |
| `CyclicSix` | 群 `kind="group"` | `m=6`，`Z/6` 加法表，`one=0` | `two = 2`, `three = 3` | 6（全部） |
| `SymmetricThree` | 群 `kind="group"` | `m=6`，`S₃` 乘法表（非交换），`one=0` | `swap = 1`（换位 (1 2)），`cycle = 3`（3-循环 (0 1 2)） | 6（全部） |

`example_state_machines()` 与 `example_finite_monoids()` 每次调用都会重新构建、交叉核对并验证这些证书；`render_generic_examples_lean()` 输出通用检查器原文 + 5 个证书段（确定性，无时间戳）。

### 5. 命令行与重新生成 / 检查

```powershell
# 泛化例子（检查器 + 5 个证书段）整份输出到 stdout
python -m f2toy.certify --generic

# 写入临时文件并用 mathlib4 的 lake 检查
python -m f2toy.certify --generic --out $env:TEMP\GenericExamples.lean
cd C:\Users\李\Documents\deepseek-harness\default-workspace\lean\mathlib4
lake env lean $env:TEMP\GenericExamples.lean

# 单独检查通用检查器本身
lake env lean C:\Users\李\Documents\deepseek-harness\default-workspace\f2toy-model\lean\GenericCertificates.lean
```

- `--generic` 与 `--problem` 互斥（同时给出会报 argparse 错误）；`--generic --certificate-only` 只输出 5 个证书段（不含检查器定义）；`--out` 对两者都可用。不带 `--generic` 时 CLI 行为与 0.54.0 完全一致（默认仍是两个线性/仿射问题）。
- 任意自定义 FSM/群/幺半群证书通过 Python API 的 `certify_*` + `render_*_lean` 生成自包含 Lean 文件（检查器 + 证书段）；把多个证书段追加到同一文件时请传互不相同的 `namespace`，且检查器只放一份（`include_checker=False`）。

### 6. 测试与 Lean 实测证据（2026-12-20）

- `lake env lean lean/GenericCertificates.lean` → 退出码 0（约 7.5 秒，无输出）。检查器定义与可靠性定理全部通过内核。
- `python -m f2toy.certify --generic` 生成到临时文件后 `lake env lean` → 退出码 0（约 7.9 秒；同一文件内核检查通用检查器 + 2 个 FSM 段 + 3 个群/幺半群段，约 5×6 条定理）。
- 额外临时内核实测（未入库，由 API 生成后 `lake env lean`）：
  - 边界组合文件（空转移列表 `n=5, start=2`；4 状态双翻转机；`Z/4` 生成元 `1`；`Z/4` 生成元 `2` 的 2 元子群；`Z/3` 空生成元列表）→ 退出码 0（约 11 秒）；
  - 8 元非交换群 `D₄`（生成元 `r, s`，`kind="group"`）→ 退出码 0（约 12.5 秒），说明乘法表/公理检查可处理比内置 6 元例子更大的群。
- `#print axioms`（临时副本，对通用检查器 7 条定理 + 5 个内置例子段的 15 条定理，共 22 条）：只出现 `propext`、`Classical.choice`、`Quot.sound`（部分 `*_check` 定理只有 `propext` 或 `[propext, Quot.sound]`）；**没有** `sorryAx`、没有 `Lean.ofReduceBool`（`native_decide`），无新公理。
- `python -m unittest tests.test_certificates`：**50 tests, OK (skipped=2)**（旧测试全通过；默认跳过 2 个 Lean 集成测试）。
- `python -m unittest tests.test_certificates_generic`：**83 tests, OK (skipped=2)**（约 0.6 秒）；设 `F2TOY_RUN_LEAN=1` 后 **83 tests, OK**（约 23.4 秒，两个 Lean 集成测试分别内核检查 `render_generic_examples_lean()` 与「自定义 4 状态机 + 自定义 `Z/4` 子群」组合文件）。
- `python -m unittest discover -s tests`：**359 tests, OK (skipped=4)**（约 4.0 秒；276 个既有测试 + 83 个新增测试）；设 `F2TOY_RUN_LEAN=1` 后 **359 tests, OK**（约 54 秒，4 个 Lean 集成测试全跑）。
- `python -m ruff check f2toy/certify.py f2toy/_certificate_checker.py tests/test_certificates_generic.py tests/test_certificates.py` → `All checks passed!`；`python -m mypy f2toy/certify.py f2toy/_certificate_checker.py` → `Success: no issues found in 2 source files`。
- 新增测试覆盖：
  - FSM：3 状态计数器、4 状态含不可达陷阱、双翻转 4 状态全可达、重复生成元、非 0 起点、空转移列表（含 `state_count` 必填/起点越界）、`expected_reachable_size`、转移名/命名空间校验、各类非法输入（状态数/长度/越界/非整数/非序列/起点）；校验失败场景（空、错词、越界/负/布尔/非序列下标、重复状态、缺起点、不封闭、越界状态、错误显式转移/起点/状态数）；
  - FSM 渲染：内容与定理、`include_checker=False`、不可达状态不渲染、自定义名字/命名空间、缺省转移名、坏命名空间、内嵌回退、检查器无禁用构造且关键定理齐全、线性检查器与 `CertificateChecker.lean` 未受影响；
  - 有限幺半群/群：`Z/6` 双生成元、`Z/4` 真子群、`S₃` 非交换与生成、截断加法（幺半群非群）、空生成元列表、`expected_size`；非结合表、左右单位元失败、表形状/元素/单位元/生成元/名字/命名空间非法；校验失败场景（空、错词、坏下标、非序列、重复、缺单位元、不封闭、越界元素、错误覆盖数据、伪造 `kind="group"` 的非群表/非结合表、手写无名字证书）；渲染内容（monoid 无群公理定理、group 含群公理与子群定理、`include_checker=False`、坏证书/坏 `kind`/坏名字、内嵌回退）；
  - 内置例子、`render_generic_examples_lean()`、CLI `--generic`（stdout、`--certificate-only`、`--out`、与 `--problem` 互斥）、默认 CLI 仍是线性管线、可选 Lean 集成。

### 7. 信任边界与边界说明

- **信任边界不变**：Python 只提供候选列表 + 见证词 + 具体转移表/乘法表/起点/单位元/生成元；数学结论由 Lean 一般定理（`checkSM_sound`、`checkMon_sound`、`stateFinset_card`、`monFinset_card`、`isMonoidTable_sound`、`isGroupTable_sound`、`groupCert_is_subgroup`）与具体 `by decide` 检查共同给出。若列表/词/表/公理任何一项不对，`decide` 失败或类型检查不通过。
- **证书仍是 Lean 源码字面量**，不是外部 JSON；没有单独的校验可执行文件。
- **内核归约规模边界**：`by decide` 在内核里完整归约词求值、重复性、封闭性检查（FSM 为 `O(|c|·k)` 次转移查找，乘法表证书另加 `O(m³)` 结合律检查）；状态/元素很多、转移表很大或群表很大时会明显变慢甚至不实用（实测 6 元 S₃ 全文件约 7.9 秒、8 元 D₄ 约 12.5 秒）。
- **FSM 的 `Fin n` 状态必须连续编号 `0..n-1`**；不接受稀疏或符号状态名（可在 Python 端自行编号，证书里是 `Fin n` 数字）。**有限群/幺半群必须给出完整乘法表**，没有从置换/矩阵/生成元关系自动建表的功能。
- **只证明闭包与基数（以及群公理/子群封闭性）**：不证书化 FSM 的语言等价性/最小化、群同构分类、同态、群作用、Sylow 等进一步性质；这些可在现有证书之上另建 Lean 定理。
- **空结构约定**：FSM 至少 1 个状态（`state_count ≥ 1`）；空转移列表只可达起点。幺半群/群表至少 1 个元素；空生成元列表只生成单位元。
- **既有线性管线零改动**：`f2toy.finite`、`CertificateChecker.lean`、`FiniteCertificates.lean`、`tests/test_certificates.py` 均未改；`build_certificate`、`verify_certificate`、`render_lean`、`render_examples_lean` 与默认 CLI 行为不变。本文档前文中“只处理 F₂ 线性映射”等旧边界描述只适用于线性/仿射管线，泛化管线见本节。
- **内嵌副本同步**：`f2toy/_certificate_checker.py` 里 `GENERIC_CHECKER_SOURCE = repr(lean/GenericCertificates.lean 原文)`；`tests/test_certificates_generic.py` 断言二者文本一致。若后续修改 `lean/GenericCertificates.lean`，需同步重写该常量（例如重新生成文件末尾的 `GENERIC_CHECKER_SOURCE` 赋值）。

### 8. 交给 lead 的集成事项（泛化证书）

- **本次改动文件**（都在任务允许范围内）：`f2toy/certify.py`、`f2toy/_certificate_checker.py`、`lean/GenericCertificates.lean`（新增）、`tests/test_certificates_generic.py`（新增）、`CERTIFICATES.md`。**未改**版本号、`CHANGELOG.md`、`lean/lakefile.toml`、`lean/F2ToyAll.lean`、`README.md`、`lean/README.md`、`LEAN_MODULE_MAP.md`、`f2toy/__init__.py`、`lean/CertificateChecker.lean`、`lean/FiniteCertificates.lean`、`tests/test_certificates.py`。
- **`lean/lakefile.toml`**：需要 lead 加 target（`GenericCertificates.lean` 目前不在任何 target 里，直接 `lake build` 不会编译它，但 `lake env lean <path>` 可单独检查）：
  ```toml
  [[lean_lib]]
  name = "GenericCertificates"
  allowNonModules = true
  ```
  并酌情把 `"GenericCertificates"` 加进 `defaultTargets`；若希望统一入口同时导入，可在 `lean/F2ToyAll.lean` 加 `import GenericCertificates`（该文件当前只 import 12 个核心模块，不含 `CertificateChecker`/`FiniteCertificates`，由 lead 决定是否纳入）。
- **不要在同一模块同时 `import GenericCertificates` 和把 `render_generic_examples_lean()` 整份（含内嵌检查器）写入同一文件**，否则会重复声明 `F2ToyGenericCertificates` 下的名字。两种用法二选一：(a) 生成文件自包含、单独 `lake env lean`；(b) 文件里只写一份检查器或 `import GenericCertificates`，再追加 `render_*_lean(cert, include_checker=False)` 的证书段（各段 `namespace` 必须互不相同）。
- **文档合并**：`README.md`、`lean/README.md`、`LEAN_MODULE_MAP.md` 需要补 `GenericCertificates.lean` 条目与新 API（`certify_state_machine`、`certify_finite_monoid`、`certify_finite_group`、`render_generic_examples_lean`、CLI `--generic`），并把证书测试描述更新为「`tests/test_certificates.py` 50 个 + `tests/test_certificates_generic.py` 83 个」；`CHANGELOG.md`、版本号（如 0.54.0 → 0.55.0）、`AXIOMS.md`/`PROOF_LEDGER.md`/`FINAL_AUDIT.md` 由 lead 统一更新（新定理仍只依赖 Lean 标准三公理，无 `sorry`/`native_decide`/新公理）。
- **打包**：`MANIFEST.in` 已有 `recursive-include lean *.lean *.md *.toml *.json`，新 Lean 文件会自动进 sdist；wheel 不含 `lean/`，由 `GENERIC_CHECKER_SOURCE` 内嵌回退覆盖。可在 `f2toy/__init__.py` 导出新 API、或加 console script（当前未做，非必需）。
- **测试建议**：合入后跑 `python -m unittest discover -s tests`（默认应 359 tests OK / skipped=4，若其他分支新增测试数会更多）；设 `F2TOY_RUN_LEAN=1` 且 `lake` 在 PATH 时跑全量 Lean 集成（约 1 分钟）；另外单独 `lake env lean lean/GenericCertificates.lean`。

## 置换生成元构造有限群证书（新增，2026-12-20）

本节补上 0.55.0「只接受现成乘法表、不能从置换生成元自动建表」的边界。新增一条从**置换生成元**到**有限群乘法表 + 见证词 + 内核检查证书**的完整 Python → Lean 流水线；通用表检查器 `lean/GenericCertificates.lean` 未改动，仍负责 `checkMon` / `isGroupTable` / `groupCert_is_subgroup`，置换部分以新的扩展段 `PERMUTATION_CHECKER_SOURCE`（命名空间 `F2ToyPermutationCertificates`）叠加在同一文件里，不新增公理。

### 1. Python API 与约定

```python
from f2toy.certify import (
    compose_permutations, permutation_group,
    certify_permutation_group, verify_permutation_certificate,
    render_permutation_group_lean, render_permutation_examples_lean,
    example_permutation_groups,
    build_permutation_group_certificate,          # = certify_permutation_group
    PermutationGroup, PermutationGroupCertificate, DEFAULT_PERMUTATION_NAMESPACE,
    PERMUTATION_CHECKER_SOURCE,
)

# S_3：3 次对称群，(1,2,0) 是 3-循环，(1,0,2) 是换位；复合约定 (p ∘ q)(i) = p[q[i]]
cert = certify_permutation_group(
    3, [(1, 2, 0), (1, 0, 2)],
    generator_names=("cycle", "swap"),
    namespace="F2ToyPermutationCertificates.Examples.SymmetricThree",
    expected_size=6,                    # 可选：断言生成子群的阶
)
cert.size, cert.degree                  # 6, 3
cert.elements[0], cert.elements[1]      # (0,1,2)（单位元在前），其余按字典序
cert.words                              # 与 elements 对齐的见证词
cert.generator_elements                 # 生成元在乘法表中的下标 (3, 2)
cert.table_certificate                  # kind="group" 的 FiniteMonoidCertificate
verify_permutation_certificate(cert)    # 幂等；坏数据抛 CertificateError
source = render_permutation_group_lean(cert)   # 自包含 Lean：通用检查器 + 扩展 + 证书段

# Z/6：6 点上的 6-循环
c6 = certify_permutation_group(6, [(1, 2, 3, 4, 5, 0)], generator_names=("shift",))

# 置换/复合校验与纯表构造（不生成 Lean 证书）
compose_permutations((1, 2, 0), (1, 0, 2))    # (2, 1, 0)
group = permutation_group(4, [(1, 2, 3, 0)], expected_size=4)   # S_4 中的 4 阶循环子群
group.mul_table, group.entries, group.generator_elements
trivial = permutation_group(4, [])             # 空生成元列表：1 元群，表 [[0]]
```

- **置换表示**：`degree` 为正整数 `n`；置换是 `0..n-1` 的排列，以单行记号元组 `(p(0), ..., p(n-1))` 给出。`_normalize_permutation` 逐项校验：必须是序列（拒绝 `str`/`bytes`）、长度恰为 `n`、每项是真正整数（拒绝 `bool`、浮点）且在 `0..n-1` 内、各项互异。`generators` 可为空、可重复；空列表生成平凡群。
- **复合约定**：`compose_permutations(left, right)` 返回 `left ∘ right`，即 `(left ∘ right)(i) = left[right[i]]`（`right` 先作用），两边都先校验为同阶置换。这与 `_symmetric_three_table` 及 Lean `comp p q i = p (q i)` 一致。见证词 `[g₁, …, gₖ]` 表示 `gen[g₁] ∘ (… ∘ (gen[gₖ] ∘ id))`（首字母最后作用），与线性/幺半群证书的 `evalMul` 约定一致。
- **`PermutationGroup`**（冻结 dataclass）字段：`degree`、`generators`（校验后的生成元元组）、`elements`（单位元在首位，其余按字典序）、`words`、`mul_table`（`mul_table[a][b]` 是 `elements[a] ∘ elements[b]` 的下标）、`generator_elements`；属性 `identity`（恒为 0）、`size`、`entries`（`(permutation, word)` 对）。
- **`PermutationGroupCertificate`**（冻结 dataclass）字段：`group: PermutationGroup` 与 `table_certificate: FiniteMonoidCertificate`；属性 `degree`、`size`、`generators`、`elements`、`words`、`entries`、`mul_table`、`generator_elements`、`identity`、`generator_names`、`namespace`（后两者取自表证书）。
- **`certify_permutation_group(degree, generators, *, generator_names=None, namespace=DEFAULT_PERMUTATION_NAMESPACE, expected_size=None)`**：
  1. 校验阶、置换、生成元名字（默认 `g0, g1, ...`，合法 Lean 标识符且互异）与命名空间；
  2. `permutation_group` 从单位置换出发按生成元**左乘**做 BFS，新置换记下见证词 `(index,) + words[current]`；
  3. 交叉核对：BFS 闭包必须等于朴素**左乘**不动点闭包，也必须等于朴素**右乘**不动点闭包；每个 `(置换,词)` 用 `compose_permutations` 直接求值核对；逐格核对 `elements[mul_table[a][b]] = elements[a] ∘ elements[b]`；核对 `0` 行为双单位元；每个元素的逆置换在集合中且表中双边逆成立；`expected_size` 若给出则核对阶；
  4. 用 `certify_finite_group(mul_table, generator_elements, identity=0, generator_names=..., namespace=..., expected_size=size)` 构造并校验表证书（`kind="group"`，复用既有 Python 群公理检查与 BFS 交叉核对）；
  5. 调 `verify_permutation_certificate` 再核对一遍后返回。
- **`verify_permutation_certificate(certificate, degree=None, generators=None)`**：可显式覆盖阶/生成元。它按解析后的生成元重建期望的 `PermutationGroup`，逐项比对 `degree/generators/elements/words/mul_table/generator_elements`；再检查表证书 `kind="group"`、`identity=0`、表与生成元下标一致，调用 `verify_finite_monoid_certificate`、校验生成元名/命名空间，最后把每条表证书见证词用**置换复合**独立求值，要求等于对应 `elements[element]` 且全部元素恰好出现一次。任何不一致抛 `CertificateError`。
- **渲染**：`render_permutation_group_lean(cert=None, *, include_checker=True)`（默认渲染第一个内置例子 `CyclicSix`）；`include_checker=False` 只输出证书段（要求目标文件已有通用检查器 + 扩展）。`render_permutation_examples_lean(*, include_checker=True)` 输出检查器 + 扩展 + 3 个内置例子，正是 `lean/PermutationCertificates.lean` 的内容（测试逐字节同步）。

### 2. Lean 侧检查与结论

生成文件由三段组成：`lean/GenericCertificates.lean` 原文 → `PERMUTATION_CHECKER_SOURCE`（`namespace F2ToyPermutationCertificates`）→ 具体证书段（如 `F2ToyPermutationCertificates.Examples.SymmetricThree`，段内 `open F2ToyGenericCertificates` 与 `open F2ToyPermutationCertificates`）。

扩展段内容（全部 `decide`/`rfl`，无 `native_decide`/`sorry`/`admit`/新公理）：

- `abbrev Perm n := Fin n → Fin n`；`permEq`（逐点布尔相等，`permEq_iff`）、`comp p q i = p (q i)`、`idPerm`、`nodupPerm`（`nodupPerm_iff`）、`evalPerm`、`inductive PermClosure (genPerms : Fin k → Perm n)`（单位元 + 对每个生成元左复合封闭）、`evalPerm_mem`。
- `checkPermRealization mul one gens genPerms elems`：`elems one = idPerm`；`∀ a b, elems (mul a b) = comp (elems a) (elems b)`；`∀ g, elems (gens.get g) = genPerms g`；`checkPermElems`：`elems a` 两两不同（`nodupPerm`）且每个 `elems a` 是 `Fin n` 上的双射（像列表 `nodupFin`，有限自映射单射即双射）。`checkPermRealization_parts` 把这些布尔条件拆成命题。
- `permClosure_iff_of_cert`：由 `checkMon mul one c = true`、`isGroupTable mul one = true` 与 `checkPermRealization ... = true` 推出
  `(∀ p, PermClosure genPerms p ↔ ∃ x ∈ c.map Prod.fst, elems x = p) ∧ (∀ x, MonClosure mul one gens x ↔ x ∈ c.map Prod.fst) ∧ ((List.finRange m).map elems).Nodup`。
  证明：生成方向对 `PermClosure` 归纳，用 `elems` 保乘法、`gens` 对应 `genPerms` 与 `checkMonClosed`；反向用表证书的见证词 `evalMul`，由 `evalPerm_of_evalMul`（对词归纳）得到 `elems (evalMul ... w) = evalPerm genPerms w`，再用 `evalPerm_mem`。

每个具体证书段包含：`N`（置换阶）、`M`（群阶）、`mulTable : MulTable M`、`one : Fin M := 0`、每个生成元表下标 `def <name> : Fin M := ...`、`abbrev generators : List (Fin M)`、`def permGenerators : Fin generators.length → Perm N`（生成元置换的向量字面量）、`def elemPerm : Fin M → Perm N`（每个表元素对应的置换，向量字面量）、`def monoidCertificate : MonCert generators`，以及定理：

- `monoidCertificate_check : checkMon mulTable one monoidCertificate = true := by decide`
- `mulTable_group_check : isGroupTable mulTable one = true := by decide`
- `permRealization_check : checkPermRealization mulTable one generators permGenerators elemPerm = true := by decide`
- `generatedClosure_card : (monFinset monoidCertificate).card = M`
- `generatedClosure_iff (x : Fin M) : MonClosure mulTable one generators x ↔ x ∈ monFinset monoidCertificate`
- `generatedSubmonoid_mul_mem {x y} (hx) (hy) : mulTable x y ∈ monFinset monoidCertificate`
- `generatedSubgroup_inv_mem {x} (hx) : ∃ y ∈ monFinset monoidCertificate, mulTable x y = one ∧ mulTable y x = one`
- `permClosure_iff (p : Perm N) : PermClosure permGenerators p ↔ ∃ x : Fin M, x ∈ monFinset monoidCertificate ∧ elemPerm x = p`

因此内核不只验证了一个抽象群表，还验证了这些置换确实是 `Fin N` 上的互异双射、乘法表逐格等于真实置换复合、生成元对得上，并给出「真正由给定置换生成的那些置换 = 表中 0..M-1 所实现的置换」的成员刻画（配合 `generatedClosure_card` 得到阶为 `M`）。

### 3. 内置置换群例子与 CLI

| 命名空间（`F2ToyPermutationCertificates.Examples.`） | 置换阶 `N` | 群阶 `M` | 生成元（名字 → 置换） |
|---|---|---|---|
| `CyclicSix` | 6 | 6 | `shift` → `(1,2,3,4,5,0)`（6-循环，`Z/6`） |
| `SymmetricThree` | 3 | 6 | `cycle` → `(1,2,0)`，`swap` → `(1,0,2)`（`S_3`，非交换） |
| `DihedralFour` | 4 | 8 | `rotation` → `(1,2,3,0)`，`reflection` → `(1,0,3,2)`（`D_4`，8 元非交换） |

```powershell
python -m f2toy.certify --permutation                                   # 检查器+扩展+3 段到 stdout
python -m f2toy.certify --permutation --out lean/PermutationCertificates.lean
python -m f2toy.certify --permutation --certificate-only                # 只输出 3 个证书段
```

`--permutation` 与 `--problem`（非 `all`）、`--generic` 互斥；不带 `--permutation` 时 CLI 行为与 0.55.0 完全一致。自定义置换群用 Python API `certify_permutation_group` + `render_permutation_group_lean(cert, include_checker=False)` 追加到已有「检查器 + 扩展」的文件（命名空间须互不相同；检查器与扩展只放一份，或直接 `render_permutation_group_lean(cert)` 自包含）。

### 4. 测试与 Lean 实测证据（2026-12-20）

- `python -m unittest tests.test_certificates_permutation`：**27 tests, OK (skipped=2)**（默认跳过 2 个 Lean 集成测试，约 0.9 秒）；设 `F2TOY_RUN_LEAN=1` 后 **27 tests, OK**（约 17.9 秒；两个集成测试分别编译 `render_permutation_examples_lean()`（3 个例子）和「3 个例子 + 自定义空生成元 4 元平凡群 + 自定义 `S_4` 中 4 阶循环子群」组合文件）。
- 既有证书测试保持兼容：`python -m unittest tests.test_certificates tests.test_certificates_generic` → **133 tests, OK (skipped=4)**（50 + 83 不变）。
- 全量默认测试 `python -m unittest discover -s tests`：**386 tests, OK (skipped=6)**（约 4.1 秒；359 既有 + 27 新增）。
- `lake env lean lean/PermutationCertificates.lean` → 退出码 0（约 8.4 秒，无输出；通用检查器 + 置换扩展 + `CyclicSix` / `SymmetricThree` / `DihedralFour` 三段全部通过内核，无 `native_decide`/`sorry`/新公理）。
- 额外临时内核实测（未入库，由 API 生成后 `lake env lean`）：
  - 平凡群（`degree=4, generators=[]`，`permGenerators : Fin 0 → Perm 4 := ![]`）+ `S_4` 中 4 阶循环子群（生成元 `(1,2,3,0)`）→ 退出码 0（约 7.8 秒）；
  - `A_4`（`degree=4`，生成元 `(1,2,0,3)` 与 `(1,0,3,2)`，12 元）→ 退出码 0（约 10.6 秒）；
  - `S_4`（24 元，生成元 `(1,2,3,0)` 与 `(1,0,2,3)`）：Python 端构造/校验正常（`permutation_group(4, ...)` 阶 24）；但 Lean 端 `mulTable_group_check` 的 `by decide`（`isGroupTable` 的 `24³` 次表比较）超过默认 200000 heartbeats 超时，把该定理 `maxHeartbeats` 提到 2000000 后 10 分钟仍未完成，已终止。**24 元及以上置换群的 Lean 内核 `decide` 目前不实用**；`S_3`/`D_4`/`A_4` 及以下规模可编译。
- `python -m ruff check f2toy/certify.py tests/test_certificates_permutation.py` → `All checks passed!`；`python -m mypy f2toy/certify.py` → `Success: no issues found in 1 source file`。
- 新增测试覆盖：复合约定与非交换性、复合非法输入；`Z/6` 循环群的元素/词/加法表；`S_3` 结构（生成元下标、非交换表、表证书字段、暴力枚举一致）；`S_4`（24 元）与 `A_4`（12 元，含于是 `S_4` 子群）；真子群（单换位 2 元）、重复生成元、空生成元平凡群（任意阶）、单位元生成元、`degree=1`；默认名字/命名空间、别名、`expected_size` 正反例；非法阶/生成元（长度、越界、重复、非整数、`bool`、`float`、字符串、非序列）、非法名字/命名空间；校验器幂等、覆盖正确/错误生成元，以及篡改 `elements`/`words`/`mul_table`/`generator_elements`/`degree`/`generators`、表证书 `kind`/`identity`/表/生成元下标/空值/坏词/缺条目/重复条目/错位词/坏名字/坏命名空间、手拼不一致证书等全部拒绝；渲染内容与关键定理、`include_checker=False`、默认例子、无源码树时回退内嵌检查器、坏证书拒绝渲染；内置 3 例与 `render_permutation_examples_lean`、与 `lean/PermutationCertificates.lean` 逐字节同步、扩展段无禁用构造；CLI `--permutation` stdout / `--certificate-only --out` / 参数冲突 / 默认与 `--generic` 行为不变；可选 Lean 集成。

### 5. 边界说明

- **仅限有限置换群**：输入是 `0..n-1` 上的置换生成元；不处理抽象群表示、矩阵群、群同态/同构分类、正规子群/商群、Sylow 定理、轨道/稳定化子等进一步结论，也不构造陪集表。
- **Python 端规模**：`permutation_group` 的 BFS 与逐格产品核对约 `O(|G|² · n)`，纯 Python 可轻松处理 `S_4`（24 元）及更大；`certify_finite_group` 的群公理检查为 `O(|G|³)`，`verify_permutation_certificate` 还会重建一次闭包；很大群请直接用 `permutation_group` 或只对需要的子群生成证书。
- **Lean 端内核归约边界**：每个具体段用 `by decide` 在核内做 `checkMon`、`isGroupTable`（`O(M³)`）与 `checkPermRealization`（`O(M²·n + M·n²)`）。实测 ≤12 元（`S_3`、`D_4`、`A_4`、`Z/6` 等）整份文件约 8–11 秒；`S_4`（24 元）`isGroupTable` 已超默认 heartbeats 且实测不实用。更大群需要优化 Lean 检查器（如用群表逐个右平移验证替代三重结合律枚举）或分块证书，本次未做。
- **信任边界**：Python 提供置换生成元、`elemPerm` 列表、表与见证词；Lean 内核独立验证表证书、群公理以及 `elemPerm` 确实是表到置换复合的互异双射实现，并由 `permClosure_iff_of_cert` 给出生成闭包刻画。Python 端的 BFS/交叉核对只是构造与早筛，不是可信性来源。
- **扩展段不是独立检查器文件**：`PERMUTATION_CHECKER_SOURCE` 定义在 `f2toy/certify.py` 中并依赖前面的通用检查器定义；`lean/PermutationCertificates.lean` 是「通用检查器原文 + 扩展 + 3 个例子」的生成文件（类似 `lean/FiniteCertificates.lean`），测试保证与 `render_permutation_examples_lean()` 逐字节一致。未改 `f2toy/_certificate_checker.py`（通用检查器内嵌回退仍由 `GENERIC_CHECKER_SOURCE` 提供；置换扩展来自 `certify.py` 自身，wheel 也可渲染）。
- **渲染同步**：修改 `PERMUTATION_CHECKER_SOURCE` 或内置例子后须重跑 `python -m f2toy.certify --permutation --out lean/PermutationCertificates.lean` 并重跑 Lean 编译。

### 6. 交给 lead 的集成事项（置换群证书）

- **本次改动文件**（均在允许范围内）：`f2toy/certify.py`、`tests/test_certificates_permutation.py`（新增）、`lean/PermutationCertificates.lean`（新增生成文件）、`CERTIFICATES.md`。**未改**版本号、`CHANGELOG.md`、`lean/lakefile.toml`、`lean/F2ToyAll.lean`、`lean/GenericCertificates.lean`、`f2toy/_certificate_checker.py`、`f2toy/__init__.py`、其他测试或文档。（工作区中 `lean/FrobeniusLiftMembership.lean`、`lean/QuadraticCharacterSums.lean` 的改动来自其他队友，与本任务无关。）
- **`lean/lakefile.toml`**（可选，由 lead 决定）：如需让 `lake build` 覆盖本文件，可加
  ```toml
  [[lean_lib]]
  name = "PermutationCertificates"
  allowNonModules = true
  ```
  并酌情加入 `defaultTargets`。不加也能用 `lake env lean lean/PermutationCertificates.lean` 单独检查（本机实测通过）。
- **不要重复声明**：`lean/PermutationCertificates.lean` 已内嵌通用检查器 + 扩展；若在别的模块 `import GenericCertificates`，只追加 `render_permutation_group_lean(cert, include_checker=False)` 的证书段，不要再写一份 `PERMUTATION_CHECKER_SOURCE` / `GenericCertificates` 源码。`F2ToyAll.lean` 目前不含 `GenericCertificates`，若纳入请同时考虑是否纳入本文件。
- **文档合并**：`README.md`、`lean/README.md`、`LEAN_MODULE_MAP.md` 可补 `lean/PermutationCertificates.lean` 与 API（`certify_permutation_group`、`permutation_group`、`render_permutation_group_lean`、`render_permutation_examples_lean`、`example_permutation_groups`、CLI `--permutation`），证书测试数更新为「`test_certificates.py` 50 + `test_certificates_generic.py` 83 + `test_certificates_permutation.py` 27」；`CHANGELOG.md`、版本号、`AXIOMS.md`/`PROOF_LEDGER.md`/`FINAL_AUDIT.md` 由 lead 统一更新（新定理只依赖 Lean 标准公理 `propext`/`Classical.choice`/`Quot.sound`，无 `sorry`/`native_decide`/新公理；未单独对置换段跑 `#print axioms`，但源码中无禁用构造，测试有静态断言）。
- **打包**：`MANIFEST.in` 的 `recursive-include lean *.lean *.md *.toml *.json` 会自动包含新 Lean 文件；wheel 不依赖 `lean/` 文件，因为通用检查器有内嵌回退且扩展段在 `certify.py` 里。可选：在 `f2toy/__init__.py` 导出新 API 或加 console script（本次未做）。
- **测试建议**：合入后跑 `python -m unittest discover -s tests`（应 386 tests OK / skipped=6），设 `F2TOY_RUN_LEAN=1` 且 PATH 含 Lean bin 时跑 `python -m unittest tests.test_certificates_permutation`（27 OK，约 18 秒）；单独 `lake env lean lean/PermutationCertificates.lean`（约 8.4 秒）。
