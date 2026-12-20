# Lean 形式化

本目录是一个独立的 Lake 包：`lean-toolchain` 固定 Lean `4.36.0`，`lakefile.toml` + `lake-manifest.json` 固定 mathlib4 `v4.36.0`（`rev fc4f59e577feb1a4956671bc04ac18aaaf8cd842`）及其 8 个依赖。核心 17 个数学模块（另有统一入口与证书检查器/生成文件）都没有 `sorry`/`admit`/`axiom`，也没有用 `native_decide`；不新增公理。

## `F2Toy.lean` — 有限层核心

- 状态空间 `State = Fin 6 → Bool`；反序 `rho`、复制映射 `mu`；
- 六个正常形映射 `sixMap : Fin 6 → State → State`；
- `six_closed`（闭包）、`six_distinct`（互异）；
- `word_into_six` / `six_into_word`（任意 `rho, mu` 词恰落到这六个映射）；
- 总结定理 `finite_layer_exactly_six`；
- `six_idempotent_iff`：幂等元恰为 `id`（索引 0）与 `mu²`（索引 4）；
- `six_unit_iff`：单位恰为 `id`（0）与 `rho`（1），配合 `rho_involution` 得单位群为 `C₂`；
- `affineMap`、`affine_distinct`、`affine_closed`、`affineMap_eq_translation_comp`、`affine_monoid_exactly_384`：由所有平移与 `L` 生成的仿射幺半群恰是 `{x ↦ sixMap k x ⊕ c}`，参数唯一，共 `6 × 64 = 384` 个元素。

这对应 [CONJECTURES.md](../CONJECTURES.md) 第 5 条与 [NOTES.md](../NOTES.md)「仿射层的闭包」。`PROOF_LEDGER.md` 有限层一行中“幂等元/可逆元分类、仿射闭包大小 384”有 Lean 覆盖；“Frobenius 不属于 L”现已由 `FrobeniusNotInL.lean` 形式化。

## `Frobenius.lean` — 有限域 Frobenius（CONJECTURES 第 19 条）

- `frobenius_order (d) [NeZero d]`：在 Mathlib 的 `GaloisField 2 d`（即 \(\mathbb F_{2^d}\)）上，Frobenius \(x \mapsto x^2\) 的阶恰为 `d`；
- `frobenius_iterate_apply`：第 `k` 次迭代是 \(x \mapsto x^{2^k}\)；
- `frobenius_fixed_card (d k) [NeZero d]`：`x ↦ x^{2^k}` 的固定点数为 \(2^{\gcd(d,k)}\)。证明走“0 加上单位群的 `n`-挠元”，用 Mathlib 的循环单位群与 `IsCyclic.card_powMonoidHom_ker`。
- `frobenius_fixed_eq_zero_or_one`：`x ↦ x^2` 的固定点恰为 0 和 1；证明直接用域中 `x * (x - 1) = 0`。

## `NumberTheory.lean` — 数论入口（6 个 theorem）

- `fermat_little`：`ZMod p` 中 `a ^ p = a`；
- `fermat_little_nat`：`a ^ p ≡ a [MOD p]`；
- `euler_totient`：互素时 `a ^ φ n ≡ 1 [MOD n]`；
- `wilson`：素数 `p` 时 `(p - 1)! = -1`（在 `ZMod p` 中）；
- `euler_criterion`：`a : ZMod p` 非零时，`a` 是平方 iff `a ^ (p / 2) = 1`；
- `card_squares_units`：奇素数 `p` 下，单位群中恰有 `(p - 1) / 2` 个元素是单位的平方（用循环单位群的平方映射像大小计数）。

前五个是 Mathlib 已有经典数论定理的**命名包装与证明入口**，不是新数论成果；最后一个 `card_squares_units` 用循环单位群的平方映射像大小计数，是对有限域单位群平方剩余数量的一个直接形式化。它们一起让 f2toy 有一个经 Lean 内核检查的数论层。

