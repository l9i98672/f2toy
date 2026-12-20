# Lean 模块地图与依赖审计（0.51.0 审计 + 0.53.0 去重记录）

> **0.53.0 状态（2026-12-20）**：已按 §6.3 对 5 个文件完成安全去重，详见 §7。下文 §1–§5 保留为 0.51.0 审计时的快照（“模块间零 import”、各表行号与声明计数均已过时），当前依赖关系与验证证据以 §7 为准。

审计日期：2026-12-20。对象：`lean/` 下现有的 11 个 Lean 模块与新增的统一入口 `lean/F2ToyAll.lean`。
0.51.0 审计时**没有修改**任何既有 Lean 文件、`lean/lakefile.toml`、版本号或 `CHANGELOG.md`；0.53.0 的去重只改了 §7.1 列出的 5 个 Lean 文件与本文件。

## 1. 结论

- **可以无冲突地统一。** 11 个模块可以同时被 `lean/F2ToyAll.lean` 导入，Lean 4.36.0 内核检查通过（exit 0，无 error / warning）。
- **没有全限定名冲突，也没有类型不兼容。** 11 个模块共 256 个用户声明（206 个 theorem/lemma + 50 个 def/abbrev/instance），全限定名两两不同。
- **模块间依赖图为空**：11 个模块互不 `import`，各自只 `import Mathlib.*`，全部是叶子模块。因此统一入口只是“汇总”，不存在导入顺序问题。
- **真正的问题是语义重复**（同一段定义/引理在别的命名空间或加后缀重抄一遍），不是编译冲突。重复集中在三组：
  1. `F2Toy.lean` ↔ `FrobeniusNotInL.lean`：20 个有限层定义/引理逐字复制到 `FrobeniusNotInL` 命名空间；
  2. `WilsonGeneral.lean` / `WilsonTwo.lean` ↔ `WilsonComposite.lean`：若干群论引理、二次幂引理和特殊情形定理被加 `_composite` 后缀重证；
  3. `Frobenius.lean` / `FrobeniusFixedField.lean` ↔ `FrobeniusFixedFieldK.lean`：一般 `k` 的版本重新证明了 `Frobenius.lean` 的计数/迭代公式，`FrobeniusFixedField.lean` 是 `k = 1` 特例但没有复用 `K` 版本。
- 这些重复**目前不阻碍在一个文件里同时使用全部结果**；如果以后要精简，建议按第 6 节分步做，且每一步都要重新跑 `lake build`。

## 2. 统一入口 `lean/F2ToyAll.lean`

文件内容只有 11 行 `import` 和一段模块文档，没有定理、没有 `sorry`/`admit`/`native_decide`/新公理：

```lean
import F2Toy
import Frobenius
import NumberTheory
import FrobeniusFixedField
import QuadraticResidues
import WilsonGeneral
import WilsonTwo
import FrobeniusNotInL
import WilsonComposite
import FrobeniusFixedFieldK
import FrobeniusLift
```

用法：`import F2ToyAll` 之后，所有公共结果仍按原命名空间访问，例如
`F2Toy.finite_layer_exactly_six`、`F2Toy.frobenius_order`、`F2Toy.fermat_little`、
`F2Toy.prod_univ_units_zmod_classification`、`FrobeniusNotInL.frobenius_transfer_not_inL`、
`FrobeniusLift.frobenius_lift_order`。

边界（不是错误）：`FrobeniusNotInL.lean` 里的 `State`/`rho`/`sixMap` 等 20 个名字与 `F2Toy` 命名空间里的同名（见 §4.1）。只 `import F2ToyAll` 不会冲突；但若同时 `open F2Toy FrobeniusNotInL`，不加限定的 `State`、`rho` 等会报歧义。**推荐一律写全限定名 `F2Toy.xxx`；`FrobeniusNotInL.xxx` 只用于该文件特有的 `InL`、`transfer`、`frobEquiv` 等。**

## 3. 模块地图

数据来自编译后 `.olean` 环境遍历（按 `Environment.constants` 归属模块统计，已剔除 `_proof_*`、`_simp_*`、`match_*`、`.eq_*`、`.congr_simp` 等自动生成辅助名）。计数是本次快照（2026-12-20 13:40–13:55）。

