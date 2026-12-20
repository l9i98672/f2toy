# 广义 Wilson 定理（一般合数模）形式化研究笔记

日期：2026-12-20。范围：`f2toy-model`（0.49.0）与本地 `mathlib4`（Lean 4.36.0）。
只使用本地代码与 Mathlib，没有联网、没有用代理。

## 1. 结论摘要

- 新文件 `lean/WilsonComposite.lean` 编译通过（exit 0，无 warning），**没有**
  `sorry` / `admit` / `native_decide` / 新公理；抽查的 `#print axioms` 显示各定理只依赖
  `propext`、`Classical.choice`、`Quot.sound`。
- 完整的一般模数分类已经形式化（`n ≥ 1`，用 `[NeZero n]` 或 `_of_pos` 版本表达）。
  先定义例外集合：

  ```lean
  def WilsonNegOneModuli (n : ℕ) : Prop :=
    n = 1 ∨ n = 2 ∨ n = 4 ∨
      ∃ p k : ℕ, p.Prime ∧ p ≠ 2 ∧ 1 ≤ k ∧ (n = p ^ k ∨ n = 2 * p ^ k)
  ```

  主定理（单位群版本）：

  ```lean
  theorem prod_univ_units_zmod_classification (n : ℕ) [NeZero n] :
      (∏ x : (ZMod n)ˣ, x) = if WilsonNegOneModuli n then -1 else 1
  ```

  把乘积写回环 `ZMod n` 的版本：

  ```lean
  theorem prod_univ_units_coe_zmod_classification (n : ℕ) [NeZero n] :
      (∏ x : (ZMod n)ˣ, (x : ZMod n)) =
        if WilsonNegOneModuli n then -1 else 1
  ```

  等价地，`prod_univ_units_coe_zmod_eq_neg_one_iff` 给出

  ```lean
  (∏ x : (ZMod n)ˣ, (x : ZMod n)) = -1 ↔
    n = 1 ∨ n = 2 ∨ n = 4 ∨
      ∃ p k : ℕ, p.Prime ∧ p ≠ 2 ∧ 1 ≤ k ∧ (n = p ^ k ∨ n = 2 * p ^ k)
  ```

  以及 `prod_univ_units_coe_zmod_eq_one_of_not` 给出其余 `n` 的乘积为 `1`。
  对 `n = 1, 2`，环里 `-1 = 1`，两种说法都成立；它们被归入例外列表，严格按
  「`= -1` iff 在列表中 / 否则 `= 1`」陈述，逻辑上一致。
- 以上定理都另有带假设 `(hn : 1 ≤ n)` 的 `_of_pos` 版本：名称以 `_of_pos` 结尾，
  例如 `prod_univ_units_coe_zmod_eq_neg_one_iff_of_pos`。

## 2. 已形式化的内容（均在 `namespace F2Toy`）

### 2.1 一般有限交换群与 2-torsion

| 名字 | 陈述 |
|---|---|
| `prod_univ_eq_prod_filter_inv_eq_composite` | 有限交换群中，所有元素之积等于所有对合（`x⁻¹ = x`）之积 |
| `prod_univ_eq_one_of_two_distinct_involutions` | **2-torsion 乘积定理**：有限交换群中若有两个互异的非平凡对合 `a, b`（`a² = b² = 1`，`a, b ≠ 1`，`a ≠ b`），则 `∏ x : G, x = 1` |
| `prod_univ_sq_eq_one` | 有限交换群中 `(∏ x : G, x) ^ 2 = 1` |
| `prod_univ_prod_eq` | 乘积群：`∏ x : G × H, x = ((∏ g, g)^|H|, (∏ h, h)^|G|)` |
| `card_units_zmod_even` | `2 < n` 时 `Fintype.card (ZMod n)ˣ` 为偶数（`ZMod.card_units_eq_totient` + `Nat.totient_even`） |

### 2.2 CRT 与合数分解

| 名字 | 陈述 |
|---|---|
| `prod_univ_units_zmod_mul_eq_one` | `m, n` 互素且 `2 < m`, `2 < n` 时，`∏ x : (ZMod (m * n))ˣ, x = 1` |
| `prod_univ_units_zmod_two_mul_odd_eq_neg_one_iff` | `m` 为奇数时，`P (2 * m) = -1 ↔ P m = -1`（`P k := ∏ x : (ZMod k)ˣ, x`） |
| `prod_univ_units_zmod_two_mul_odd_eq_one_iff` | `m` 为奇数时，`P (2 * m) = 1 ↔ P m = 1` |

