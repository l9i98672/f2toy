# 提升 Frobenius 不属于提升 `⟨rho, mu⟩`：Lean 形式化记录

日期：2026-12-20

目标：补完 `NOTES.md` 第 3 条的后半句——对任意精度 `k ≥ 1`，提升后的
Frobenius `σ_k` 不属于由提升的 `ρ, μ` 生成的幺半群。

**结论：完整证明已完成，且对一般 `k ≥ 1` 一次证出（不是只做 `k = 1/2` 的
部分结果）。** 新增/改动的仓库文件只有
`lean/FrobeniusLiftMembership.lean`（新文件，940 行）与本文件；没有改版本号、
`CHANGELOG`、`NOTES.md`、`FrobeniusLift.lean` 或其他任何仓库文件。

---

## 1. 主要定理

全部内容位于命名空间 `FrobeniusLiftMembership`，文件
`lean/FrobeniusLiftMembership.lean`。

```lean
/-- 主定理：对每个 k ≥ 1，提升的 Frobenius `sigma k` 不在由提升的
`rho`、`mu` 生成的幺半群中。 -/
theorem sigma_not_mem_lifted_monoid (k : ℕ) (hk : 0 < k) :
    ¬ InLiftedMonoid k hk (sigma k hk)

/-- 模 2 核心：Frob (x ↦ x^2) 不是 rhoF, muF 的任何一个词。 -/
theorem frobenius_not_mem_wordMonoid :
    ¬ ∃ w : List Bool, ∀ x : F, Frob x = evalWordF w x

theorem frob_bijective : Function.Bijective Frob
theorem frob_iterate_two_ne_id : Frob^[2] ≠ id
lemma a_pow_four_ne_a : a ^ 4 ≠ a
lemma red_surjective (k : ℕ) (hk : 0 < k) : Function.Surjective (red k hk)
lemma red_liftRho (k : ℕ) (hk : 0 < k) (x : R k) :
    red k hk (liftRho k hk x) = rhoF (red k hk x)
lemma red_liftMu (k : ℕ) (hk : 0 < k) (x : R k) :
    red k hk (liftMu k hk x) = muF (red k hk x)
```

其中：

- `R k = AdjoinRoot (fk k)`, `fk k = X^6 + X + 1 ∈ (ZMod (2^k))[X]`；
  `sigma k hk : R k →+* R k` 是从 `FrobeniusLift.lean` 原样复制的 Hensel 提升
  Frobenius（同样的 `AdjoinRoot.lift` 构造），不是额外假设的映射。
- `liftRho k hk`、`liftMu k hk : R k →ₗ[ZMod (2^k)] R k` 是 `ρ, μ` 的提升，
  见第 2 节。
- `InLiftedMonoid k hk f := ∃ w : List Bool, ∀ x : R k, f x = evalWordLift k hk w x`，
  即由 `liftRho`、`liftMu` 两个生成元按任意有限词复合得到的幺半群（词里的
  `true` 表示 `liftRho`，`false` 表示 `liftMu`，与 `FrobeniusNotInL.lean` 的
  `evalWord`/`InL` 约定一致）。

---

## 2. “提升的 ρ, μ” 的 Lean 定义

`R k = (Z/2^k)[x]/(x^6+x+1)` 是 `A k := ZMod (2^k)` 上的自由模，幂基为

```
1, alpha k, (alpha k)^2, ..., (alpha k)^5      (alpha k = AdjoinRoot.root (fk k))
```

（`baseR k hk`，`baseR_apply : baseR k hk i = alpha k ^ i`）。

`ρ, μ` 在有限层是坐标映射

```
(ρ x)_i = x_{rev i}
(μ x)_i = x_{muIdx i},   muIdx = [1, 2, 3, 2, 3, 4]（0 起算）
```

把它们在幂基下的 `0/1` 矩阵按同一公式提升到 `A k` 上，就得到
`liftRho`、`liftMu`：

```lean
noncomputable def liftRho (k : ℕ) (hk : 0 < k) : R k →ₗ[A k] R k :=
  (coords k hk).symm.toLinearMap.comp
    ((coordRho (A k)).comp (coords k hk).toLinearMap)
```