| 模块 | 命名空间 | 公共 theorem/lemma | 其他声明（def/abbrev/instance） | 职责 | 直接 import 的 Mathlib 模块数 |
|---|---|---:|---:|---|---:|
| `F2Toy.lean` | `F2Toy` | 20 | 8 | 有限层 `State`/`rho`/`mu`/`sixMap`、`L` 恰有 6 元、幂等元与单位、384 元仿射闭包 | 4 |
| `Frobenius.lean` | `F2Toy` | 4 | 0 | `GaloisField 2 d` 上 Frobenius 的阶、迭代公式、固定点数、`x^2=x` 的解 | 2 |
| `NumberTheory.lean` | `F2Toy` | 6 | 0 | Fermat、Euler、Wilson、Euler 判别法、单位平方计数 | 3 |
| `FrobeniusFixedField.lean` | `F2Toy` | 13 | 1 | `k = 1` 固定点集 `frobeniusFixedSubfield d` 是子域，等于素子域 `⊥`，基数 2 | 1 |
| `QuadraticResidues.lean` | `F2Toy` | 5 | 0 | `ZMod p` 平方/非平方计数、`-1` 是平方 iff `p % 4 ≠ 3` | 3 |
| `WilsonGeneral.lean` | `F2Toy` | 10 | 0 | 奇素数幂单位乘积、`x^2=1` 仅 `±1`、对合计数 | 1 |
| `WilsonTwo.lean` | `F2Toy` | 15 | 1 | 模 `2^k` 单位乘积、对合分类与计数 | 1 |
| `FrobeniusNotInL.lean` | `FrobeniusNotInL` | 28 | 10 | 任意双射传输后的 Frobenius 不属于 `L`；自包含副本 | 2 |
| `WilsonComposite.lean` | `F2Toy` | 23 | 1 | 合数模 Wilson 全分类（`WilsonNegOneModuli`、CRT 与 `2`-幂分解） | 1 |
| `FrobeniusFixedFieldK.lean` | `F2Toy` | 15 | 2 | 任意 `k` 的固定子域 `frobeniusFixedSubfieldK d k`，基数 `2 ^ gcd d k` | 2 |
| `FrobeniusLift.lean` | `FrobeniusLift` | 67 | 27 | `(ZMod 2^k)[X]/(X^6+X+1)` 上提升 Frobenius 的阶为 6 | 7 |
| **合计** | — | **206** | **50** | — | — |

依赖图：

```text
Mathlib.* ──► F2Toy            ──┐
Mathlib.* ──► Frobenius        ──┤
Mathlib.* ──► NumberTheory     ──┤
Mathlib.* ──► FrobeniusFixedField   ──┤
Mathlib.* ──► QuadraticResidues ──┤      F2ToyAll.lean（只 import，无新声明）
Mathlib.* ──► WilsonGeneral     ──┤◄─── 以上 11 个模块（彼此之间零 import）
Mathlib.* ──► WilsonTwo         ──┤
Mathlib.* ──► FrobeniusNotInL   ──┤
Mathlib.* ──► WilsonComposite   ──┤
Mathlib.* ──► FrobeniusFixedFieldK ──┤
Mathlib.* ──► FrobeniusLift     ──┘
```

说明：`lean/CertificateChecker.lean`、`lean/FiniteCertificates.lean` 是本次会话期间由其它并行工作新增的未跟踪文件，不在上述 11 个模块清单内，**没有被 `F2ToyAll.lean` 导入**。如果它们最终合入并希望纳入统一入口，需由 lead 决定是否在 `F2ToyAll.lean` 追加对应 `import` 并重新验证。

## 4. 重名与重复定义清单

### 4.1 同名不同命名空间：`F2Toy.lean` ↔ `FrobeniusNotInL.lean`（20 个，全部为逐字副本）

`FrobeniusNotInL.lean` 为保持“从 mathlib4 checkout 单文件可查”而把有限层复制进了自己的命名空间。声明与证明均相同，因此全限定名不同、可共存。行号对：

| 短名 | `F2Toy.lean` | `FrobeniusNotInL.lean` |
|---|---:|---:|
| `State` | 24 | 51 |
| `rho` | 26 | 53 |
| `mu` | 28 | 55 |
| `sixMap` | 37 | 64 |
| `rho_involution` | 45 | 72 |
| `rho_mu_comm` | 51 | 78 |
| `mu_four_eq_two` | 54 | 81 |
| `rho_mu2_eq_mu3` | 57 | 84 |
| `six_closed` | 61 | 88 |
| `six_distinct` | 67 | 94 |
| `gen` | 71 | 98 |
| `evalWord` | 74 | 101 |
| `word_into_six` | 79 | 106 |
| `six_into_word` | 103 | 130 |
| `finite_layer_exactly_six` | 116 | 160 |
| `bxor` | 145 | 173 |
| `rho_bxor` | 155 | 175 |
| `mu_bxor` | 159 | 179 |
| `sixMap_bxor` | 163 | 183 |
| `sixMap_zero` | 151 | 188 |