### 2.3 素数幂与幂次 2

| 名字 | 陈述 |
|---|---|
| `prod_univ_units_zmod_prime_pow_eq_neg_one_composite` | 奇素数 `p`、`k ≥ 1`：`∏ x : (ZMod (p ^ k))ˣ, x = -1` |
| `prod_univ_units_zmod_two_pow_eq_one_composite` | `k ≥ 3`：`∏ x : (ZMod (2 ^ k))ˣ, x = 1` |
| `prod_univ_units_zmod_one_eq_neg_one` | `n = 1` 时乘积为 `-1`（`decide`） |
| `prod_univ_units_zmod_two_eq_neg_one_composite` | `n = 2` 时乘积为 `-1`（`decide`） |
| `prod_univ_units_zmod_four_eq_neg_one_composite` | `n = 4` 时乘积为 `-1`（`decide`） |

### 2.4 一般模数主定理

| 名字 | 陈述 |
|---|---|
| `prod_univ_units_zmod_classification` | `[NeZero n]` 下：`P n = if WilsonNegOneModuli n then -1 else 1`（单位群中） |
| `prod_univ_units_zmod_eq_neg_one_iff` | `[NeZero n]` 下：`P n = -1 ↔ WilsonNegOneModuli n` |
| `prod_univ_units_zmod_eq_one_of_not` | `¬ WilsonNegOneModuli n` 时 `P n = 1` |
| `prod_univ_units_coe_zmod_eq_neg_one_iff` | 环值版本：`∏ x, (x : ZMod n) = -1 ↔ WilsonNegOneModuli n` |
| `prod_univ_units_coe_zmod_eq_one_of_not` | 环值版本：例外列表外乘积为 `1` |
| `prod_univ_units_coe_zmod_classification` | 环值版本：`∏ x, (x : ZMod n) = if WilsonNegOneModuli n then -1 else 1` |
| `prod_univ_units_zmod_classification_of_pos` | 把 `[NeZero n]` 换成 `(hn : 1 ≤ n)` 的版本 |
| `prod_univ_units_coe_zmod_classification_of_pos` | 同上，环值版本 |
| `prod_univ_units_coe_zmod_eq_neg_one_iff_of_pos` | 同上，`-1` iff 版本（`hn : 1 ≤ n`） |
| `prod_univ_units_coe_zmod_eq_one_of_not_of_pos` | 同上，例外外为 `1`（`hn : 1 ≤ n`） |

## 3. 证明策略

1. **2-torsion 乘积定理**（`prod_univ_eq_one_of_two_distinct_involutions`）。
   先用 `prod_univ_eq_prod_filter_inv_eq_composite` 把全体乘积化成对合集
   `T = {x | x⁻¹ = x}` 上的乘积。若 `a, b` 是互异的非平凡对合，则
   `V = {1, a, b, a * b}` 有 4 个元素且对对合封闭；`T` 上的右陪集等价关系
   把 `T` 分成若干个 `x * V`，每个类有 4 个元素且类内乘积为
   `x · ax · bx · abx = (x²)²(a²)(b²) = 1`。由
   `Finset.prod_cancels_of_partition_cancels` 得 `∏_{x∈T} x = 1`。
2. **乘积群的乘积**：用 `Fintype.prod_prod_type` 与 `Finset.prod_pow` 证明
   `prod_univ_prod_eq`。
3. **CRT**：`unitsCRT h` 把 `(ZMod (m*n))ˣ` 等同于 `(ZMod m)ˣ × (ZMod n)ˣ`
   （`ZMod.chineseRemainder` + `Units.mapEquiv` + `MulEquiv.prodUnits`）。
   `unitsCRT_prod` 给出
   `e (P (m*n)) = (P m ^ |U n|, P n ^ |U m|)`。
4. **互素且都大于 2**：`m, n > 2` 时两个单位群阶数都是偶数
   （`card_units_zmod_even`），而 `P m ^ 2 = P n ^ 2 = 1`
   （`prod_univ_sq_eq_one`），故 `e (P (m*n)) = (1, 1)`，于是 `P (m*n) = 1`。
