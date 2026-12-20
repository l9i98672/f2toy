# 有限 Frobenius 不属于 `L`：Lean 形式化记录

日期：2026-12-20

目标：形式化 `NOTES.md` 第 2 条——在 `V = State = Fin 6 → Bool` 装成
`F_64` 后，Frobenius `σ : x ↦ x^2` 不属于由 `rho`、`mu` 生成的六元幺半群
`L = {I, rho, mu, mu∘rho, mu², mu³}`。

**结论：完整证明已完成，并且证明了一个不依赖基选择的加强版。**
新增文件只有 `lean/FrobeniusNotInL.lean`（以及本记录）。

## 1. 形式化结果

全部结果位于命名空间 `FrobeniusNotInL`，文件
`lean/FrobeniusNotInL.lean`。核心定理：

```lean
theorem frobenius_transfer_not_sixMap
    (e : State ≃ GaloisField 2 6) (k : Fin 6) :
    ¬ (∀ x : State, transfer e x = sixMap k x)
```

其中
`transfer e := fun x => e.symm (frobEquiv (e x))`，
`frobEquiv : GaloisField 2 6 ≃ₐ[ZMod 2] GaloisField 2 6` 是 Mathlib 的
Frobenius 自同构，即 `x ↦ x^2`（`frobEquiv_apply`）。

等价地，在 `F_64` 上把六个映射搬运过去：

```lean
theorem frobenius_not_mem_transferred_sixMap
    (e : State ≃ GaloisField 2 6) (k : Fin 6) :
    (⇑frobEquiv : GaloisField 2 6 → GaloisField 2 6) ≠
      fun y => e (sixMap k (e.symm y))
```

以及词形式的 `L`：

```lean
theorem frobenius_transfer_not_inL (e : State ≃ GaloisField 2 6) :
    ¬ InL (fun x : State => e.symm (frobEquiv (e x)))
```

其中 `InL f := ∃ w : List Bool, ∀ x, f x = evalWord w x`，并且
`inL_iff_sixMap` 证明它与“存在 `k : Fin 6` 使 `f` 与 `sixMap k` 处处相等”
等价。

## 2. 证明思路：不需要选基

原 `NOTES.md` 的证明用了坐标：秩为 6 的只有 `I`、`rho`，而 `ρ(1)=e_6`、
`σ(1)=1`。形式化时我们发现非成员性实际上是基无关的，因此证明比“固定一个
`F₂`-线性等价然后做矩阵计算”更强：

1. 任意给定双射 `e : State ≃ GaloisField 2 6`，令
   `T_e = e.symm ∘ σ ∘ e`。`T_e` 是双射，且 `T_e` 的平方不是 `id`：
   若 `T_e^[2] = id`，与 `e` 共轭可得 `σ^[2] = id`，从而
   `σ ^ 2 = 1`，于是 `orderOf σ ∣ 2`；但 `frobEquiv_order` 给出
   `orderOf σ = 6`，而 `6 ∤ 2`，矛盾。
   （`transfer_iterate` 证明共轭与迭代交换；
   `transfer_iterate_two_ne_id` 给出 `(transfer e)^[2] ≠ id`。）
2. 有限计算 `sixMap_injective_iff` / `sixMap_bijective_iff`：
   六个 `sixMap k` 中只有 `k = 0`（`id`）和 `k = 1`（`rho`）是单射/双射；
   `sixMap_zero_sq`、`sixMap_one_sq` 给出这两者的平方均为 `id`。
3. 若 `T_e = sixMap k`，则 `sixMap k` 是双射，故 `k = 0 ∨ k = 1`；
   于是 `T_e^[2] = sixMap k^[2] = id`，与第 1 步矛盾。

由于这个论证对**每一个双射** `e` 成立，它自动覆盖每一个 `F₂`-线性等价
`State ≃ₗ[ZMod 2] GaloisField 2 6`——线性等价当然是双射。因此本文件
没有构造具体的基、矩阵或 `State` 上的 `ZMod 2`-模结构，也不需要它们。

## 3. 文件里的主要定义与定理

有限层（逐字重复 `F2Toy.lean` 中的对应定义，原因见第 5 节）：

- `State := Fin 6 → Bool`，`rho`，`mu`，`sixMap : Fin 6 → State → State`；
- `gen`，`evalWord`；
- `six_closed`、`six_distinct`、`word_into_six`、`six_into_word` 与汇总
  `finite_layer_exactly_six`：`⟨rho, mu⟩` 恰好是六个正常形映射；
- `InL` 与 `inL_iff_sixMap`；
- `bxor`、`sixMap_bxor`、`sixMap_zero`：六个映射都是 `F₂`-线性映射
  （坐标异或加法、零元保持）。

可判定计算：

- `sixMap_injective_iff`：`∀ k, Function.Injective (sixMap k) ↔ k = 0 ∨ k = 1`，
  由 `decide` 在有限状态空间上直接核验；
- `sixMap_bijective_iff`：同样结论对 `Function.Bijective` 成立，经
  `Finite.injective_iff_bijective` 从前者得到；
- `sixMap_zero_sq`、`sixMap_one_sq`：`id` 和 `rho` 的平方都是 `id`。