（`F2Toy.lean` 另有 `bxor_right_cancel`、`six_idempotent_iff`、`six_unit_iff`、`affineMap` 等仿射层内容；`FrobeniusNotInL.lean` 另有 `InL`、`sixMap_injective_iff`、`frobEquiv`、`transfer` 等，这些不重复。）

### 4.2 Wilson 三件套内部的语义重复

全限定名都不冲突（公开的重复定理被加了 `_composite` 后缀，私有引理被 `private` 修饰而内部改名），但同一段证明存在两份：

| 内容 | 原位置（行） | 重复位置（行） | 可见性 |
|---|---|---|---:|
| 有限交换群全体元素之积 = 对合之积 | `WilsonGeneral.lean:53` `prod_univ_eq_prod_filter_inv_eq` | `WilsonComposite.lean:33` `prod_univ_eq_prod_filter_inv_eq_composite`；`WilsonTwo.lean:406` `private prod_univ_eq_prod_filter_inv_eq'` | 2 公开 + 1 私有 |
| 有限循环群中非平凡对合 = 全体元素之积 | `WilsonGeneral.lean:79` `IsCyclic.prod_univ_eq_of_sq_eq_one` | `WilsonComposite.lean:323` `private isCyclic_prod_univ_eq_of_sq_eq_one` | 1 公开 + 1 私有 |
| `2 < p^k`（奇素数、`k ≥ 1`） | `WilsonGeneral.lean:120` `private two_lt_prime_pow` | `WilsonComposite.lean:355` `private two_lt_prime_pow_composite` | 均为私有 |
| `((2 : ZMod (2^k))^(k-1))^2 = 0` | `WilsonTwo.lean:137` `private sq_two_pow_sub_one` | `WilsonComposite.lean:381` `private sq_two_pow_sub_one_composite` | 均为私有 |
| `2 * 2^(k-1) = 0` in `ZMod (2^k)` | `WilsonTwo.lean:149` `private two_mul_two_pow_sub_one` | `WilsonComposite.lean:393` `private two_mul_two_pow_sub_one_composite` | 均为私有 |
| `2^(k-1) ≠ 0` in `ZMod (2^k)` | `WilsonTwo.lean:303` `private two_pow_half_ne_zero` | `WilsonComposite.lean:405` `private two_pow_half_ne_zero_composite` | 均为私有 |
| `2^(k-1) + 2 ≠ 0`（`k ≥ 3`） | `WilsonTwo.lean:317` `private two_pow_half_add_two_ne_zero` | `WilsonComposite.lean:419` `private two_pow_half_add_two_ne_zero_composite` | 均为私有 |
| `unitOneAddHalf` 定义 | `WilsonTwo.lean:233` | `WilsonComposite.lean:439` `unitOneAddHalf_composite` | 均为私有 |
| `coe_unitOneAddHalf` | `WilsonTwo.lean:247` | `WilsonComposite.lean:453` `coe_unitOneAddHalf_composite` | 均为私有 |
| `unitOneAddHalf_ne_one` / `_ne_neg_one` | `WilsonTwo.lean:357` / `369` | `WilsonComposite.lean:460` / `472` `_composite` | 均为私有 |
| 奇素数幂 Wilson：乘积 `= -1` | `WilsonGeneral.lean:130` `prod_univ_units_zmod_prime_pow_eq_neg_one` | `WilsonComposite.lean:365` `prod_univ_units_zmod_prime_pow_eq_neg_one_composite` | 2 公开 |
| `2^k`（`k ≥ 3`）乘积 `= 1` | `WilsonTwo.lean:453` `prod_univ_units_zmod_two_pow_eq_one` | `WilsonComposite.lean:485` `prod_univ_units_zmod_two_pow_eq_one_composite` | 2 公开 |
| `2^k`（`k ∈ {1,2}`）乘积 `= -1` | `WilsonTwo.lean:510` `prod_univ_units_zmod_two_pow_eq_neg_one` | `WilsonComposite.lean:523` `prod_univ_units_zmod_two_eq_neg_one_composite`、`:526` `..._four...` | 公开 |

