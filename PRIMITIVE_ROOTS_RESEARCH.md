# 有限域单位群的阶分布与本原根计数：Lean 形式化记录

日期：2026-12-20

目标：在 f2toy 0.54.0 仓库新增 `lean/PrimitiveRoots.lean`，形式化

- 素数模 `p` 下，`(ZMod p)ˣ` 中阶恰为 `d`（`d ∣ p - 1`）的元素数为 `Nat.totient d`；
- 本原根（阶为 `p - 1` 的单位）的个数为 `Nat.totient (p - 1)`，以及本原根存在；
- 将同样的计数推广到任意有限域 `K` 与具体构造 `GaloisField p n`（`n ≠ 0`）；
- 附带 `d` 次单位根个数（`Nat.gcd d (q - 1)`）与阶数分拆求和恒等式。

**结论：全部证明完成，无 `sorry`/`admit`/`native_decide`/新公理，单独编译通过（exit 0，无输出无警告）。**
本任务只新增 `lean/PrimitiveRoots.lean` 与本文件，没有改版本号、`CHANGELOG`、`lakefile.toml`、
`F2ToyAll.lean`、`lean/README.md` 或任何其他仓库文件。未联网、未使用代理。

---

## 1. 文件与规模

- 新文件：`lean/PrimitiveRoots.lean`（331 行，命名空间 `F2Toy`）。
- 23 条具名 `theorem`，外加 1 条具体的 `example`（`p = 7` 时本原根个数为 2）。
- 只依赖 Mathlib 既有模块，导入：
  - `Mathlib.FieldTheory.Finite.Basic`
  - `Mathlib.FieldTheory.Finite.GaloisField`
  - `Mathlib.GroupTheory.SpecificGroups.Cyclic`
  - `Mathlib.RingTheory.IntegralDomain`
  - `Mathlib.RingTheory.RootsOfUnity.PrimitiveRoots`

未导入仓库内其他 Lean 模块，因此不依赖其他本地 `.olean`，可直接从 mathlib4 目录用
`lake env lean <本文件>` 单独编译。

---

## 2. 主要定理

### 2.1 一般有限域

```lean
/-- 有限域 K（q = Fintype.card K）中，对 d ∣ q - 1，阶恰为 d 的单位有 φ(d) 个。 -/
theorem card_orderOf_eq_totient_units {K : Type*} [Field K] [Fintype K]
    {d : ℕ} (hd : d ∣ Fintype.card K - 1) :
    Nat.card {x : Kˣ // orderOf x = d} = Nat.totient d

/-- 同样的计数写成域元素 x : K；零元阶为 0，不影响 d > 0 的情形。 -/
theorem card_orderOf_eq_totient_field {K : Type*} [Field K] [Fintype K]
    {d : ℕ} (hd : d ∣ Fintype.card K - 1) :
    Nat.card {x : K // orderOf x = d} = Nat.totient d

/-- 不假设 d ∣ q - 1：单位群中阶为 d 的元素数为 φ(d)（整除时）或 0（不整除时）。 -/
theorem card_orderOf_units_eq_ite {K : Type*} [Field K] [Fintype K] (d : ℕ) :
    Nat.card {x : Kˣ // orderOf x = d} =
      if d ∣ Fintype.card K - 1 then Nat.totient d else 0

/-- 域元素版本的不整除情形需要 d ≠ 0（因为 0 : K 的阶是 0）。 -/
theorem card_orderOf_field_eq_ite {K : Type*} [Field K] [Fintype K]
    {d : ℕ} (hd0 : d ≠ 0) :
    Nat.card {x : K // orderOf x = d} =
      if d ∣ Fintype.card K - 1 then Nat.totient d else 0
```

本原根与配套计数：