Frobenius 与搬运：

- `frobEquiv`、`frobEquiv_apply : frobEquiv x = x ^ 2`；
- `frobEquiv_order : orderOf frobEquiv = 6`；
  `frobEquiv_pow_two_ne_one`、`frobEquiv_iterate_two_ne_id`；
- `transfer`、`transfer_iterate`、`transfer_iterate_two_ne_id`；
- `frobenius_transfer_not_sixMap`（主定理）、
  `frobenius_not_mem_transferred_sixMap`、`frobenius_transfer_not_inL`；
- `nonempty_state_equiv : Nonempty (State ≃ GaloisField 2 6)`：
  `GaloisField.card` 给出 `|F_64| = 64`，`Fintype.equivOfCardEq` 给出双射，
  说明主定理不是空论。

## 4. 复现与验证

环境：Lean `4.36.0`，Mathlib `v4.36.0`（`rev fc4f59e577feb1a4956671bc04ac18aaaf8cd842`）。

```powershell
$env:PATH = "C:\Users\李\AppData\Local\lean\4.36.0\bin;$env:PATH"
cd C:\Users\李\Documents\deepseek-harness\default-workspace\lean\mathlib4
lake env lean C:\Users\李\Documents\deepseek-harness\default-workspace\f2toy-model\lean\FrobeniusNotInL.lean
```

实测（2026-12-20）：exit code `0`，无任何输出，约 `19.6 s`。

`#print axioms`（在临时副本上执行，未改动仓库文件）对以下定理全部给出
`[propext, Classical.choice, Quot.sound]`：

`finite_layer_exactly_six`、`sixMap_injective_iff`、`sixMap_bijective_iff`、
`sixMap_bxor`、`inL_iff_sixMap`、`frobEquiv_order`、
`frobEquiv_iterate_two_ne_id`、`frobenius_transfer_not_sixMap`、
`frobenius_not_mem_transferred_sixMap`、`frobenius_transfer_not_inL`、
`nonempty_state_equiv`。

没有使用 `sorry`、`admit`、`native_decide`、新 `axiom`、`set_option`、
`unsafe` 或 `implemented_by`；有限计算全部由内核 `decide` 完成。
（`six_distinct`、`six_closed` 等也只用 `decide`。）

## 5. 实现细节与障碍记录

- **自包含原因**：仓库的 `lean/F2Toy.lean` 与 `lean/Frobenius.lean` 是独立
  模块；用规定的 `cd mathlib4; lake env lean <文件>` 单独检查新文件时，
  `F2Toy` / `Frobenius` 不在 `LEAN_PATH` 上，且仓库里没有 `lean/.lake`。
  因此新文件自包含：重复了 `State`、`rho`、`mu`、`sixMap`、`gen`、
  `evalWord` 及相应证明（都在 `FrobeniusNotInL` 命名空间，不与 `F2Toy`
  冲突），Frobenius 部分直接调用 Mathlib。
- **遇到的唯一计算障碍**：最初直接对
  `∀ k, Function.Bijective (sixMap k) ↔ k = 0 ∨ k = 1` 做 `decide` 触发
  `maximum recursion depth has been reached`（6 个映射 × 注入性 × 满射性
  的嵌套可判定搜索太大）。改成先判定注入性 `sixMap_injective_iff`
  （`decide` 直接通过），再用有限类型引理
  `Finite.injective_iff_bijective` 得到双射版本。
- 为控制编译时间，只导入
  `Mathlib.FieldTheory.Finite.GaloisField` 与 `Mathlib.Tactic.FinCases`，
  没有 `import Mathlib`。

## 6. 边界

- **已证**：`NOTES.md` 第 2 条的非成员性；对任意双射（因而任意
  `F₂`-线性等价、任意基）都成立；六个 `sixMap` 恰是 `L` 的元素；它们是
  `F₂`-线性的；只有 `id`、`rho` 是双射且平方为 `id`；`GaloisField 2 6`
  上 Frobenius 的阶为 6。
- **未证 / 未做**：
  - 没有形式化 `NOTES.md` 第 3 条（2 进提升 `R_k`、`σ_k` 阶为 6、
    Hensel 唯一性），也没有形式化第 1 条的完整乘法表（只证了 `L` 是六个
    正常形，及 F2Toy 已有关系的自包含版本）；
  - 没有证明非满秩四个映射的精确秩 `4, 4, 2, 2`；这里只判定了是否为
    双射（满秩 6），这已足够证明非成员性；
  - 没有选取具体多项式模型 `F₂[x]/(x^6+x+1)`，也没有给出 `rho`、`mu`
    在某个坐标基下的显式矩阵；`GaloisField 2 6` 是 Mathlib 的抽象分裂域
    模型，非成员性用共轭/阶论证绕开了基的选择；
  - 没有改动 `lean/lakefile.toml` 的 `defaultTargets`，也没有改动
    `lean/README.md`、`NOTES.md`、`PROOF_LEDGER.md` 等文件（按任务约定
    只新增本文件与 `lean/FrobeniusNotInL.lean`）。

这是一条关于有限 toy 结构的小定理，不涉及算术张量几何或数论猜想。