## `FrobeniusFixedField.lean` — 固定子域（13 个 theorem/lemma）

- `frobeniusFixedSubfield d`：`{x : GaloisField 2 d | x^2 = x}` 作为 `Subfield`；
- `frobeniusFixedSubfield_eq_zero_or_one`、`frobeniusFixedSubfield_eq_bot`：固定子域恰为素子域 `⊥`；
- `frobeniusFixedSubfield_card`：基数为 2；`..._card_eq_frobenius_fixed_card` 与 `frobenius_fixed_card d 1` 相接；
- 显式闭包引理：加法、乘法、负元、逆元、0、1。

## `QuadraticResidues.lean` — 二次剩余计数（5 个 theorem）

- `card_squares_zmod`：奇素数 `p` 下，`ZMod p` 中平方数（含 0）恰有 `(p+1)/2` 个；
- `card_nonsquares_zmod`：非平方数恰有 `(p-1)/2` 个；
- `isSquare_neg_one_iff_mod_four` / `isSquare_neg_one_iff_mod_four_eq_one`：`-1` 是平方 iff `p % 4 ≠ 3`（等价地 `p % 4 = 1`）；
- `card_squares_units'`：单位平方计数的本地重述。

## `WilsonGeneral.lean` — 广义 Wilson（10 个 theorem）

- **主定理** `prod_univ_units_zmod_prime_pow_eq_neg_one`：奇素数 `p`、`k ≥ 1` 时，`ZMod (p^k)` 所有单位之积为 `-1`（Mathlib 直接覆盖 `k=1`，`k≥2` 是这里的新形式化）；
- `sq_eq_one_iff_zmod_prime_pow`：`x^2 = 1` 在 `ZMod (p^k)` 中当且仅当 `x = ±1`；
- 单位群对合计数 `card_sq_eq_one_units_zmod_prime_pow`、环中乘积版本和 `k=2` 显式推论；
- 研究记录见 [WILSON_RESEARCH.md](../WILSON_RESEARCH.md)。

## `WilsonTwo.lean` — 模 \(2^k\) 单位群乘积（15 个 theorem）

- `prod_univ_units_zmod_two_pow`：\(k\le2\) 时所有单位之积为 `-1`，\(k\ge3\) 时为 `1`；
- `sq_eq_one_iff_zmod_two_pow` / `sq_eq_one_iff_units_zmod_two_pow`：\(k\ge3\) 时 `x^2 = 1` 的四个解（`±1`、`±1 + 2^(k-1)`）；
- `card_sq_eq_one_units_zmod_two_pow`：对合单位恰有 4 个；以及环内乘积版本和 \(k=1,2\) 的具体情形。

## `FrobeniusNotInL.lean` — Frobenius 不属于 \(L\)（28 个 theorem/lemma）

- 对任意双射 \(e : \text{State} \simeq \mathrm{GaloisField}\ 2\ 6\)，传输后的 Frobenius \(e^{-1}\circ(\cdot^2)\circ e\) 都不是六个 `sixMap k` 之一；
- `frobenius_not_mem_transferred_sixMap` 与 `frobenius_transfer_not_inL`：对应的 Frobenius 不属于由 `rho,mu` 生成的线性幺半群 \(L\)；
- `frobEquiv_order`：\(\mathbb F_{64}\) 上 Frobenius 的阶为 6；
- 证明用阶与共轭：Frobenius 阶为 6，故共轭后平方不为 `id`；而 \(L\) 的六个映射中只有 `id` 和 `rho` 是双射，且两者平方均为 `id`，矛盾。研究记录见 [FROBENIUS_NOT_IN_L_RESEARCH.md](../FROBENIUS_NOT_IN_L_RESEARCH.md)。

## `WilsonComposite.lean` — 广义 Wilson 全分类（23 个 theorem）