```lean
theorem exists_primitiveRoot_field {K : Type*} [Field K] [Fintype K] :
    ∃ g : Kˣ, orderOf g = Fintype.card K - 1

theorem card_primitiveRoots_field {K : Type*} [Field K] [Fintype K] :
    Nat.card {x : Kˣ // orderOf x = Fintype.card K - 1} =
      Nat.totient (Fintype.card K - 1)

/-- 与 Mathlib 的 `primitiveRoots` 有限集对接。 -/
theorem card_primitiveRoots_field_finset {K : Type*} [Field K] [Fintype K] :
    #(primitiveRoots (Fintype.card K - 1) K) = Nat.totient (Fintype.card K - 1)

/-- 有限域中 d 次单位根的个数（对 d = 0 也成立，此时两边都等于 q - 1）。 -/
theorem card_pow_eq_one_units_field {K : Type*} [Field K] [Fintype K] (d : ℕ) :
    Nat.card {x : Kˣ // x ^ d = 1} = Nat.gcd d (Fintype.card K - 1)

/-- 按阶分拆后求和恢复单位群阶。 -/
theorem sum_card_orderOf_units_field {K : Type*} [Field K] [Fintype K] :
    ∑ d ∈ (Fintype.card K - 1).divisors, Nat.card {x : Kˣ // orderOf x = d}
      = Fintype.card K - 1
```

### 2.2 素数模 `ZMod p`

```lean
theorem card_orderOf_eq_totient_zmod (p : ℕ) [Fact p.Prime] {d : ℕ} (hd : d ∣ p - 1) :
    #{x : (ZMod p)ˣ | orderOf x = d} = Nat.totient d

theorem card_orderOf_units_eq_ite_zmod (p : ℕ) [Fact p.Prime] (d : ℕ) :
    #{x : (ZMod p)ˣ | orderOf x = d} =
      if d ∣ p - 1 then Nat.totient d else 0

theorem card_orderOf_eq_totient_field_zmod (p : ℕ) [Fact p.Prime] {d : ℕ} (hd : d ∣ p - 1) :
    #{x : ZMod p | orderOf x = d} = Nat.totient d

theorem card_pow_eq_one_units_zmod (p : ℕ) [Fact p.Prime] (d : ℕ) :
    #{x : (ZMod p)ˣ | x ^ d = 1} = Nat.gcd d (p - 1)

/-- 每个素数都有本原根（模 p 的原根）。 -/
theorem exists_primitiveRoot_zmod (p : ℕ) [Fact p.Prime] :
    ∃ g : (ZMod p)ˣ, orderOf g = p - 1

/-- 模 p 本原根个数为 φ(p - 1)，以单位群元素表述。 -/
theorem card_primitiveRoots_zmod (p : ℕ) [Fact p.Prime] :
    #{g : (ZMod p)ˣ | orderOf g = p - 1} = Nat.totient (p - 1)

/-- 模 p 本原根个数为 φ(p - 1)，以 Mathlib 的 `IsPrimitiveRoot`（在 `ZMod p` 上）表述。 -/
theorem card_isPrimitiveRoot_zmod (p : ℕ) [Fact p.Prime] :
    #{g : ZMod p | IsPrimitiveRoot g (p - 1)} = Nat.totient (p - 1)

/-- Mathlib 的 `primitiveRoots (p - 1) (ZMod p)` 有限集计数。 -/
theorem card_primitiveRoots_zmod_finset (p : ℕ) [Fact p.Prime] :
    #(primitiveRoots (p - 1) (ZMod p)) = Nat.totient (p - 1)
```

具体检查（`example`）：

```lean
example : #{g : ZMod 7 | IsPrimitiveRoot g 6} = 2 := by
  rw [@card_isPrimitiveRoot_zmod 7 ⟨by decide⟩]
  decide
```

### 2.3 `GaloisField p n`

`GaloisField p n` 只带有 `Finite` 实例而没有全局 `Fintype` 实例，因此定理结论统一用
`Nat.card {… // …}` 表述（不要求调用者挑选 `Fintype` 实例）；`n ≠ 0` 来自
`GaloisField.card` 的前提。