### 4.3 Frobenius 家族内部的语义重复

- `Frobenius.lean:27` `frobenius_iterate_apply` 与 `FrobeniusFixedFieldK.lean:135` `frobeniusIterate_apply_pow` 陈述相同（`σ^[k] x = x ^ 2^k`）。
- `Frobenius.lean:38` `frobenius_fixed_card` 与 `FrobeniusFixedFieldK.lean:148` `frobeniusIterate_fixed_card` 陈述相同（固定点数 `= 2 ^ gcd d k`）。
- `FrobeniusFixedField.lean:27` `frobeniusFixedSubfield d` 是 `FrobeniusFixedFieldK.lean:50` `frobeniusFixedSubfieldK d 1` 的 `k = 1` 情形；`FrobeniusFixedField.lean:119` `frobeniusFixedSubfield_card` 对应 `FrobeniusFixedFieldK.lean:225` `frobeniusFixedSubfieldK_card d 1`；`FrobeniusFixedField.lean:109` `frobeniusFixedSubfield_eq_bot` 对应 `FrobeniusFixedFieldK.lean` 的 `frobeniusFixedSubfieldK_one_eq_bot`；闭包引理族（`zero_mem_…`/`one_mem_…`/`add_mem_…`/`neg_mem_…`/`mul_mem_…`/`inv_mem_…`）同样是 `k = 1` 与一般 `k` 两份。
- `FrobeniusNotInL.lean` 中的 `frobEquiv_order` 是 `Frobenius.lean` 的 `frobenius_order 6` 在 `GaloisField 2 6` 上的特例重证（命名空间不同，未重名）。

### 4.4 易误判为重复但实际不同的名字

- `F2Toy.card_squares_units`（`NumberTheory.lean:58`）与 `F2Toy.card_squares_units'`（`QuadraticResidues.lean:49`）：**陈述相同、名字只差一个撇号**，都是“奇素数 `p` 下单位平方恰有 `(p-1)/2` 个”。`QuadraticResidues.lean` 文档已注明是为独立编译保留的本地重述。因为全限定名不同，可共存；是 API 层面的重复，不是冲突。
- `FrobeniusLift.A`（`abbrev A (k) := ZMod (2^k)`）与 `FrobeniusLift.a`（`abbrev F` 中的 `a`）：仅大小写不同，Lean 区分大小写，不是重复。

## 5. 验证记录（本地，离线）

环境：Lean `4.36.0`（commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`），`lean-toolchain` = `leanprover/lean4:v4.36.0`；
mathlib4 检出位于 `C:\Users\李\Documents\deepseek-harness\default-workspace\lean\mathlib4`（已有预编译 `.olean`，无需联网/代理）。

关键事实：仓库 `lean/` 下没有 `.lake/`，11 个模块也没有 `.olean`；直接 `lake env lean lean/F2ToyAll.lean` 会因 `unknown module prefix 'F2Toy'` 失败。**必须先为 11 个模块生成 `.olean` 并放进 `LEAN_PATH`**。本次把 `.olean` 产物放在仓库外的临时目录（`default-workspace\tmp\leanwork\oleans2`），没有往仓库写任何构建产物。

实际执行的完整验证（PowerShell，依赖路径按本机实际路径替换）：

```powershell
$env:PATH = 'C:\Users\李\AppData\Local\lean\4.36.0\bin;' + $env:PATH
$repo = '<default-workspace>\f2toy-model\lean'
$mathlib = '<default-workspace>\lean\mathlib4'
$out = '<temp>\f2toy-oleans'
New-Item -ItemType Directory -Force -Path $out | Out-Null
$env:LEAN_PATH = $out                      # 让 lake env 把 $out 追加进 LEAN_PATH
Set-Location $mathlib
$mods = 'F2Toy','Frobenius','NumberTheory','FrobeniusFixedField','QuadraticResidues',
        'WilsonGeneral','WilsonTwo','FrobeniusNotInL','WilsonComposite',
        'FrobeniusFixedFieldK','FrobeniusLift'