- `WilsonNegOneModuli n`: `n = 1 ∨ n = 2 ∨ n = 4 ∨ ∃ p k, p.Prime ∧ p ≠ 2 ∧ 1 ≤ k ∧ (n = p^k ∨ n = 2*p^k)`；
- `prod_univ_units_zmod_classification_of_pos`：`n ≥ 1` 时，单位乘积为 `-1` 当且仅当 `n` 在上述例外列表，否则为 `1`；
- 环内版本 `prod_univ_units_coe_zmod_eq_neg_one_iff_of_pos`；
- 关键引理：两个互异非平凡对合使全群乘积为 1、互素合数模的 CRT 乘积、`2 * 奇数` 情形、奇素数幂、`2^k (k≥3)`；
- 边界：`n=0` 不纳入；`n=1,2` 中 `-1=1`，分类仍一致。研究记录见 [WILSON_COMPOSITE_RESEARCH.md](../WILSON_COMPOSITE_RESEARCH.md)。

## `FrobeniusFixedFieldK.lean` — 一般 \(k\) 的固定子域（14 个 theorem/lemma）

- `frobeniusFixedSubfieldK d k`：\(\{x : \mathbb F_{2^d} \mid \sigma^k(x)=x\}\) 是 `Subfield`（任意 \(d,k\)）；
- 加法/乘法/负元/逆元/0/1 封闭；`k=0` 时为 `⊤`，`k=1` 时为素子域；
- `frobeniusFixedSubfieldK_card`：当 \(d\ne0\) 时，固定子域基数为 \(2^{\gcd(d,k)}\)，并与 `frobenius_fixed_card` 的固定点计数对接。

## `FrobeniusLift.lean` — 2 进提升 Frobenius 的阶（61 个 theorem/lemma）

- 定义 \(R_k=(\mathbb Z/2^k)[X]/(X^6+X+1)\)、\(\alpha=X\)、模 2 剩余域 \(F=\mathrm{AdjoinRoot}(X^6+X+1)\)；
- 证明 \(X^6+X+1\) 在 \(\mathbb F_2\) 上不可约、\(\alpha\) 在 \(F_{64}\) 中的乘法阶为 63；
- 用 Mathlib `HenselianRing` 与幂零理想完备性证明 Hensel 根 \(\beta\) 存在且唯一；
- 构造提升 Frobenius \(\sigma_k\)，证明 \(\sigma_k^6=\mathrm{id}\) 且对 \(1\le m<6\)，\(\sigma_k^m\ne\mathrm{id}\)；
- 主定理 `frobenius_lift_order`：提升 Frobenius 的阶恰为 6。未形式化 NOTES 第 3 条后半句“\(\sigma_k\) 不属于由提升的 \(\rho,\mu\) 生成的幺半群”；细节见 [FROBENIUS_LIFT_RESEARCH.md](../FROBENIUS_LIFT_RESEARCH.md)。

## F2ToyAll.lean — 统一入口

- 仅含 11 条 import，汇总核心 11 个模块；没有新声明；
- 模块依赖/重复审计见 [LEAN_MODULE_MAP.md](../LEAN_MODULE_MAP.md)。

## `FrobeniusLiftMembership.lean` — 提升 Frobenius 不属于提升幺半群（72 个 theorem/lemma）

- 对任意 `k ≥ 1`，提升 Frobenius `sigma k` 不属于由提升的 `rho, mu` 生成的幺半群；
- 通过幂基 `1, α, …, α^5` 将 `rho, mu` 提升为 `ZMod (2^k)`-线性自同态，模 2 约化后归约到有限层六元幺半群，再由 Frobenius 阶为 6 导出矛盾；
- 主定理 `FrobeniusLiftMembership.sigma_not_mem_lifted_monoid`；研究记录见 [FROBENIUS_LIFT_MEMBERSHIP_RESEARCH.md](../FROBENIUS_LIFT_MEMBERSHIP_RESEARCH.md)。

## `CertificateChecker.lean` / `FiniteCertificates.lean` — 证明生产式计算

