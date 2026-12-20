# 证明生产式的有限计算流水线：`f2toy.certify`

## 结论

`f2toy.certify` 是一个小而完整、真的可用的 Python → Lean 证书原型。它在 Python 里运行真实的 `f2toy.finite` 有限计算，生成一份 Lean 源码；Lean 内核只用普通的 `decide` / `rfl` 检查这份源码，就证明：

- 由 `rho`、`mu` 生成的线性半群 `L ⊆ End(F₂⁶)` 恰有 **6** 个元素（`linearClosure_card`、`linearClosure_iff`）；
- 由所有平移 `(1, b)`（`b ∈ F₂⁶`）以及 `(rho, 0)`、`(mu, 0)` 生成的仿射半群恰是 `L × F₂⁶`，共有 **`6 × 64 = 384`** 个元素（`affineClosure_card`、`affineClosure_iff`）。

这里的 `rho : xᵢ ↦ x_{7-i}`、`mu : (x₁,…,x₆) ↦ (x₂,x₃,x₄,x₃,x₄,x₅)` 与
`f2toy.finite.LinearMap.reversal(6)`、`LinearMap.mu(6)` 逐位一致；
Python 端还会拿 `generated_linear_monoid`、`affine_monoid`、`generated_affine_monoid` 的结果交叉核对（6 和 384）。

没有使用 `native_decide`，没有 `sorry`/`admit`，没有新增公理。
`#print axioms` 对五条新定理都只列出 Lean/Mathlib 的标准公理
`propext`、`Classical.choice`、`Quot.sound`。

## 文件

| 文件 | 作用 |
|---|---|
| `f2toy/certify.py` | 生成证书（BFS + 见证词）、Python 端校验、交叉核对、渲染 Lean 源码、CLI |
| `lean/CertificateChecker.lean` | 通用 Lean 检查器与可靠性定理（不含具体证书数据） |
| `lean/FiniteCertificates.lean` | **生成文件**：检查器原文 + 具体证书 + `linearCertificate_check : … = true := by decide` + 推论；不要手改 |
| `tests/test_certificates.py` | 生成、校验、失败场景、渲染同步、CLI，以及一个可选的 Lean 集成测试 |
| `CERTIFICATES.md` | 本文件 |

## 证书格式

证书是 `(矩阵, 见证词)` 的列表，对应 Lean 类型
`LinCert := List (LM × List (Fin 2))`。每个矩阵是 `F₂` 上的 6×6 矩阵（列 `j` 是基向量 `eⱼ` 的像）；见证词是生成元下标的列表，`0 = rho`、`1 = mu`，从左到右表示左乘：

```text
word = [g₁, …, gₖ]   表示   gen g₁ * (… * (gen gₖ * 1))
```

具体证书（节选，完整 6 条见 `lean/FiniteCertificates.lean`；矩阵按行书写）：

```lean
def linearCertificate : LinCert :=
[  (!![0, 0, 1, 0, 0, 0; 0, 0, 0, 1, 0, 0; …], [1, 1]),   -- mu * mu
   (!![0, 0, 0, 1, 0, 0; 0, 0, 1, 0, 0, 0; …], [1, 1, 0]), -- mu * (mu * rho)
   (!![0, 1, 0, 0, 0, 0; 0, 0, 1, 0, 0, 0; …], [1]),       -- mu
   (!![0, 0, 0, 0, 1, 0; 0, 0, 0, 1, 0, 0; …], [1, 0]),    -- mu * rho
   (!![1, 0, 0, 0, 0, 0; 0, 1, 0, 0, 0, 0; …], []),        -- 单位矩阵 id
   (!![0, 0, 0, 0, 0, 1; 0, 0, 0, 0, 1, 0; …], [0]) ]      -- rho
```

Python 的 `LinearCertificate.entries` 就是这些 `(LinearMap, word)` 对；`elements`、`words` 是只读视图。

## 流水线

1. **Python 计算与交叉核对**（`build_certificate`）
   - 从 `LinearMap.reversal(6)`、`LinearMap.mu(6)` 出发做 BFS，记录每个新元素的父元素和生成元，得到见证词；
   - 要求 BFS 结果恰好等于 `generated_linear_monoid([rho, mu])`（6 个元素）；
   - 要求 `affine_monoid(6, L)` 与 `generated_affine_monoid(平移们 + rho + mu)` 都是 384 个元素且集合相等。