foreach ($m in $mods) {
  lake env lean.exe -R $repo -o "$out\$m.olean" -i "$out\$m.ilean" "$repo\$m.lean"
  if ($LASTEXITCODE -ne 0) { throw "$m failed" }
}
lake env lean.exe -R $repo -o "$out\F2ToyAll.olean" -i "$out\F2ToyAll.ilean" "$repo\F2ToyAll.lean"
if ($LASTEXITCODE -ne 0) { throw 'F2ToyAll failed' }
```

结果（2026-12-20，两次独立跑均相同）：

- 11 个模块逐个编译全部 **exit 0**；`F2ToyAll` 编译 **exit 0**，无输出（15.3 s；纯 `lake env` 那一轮 9.9 s，整轮含冷启动 198.9 s）。
- 唯一输出是 `FrobeniusLift.lean:372` 与 `:441` 的两条**既有** linter warning（`Variable name hk is not explicitly referenced`），不是 error，与统一入口无关，本次未改动。
- 另建临时检查文件 `import F2ToyAll`，对 11 个模块各取一个代表定理 `#check`，并 `#print axioms` 12 个代表结果（`F2Toy.finite_layer_exactly_six`、`F2Toy.affine_monoid_exactly_384`、`F2Toy.frobenius_order`、`F2Toy.fermat_little`、`F2Toy.prod_univ_units_zmod_prime_pow_eq_neg_one`、`F2Toy.prod_univ_units_zmod_two_pow`、`FrobeniusNotInL.frobenius_transfer_not_inL`、`F2Toy.prod_univ_units_zmod_classification`、`F2Toy.frobeniusFixedSubfieldK_card`、`FrobeniusLift.frobenius_lift_order`、`F2Toy.frobeniusFixedSubfield_card`、`F2Toy.card_squares_zmod`）：全部 `#check` 成功，公理依赖一律只有 `[propext, Classical.choice, Quot.sound]`，exit 0。
- 对 11 个源文件扫描 `sorry`/`admit`/`native_decide`/`axiom`：只命中 `QuadraticResidues.lean` 与 `CertificateChecker.lean` 的文档注释里的说明文字，无实际使用；`F2ToyAll.lean` 不含任何证明代码。

## 6. 边界、文档漂移与后续建议

### 6.1 需要 lead 合入的事项（本次未越权改）

1. **收录新文件**：`lean/F2ToyAll.lean` 与 `LEAN_MODULE_MAP.md`（当前均为未跟踪文件，其它 Lean 文件未动）。
2. **让 CI 覆盖统一入口（可选但建议）**：`lean/lakefile.toml` 的 `defaultTargets` 与 `[[lean_lib]]` 目前都没有 `F2ToyAll`，所以现有 `lake build` 不会检查它。要纳入 CI，需要加 `"F2ToyAll"` 到 `defaultTargets` 并加 `[[lean_lib]] name = "F2ToyAll"`（是否加 `allowNonModules = true` 与原条目一致即可）；这一步本次按任务约束没有做。
3. **`lean/README.md`**：本次没有改（避免与 lead 并发编辑）。建议合并时在“编译”一节补一句：“11 个模块之外新增统一入口 `F2ToyAll.lean`，`import F2ToyAll` 可一次获得全部结果；验证前需先构建 11 个模块的 `.olean`，详见 `LEAN_MODULE_MAP.md`。”
4. **可选顺手修**：`FrobeniusLift.lean:372`、`:441` 两个未使用变量 `hk` 告警，以及 README §验证状态/范围里的数字。

### 6.2 文档数字漂移（观察，未改）

`lean/README.md` 第 131 行写“共 **199 个 theorem/lemma**”。按本次编译环境统计实为 **206 个 theorem/lemma**（另 50 个 def/abbrev/instance）。逐模块对照：README 分节与本次统计一致的是 F2Toy 20、Frobenius 4、NumberTheory 6、FixedField 13、QuadraticResidues 5、WilsonGeneral 10、WilsonTwo 15、FrobeniusNotInL 28、WilsonComposite 23；不一致的是 `FrobeniusFixedFieldK.lean`（README 写 14，实计 15）与 `FrobeniusLift.lean`（README 写 61，实计 67）。这两个文件在 2026-12-20 13:21 / 13:33 有并行改动，合并前请以最新工作树重跑统计为准。

### 6.3 重构建议（按收益/风险排序，均为后续工作，不在本次改动内）

