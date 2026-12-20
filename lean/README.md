# Lean 形式化

本目录是一个独立的 Lake 包：`lean-toolchain` 固定 Lean `4.36.0`，`lakefile.toml` + `lake-manifest.json` 固定 mathlib4 `v4.36.0`（`rev fc4f59e577feb1a4956671bc04ac18aaaf8cd842`）及其 8 个依赖。三个 Lean 模块都没有 `sorry`/`admit`/`axiom`，也没有用 `native_decide`；不新增公理。

## `F2Toy.lean` — 有限层核心

- 状态空间 `State = Fin 6 → Bool`；反序 `rho`、复制映射 `mu`；
- 六个正常形映射 `sixMap : Fin 6 → State → State`；
- `six_closed`（闭包）、`six_distinct`（互异）；
- `word_into_six` / `six_into_word`（任意 `rho, mu` 词恰落到这六个映射）；
- 总结定理 `finite_layer_exactly_six`；
- `six_idempotent_iff`：幂等元恰为 `id`（索引 0）与 `mu²`（索引 4）；
- `six_unit_iff`：单位恰为 `id`（0）与 `rho`（1），配合 `rho_involution` 得单位群为 `C₂`；
- `affineMap`、`affine_distinct`、`affine_closed`、`affineMap_eq_translation_comp`、`affine_monoid_exactly_384`：由所有平移与 `L` 生成的仿射幺半群恰是 `{x ↦ sixMap k x ⊕ c}`，参数唯一，共 `6 × 64 = 384` 个元素。

这对应 [CONJECTURES.md](../CONJECTURES.md) 第 5 条与 [NOTES.md](../NOTES.md)「仿射层的闭包」。`PROOF_LEDGER.md` 有限层一行中“幂等元/可逆元分类、仿射闭包大小 384”现在有 Lean 覆盖；“Frobenius 不属于 L”仍未形式化，见 [LEAN_NEXT_STEPS.md](../LEAN_NEXT_STEPS.md)。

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
```

两个文件均无输出即通过（exit 0）。

## 验证状态（2026-12-19，本地，Lean 4.36.0 + mathlib4 v4.36.0）

- `lake env lean ...\lean\F2Toy.lean`：exit 0、无输出，约 17.4 s；
- `lake env lean ...\lean\Frobenius.lean`：exit 0、无输出，约 8.4 s；
- `lake build`（`lean/`，本地 mathlib4 依赖走 junction，无网络）：exit 0，4213 jobs，约 18.8 s，无编译警告；
- `#print axioms`：`finite_layer_exactly_six`、`six_idempotent_iff`、`six_unit_iff`、`affine_distinct`、`affine_closed`、`affine_monoid_exactly_384`、`frobenius_order`、`frobenius_iterate_apply`、`frobenius_fixed_card` 只依赖 `[propext, Classical.choice, Quot.sound]`；
- 时间对比：原先整包 `import Mathlib` 在本机冷缓存下约 427 s；改为 `Mathlib.Tactic.FinCases` / `Mathlib.Data.Fintype.*` 等窄导入后 `F2Toy.lean` 约 17 s，新增的 `Frobenius.lean` 约 8 s；
- GitHub Actions 目前仍未编译 Lean：`.github/workflows/` 未改动，`actionlint` 对现有 3 个 workflow 通过（exit 0）。CI 的取舍、障碍和草案见根目录 [LEAN_NEXT_STEPS.md](../LEAN_NEXT_STEPS.md)。

**范围**：覆盖有限层核心、仿射闭包、`GaloisField 2 d` 的 Frobenius 阶/固定点数，以及 5 个经典数论定理的入口包装（共 30 个 theorem）；没有形式化域层实现（log/antilog 表）、2 进层、Hodge、abelian、adelic、truth、selfref、polar、tensor_graph 或公理系统全文。