其中 `coords k hk : R k ≃ₗ[A k] (Fin 6 → A k)` 是幂基坐标。两条坐标公式：

```lean
lemma coords_liftRho (k) (hk) (x : R k) (i : Fin 6) :
    coords k hk (liftRho k hk x) i = coords k hk x (Fin.rev i)
lemma coords_liftMu (k) (hk) (x : R k) (i : Fin 6) :
    coords k hk (liftMu k hk x) i = coords k hk x (muIdx i)
```

这与 `f2toy/lift2.py` 中 `Z2Extension.apply_linear` 的“同一 `0/1` 矩阵”提升
是同一个约定（`LinearMap.images[j]` 为基向量 `e_j` 的像，系数在幂基下）。
提升后的映射是 `A k`-线性的，因而是加性的；它们不是环同态（`ρ, μ` 本来也
只是 `F₂`-线性的），定理讨论的是由这两个函数生成的复合幺半群。

---

## 3. 证明结构（全部由 Lean 内核检查）

1. **有限层（`State = Fin 6 → Bool`）**：自包含复制了原
   `FrobeniusNotInL.lean` 的有限部分——`rho`、`mu`、`sixMap`、`gen`、
   `evalWord`、`InL`，以及
   - `word_into_six : ∀ w, ∃ k : Fin 6, ∀ x, evalWord w x = sixMap k x`；
   - `sixMap_bijective_iff : ∀ k, Function.Bijective (sixMap k) ↔ k = 0 ∨ k = 1`
     （`decide`）；
   - `sixMap_zero_sq`、`sixMap_one_sq`：`id` 与 `rho` 的平方都是 `id`。

2. **剩余域层**：`F = AdjoinRoot f2`（`f2 = X^6 + X + 1`），`a = root f2`，
   幂基 `baseF : Basis (Fin 6) (ZMod 2) F`。`f2_irreducible`（带显式 Rabin
   证书 `q64`、`s1..t3`）从 `FrobeniusLift.lean` 原样复制，从而 `F` 是域。
   由幂基坐标定义 `rhoF, muF : F →ₗ[ZMod 2] F`，以及双射
   `eState : State ≃ F`（`(x_i) ↦ ∑ x_i a^i`），并证明
   `eState_rho : eState (rho x) = rhoF (eState x)`、`eState_mu` 同理。

3. **截断环与模 2 约化**：`R k`、`red k hk : R k →+* F`、Hensel 提升的
   `sigma k hk` 以及 `red_sigma_apply : red (sigma x) = Frob (red x)` 均从
   `FrobeniusLift.lean` 原样复制（含 `ker_red`、`exists_root`、`root_unique`、
   `eq_beta_of_root`、`sigma`、`sigma_of`、`sigma_alpha`、`Frob` 等全部依赖）。

4. **坐标下的约化**：`coordsF_red`：
   `coordsF (red k hk x) j = cast2 k hk (coords k hk x j)`。
   做法是把 `x` 展成 `∑ of c_i * alpha^i`，用 `red_of`/`red_root` 逐项取像，
   再用 `Basis.equivFun_self` 抽取坐标。由此得到
   `red_liftRho`、`red_liftMu`：模 2 约化与两个提升交换。

5. **`red` 满射**：`red_surjective`。对 `x : F`，把 `coordsF x` 的每个坐标用
   `ZMod.castHom_surjective` 提升到 `A k`，再用幂基拼回 `R k`。

6. **`F` 上的 Frobenius 事实**：
   - `a ^ 4 ≠ a`：若 `a^4 = a`，则幂基坐标中 `baseF 4 = baseF 1`，但坐标
     抽取给出 `0 = 1`（`Basis.equivFun_self`），矛盾。
   - `Frob_iterate_two_apply : Frob^[2] x = x ^ 4`，故
     `frob_iterate_two_ne_id : Frob^[2] ≠ id`。
   - `frob_bijective`：`F` 是域，`Frob (x - y) = 0 → (x - y)^2 = 0 → x = y`，
     即 `Frob` 单射；再由幂基给出 `Fintype F`（`fintypeOfFintype baseF`），
     有限集上单射即双射（`Finite.injective_iff_bijective`）。

