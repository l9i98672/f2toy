# 有限域二次特征和与平方根计数：Lean 形式化记录

日期：2026-12-20；仓库：`f2toy-model`，版本 0.55.0（未改动版本号、`CHANGELOG`、`lakefile.toml`、`F2ToyAll.lean`、`lean/README.md` 或其他仓库文件）。

**结论：完成并编译通过（exit 0，无输出、无警告）。** 只新增 `lean/QuadraticCharacterSums.lean` 与本文件。

---

## 1. 查到的 Mathlib 直接定理

本次只导入 Mathlib（`Mathlib.NumberTheory.LegendreSymbol.Basic` 与 `Mathlib.Tactic`），未导入仓库内其他本地模块。Mathlib 已有以下直接结果，本文件不重复证明它们本身，而是明确以它们为基础证明非平凡的计数与特征和推论：

| Mathlib 定理 | 位置（本地 mathlib4） | 内容 |
|---|---|---|
| `quadraticChar_card_sqrts` | `Mathlib/NumberTheory/LegendreSymbol/QuadraticChar/Basic.lean:214` | `hF : ringChar F ≠ 2` 时 `#{x : F \| x ^ 2 = a}.toFinset = quadraticChar F a + 1` |
| `quadraticChar_sum_zero` | `Mathlib/NumberTheory/LegendreSymbol/QuadraticChar/Basic.lean:239` | `hF : ringChar F ≠ 2` 时 `∑ a : F, quadraticChar F a = 0` |
| `legendreSym.card_sqrts` | `Mathlib/NumberTheory/LegendreSymbol/Basic.lean:197` | `p ≠ 2` 时 `↑{x : ZMod p \| x ^ 2 = a}.toFinset.card = legendreSym p a + 1` |
| `quadraticChar_one_iff_isSquare` | `QuadraticChar/Basic.lean:134` | 非零元上 `χ a = 1 ↔ IsSquare a` |
| `quadraticChar_sq_one` | `QuadraticChar/Basic.lean:145` | 非零元上 `χ a ^ 2 = 1` |
| `quadraticChar_neg_one_iff_not_isSquare` | `QuadraticChar/Basic.lean:159` | `χ a = -1 ↔ ¬ IsSquare a` |
| `legendreSym.eq_one_iff` / `legendreSym.eq_neg_one_iff` | `Mathlib/NumberTheory/LegendreSymbol/Basic.lean:180,190` | Legendre 符号与平方性、非平方性的对应 |

因此本文件的目标写成了“直接定理的非平凡推论”：根数三分法、平方/非平方计数、二阶矩、移位和与 Jacobi 和、以及 `ZMod p` 特化。

---

## 2. 文件与规模

- `lean/QuadraticCharacterSums.lean`：480 行，命名空间 `F2Toy`；1 个定义 `sqrts`、37 个 `theorem`。
- 依赖：仅 Mathlib 的两个导入（见上）；无本地 `.olean` 依赖。
- 无占位符、无计算型判定捷径、无新公理；文件内不含 `sorry` / `admit` / `native_decide` 字样。

---

## 3. 主要结果

### 3.1 一般有限域：平方根计数三分法

设 `F` 为有限域，`hF : ringChar F ≠ 2`，`sqrts a := univ.filter (fun x => x ^ 2 = a)`。

- `card_sqrts_eq`：`((sqrts a).card : ℤ) = quadraticChar F a + 1`（`quadraticChar_card_sqrts` 的 `sqrts` 版本）。
- `card_sqrts_zero`：`(sqrts 0).card = 1`。
- `card_sqrts_of_isSquare`：`a ≠ 0` 且 `IsSquare a` 时 `(sqrts a).card = 2`。
- `card_sqrts_of_not_isSquare`：`¬ IsSquare a` 时 `(sqrts a).card = 0`。
- `card_sqrts_trichotomy`：`a = 0 ∧ #=1`，或 `a ≠ 0 ∧ IsSquare a ∧ #=2`，或 `¬ IsSquare a ∧ #=0`。
- `card_sqrts_eq_one_iff` / `card_sqrts_eq_two_iff` / `card_sqrts_eq_zero_iff`：上述三条的 `↔` 形式。

### 3.2 平方与非平方的个数

- `sum_card_sqrts`（无需 `hF`）：`∑ a : F, (sqrts a).card = Fintype.card F`，对所有有限域（包括特征 2）成立。
- `card_sqrts_eq_one_add_indicator` / `sum_card_sqrts_eq_indicator`：把点值根数写成 `1_[a=0] + 2·1_[a≠0 ∧ IsSquare a]`，并求和，得到纤维计数恒等式。
- `card_nonzero_squares`（`hF`）：非零平方元恰有 `(q - 1) / 2` 个。
- `card_nonzero_nonsquares`（`hF`）：非平方元恰有 `(q - 1) / 2` 个。
- `card_squares`（`hF`）：含零的平方元恰有 `(q + 1) / 2` 个。