```lean
theorem card_orderOf_eq_totient_galoisField {p n d : ℕ} [Fact p.Prime] (hn : n ≠ 0)
    (hd : d ∣ p ^ n - 1) :
    Nat.card {x : (GaloisField p n)ˣ // orderOf x = d} = Nat.totient d

theorem card_orderOf_galoisField_eq_ite {p n d : ℕ} [Fact p.Prime] (hn : n ≠ 0) :
    Nat.card {x : (GaloisField p n)ˣ // orderOf x = d} =
      if d ∣ p ^ n - 1 then Nat.totient d else 0

theorem card_pow_eq_one_units_galoisField {p n d : ℕ} [Fact p.Prime] (hn : n ≠ 0) :
    Nat.card {x : (GaloisField p n)ˣ // x ^ d = 1} = Nat.gcd d (p ^ n - 1)

theorem exists_primitiveRoot_galoisField {p n : ℕ} [Fact p.Prime] (hn : n ≠ 0) :
    ∃ g : (GaloisField p n)ˣ, orderOf g = p ^ n - 1

theorem card_primitiveRoots_galoisField {p n : ℕ} [Fact p.Prime] (hn : n ≠ 0) :
    Nat.card {g : (GaloisField p n)ˣ // orderOf g = p ^ n - 1} =
      Nat.totient (p ^ n - 1)

theorem card_primitiveRoots_galoisField_finset {p n : ℕ} [Fact p.Prime] (hn : n ≠ 0) :
    #(primitiveRoots (p ^ n - 1) (GaloisField p n)) = Nat.totient (p ^ n - 1)
```

---

## 3. 证明路径

核心链条全部来自 Mathlib，没有手工重证循环群结构定理：

1. **有限域单位群循环。**
   `Mathlib.RingTheory.IntegralDomain` 中有
   `instance [Finite Rˣ] : IsCyclic Rˣ`（`[CommRing R] [IsDomain R]`）。
   对 `[Field K] [Fintype K]`，`Kˣ` 有限（`Finite Kˣ` 由 `Finite K` 经 `Units` 得到），
   于是 `IsCyclic Kˣ` 由实例搜索直接得到，无需额外导入 `ZMod` 循环性定理。

2. **循环群的阶分布。**
   `IsCyclic.card_orderOf_eq_totient` 给出：若 `d ∣ Fintype.card G` 且 `[IsCyclic G] [Fintype G]`，
   则 `#{a : G | orderOf a = d} = Nat.totient d`。对 `G = Kˣ` 使用
   `Fintype.card_units (α := K) : Fintype.card Kˣ = Fintype.card K - 1`
   （需要 `[DecidableEq K]`，由证明内 `classical` 提供），把假设 `d ∣ Fintype.card K - 1`
   转成 `d ∣ Fintype.card Kˣ`。`Nat.card` 子类型计数经
   `Nat.card_eq_fintype_card` 与 `Fintype.card_subtype` 转成 `Finset` 过滤计数。

3. **从单位到域元素。**
   `orderOf_zero K : orderOf (0 : K) = 0`；在 `d ∣ q - 1` 时 `q - 1 > 0`（`Fintype.one_lt_card`
   与 `omega`），故 `d ≠ 0`，零元不贡献。过滤集之间有
   `filter (orderOf · = d) = (filter (orderOf · = d) on Kˣ).image Units.val`：
   正向用 `Units.mk0`、`orderOf_units`、`Units.val_mk0`，反向用 `orderOf_units` 与
   `Units.val_injective` 配合 `Finset.card_image_of_injective`。

4. **不整除时为 0。**
   对任意 `x : Kˣ`，`orderOf_dvd_card : orderOf x ∣ Fintype.card Kˣ`；若
   `orderOf x = d` 且 `¬ d ∣ q - 1`，再用 `← Fintype.card_units` 即得矛盾。
   于是过滤集为空（`Finset.filter_eq_empty_iff`）。

5. **本原根存在与计数。**
   `IsCyclic.exists_generator` 给出生成元 `g : Kˣ`；`orderOf_eq_card_of_forall_mem_zpowers`
   说明 `orderOf g = Nat.card Kˣ`，再改写 `Nat.card_eq_fintype_card` 与 `Fintype.card_units`。
   `IsPrimitiveRoot.card_primitiveRoots` 则直接给出 `primitiveRoots (q - 1) K` 的计数：
   先用 `IsPrimitiveRoot.coe_units_iff` 与 `IsPrimitiveRoot.iff_orderOf` 把生成元转成
   Mathlib 的 `IsPrimitiveRoot` 谓词。