7. **模 2 非成员性 → 提升非成员性**：
   - 若 `Frob = evalWordF w`，令 `T x = eState.symm (Frob (eState x))`。
     由 `eState_symm_evalWordF` 得 `T = evalWord w`，由 `word_into_six` 得
     `T = sixMap k`。
   - `Frob` 双射 ⇒ `T` 双射 ⇒ `sixMap k` 双射 ⇒（`sixMap_bijective_iff`）
     `k = 0 ∨ k = 1` ⇒ `T^[2] = id`（`sixMap_zero_sq`/`sixMap_one_sq`）。
   - 但 `T^[2]` 与 `Frob^[2]` 共轭，故 `Frob^[2] = id`，与
     `frob_iterate_two_ne_id` 矛盾。这就证明了 `frobenius_not_mem_wordMonoid`。
   - 若 `InLiftedMonoid k hk (sigma k hk)`，即 `sigma k hk = evalWordLift w`，
     对任意 `x : F` 取 `y` 使 `red y = x`（`red_surjective`），则
     ```
     Frob x = Frob (red y) = red (sigma y) = red (evalWordLift w y)
            = evalWordF w (red y) = evalWordF w x
     ```
     （用到 `red_sigma_apply`、`red_evalWordLift`、`red_surjective`），
     与 `frobenius_not_mem_wordMonoid` 矛盾。证毕。

---

## 4. 复现与验证

环境：Lean `4.36.0`，Mathlib `v4.36.0`（`lean/` 目录下 `lakefile.toml` 的
`mathlib` rev `v4.36.0`）。

```powershell
$env:PATH = "C:\Users\李\AppData\Local\lean\4.36.0\bin;$env:PATH"
cd C:\Users\李\Documents\deepseek-harness\default-workspace\lean\mathlib4
lake env lean C:\Users\李\Documents\deepseek-harness\default-workspace\f2toy-model\lean\FrobeniusLiftMembership.lean
```

实测（2026-12-20）：`exit code 0`，约 `22 s`，只有两条
`Variable name hk is not explicitly referenced` 警告（来自从
`FrobeniusLift.lean` 原样复制的 `isAdicComplete_I` 与 `root_unique`，原文件也有
同样两条警告）；新写部分的警告已清零。

`#print axioms`（在临时副本上执行，未改动仓库文件）对以下定理全部只给出
`[propext, Classical.choice, Quot.sound]`：

`sigma_not_mem_lifted_monoid`、`frobenius_not_mem_wordMonoid`、
`frob_bijective`、`frob_iterate_two_ne_id`、`a_pow_four_ne_a`、
`red_surjective`、`red_liftRho`、`red_liftMu`、`coords_liftRho`、
`red_evalWordLift`、`sixMap_bijective_iff`、`f2_irreducible`。

没有使用 `sorry`、`admit`、`native_decide`、新 `axiom`、`set_option`、
`unsafe` 或 `implemented_by`；有限计算（`six_*`、`sixMap_bijective_iff` 等）
全部是内核 `decide`。文件里 `decide` 的出现位置仅有限层与 `boolEquivZ2`。

---

## 5. 实现细节与遇到的问题

- **自包含复制**：用规定的 `cd mathlib4; lake env lean <文件>` 检查时，仓库的
  `lean/` 不在 `LEAN_PATH` 上，且没有 `lean/.lake`。因此新文件不 import 任何
  本地模块：
  - 有限层从 `FrobeniusNotInL.lean` 的早期自包含版本复制而来；
  - `f2`、`f2_irreducible` 证书、`R k`/`red`/`sigma`/`red_sigma_apply` 等从
    `FrobeniusLift.lean` 原样复制。
  这样新文件可以单独编译，命名空间独立，不与原有文件冲突。
- **`FrobeniusNotInL.lean` 在本任务期间被别的改动重构成 import `F2Toy`**：
  第一次机械抽取行号时抽到的是别名（`abbrev State := F2Toy.State`），在只有
  Mathlib 的 `LEAN_PATH` 下报 `Unknown identifier F2Toy.State`。改成把原有限层
  定义与 `decide` 证明直接内联（自包含）后通过。没有修改
  `FrobeniusNotInL.lean`。