### 3.3 平方和与二阶矩

- `quadraticChar_sq_sum`（无需 `hF`）：`∑ a : F, quadraticChar F a ^ 2 = (Fintype.card F : ℤ) - 1`。
- `sum_card_sqrts_sq`（`hF`）：`∑ a : F, ((sqrts a).card : ℤ) ^ 2 = 2 * Fintype.card F - 1`。
- `sum_card_sqrts_sq_nat`（`hF`）：自然数版本 `∑ a : F, (sqrts a).card ^ 2 = 2 * Fintype.card F - 1`。

证明：由 `card_sqrts_eq` 把根数换成 `χ a + 1`，展开 `(χ a + 1)^2 = χ a^2 + 2χ a + 1`，再用 `quadraticChar_sq_sum` 与 `quadraticChar_sum_zero`。

### 3.4 移位和与 Jacobi 和

- `quadraticChar_sum_mul_shift`（`hF`，`{t : F} (ht : t ≠ 0)`）：
  `∑ x : F, quadraticChar F x * quadraticChar F (x + t) = -1`。
- `quadraticChar_jacobi_sum`（`hF`）：
  `∑ x : F, quadraticChar F x * quadraticChar F (1 - x) = -quadraticChar F (-1)`。

### 3.5 `ZMod p` 特化（奇素数 `p`）

- `ringChar_zmod_ne_two`：`Fact p.Prime`、`hp : p ≠ 2` 时 `ringChar (ZMod p) ≠ 2`。
- `sum_range_zmod`：`[NeZero p]` 时 `∑ a ∈ Finset.range p, f (a : ZMod p) = ∑ x : ZMod p, f x`（用 `ZMod.val` 与 `ZMod.natCast_zmod_val` 建的双射）。
- `quadraticChar_zmod_sum_zero`：`∑ x : ZMod p, quadraticChar (ZMod p) x = 0`。
- `legendreSym_sum_range_zero`：`∑ a ∈ Finset.range p, legendreSym p (a : ℤ) = 0`。
- `legendreSym_sq_sum_range`：对每个素数 `p`（包括 `p = 2`）都有 `∑ a ∈ Finset.range p, (legendreSym p (a : ℤ)) ^ 2 = (p : ℤ) - 1`。
- `card_sqrts_zmod_eq`：`((sqrts (a : ZMod p)).card : ℤ) = legendreSym p a + 1`。
- `card_sqrts_zmod_eq_one_iff` / `_eq_two_iff` / `_eq_zero_iff`：`a : ℤ` 在 `ZMod p` 中的根数分别为 1 / 2 / 0 的充要条件（`a ≡ 0`；`a ≢ 0` 且平方；非平方）。
- `card_sqrts_zmod_of_dvd` / `_of_isSquare` / `_of_not_isSquare`：三条显式取值推论。
- `card_nonzero_squares_zmod`：`(p - 1) / 2`；`card_nonzero_nonsquares_zmod`：`(p - 1) / 2`；`card_squares_filter_zmod`：`(p + 1) / 2`（均为 `ZMod p` 上的 filter 基数）。
- `legendreSym_mul_shift_sum_range`：`∑ a ∈ range p, legendreSym p ((a : ℤ) * ((a : ℤ) + 1)) = -1`。
- `legendreSym_jacobi_sum_range`：`∑ a ∈ range p, legendreSym p ((a : ℤ) * (1 - (a : ℤ))) = -legendreSym p (-1)`。

> 与已有 `lean/QuadraticResidues.lean` 的关系：后者已从循环单位群路线证明 `card_squares_zmod`、`card_nonsquares_zmod`、`isSquare_neg_one_iff_mod_four` 等。本文件走二次特征/纤维计数路线；为避免与已有定理重名，`ZMod p` 的 filter 基数命名加了 `_filter` / `_nonzero_` 前缀，数值结论一致，不与旧文件冲突。

---

## 4. 证明路径要点

