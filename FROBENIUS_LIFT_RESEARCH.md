# FrobeniusLift.lean 研究笔记

对应 `NOTES.md` 第 3 条（2 进提升 Frobenius 的阶恰为 6）。本文件记录
`lean/FrobeniusLift.lean` 里**已经由 Lean 内核检查**的结果与尚未形式化的边界。

## 已证结论（全部对任意精度 k ≥ 1）

记号：`F₂ = ZMod 2`，`f₂ = X^6 + X + 1 ∈ F₂[X]`，`F = AdjoinRoot f₂`，
`a = root f₂`。对 `k : ℕ`（`hk : 0 < k`）：

- `A k = ZMod (2^k)`，`fk k = X^6 + X + 1 ∈ (A k)[X]`，`R k = AdjoinRoot (fk k)`，
  `alpha k = root (fk k)`，`I k = Ideal.span {(2 : R k)}`；
- `red k hk : R k →+* F` 是模 2 约化，`red (alpha k) = a`；
- `Frob : F →+* F` 是 `x ↦ x^2`（即 `frobeniusAlgHom (ZMod 2) F`）；
- `sigma k hk : R k →+* R k` 是提升的 Frobenius：固定常数、`sigma (alpha k) = beta k hk`，
  其中 `beta k hk` 是 `X^6+X+1` 在 `R k` 中的唯一根，满足 `beta - alpha^2 ∈ I k`。

### 1. 有限域层（模 2）

- **`f2_irreducible : Irreducible f2`**。用 Mathlib 的判据
  `Polynomial.irreducible_iff_dvd_X_pow_card_pow_sub_X_and_isCoprime`：
  给出显式证书 `X^64 - X = f2 * q64`，以及 `IsCoprime f2 (X^2-X)`、`IsCoprime f2 (X^4-X)`、
  `IsCoprime f2 (X^8-X)` 的显式 Bézout 系数（`s1,t1`、`s2,t2`、`s3,t3`）。
  所有多项式等式在 `(ZMod 2)[X]` 里通过 `ring_nf` + `2 = 0` 化简，由内核验证。
- **`order_a : orderOf a = 63`**。证书：`a^63 = 1`（`X^63 - 1 = f2 * q63`），
  且 `a^21 ≠ 1`、`a^9 ≠ 1`（余式分别为 `r21 = X^5+X^4+X^3+X`、`r9 = X^4+X^3+1`，
  次数 < 6 且非零，因此不可能被 `f2` 整除）。由于 63 的每个真因子整除 21 或 9，阶为 63。
  这也自动说明 `F` 是域（事实上由 `f2_irreducible` 已得 `Field (AdjoinRoot f2)`）。

### 2. 截断环 `R_k` 的结构

- **`ker_red : RingHom.ker (red k hk) = I k`**。包含 `I k ⊆ ker` 直接由 `red (2) = 0`；
  反向用 `polynomial %ₘ fk` 的唯一次数 < 6 代表元：若 `r = p %ₘ fk` 的模 2 像为 0，
  则 `r.map cast2` 被 `f2` 整除且次数 < 6，故为 0；逐系数推出 `r` 的系数都在 `(2)` 中，
  从而 `mk r ∈ I k`。
- **`(2 : R k)^k = 0`**（`two_pow_eq_zero`）、**`I k ^ k = ⊥`**（`I_pow_eq_bot`）。
- **`isAdicComplete_I : IsAdicComplete (I k) (R k)`**：幂零理想 `I k` 的 adic 完备性按定义直接验证
  （Hausdorff + precomplete：`n ≥ k` 时 `I^n = 0`）。

### 3. Hensel 提升与 σ_k 的定义

- `fR k : (R k)[X] = X^6 + X + 1`。
- **`exists_root`**：存在 `β : R k` 使得 `(fR k).IsRoot β` 且 `β - alpha^2 ∈ I k`。
  证明走 Mathlib `HenselianRing`（`IsAdicComplete.henselianRing`）：需要
  - `fR k` monic；
  - `(fR k).eval (alpha^2) ∈ I k`：`fR(alpha^2) = 2 * (alpha^2 + alpha + 1)`；
  - `fR'(alpha^2)` 在 `R k / I k` 中可逆：`fR'(alpha^2) - 1 = 2 * (3 * alpha^10) ∈ I k`，
    故商环中的像等于 1，是单位。
- **`root_unique`**：在 `I k` 幂零的交换环里，若 `f(a)=f(b)=0`、`a-b ∈ I k`、
  `f'(a)-1 ∈ I k`，则 `a=b`。用 Taylor 展开
  `exists_mul_sq_add_linear_part_eq_eval_add` 与 `IsNilpotent.isUnit_one_add`。