6. **`d` 次单位根个数。**
   `{x : Kˣ // x ^ d = 1}` 经 `Nat.card_congr (Equiv.subtypeEquivRight …)` 与
   `(powMonoidHom d : Kˣ →* Kˣ).ker` 等势（用 `MonoidHom.mem_ker`、`powMonoidHom_apply`）；
   `IsCyclic.card_powMonoidHom_ker` 给出 `Nat.card (powMonoidHom d).ker = (Nat.card Kˣ).gcd d`；
   最后改写 `Nat.card_eq_fintype_card`、`Fintype.card_units`、`Nat.gcd_comm`。

7. **阶分布求和。**
   对 `d ∈ (q - 1).divisors` 用 `Nat.mem_divisors` 得到 `d ∣ q - 1`，逐项代入
   `card_orderOf_eq_totient_units`，再用 Mathlib 的 `Nat.sum_totient`。

8. **`ZMod p`。**
   `[Fact p.Prime]` 给出 `Field (ZMod p)` 与（经 `ZMod.fintype` 的）`Fintype (ZMod p)`；
   `ZMod.card p : Fintype.card (ZMod p) = p` 把一般有限域定理特化到 `p - 1`。
   `card_isPrimitiveRoot_zmod` 用 `IsPrimitiveRoot.iff_orderOf` 把
   `#{g : ZMod p | IsPrimitiveRoot g (p - 1)}` 化为 `orderOf g = p - 1` 的过滤集，再用
   `card_orderOf_field_eq_ite`（`d = p - 1 ≠ 0` 由 `Nat.sub_ne_zero_of_lt` 与素数 `p > 1` 得到）。

9. **`GaloisField p n`。**
   在证明内 `let : Fintype (GaloisField p n) := Fintype.ofFinite (GaloisField p n)`，
   用 `GaloisField.card hn : Nat.card (GaloisField p n) = p ^ n`
   与 `Nat.card_eq_fintype_card` 把 `Fintype.card` 换成 `p ^ n`，再套用第 2.1 节的一般定理。

---

## 4. 编译与公理核验

环境：Windows，Lean `4.36.0`（`C:\Users\李\AppData\Local\lean\4.36.0\bin`），
本地 mathlib4 `v4.36.0`（`default-workspace\lean\mathlib4`，HEAD `fc4f59e`）。

实际编译命令（按任务约定，从 mathlib4 目录用 `lake env lean` 单独编译）：

```powershell
$env:Path = 'C:\Users\李\AppData\Local\lean\4.36.0\bin;' + $env:Path
cd C:\Users\李\Documents\deepseek-harness\default-workspace\lean\mathlib4
lake env lean C:\Users\李\Documents\deepseek-harness\default-workspace\f2toy-model\lean\PrimitiveRoots.lean
```

结果：

- exit code `0`；stdout/stderr 均为空，无错误、无警告。本机热缓存下约 12 秒。
- 源码中无 `sorry`、`admit`、`native_decide`、`axiom`（正则按整词扫描，零匹配）。
- 在 `%TEMP%` 的临时副本中追加对全部 23 条具名定理的 `#print axioms`，
  编译输出逐条均为：

  ```
  depends on axioms: [propext, Classical.choice, Quot.sound]
  ```

  即只使用 Lean/Mathlib 的标准三公理，没有新公理，也没有 `sorryAx`。
  （`#print axioms` 只在临时副本上运行，未改动仓库文件。）

未运行整包 `cd lean; lake build`：本任务约定只新增上述两个文件，不能改
`lean/lakefile.toml` 的构建目标；并且工作区当时有别的任务的并行改动。按任务指定方式
单独编译已通过。

---

## 5. 边界与注意事项

1. **只适用于有限域（循环单位群情形）。**
   一般合数模 `n` 的 `(ZMod n)ˣ` 不一定循环，阶分布不再是 `φ(d)`。例如
   `(ZMod 8)ˣ ≅ C₂ × C₂`，没有阶为 4 的元素，而 `Nat.totient 4 = 2`；阶为 2 的单位有 3 个，
   而 `Nat.totient 2 = 1`。因此本文件不对一般 `ZMod n` 断言 `φ(d)` 计数。
   若需要，可另用 Mathlib 的 `ZMod.isCyclic_units_iff`（模 `n` 单位群循环的完整判定：
   `n = 1, 2, 4, p^k, 2p^k`，`p` 为奇素数）加 `[IsCyclic (ZMod n)ˣ]` 做条件版推广；
   本次没有做。