1. **根数三分法**：由 `card_sqrts_eq` 代入 `χ a = 0, 1, -1` 三个分支；`card_sqrts_eq_one_iff` 等方向用 `χ a = 0 ↔ a = 0`、`χ a = 1 ↔ IsSquare a`（非零）、`χ a = -1 ↔ ¬IsSquare a`。实现上避免对 `quadraticChar` 表达式使用 `norm_num`（它会展开成 `quadraticCharFun`，使 `omega` 把它当成不同原子），改用 `omega` 直接消去 `ℤ` 等式。
2. **平方/非平方计数**：把 `∑ a, (sqrts a).card` 展开成对 `(a, x)` 的双重计数（`Finset.sum_comm`），得 `= q`；再按点值恒等式 `#roots(a) = 1_[a=0] + 2·1_[a≠0 ∧ IsSquare a]` 拆和，得到 `2N + 1 = q`；由 `FiniteField.odd_card_of_char_ne_two hF : q % 2 = 1` 得 `N = (q - 1) / 2`。非平方数由 `Finset.card_filter_add_card_filter_not` 分拆，平方数 = 1 + N。
3. **二阶矩**：见 3.3。`sum_card_sqrts_sq_nat` 通过 `Nat.cast_injective` 提升自整数版本。
4. **移位和**：逐点证明 `χ x · χ (x + t) = χ (x / (x + t))`（`x + t = 0` 时两边都是 0）；去掉 `x = -t` 项（值为 0）；用 `Finset.sum_nbij'` 在 `univ.erase (-t)` 与 `univ.erase 1` 之间建立双射，映射为 `x ↦ x / (x + t)`、逆为 `y ↦ t * y / (1 - y)`；余额用 `add_sum_erase` 和 `quadraticChar_sum_zero` 得 `-χ 1 = -1`。
5. **Jacobi 和**：作代换 `x = -y`，用 `χ (-y) = χ (-1) χ y` 与 `χ (-1)^2 = 1`，归约到 `t = 1` 的移位和。
6. **`ZMod p` 搬运**：`sum_range_zmod` 用 `Finset.sum_nbij'` 与 `ZMod.val` 的往返恒等式（`ZMod.val_natCast_of_lt`、`ZMod.natCast_zmod_val`）把 `range p` 上的和搬到 `ZMod p`；再把 `legendreSym p a` 展开为 `quadraticChar (ZMod p) (a : ZMod p)`。

---

## 5. 编译与审计

- 环境：Lean `4.36.0`（`C:\Users\李\AppData\Local\lean\4.36.0\bin`），本地 mathlib4 `v4.36.0` 位于 `C:\Users\李\Documents\deepseek-harness\default-workspace\lean\mathlib4`。
- 命令（PowerShell）：
  ```powershell
  $env:PATH = 'C:\Users\李\AppData\Local\lean\4.36.0\bin;' + $env:PATH
  cd C:\Users\李\Documents\deepseek-harness\default-workspace\lean\mathlib4
  lake env lean ..\..\f2toy-model\lean\QuadraticCharacterSums.lean
  ```
- 结果：**exit 0，无输出、无警告**（最终版本实测；此前临时追加的 `#print axioms` 已删除，删后再编译仍 exit 0）。
- 公理审计：对 13 个代表性主定理（包括 `card_sqrts_trichotomy`、`card_nonzero_squares`、`card_nonzero_nonsquares`、`card_squares`、`quadraticChar_sq_sum`、`sum_card_sqrts_sq_nat`、`quadraticChar_sum_mul_shift`、`quadraticChar_jacobi_sum`、`legendreSym_sum_range_zero`、`legendreSym_sq_sum_range`、`legendreSym_mul_shift_sum_range`、`legendreSym_jacobi_sum_range`、`card_squares_filter_zmod`）执行 `#print axioms`，结果均为
  `[propext, Classical.choice, Quot.sound]`，即仅 Lean 标准三条公理，无新公理。
- 联网/代理：未使用。

---

## 6. 边界与后续

- `hF : ringChar F ≠ 2` 是平方根 2/0 三分法、平方/非平方各半、移位和与 Jacobi 和所必需的；特征 2 时平方映射是双射，非零元各有一个平方根，`quadraticChar` 在非零元上恒为 1，相关 2/0 计数不成立。`sum_card_sqrts` 与 `quadraticChar_sq_sum` 不假设奇特征，对特征 2 同样成立。
- 移位和必须 `t ≠ 0`；`t = 0` 时退化为 `∑ χ(x)^2 = q - 1`。
- `legendreSym_sum_range_zero`、根数三分法与移位/Jacobi 和假设奇素数 `p ≠ 2`；`legendreSym_sq_sum_range` 对 `p = 2` 也正确，故未带 `p ≠ 2`。
- 未在本次文件中形式化的自然延伸：由 Jacobi 和计算仿射圆锥曲线 `x^2 + y^2 = a` 的点数（`a ≠ 0` 时为 `q - χ(-1)`，`a = 0` 时为 `2q - 1`）。这只需对每个 `x` 用根数公式再作一次代换，留作后续工作。
- 本次写入范围严格限定为 `lean/QuadraticCharacterSums.lean` 与 `QUADRATIC_CHARACTER_RESEARCH.md`；`git status` 中出现的其他改动（如 `CERTIFICATES.md`、`LEAN_MODULE_MAP.md`、`f2toy/certify.py`、`lean/FrobeniusLiftMembership.lean`、`lean/PermutationCertificates.lean`、`tests/test_certificates_permutation.py`）由并行任务产生，不是本任务修改的。