- `sigma k hk := AdjoinRoot.lift (of (fk k)) (beta k hk) ...`，`sigma_alpha`、`sigma_of` 给出生成元上的值。
- **`sigma_eq_of_lift`**：若环自同态 `τ : R k →+* R k` 固定常数且 `red (τ (alpha k)) = a^2`，
  则 `τ = sigma k hk`。这给出提升 Frobenius 在所述条件下的唯一性。

### 4. 模 2 相容性与阶

- **`red_sigma_apply : red (sigma x) = Frob (red x)`**：用 `AdjoinRoot.ringHom_ext` 比较两个环同态；
  在 `alpha` 上用到 `sigma (alpha)=beta ≡ alpha^2 (mod I)`。
- **`red_sigma_iterate`**：`red ((sigma)^[m] x) = Frob^[m] (red x)`。
- **`Frob_iterate_apply : Frob^[m] x = x^(2^m)`**。
- **`sigma_six_alpha : (sigma)^[6] (alpha) = alpha`**：
  `red ((sigma)^[6] alpha) = Frob^[6] a = a^64 = a`（`order_a` 给出 `a^63=1`）；
  两边都是 `fR` 的根，且差在 `I k` 中，`fR'(alpha)-1 ∈ I k`，由 `root_unique` 得相等。
- **`sigma_iterate_six : (sigma k hk)^[6] = id`**：用 `sigmaPowHom`（迭代的环同态版本）
  与 `AdjoinRoot.ringHom_ext`，在 `of` 与 `alpha` 上分别验证。
- **`sigma_iterate_ne_id`**：若 `1 ≤ m < 6` 且 `(sigma)^[m] = id`，则 `Frob^[m] a = a`，
  即 `a^(2^m) = a`，从而 `a^(2^m - 1) = 1`；于是 `orderOf a = 63 ∣ 2^m - 1`，
  但 `m=1,2,3,4,5` 时 `2^m-1 = 1,3,7,15,31`，均不被 63 整除，矛盾。
- **`sigma_bijective : Function.Bijective (sigma k hk)`**（由 `sigma^[6]=id`，`sigma^[5]` 是逆）。
- **`frobenius_lift_order`**：合并为
  `(sigma k hk)^[6] = id ∧ (∀ m, 0 < m → m < 6 → (sigma k hk)^[m] ≠ id) ∧ Function.Bijective (sigma k hk)`。

> 说明：这里用函数迭代 `^[m]` 表述“阶为 6”，而不是 `RingHom` 乘法群里的 `orderOf`。
> Mathlib 中 `RingHom` 的乘法是逐点的（因为余域交换），`(sigma)^6` 作为 RingHom 不等于迭代 6 次。

## 验证方式与公理

从 mathlib4 目录编译：

```
PATH 加 C:\Users\李\AppData\Local\lean\4.36.0\bin
cd C:\Users\李\Documents\deepseek-harness\default-workspace\lean\mathlib4
lake env lean C:\Users\李\Documents\deepseek-harness\default-workspace\f2toy-model\lean\FrobeniusLift.lean
```

在 Lean 4.36.0 + Mathlib v4.36.0 下编译通过（只有两条未使用变量/linter 警告）。
对 `frobenius_lift_order`、`order_a`、`f2_irreducible`、`sigma_eq_of_lift` 执行
`#print axioms`，均只依赖 `[propext, Classical.choice, Quot.sound]`。
文件中没有占位符、`native_decide` 或新公理声明。

## 未决 / 边界

1. **`NOTES.md` 第 3 条的后半句未形式化**：`σ_k` 不在由提升的 `ρ, μ` 生成的幺半群中。
   需要先把 `ρ, μ`（0/1 矩阵）提升为 `R_k` 上的加性/环自同态并形式化“生成的幺半群”，
   再模 2 归约到 `FrobeniusNotInL.lean` 的结论。本文件只完整证明了第 3 条中
   “提升 Frobenius 的阶恰为 6”这一部分。
2. **只处理截断环 `R_k = (Z/2^k)[x]/(f)`**：没有构造 ℤ₂ 上的完备未分歧扩张，
   也没有一般 `p` 或一般不可约多项式的理论；`k = 0` 的退化情形不在定理范围内
   （所有主定理都带 `hk : 0 < k`）。
3. **`IsLocalRing (R k)` 未显式声明为实例**：已知 `R k / I k ≅ F` 是域且 `I k` 幂零，
   可以推出局部性，但本文件的主定理并不需要这个实例，故没有补写。
4. **`f2_irreducible` 的证书是显式的**：`q64, q63, q21, q9, r21, r9, s1..t3` 都是写出的具体多项式，
   没有用搜索或外部计算步骤；因此重放证明不依赖网络或额外信任。