- `f2toy/certify.py` 从真实有限计算生成证书（默认 6 元线性幺半群/384 个仿射映射；泛化到 `d ≥ 1` 与任意线性生成元列表，含 3 维 20/160 的第二例子）；
- `CertificateChecker.lean` 用内核 `decide` 检查证书（无 `native_decide`、无 `sorry`）；
- `FiniteCertificates.lean` 是生成出的检查器 + 两个证书段（6 维与 3 维）；
- 用法、边界和失败模式见 [CERTIFICATES.md](../CERTIFICATES.md)。

## `GenericCertificates.lean` — 通用有限证书（29 个 theorem/lemma）

- 任意有限状态机（Fin n 状态、任意转移函数、起点）的可达集与见证词证书；
- 任意有限幺半群/群的乘法表、生成元、词、闭包、群公理/子群封闭性证书；
- 内置 ThreeStateCounter、ThreeOfFourStates、TruncatedAddition、CyclicSix、SymmetricThree；
- 对应 Python API `f2toy.certify` 的 `certify_state_machine` / `certify_finite_monoid` / `certify_finite_group`，CLI `python -m f2toy.certify --generic`；
- 用法/边界见 [CERTIFICATES.md](../CERTIFICATES.md)。

## `PrimitiveRoots.lean` — 本原根计数与单位群阶分布（23 个 theorem）

- 对任意有限域，证明单位群中阶恰为 d 的元素数为 `Nat.totient d`（d | q-1），否则为 0；
- 存在本原根、本原根数为 `Nat.totient (q-1)`、d 次单位根数为 `gcd d (q-1)`；
- 特化到 `ZMod p`（p 素数）和 `GaloisField p n`；研究记录见 [PRIMITIVE_ROOTS_RESEARCH.md](../PRIMITIVE_ROOTS_RESEARCH.md)。

## `QuadraticCharacterSums.lean` — 二次特征和与平方根计数（37 个 theorem）

- 奇数阶有限域上的平方根计数三分法、平方/非平方各半、二次特征和 `∑χ=0`、移位和与 Jacobi 和；
- 特化到 `ZMod p` 的 Legendre 符号；
- 研究记录见 [QUADRATIC_CHARACTER_RESEARCH.md](../QUADRATIC_CHARACTER_RESEARCH.md)。

## `PermutationCertificates.lean` — 置换生成元有限群证书（60 个 theorem/lemma）

- 从置换生成元自动构造有限群乘法表/证书；
- 通用检查器 + 置换扩展 + 3 个内置例子（Z/6、S3、D4）；CLI `--permutation`；
- 测试 `tests/test_certificates_permutation.py` 27 个；边界见 [CERTIFICATES.md](../CERTIFICATES.md)。

## SetCost.lean — 集合值代价轨道 / 图灵机提升（6 个 theorem/lemma）

- CostOperator α := Finset α → Finset α；
- exists_eventually_periodic：有限类型上任意自映射轨道最终周期；
- finset_cost_orbit_eventually_periodic：有限集合代价算子的特例；
- deterministicOperator / deterministicOperator_iterate_singleton：把确定性一步函数提升为有限集上的 CostOperator，单元素轨道就是机器运行；
- 没有形式化 Turing 带、通用图灵机或停机不可判定性，也没有 sorry / 自定义公理。

## `TuringCost.lean` — 有限纸带编码与编码步进（6 个 theorem/lemma）

- `TuringToken` / `TuringConfig`：状态、读写头、有限非空白带格的编码；
- `encodeConfig_injective`：编码单射；
- `encodeStep` / `turingCostOperator`：在编码集合上定义一步 `CostOperator`；
- `turingCostOperator_iterate_encode`：编码轨道等于机器步进轨道；
- 只处理有限支撑纸带；不含通用图灵机停机不可判定性。

## 编译

### 方式 A：独立 Lake 包（推荐，CI 也用这个入口）

```powershell
cd lean
lake build
```