1. **`FrobeniusNotInL.lean` 改为 `import F2Toy` 并删除 20 个副本**（收益最大：约 130 行重复）。它只需要把 `FrobeniusNotInL.lean` 中 `State`…`sixMap_zero` 的定义与引理删掉、在文件头 `import F2Toy`，并把内部引用改成 `F2Toy.xxx`（或 `open F2Toy` 后保留本命名空间的独有名字）。代价：单文件 `lake env lean FrobeniusNotInL.lean`（从 mathlib4 直接跑、无 `.olean`）将不再自包含，必须靠 `lake build` 或先构建 `F2Toy.olean`。若仍要保留自包含承诺，可至少加注释“与 F2Toy.lean 同步维护”，并考虑把 20 个名字做成 `abbrev`/`alias` 而非重证。
2. **`WilsonComposite.lean` 改为 `import WilsonGeneral` + `import WilsonTwo`，删掉 §4.2 表中的 `_composite` 公开副本与私有副本**。其公开名是带后缀的别名/重述，删除前若要 API 兼容，可把 `_composite` 名字保留为一行 `alias`/`theorem ... := 原名`。这样合数分类的证明直接复用两文件的结果，约省 200–300 行。`WilsonGeneral.lean` 与 `WilsonTwo.lean` 都是叶子，导入后不会有重名。
3. **Frobenius 家族合并**：以 `FrobeniusFixedFieldK.lean` 的任意 `k` 版本为主，`FrobeniusFixedField.lean` 的 `k = 1` 结果改为其推论（或让两者都 `import Frobenius` 复用 `frobenius_iterate_apply`/`frobenius_fixed_card`，删掉 `frobeniusIterate_apply_pow`/`frobeniusIterate_fixed_card` 的重复证明）。
4. **`card_squares_units'`**：`QuadraticResidues.lean` 改 `import NumberTheory` 后直接用 `card_squares_units`，或保留 `card_squares_units'` 为一行别名。注意 `NumberTheory.lean` 与 `QuadraticResidues.lean` 导入的 Mathlib 模块基本重合，迁移成本低。
5. 每次重构单独提交，验收标准：`lake build`（含 `F2ToyAll` target）exit 0；然后重跑上面的 `.olean` + `#print axioms` 检查，确认没有新增公理。

### 6.4 统一入口的维护约定

- 新增 Lean 模块时：把它加入 `lean/lakefile.toml` 的默认 target、`lean/F2ToyAll.lean` 的 import 列表，并在本文件的 §3 表格补一行。
- 不要给 `F2ToyAll.lean` 添加证明或定义；它只做汇总入口。
- 不要在没有确认的情况下删除旧模块名：下游可能仍在 `import F2Toy` / `import WilsonTwo` 等单模块。统一入口是**新增**，不是把旧入口合并替换。

## 7. 0.53.0 去重实施记录（2026-12-20）

实施范围遵守任务约束：只改了 `lean/FrobeniusNotInL.lean`、`lean/WilsonComposite.lean`、`lean/QuadraticResidues.lean`、`lean/FrobeniusFixedFieldK.lean`、`lean/FrobeniusFixedField.lean` 和本文件。未改 `lean/lakefile.toml`、`lean/F2ToyAll.lean`、版本号、`CHANGELOG.md`、`README.md`、`lean/README.md`、`WilsonGeneral.lean`、`WilsonTwo.lean`、`Frobenius.lean`、`NumberTheory.lean`。

### 7.1 已完成的去重项