- **缺少 import**：`Polynomial.irreducible_iff_dvd_X_pow_card_pow_sub_X_and_isCoprime`
  需要 `Mathlib.FieldTheory.Finite.Extension` / `Finite.Basic`（以及
  `Mathlib.GroupTheory.OrderOfElement`），补上后 `f2_irreducible` 正常。
- **`coords` 是普通 `noncomputable def`**：`rw` 末尾的 `rfl` 不展开 semireducible
  定义，展开 `coords` 的等式改用 `simp [coords]` 消掉。
- **`coords_liftRho`/`coords_liftMu`**：直接 `simp [liftRho, coords, ...]`
  会把 `Basis.equivFun.symm` 展开成 `Finsupp` 求和；改成
  `change coords k hk ((coords k hk).symm (...)) i = _` 后用
  `LinearEquiv.apply_symm_apply` 再 `rfl`。
- **`coordsF_red` 的 `hx` 展开**：`rw [← sum_equivFun]` 会把等式两边的 `x`
  都重写掉，要用 `conv_lhs => rw [← (baseR k hk).sum_equivFun x]` 只重写左边。
- **`baseF_apply` 方向**：`hterm` 中要把 `a ^ i` 换回幂基向量，需
  `rw [← baseF_apply]`。
- **`eState_symm_evalWordF` 的 `nil` 情形**：`evalWordF []` 不按 `rfl` 归约到 `id`，
  改成 `simp [evalWordF, evalWord]`。
- **避免用 `obtain ⟨x, hx⟩ := eState.surjective y` 后手写重写**：直接把
  `eState.symm y` 代入 `T^[2]`，用 `eState.apply_symm_apply` 收尾，更稳。

---

## 6. 已证 / 边界

**已证：**

- 对每个 `k ≥ 1`：`sigma k hk ∉ InLiftedMonoid k hk`，其中：
  - `R k = (Z/2^k)[x]/(x^6+x+1)`；
  - `liftRho`、`liftMu` 是 `ρ, μ` 在幂基 `1, α, …, α^5` 下的 `0/1` 矩阵提升
    （`A k`-线性，且与 `f2toy` 的 `apply_linear` 约定一致）；
  - `InLiftedMonoid` 是这两个提升生成的复合幺半群（任意有限词）。
- 模 2 层：`rhoF, muF` 关于幂基坐标与有限层 `rho, mu` 通过双射 `eState`
  共轭；`Frob = (x ↦ x²)` 不是它们的词（`frobenius_not_mem_wordMonoid`）。
- 提升层辅助事实：`red` 与 `liftRho`、`liftMu`、`sigma` 交换；`red` 满射；
  `F` 上 `Frob` 双射且 `Frob^[2] ≠ id`（`a^4 ≠ a`）。
- 有限层：六元正常形、`sixMap_bijective_iff`、`sixMap_zero_sq/one_sq` 等
  （自包含副本）。

**边界 / 未做：**

- 只处理截断环 `R k = (ZMod (2^k))[x]/(x^6+x+1)`（`k ≥ 1`）；没有构造完整的
  `Z₂` 未分歧扩张，也没有一般 `p` 或一般不可约多项式的理论。`k = 0` 不在定理
  范围（所有主定理带 `hk : 0 < k`）。
- **`sigma_k` 的阶恰为 6** 这一半不在本文件里重新证明：它由
  `FrobeniusLift.lean` 的 `frobenius_lift_order` 给出。本文件只复制了定义
  `sigma` 所需的 Hensel 构造与 `red_sigma_apply`，没有复制阶的证书；两半合起来
  才是 `NOTES.md` 第 3 条的完整陈述。
- 这里的“提升”特指上述幂基下 `0/1` 矩阵的 `A k`-线性提升；没有讨论其他
  基下的提升或非线性的提升。`σ_k` 是环自同态（因此是 `A k`-线性的），
  `ρ_k, μ_k` 只是 `A k`-线性（加性）映射，不是环同态。
- 没有修改 `LEAN_MODULE_MAP.md`、`lakefile.toml` 的 `defaultTargets`、
  `NOTES.md`、`PROOF_LEDGER.md` 或版本号/`CHANGELOG`（按任务约定只新增
  `lean/FrobeniusLiftMembership.lean` 与本文件）。

这是一条有限结构 + 2 进提升的 toy 定理，不涉及算术张量几何或数论猜想。