2. **一般有限域定理带 `[Fintype K]`。**
   这是为了在陈述里使用 `Fintype.card K` 与 `Nat.card` 子类型，避免 `Nat.card` 与
   `Fintype.card` 两种口径混用。`GaloisField` 只有 `Finite` 实例，所以第 2.3 节全部用
   `Nat.card {… // …}` 表述，证明内局部选 `Fintype.ofFinite` 后再调用一般定理。

3. **零元与 `d = 0`。**
   `orderOf (0 : K) = 0`，所以对域元素 `x : K` 的过滤计数在 `d = 0` 时恰有 1 个解（零元），
   而不是 `0`。因此 `card_orderOf_field_eq_ite` 显式要求 `hd0 : d ≠ 0`；
   主定理 `card_orderOf_eq_totient_field` 的假设 `d ∣ Fintype.card K - 1` 自动保证
   `d ≠ 0`（`Field` 非平凡，`q ≥ 2`）。单位群版本 `card_orderOf_units_eq_ite` 不需要这个限制
   （单位群有限，`orderOf` 不为 0），`card_pow_eq_one_units_field` 在 `d = 0` 时也成立。

4. **`GaloisField p n` 要求 `n ≠ 0`。**
   `GaloisField.card` 以及本文件的 `GaloisField` 定理都带 `hn : n ≠ 0`。`n = 0` 时
   `X ^ p ^ 0 - X = X - X = 0`，分裂域退化，元素个数不是 `p ^ 0 = 1`；本文件没有处理
   `n = 0`，也不应把 `p ^ n - 1` 的公式直接套到 `n = 0`。

5. **`p = 2` 与 `q = 2`。**
   `p - 1 = 1`，`Nat.totient 1 = 1`，`(ZMod 2)ˣ` 只有单位 `1`；`GaloisField 2 1` 同理。
   所有定理对这些退化参数照常成立，未单独列出。

6. **数学定位。**
   主计数定理是 Mathlib 的 `IsCyclic.card_orderOf_eq_totient` 与有限域单位群循环性的直接
   推论，不是新的数论定理。本文件的增量在于：把它明确地落到有限域元素、`ZMod p` 的
   “模 `p` 阶分布/本原根个数/本原根存在”、`GaloisField p n`，并与 Mathlib 的
   `IsPrimitiveRoot` / `primitiveRoots` 接口及 `d` 次单位根计数接起来。

---

## 6. 改动范围与后续集成建议

- 本次只新建：
  - `lean/PrimitiveRoots.lean`
  - `PRIMITIVE_ROOTS_RESEARCH.md`（本文件）
- 没有修改：`lean/lakefile.toml`、`lean/F2ToyAll.lean`、`lean/README.md`、
  `LEAN_MODULE_MAP.md`、版本号、`CHANGELOG.md`、任何 Python 源码或测试。
- 工作区中同时可见的并行改动（`f2toy/_certificate_checker.py`、`f2toy/certify.py`、
  `lean/GenericCertificates.lean`、`tests/test_certificates_generic.py`）属于其他任务，
  本任务未触碰、未验证。
- 若 lead 要把它接入整包构建，可考虑（本次均未执行）：
  1. 在 `lean/lakefile.toml` 增加 `[[lean_lib]] name = "PrimitiveRoots"` 并加入
     `defaultTargets`（文件不依赖本地模块，也可直接由 `lake env lean` 编译）；
  2. 在 `lean/F2ToyAll.lean` 中 `import PrimitiveRoots`；
  3. 在 `lean/README.md`、`LEAN_MODULE_MAP.md`、`PROOF_LEDGER.md` 补充本模块条目与
     验证记录；
  4. 若 CI 纳入 Lean 构建，随之运行该目标即可；本文件没有额外的联网或新依赖需求。