| 文件 | 改动 | 行数（前 → 后） |
|---|---|---:|
| `lean/FrobeniusNotInL.lean` | `import F2Toy`；原先逐字复制的 20 个有限层声明改为兼容层：`State`/`rho`/`mu`/`sixMap`/`gen`/`evalWord`/`bxor` 为 `abbrev` 指向 `F2Toy.*`，13 个定理为一行证明别名。`InL`、`inL_iff_sixMap` 与全部 Frobenius 部分保持原样。 | 338 → 295（−43） |
| `lean/WilsonComposite.lean` | `import WilsonGeneral` + `import WilsonTwo`；删除 10 个 `_composite` 私有副本（`isCyclic_prod_univ_eq_of_sq_eq_one`、`two_lt_prime_pow_composite`、`sq_two_pow_sub_one_composite`、`two_mul_two_pow_sub_one_composite`、`two_pow_half_ne_zero_composite`、`two_pow_half_add_two_ne_zero_composite`、`unitOneAddHalf_composite`、`coe_unitOneAddHalf_composite`、`unitOneAddHalf_ne_one_composite`、`unitOneAddHalf_ne_neg_one_composite`）；5 个公开 `_composite` 定理（`prod_univ_eq_prod_filter_inv_eq_composite`、`prod_univ_units_zmod_prime_pow_eq_neg_one_composite`、`prod_univ_units_zmod_two_pow_eq_one_composite`、`prod_univ_units_zmod_two_eq_neg_one_composite`、`prod_univ_units_zmod_four_eq_neg_one_composite`）保留原名，改为一行证明别名；分类定理内部改用规范名。CRT、合数分解与分类部分不动。 | 732 → 548（−184） |
| `lean/QuadraticResidues.lean` | `import NumberTheory`；`card_squares_units'` 改为 `card_squares_units` 的一行别名（原名保留）。 | 180 → 166（−14） |
| `lean/FrobeniusFixedFieldK.lean` | `import Frobenius`；`frobeniusIterate_apply_pow`、`frobeniusIterate_fixed_card` 改为 `frobenius_iterate_apply`、`frobenius_fixed_card` 的一行别名（原名保留）。 | 230 → 164（−66） |
| `lean/FrobeniusFixedField.lean` | `import FrobeniusFixedFieldK`；`frobeniusFixedSubfield d` 改为 `frobeniusFixedSubfieldK d 1`；`frobeniusFixedSubfield_eq_bot` 改为 `frobeniusFixedSubfieldK_one_eq_bot d`。其余原有 theorem 名全部保留。 | 138 → 124（−14） |
| **合计** | | **1618 → 1297（−321）** |

### 7.2 兼容性

- 5 个文件原有的公开全限定名全部保留：临时检查文件 `import F2ToyAll` 后用 99 个 `#check` 逐一确认（`FrobeniusNotInL` 38 个、`WilsonComposite` 24 个、`QuadraticResidues` 5 个、`FrobeniusFixedFieldK` 17 个、`FrobeniusFixedField` 14 个，另多检查了规范名 `F2Toy.card_squares_units`），并加 6 个 `example` 检查定义/陈述兼容性（例如 `(d : ℕ) : frobeniusFixedSubfield d = frobeniusFixedSubfieldK d 1 := rfl`、`FrobeniusNotInL.sixMap = F2Toy.sixMap := rfl`）。exit 0。
- 别名都是可归约的 `abbrev` 或证明别名，不引入新公理。`FrobeniusNotInL` 的定理陈述经过缩写展开后与 `F2Toy` 中的规范结果定义等价；`_composite` 定理与规范定理陈述相同。
- 新增依赖（相对 0.51.0 审计）：`FrobeniusNotInL → F2Toy`；`WilsonComposite → WilsonGeneral, WilsonTwo`；`QuadraticResidues → NumberTheory`；`FrobeniusFixedFieldK → Frobenius`；`FrobeniusFixedField → FrobeniusFixedFieldK`。其余模块（`F2Toy`、`Frobenius`、`NumberTheory`、`WilsonGeneral`、`WilsonTwo`、`FrobeniusLift`）仍只依赖 Mathlib；`F2ToyAll` 仍是只 `import` 的汇总入口。当前依赖图：

```text
F2Toy ◄── FrobeniusNotInL
Frobenius ◄── FrobeniusFixedFieldK ◄── FrobeniusFixedField
NumberTheory ◄── QuadraticResidues
WilsonGeneral ◄── WilsonComposite
WilsonTwo ◄── WilsonComposite
(FrobeniusLift 仍只依赖 Mathlib；F2ToyAll 汇总 11 个模块)
```

  `lake build` 会按依赖顺序构建；但单独从 mathlib4 运行 `lake env lean <file>` 时，必须先有被 import 模块的 `.olean`（`F2Toy`、`Frobenius`、`NumberTheory`、`WilsonGeneral`、`WilsonTwo`、`FrobeniusFixedFieldK`）。`lean/README.md` 里的“可独立编译”说明与单独命令清单已不再适用，本次未改 README（不在允许范围），留待 lead 处理。

### 7.3 本地编译与公理验证（离线）

环境：Lean 4.36.0（路径 `C:\Users\李\AppData\Local\lean\4.36.0\bin`），mathlib4 预编译缓存位于 `default-workspace\lean\mathlib4`；产物放在仓库外 `default-workspace\tmp\leanwork\dedup-oleans`，未往仓库写构建产物。命令模板（在 mathlib4 目录下）：

