# 广义 Wilson 定理（奇素数幂）形式化研究笔记

日期：2026-12-20。
范围：`f2toy-model`（0.47.0，HEAD `3f98f36`）与本地 `mathlib4`（`fc4f59e`，Lean 4.36.0）。
只使用本地代码与 Mathlib，没有联网、没有用代理。

## 1. 结论摘要

- 新文件 `lean/WilsonGeneral.lean` 编译通过（exit 0，无 warning），**没有**
  `sorry` / `admit` / `native_decide` / 新公理；`#print axioms` 显示各定理只依赖
  `propext`、`Classical.choice`、`Quot.sound`。
- 主定理 `F2Toy.prod_univ_units_zmod_prime_pow_eq_neg_one`：

  ```lean
  theorem prod_univ_units_zmod_prime_pow_eq_neg_one (p k : ℕ) [Fact p.Prime] (hp2 : p ≠ 2)
      (hk : 1 ≤ k) :
      ∏ x : (ZMod (p ^ k))ˣ, x = -1
  ```

  这正是「奇素数 `p`、`k ≥ 1` 时 `ZMod (p^k)` 所有单位之积为 `-1`」。
- **Mathlib 已有的相关定理**（全在 `Mathlib` 源码里核对过）：
  - `ZMod.wilsons_lemma`：阶乘版 Wilson 定理 `((p - 1)! : ZMod p) = -1`，只对素数模；
  - `FiniteField.prod_univ_units_id_eq_neg_one`：对任意有限整环 `K`（特别地有限域），
    `∏ x : Kˣ, x = -1`。它**恰好给出 `k = 1`（模素数 p）情形**，但不能用于
    `ZMod (p^k)`（`k ≥ 2` 时有零因子、不是整环）；
  - 没有找到 `ZMod (p^k)` 素数幂单位乘积的直接定理。因此：`k = 1` 是 Mathlib 已有的结论
    （本文件用 `prod_univ_units_zmod_prime_eq_neg_one` 直接引用它作对照），
    `k ≥ 2` 的广义版本是本次新增，且推导路线和 Mathlib 的域上配对证明不同
    （见 §3，用的是单位群循环性 + 对合计数）。

## 2. 已形式化的内容（均在 `namespace F2Toy`）

### 2.1 一般有限交换群 / 循环群引理

| 名字 | 陈述 |
|---|---|
| `prod_univ_eq_prod_filter_inv_eq` | 有限交换群中，所有元素之积等于所有对合（`x⁻¹ = x`，等价于 `x ^ 2 = 1`）之积 |
| `IsCyclic.prod_univ_eq_of_sq_eq_one` | 有限循环群中，若 `y ^ 2 = 1` 且 `y ≠ 1`，则 `y = ∏ x : G, x` |
| `IsCyclic.eq_one_or_prod_of_sq_eq_one` | 有限循环群中 `y ^ 2 = 1 → y = 1 ∨ y = ∏ x : G, x` |

### 2.2 奇素数幂的 Wilson 型结果

| 名字 | 陈述 |
|---|---|
| `prod_univ_units_zmod_prime_pow_eq_neg_one` | **主定理**：`∏ x : (ZMod (p ^ k))ˣ, x = -1`（`p` 奇素数，`k ≥ 1`） |
| `sq_eq_one_iff_units_zmod_prime_pow` | 单位群中 `u ^ 2 = 1 ↔ u = 1 ∨ u = -1` |
| `sq_eq_one_iff_zmod_prime_pow` | 环中 `x ^ 2 = 1 ↔ x = 1 ∨ x = -1`（即 `x ^ 2 ≡ 1 [MOD p^k] ↔ x ≡ ±1`） |
| `card_sq_eq_one_units_zmod_prime_pow` | `Nat.card {u : (ZMod (p ^ k))ˣ // u ^ 2 = 1} = 2` |
| `prod_univ_units_coe_zmod_prime_pow_eq_neg_one` | 把乘积写回环里：`∏ x : (ZMod (p ^ k))ˣ, (x : ZMod (p ^ k)) = -1` |
| `prod_univ_units_zmod_prime_eq_neg_one` | `k = 1` 情形，直接调用 Mathlib 的 `FiniteField.prod_univ_units_id_eq_neg_one`（对照用） |
| `prod_univ_units_zmod_prime_sq_eq_neg_one` | `k = 2` 的显式推论 |

后三个「平方为 1 的解只有 ±1 / 恰有 2 个」是对主定理的非平凡推论（分类 + 计数），
也可独立地看作 Mathlib `IsCyclic.card_powMonoidHom_ker` 在 `ZMod (p^k)` 上的应用。

## 3. 证明策略（与 Mathlib 域上证法的区别）