5. **奇数倍的 2**：对奇数 `m`，`(ZMod 2)ˣ` 平凡、`P 2 = 1`，在 `unitsCRT` 下
   `P (2*m)` 对应 `(1, P m)`，而 `-1` 对应 `(-1 mod 2, -1) = (1, -1)`；
   由此得到 `P (2*m) = -1 ↔ P m = -1`，同理对 `= 1`。
6. **奇素数幂**：与 `WilsonGeneral.lean` 相同的路线（因本文件独立编译，相关引理在
   文件内重新证明）：单位群 `(ZMod (p^k))ˣ` 循环
   （`ZMod.isCyclic_units_of_prime_pow`）；有限循环群中非平凡对合等于全体乘积；
   `-1` 是非平凡对合，故 `P (p^k) = -1`。
7. **幂次 2，`k ≥ 3`**：`-1` 与 `1 + 2^(k-1)`（用 `ZMod.unitOfCoprime` 造单位）
   是两个互异的非平凡对合，直接套 2-torsion 乘积定理得 `P (2^k) = 1`。
   `n = 1, 2, 4` 由 `decide` 直接验证。
8. **例外列表外的 `n`**：纯数论拆分引理
   `exists_coprime_split_or_two_pow` 说：若 `n ≥ 1` 不在 `WilsonNegOneModuli` 中，
   则要么 `n = 2^a`，要么 `n = m*k` 且 `m, k > 2`、`m, k` 互素。
   证明取一个奇素因子 `p`（否则 `n` 是 2 的幂），令 `m = p ^ v_p(n)`、
   `k = n / m`；`k = 1` 或 `2` 会分别给出 `n = p^a` 或 `n = 2p^a`，与假设矛盾，
   故 `k > 2`。随后分别用第 7 步（此时 `a ≥ 3`）和第 4 步即得 `P n = 1`。

## 4. 复现与验证证据

编译命令（在 PowerShell 中）：

```powershell
$env:PATH = 'C:\Users\李\AppData\Local\lean\4.36.0\bin;' + $env:PATH
Set-Location 'C:\Users\李\Documents\deepseek-harness\default-workspace\lean\mathlib4'
lake env lean 'C:\Users\李\Documents\deepseek-harness\default-workspace\f2toy-model\lean\WilsonComposite.lean'
```

结果：exit 0，约 9.2 s，无任何输出（无 error、无 warning）。

公理检查（把同一文件复制到临时文件并追加 `#print axioms ...` 后重编译）：下面这些
定理全部只依赖 `[propext, Classical.choice, Quot.sound]`：

`prod_univ_units_zmod_classification`、`prod_univ_units_zmod_eq_neg_one_iff`、
`prod_univ_units_coe_zmod_eq_neg_one_iff`、`prod_univ_units_coe_zmod_eq_one_of_not_of_pos`、
`prod_univ_eq_one_of_two_distinct_involutions`、
`prod_univ_units_zmod_two_pow_eq_one_composite`、
`prod_univ_units_zmod_prime_pow_eq_neg_one_composite`。

源码内没有 `sorry`、`admit`、`native_decide` 或 `axiom` 声明。

改动范围：仅新增 `lean/WilsonComposite.lean` 与本文件 `WILSON_COMPOSITE_RESEARCH.md`；
未改其他 Lean 文件、测试、版本号、CHANGELOG。

## 5. 边界与未决

- **`n = 0`**：`ZMod 0 = ℤ`，单位群是 `{±1}`，乘积为 `-1`。本文件按任务约定只处理
  `n ≥ 1`（用 `[NeZero n]` / `1 ≤ n` 排除 0），没有声明 `n = 0` 的情形。
- **`n = 1, 2`**：环中 `-1 = 1`，乘积同时等于 `-1` 和 `1`；这不影响 iff 分类，
  因为 1、2 都在例外列表中。其它 `n` 时环中 `1 ≠ -1`。
- **无剩余障碍**：`n ≥ 1` 的完整分类（包括例外列表内 `= -1` 与列表外 `= 1` 两个方向）
  均已证明，没有 `sorry` 或待证引理。
- 没有使用 Mathlib 的 `ZMod.isCyclic_units_iff` 作为黑盒来推出分类；本文件走的是
  CRT + 素数分解 + 2-torsion 乘积累加的独立路线。两者结论一致。
- 未向 Mathlib 上游提 PR（本地任务、无网络）。