```powershell
$env:PATH = 'C:\Users\李\AppData\Local\lean\4.36.0\bin;' + $env:PATH
$repo = '<default-workspace>\f2toy-model\lean'
$out  = '<default-workspace>\tmp\leanwork\dedup-oleans'
$env:LEAN_PATH = $out
Set-Location '<default-workspace>\lean\mathlib4'
lake env lean.exe -R $repo -o "$out\$m.olean" -i "$out\$m.ilean" "$repo\$m.lean"
```

结果（2026-12-20，全部 exit 0）：

| 模块 | 结果 |
|---|---|
| `F2Toy` / `Frobenius` / `NumberTheory` / `WilsonGeneral` / `WilsonTwo`（依赖，未改） | exit 0（18.2s / 8.9s / 8.3s / 8.6s / 9.7s） |
| `FrobeniusFixedFieldK`（改后） | exit 0，8.3s，无输出 |
| `FrobeniusFixedField`（改后） | exit 0，8.5s，无输出 |
| `FrobeniusNotInL`（改后） | exit 0，12.1s，无输出 |
| `WilsonComposite`（改后） | exit 0，9.4s，无输出 |
| `QuadraticResidues`（改后） | exit 0，8.3s，无输出 |
| `FrobeniusLift`（未改） | exit 0，13.1s，只有既有的两条 `hk` 未使用变量 warning |
| `F2ToyAll`（未改） | exit 0，10.2s，无输出 |

兼容/公理检查文件：`tmp\leanwork\dedup-check.lean`（`import F2ToyAll`；99 个 `#check`、6 个 `example`、23 个 `#print axioms`）。`lake env lean.exe` 结果 **exit 0，0 error，0 处 `sorryAx`**；23 个代表声明（含全部 5 个 `_composite` 公开别名、`card_squares_units'`、`frobeniusIterate_apply_pow`、`frobeniusIterate_fixed_card`、`frobeniusFixedSubfield_eq_bot`、`frobeniusFixedSubfield_card` 以及 `FrobeniusNotInL.finite_layer_exactly_six`、`frobenius_transfer_not_inL` 等）的 `#print axioms` 一律为 `[propext, Classical.choice, Quot.sound]`。

对 5 个改后文件扫描 `sorry` / `admit` / `native_decide` / `axiom`：唯一命中是 `lean/QuadraticResidues.lean` 文档注释里的说明文字“no new axioms, `sorry`, `admit`, or `native_decide` are used.”，无实际使用。

### 7.4 未决与保留项

1. **未运行仓库级 `lake build`**：仓库 `lean/` 下没有 `.lake/`，`lake build` 会解析/拉取 mathlib 依赖；本任务禁止联网和代理，因此采用与 §5 等价的模块级 `.olean` 编译验证（含 `F2ToyAll`）。CI 的 `lake build` 预期按新 import 图工作，但未在本地实跑。
2. **`FrobeniusFixedField.frobeniusFixedSubfield_eq_zero_or_one` 未复用 `Frobenius.frobenius_fixed_eq_zero_or_one`**：后者带 `[NeZero d]`，而前者的原陈述对所有 `d` 成立；为避免改陈述/加实例，保留了原有的因式分解证明（约 12 行，与前者重复）。若要彻底合并，需要在 `Frobenius.lean` 增加无 `NeZero` 假设的版本，但该文件不在本任务允许改动的列表内。
3. **`FrobeniusNotInL.frobEquiv_order` 仍是 `GaloisField 2 6` 的特例重证**（与 `Frobenius.frobenius_order` 对应，但对象分别是 `AlgEquiv` 与 `AlgHom`）；需要桥接 API，风险/收益不划算，未动。
4. **`WilsonTwo.lean` 的私有 `prod_univ_eq_prod_filter_inv_eq'`（约 24 行）仍是同一群论引理的第三份副本**；`WilsonTwo.lean` 不在本任务写范围，且它是 `private`，无法从 `WilsonComposite.lean` 复用。后续若允许改 `WilsonTwo.lean`，可让它 `import WilsonGeneral` 并删掉私有副本。
5. `WilsonComposite` 的 `prod_univ_eq_one_of_two_distinct_involutions` 是 `WilsonGeneral`/`WilsonTwo` 中没有的合数分类专用引理，保留；`FrobeniusFixedField` 的闭包 API（`zero_mem_…` 等）与 `FrobeniusFixedFieldK` 的闭包 API 都是一行 `.zero_mem` 等包装，属于对外 API，保留。
6. `lean/README.md` 与根目录 `README.md` 中“各文件可独立编译”的描述没有更新（不在允许改动范围），交由 lead 处理。