1. **对合配对（一般交换群）**：令 `T = {x ∈ G | x⁻¹ = x}`。在 `univ \ T` 上映射
   `x ↦ x⁻¹` 是无不动点的对合，而且 `x * x⁻¹ = 1`。用 `Finset.prod_involution` 得
   `∏_{x ∈ univ \ T} x = 1`；再用 `Finset.prod_sdiff` 得
   `∏_{x : G} x = ∏_{x ∈ T} x`。
2. **循环群中对合至多一个非平凡元**：`T` 恰是 `powMonoidHom 2 : G →* G` 的核；
   由 `IsCyclic.card_powMonoidHom_ker`，
   `|T| = gcd (Nat.card G) 2 ≤ 2`。若 `y ≠ 1` 且 `y² = 1`，则 `T` 含 `1, y` 且
   `|T| ≤ 2`，于是 `T = {1, y}`（`Finset.eq_of_subset_of_card_le`），
   所以 `∏_{x : G} x = ∏_{x ∈ T} x = 1 * y = y`。
3. **奇素数幂单位群循环**：由 Mathlib 的
   `ZMod.isCyclic_units_of_prime_pow (p) hp hp2 k : IsCyclic (ZMod (p ^ k))ˣ`。
   当 `p` 奇、`k ≥ 1` 时 `p^k ≥ 3`，故 `ZMod.neg_one_ne_one` 给出 `-1 ≠ 1`；
   而 `(-1)² = 1`（`simp`）。取 `y = -1`，第 2 步直接给出 `∏ x, x = -1`。
4. 由第 2 步的「对合要么是 1 要么等于全体乘积」立刻得到单位群中 `u² = 1 ↔ u = ±1`；
   环中元素若 `x² = 1` 则是单位（`isUnit_iff_exists_inv`），化为单位情形；再由
   `1 ≠ -1` 得计数为 2。

## 4. 复现与验证证据

编译命令（在 PowerShell 中）：

```powershell
$env:PATH = 'C:\Users\李\AppData\Local\lean\4.36.0\bin;' + $env:PATH
Set-Location 'C:\Users\李\Documents\deepseek-harness\default-workspace\lean\mathlib4'
lake env lean 'C:\Users\李\Documents\deepseek-harness\default-workspace\f2toy-model\lean\WilsonGeneral.lean'
```

结果：exit 0，约 8.7 s，无任何输出（无 error、无 warning）。

公理检查（把同一文件复制到临时文件并追加 `#print axioms ...` 后重编译）：下面 10 个
定理全部只依赖 `[propext, Classical.choice, Quot.sound]`：

`prod_univ_eq_prod_filter_inv_eq`、`IsCyclic.prod_univ_eq_of_sq_eq_one`、
`IsCyclic.eq_one_or_prod_of_sq_eq_one`、`prod_univ_units_zmod_prime_pow_eq_neg_one`、
`sq_eq_one_iff_units_zmod_prime_pow`、`sq_eq_one_iff_zmod_prime_pow`、
`card_sq_eq_one_units_zmod_prime_pow`、`prod_univ_units_zmod_prime_eq_neg_one`、
`prod_univ_units_zmod_prime_sq_eq_neg_one`、`prod_univ_units_coe_zmod_prime_pow_eq_neg_one`。

源码内没有 `sorry`、`admit`、`native_decide` 或 `axiom` 声明。

改动范围：仅新增 `lean/WilsonGeneral.lean` 与本文件 `WILSON_RESEARCH.md`；
未改其他 Lean 文件、测试、版本号、CHANGELOG。

## 5. 边界与未决

- **`k = 0`**：`ZMod (p ^ 0) = ZMod 1` 是零环，单位群平凡，两边都等于唯一的元素，
  命题平凡成立；主定理用 `1 ≤ k` 排除了它，没有单独形式化。
- **`p = 2`**：结论对 `k ≥ 3` 不成立。例如模 8 的单位为 `1, 3, 5, 7`，
  乘积 `1·3·5·7 = 105 ≡ 1 (mod 8)`，而 `-1 ≡ 7`。因此「`p` 奇」是必要条件。
  （`p = 2` 且 `k = 1, 2` 时结论其实成立，但不在本定理范围内。）
- **一般模数 `n`**：未处理。已知完全分类为：所有单位之积 ≡ -1 当且仅当
  `n = 2, 4, p^k, 2p^k`（`p` 为奇素数）；`ZMod n` 单位群循环的充要条件 Mathlib 已有
  `ZMod.isCyclic_units_iff`，但本次任务范围是奇素数幂，未推广到一般 `n`。
- 未向 Mathlib 上游提 PR（本地任务、无网络）。`prod_univ_eq_prod_filter_inv_eq` 与
  `IsCyclic.prod_univ_eq_of_sq_eq_one` 可能是对社区有用的一般引理，但未检索到
  Mathlib 中已有同名/同陈述定理。