2. **Python 端校验**（`verify_certificate`）：与 Lean 的 `checkLin` 逐条对应——
   每条词从单位矩阵出发求值必须等于对应矩阵；矩阵两两不同；必须列出单位矩阵；列表必须对两个生成元的左乘封闭。失败抛 `CertificateError`。
3. **渲染**（`render_lean`）：把 `lean/CertificateChecker.lean` 原文与具体证书段拼成一个自包含的 Lean 文件 `lean/FiniteCertificates.lean`，其中核心检查是：

   ```lean
   theorem linearCertificate_check : checkLin linearCertificate = true := by decide
   ```

   随后由通用可靠性定理得到 `linearClosure_card : (linFinset linearCertificate).card = 6`、
   `affineClosure_card : (affSet (linFinset linearCertificate)).card = 384` 等。
4. **Lean 内核检查**：用 `lake env lean lean/FiniteCertificates.lean` 编译；`decide` 在内核里归约整个 `checkLin` 布尔表达式，不经过 `native_decide`。

### 为什么证书检查足以证明结论

- **可靠性（`checkLin_sound`）**：词检查保证每个列出的矩阵都属于归纳闭包 `LinClosure`；再加上列出单位元、对 `rho`/`mu` 左乘封闭，任何 `LinClosure` 中的元素都必须在列表里（对归纳定义做归纳）。于是 `LinClosure A ↔ A ∈ linFinset c`，且列表无重复。
- **仿射部分（`affClosure_iff_mem`）**：`affSet (linFinset c) = linFinset c ×ˢ Finset.univ`。每个仿射生成元都保持这个集合（平移 `(1,b)` 只改平移分量；`(rho,0)`、`(mu,0)` 对第一分量用线性闭包的封闭性）；反过来任意 `(A,b)` 等于 `(1,b) ∘ (A,0)`，而 `(A,0)` 可由 `A` 的词提升得到。
- **基数（`affSet_card`）**：`Finset.card_product` 给出 `|L| * |F₂⁶| = 6 * 64 = 384`（`Fintype.card_fun` 在内核里直接归约出 64）。

**信任边界**：Python 只提供“候选列表 + 见证词”；数学结论由 Lean 一般定理 `checkLin_sound`、`affClosure_iff_mem` 和具体的 `by decide` 检查共同给出，不依赖 Python 的 BFS 正确性。若候选列表或词不对，`decide` 会失败（或字词检查不通过）。仿射部分除线性证书外没有其他 Python 数据。

## 用法

在仓库根目录（`f2toy-model/`）：

```powershell
# 生成并覆盖 lean/FiniteCertificates.lean（内容确定性，无时间戳）
python -m f2toy.certify --out lean/FiniteCertificates.lean

# 输出到 stdout（UTF-8）
python -m f2toy.certify

# 只输出具体证书段（便于追加到别处的检查器后面）
python -m f2toy.certify --certificate-only
```

Python API：

```python
from f2toy.certify import build_certificate, render_lean, verify_certificate

cert = build_certificate()          # 已含交叉核对与 verify_certificate
verify_certificate(cert)            # 幂等；坏证书抛 CertificateError
print(len(cert.elements), cert.words[0])
source = render_lean(cert)          # 自包含 Lean 源码
```

Lean 编译（本机实测方式；仓库 `lean/` 自身没有 `.lake`，所以用 mathlib4 目录的 `lake env`）：

```powershell
$env:PATH = "C:\Users\李\AppData\Local\lean\4.36.0\bin;$env:PATH"
cd C:\Users\李\Documents\deepseek-harness\default-workspace\lean\mathlib4
lake env lean C:\Users\李\Documents\deepseek-harness\default-workspace\f2toy-model\lean\CertificateChecker.lean
lake env lean C:\Users\李\Documents\deepseek-harness\default-workspace\f2toy-model\lean\FiniteCertificates.lean
```

重新生成后必须重跑 Lean 编译；也可以先改 `lean/CertificateChecker.lean` 再执行
`python -m f2toy.certify --out lean/FiniteCertificates.lean`。测试
`test_checked_in_lean_files_are_generated_and_in_sync` 保证 `lean/FiniteCertificates.lean`
与渲染结果逐字节一致。

## 测试与实测结果（2026-12-20）

- `python -m unittest tests.test_certificates`：**23 个测试，22 通过 + 1 跳过**
  （跳过的是默认关闭的 Lean 集成测试；覆盖 BFS 生成、独立词求值、仿射交叉核对 384、
  空证书/错词/越界与非整数下标/重复/缺单位元/不封闭/错的生成元/错误维度、
  渲染内容与禁用构造检查、渲染拒绝坏证书、与仓库内 Lean 文件同步、CLI `--out` 与 `--certificate-only`）。