首次运行需要联网按 `lake-manifest.json` 拉取 mathlib4 `v4.36.0` 及依赖并取得预编译 `.olean`（`lake exe cache get`，见根目录 `LEAN_NEXT_STEPS.md` 的 CI 说明）。本机已有 mathlib4 离线缓存时，可在 `lean\.lake\packages\` 下用 junction 指向 `default-workspace\lean\mathlib4` 与各依赖，再 `lake build`（`.gitignore` 已忽略 `lean/.lake/`）。

### 方式 B：借已有的 mathlib4 checkout

```powershell
cd <mathlib4 目录>
lake env lean <repo>/lean/F2Toy.lean
lake env lean <repo>/lean/Frobenius.lean
lake env lean <repo>/lean/NumberTheory.lean
lake env lean <repo>/lean/FrobeniusFixedField.lean
lake env lean <repo>/lean/QuadraticResidues.lean
lake env lean <repo>/lean/WilsonGeneral.lean
lake env lean <repo>/lean/WilsonTwo.lean
lake env lean <repo>/lean/FrobeniusNotInL.lean
lake env lean <repo>/lean/WilsonComposite.lean
lake env lean <repo>/lean/FrobeniusFixedFieldK.lean
lake env lean <repo>/lean/FrobeniusLift.lean
lake env lean <repo>/lean/FrobeniusLiftMembership.lean
lake env lean <repo>/lean/GenericCertificates.lean
lake env lean <repo>/lean/PrimitiveRoots.lean
lake env lean <repo>/lean/QuadraticCharacterSums.lean
lake env lean <repo>/lean/PermutationCertificates.lean
lake env lean <repo>/lean/FiniteCertificates.lean
lake env lean <repo>/lean/CertificateChecker.lean
lake env lean <repo>/lean/F2ToyAll.lean
```

核心文件/入口/证书文件见下文；部分模块现在 import 其他模块，本地逐文件编译前需先构建依赖 olean 或直接使用 `lake build`。

## 验证状态（2026-12-20，本地 + GitHub Actions）

- `lake env lean ...\lean\F2Toy.lean`：exit 0、无输出，约 17.4 s；
- `lake env lean ...\lean\Frobenius.lean`：exit 0、无输出，约 8.4 s；
- `lake build`（`lean/`，本地 mathlib4 依赖走 junction，无网络）：exit 0，4213 jobs，约 18.8 s，无编译警告；
- `#print axioms`：`finite_layer_exactly_six`、`six_idempotent_iff`、`six_unit_iff`、`affine_distinct`、`affine_closed`、`affine_monoid_exactly_384`、`frobenius_order`、`frobenius_iterate_apply`、`frobenius_fixed_card` 只依赖 `[propext, Classical.choice, Quot.sound]`；
- 时间对比：原先整包 `import Mathlib` 在本机冷缓存下约 427 s；改为 `Mathlib.Tactic.FinCases` / `Mathlib.Data.Fintype.*` 等窄导入后 `F2Toy.lean` 约 17 s，新增的 `Frobenius.lean` 约 8 s；
- GitHub Actions 的 `.github/workflows/lean.yml` 已编译包括新增数论文件在内的全部 Lake 默认目标，多次运行成功；0.47.0 及之后每次发布均实际跑过 Lean CI。

**范围**：覆盖有限层核心、仿射闭包、`GaloisField 2 d` 的 Frobenius 阶/固定点数/固定子域、Frobenius 不属于 \(L\)、5 个经典数论入口包装、平方剩余计数、**一般合数模的广义 Wilson 全分类**、以及 **2 进提升 Frobenius 的阶为 6**，共 **499 个 theorem/lemma 声明（含辅助与证书检查器）**（另有证书检查器/生成证书的 39 个 theorem 声明）；没有形式化域层实现（log/antilog 表）、2 进提升的非成员性、Hodge、abelian、adelic、truth、selfref、polar、tensor_graph 或公理系统全文。