- 全量测试 `python -m unittest discover -s tests`：**249 tests, OK (skipped=1)**。
- 打开 Lean 集成测试：
  `set F2TOY_RUN_LEAN=1` 且 `PATH` 含 Lean `bin` 后运行
  `python -m unittest tests.test_certificates.LeanIntegrationTests -v` → **OK**（约 14 秒，临时目录里让 `lake env lean` 编译 `render_lean()` 的输出）。
- `lake env lean lean/CertificateChecker.lean` → 退出码 0（无输出）。
- `lake env lean lean/FiniteCertificates.lean` → 退出码 0（约 13.5 秒，无输出）。
- `#print axioms`（临时副本里对五条定理）：均只依赖 `[propext, Classical.choice, Quot.sound]`。
- `python -m ruff check f2toy/certify.py tests/test_certificates.py` → 全部通过；
  `python -m mypy f2toy/certify.py` → `Success: no issues found`。

## 边界与未实现项

这是一个原型，不是通用证明器：

- **固定参数**：维度硬编码为 6，生成元硬编码为 `rho`、`mu`，仿射生成元硬编码为全部 64 个平移加 `(rho,0)`、`(mu,0)`。不支持任意维度、任意生成元列表或任意有限群/单位群计算。
- **只证明闭包规模与成员刻画**：没有证书化 `affine_fixed_points` 计数、`GF2Field` 乘法表、`soft` 正常形、幂等元/可逆元枚举等其他有限计算；这些需要另外的 Lean 闭包定义与检查器。
- **证书是 Lean 源码字面量**，不是外部 JSON/二进制格式；没有 Lean 端解析器、没有独立检查可执行文件，也没有证明搜索/自动构造词以外的自动化（词由 Python BFS 给出，Lean 只核验）。
- `render_lean` 从源码树的 `lean/CertificateChecker.lean` 读取通用检查器；只安装 wheel、不带 `lean/` 目录时无法渲染（会抛 `FileNotFoundError`）。`lean/` 目录目前未打包进 wheel / package data。
- `FiniteCertificates.lean` 是自包含的：它没有 `import F2Toy`，在独立命名空间 `F2ToyCertificates` 里重新给出了 `rho`、`mu` 的矩阵定义；与 `lean/F2Toy.lean` 中已有的 384 证明没有交叉引用（两者互不影响，可后续再桥接）。
- 没有改动 `f2toy/__init__.py`、`f2toy/__main__.py`；入口是 `python -m f2toy.certify`。
- 没有改动 `lean/lakefile.toml`、`lean/README.md`、`README.md`、版本号和 `CHANGELOG.md`（按任务约定留给 lead 合并）。

## 待 lead 集成事项

1. **`lean/lakefile.toml`**：把 `CertificateChecker`、`FiniteCertificates` 加进 `defaultTargets`，并各加一个 `[[lean_lib]]`（`allowNonModules = true`）。`FiniteCertificates.lean` 已内嵌检查器、不 `import CertificateChecker`，两者相互独立，无构建顺序依赖；若只想收一个 target，加 `FiniteCertificates` 即可。
2. **不要在同一模块里同时 `import CertificateChecker` 和 `import FiniteCertificates`**：后者已包含前者的定义，同时导入会重复声明同一命名空间的名字。若要把证书并入统一入口（例如另一个 agent 的 `lean/F2ToyAll.lean`），只加 `import FiniteCertificates`（或只加 `CertificateChecker` 再加证书段，二者选一）。
3. **文档**：在 `lean/README.md` 增加两节（通用检查器 + 生成证书）；在 `README.md` 文件树/说明里加入 `CERTIFICATES.md`、`f2toy/certify.py`、`lean/CertificateChecker.lean`、`lean/FiniteCertificates.lean`，并更新测试数量（本次新增 23 个，其中默认 22 通过 + 1 条件跳过）。若 `mkdocs.yml` 列了文档导航，可按需加入 `CERTIFICATES.md`。
4. **可选**：在 `f2toy/__init__.py` 导出 `certify` 的公共 API，或在 `pyproject.toml` 增加 `f2toy-certify` 脚本入口；把 `lean/` 纳入 sdist/package data（当前未做）。
5. **发布记录**：`AXIOMS.md` / `PROOF_LEDGER.md` / `FINAL_AUDIT.md` / `CHANGELOG.md` 由 lead 统一更新；本条目的公理使用仅为 Lean 标准三公理。
