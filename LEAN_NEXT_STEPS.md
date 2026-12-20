# Lean 与 CI 下一步（2026-12-19）

## 结论

这次没有动任何 CI YAML，也没有动 `f2toy/`、`tests/`、版本号、`CHANGELOG.md`、`__init__.py` 或 `docs/`。实际落地的是 Lean 侧的可维护增量：

1. `lean/F2Toy.lean` 在原有有限层核心之上，补上了 `PROOF_LEDGER.md` 有限层一行里尚未形式化的两类结论：
   - `six_idempotent_iff`：六元幺半群的幂等元恰为 `id` 与 `mu²`；
   - `six_unit_iff`：单位恰为 `id` 与 `rho`（单位群 `C₂`）；
   - `affine_distinct` / `affine_closed` / `affineMap_eq_translation_comp` / `affine_monoid_exactly_384`：由所有平移与 `L` 生成的仿射幺半群恰为 `{x ↦ sixMap k x ⊕ c}`，参数唯一，共 `384` 个元素。
2. 新增 `lean/Frobenius.lean`，用 Mathlib 的 `GaloisField 2 d` 形式化 `CONJECTURES.md` 第 19 条：
   - `frobenius_order`：`x ↦ x²` 的阶恰为 `d`；
   - `frobenius_iterate_apply`：第 `k` 次迭代是 `x ↦ x^(2^k)`；
   - `frobenius_fixed_card`：`x ↦ x^(2^k)` 的固定点数为 `2 ^ gcd d k`。
3. `lean/` 变成可独立构建的 Lake 包：`lean-toolchain`（Lean `4.36.0`）、`lakefile.toml`、`lake-manifest.json`（固定 mathlib4 `v4.36.0`，`rev fc4f59e577feb1a4956671bc04ac18aaaf8cd842`，及 8 个传递依赖的 rev）。本地离线验证 `lake build` 通过。
4. `F2Toy.lean` 的整包 `import Mathlib` 改为 4 个窄导入（`Mathlib.Tactic.FinCases`、`Mathlib.Data.Fintype.Pi`、`Mathlib.Data.Fintype.Prod`、`Mathlib.Data.Fintype.BigOperators`）。本机冷缓存下编译时间从约 **427 s** 降到约 **17 s**；这使“以后把 Lean 接进 CI”从昂贵变得现实。
5. `lean/README.md` 已更新（文件内容、两种编译方式、验证状态）。

**后续（2026-12-19）：** lead 已加入独立 `.github/workflows/lean.yml` 并在 GitHub Actions 上首次运行成功（run 50501748596）：mathlib cache 下载/解压约 2 分钟，`lake build` 完成 4213 jobs。下面是当时的评估与草案，保留作历史记录。

## 实际验证命令与结果

环境：Windows；`C:\Users\李\AppData\Local\lean\4.36.0\bin`（Lean 4.36.0）；本地 mathlib4 `v4.36.0`（`default-workspace\lean\mathlib4`，HEAD `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`，`.lake/build` 下 8731 个 `.olean`、约 6.34 GB）。

| 命令 | 结果 |
|---|---|
| `cd <mathlib4>; lake env lean <repo>\lean\F2Toy.lean` | exit 0，无输出，17.39 s |
| `cd <mathlib4>; lake env lean <repo>\lean\Frobenius.lean` | exit 0，无输出，8.44 s |
| `cd <repo>\lean; lake build`（`.lake\packages\*` 为指向本地 mathlib4 及依赖的 junction，全程无网络） | exit 0，`Build completed successfully (4213 jobs)`，18.84 s；Frobenius 6.8 s、F2Toy 15 s；无编译警告 |
| `#print axioms`（上面 9 条主定理） | 均只依赖 `[propext, Classical.choice, Quot.sound]` |
| `Select-String -Pattern 'sorry\|admit\|^axiom \|native_decide'` 扫两个 `.lean` | 0 命中 |
| `<Temp>\actionlint-1.7.12\actionlint.exe -no-color`（在仓库根运行） | exit 0；`.github/workflows` 无改动 |

补充：

- 最初用 `import Mathlib` 编译旧版 `F2Toy.lean` 时，本机冷缓存耗时 **427.1 s**；`RELEASE_CHECKLIST.md` 记录的此前热缓存约 31 s。窄导入后 17 s 是含启动的实测值。
- `lake build` 时会打印一行 `info: mathlib: remote URL changed`（本地 junction checkout 的 remote 与 manifest 里的 URL 写法差异），不影响构建与产物；`lean/.lake/` 已被 `.gitignore` 忽略，验证用的 junction 与构建产物已清理。
- 验证 `lake build` 的本地离线做法：新建 `lean\.lake\packages\{mathlib,batteries,Qq,aesop,proofwidgets,importGraph,LeanSearchClient,plausible,Cli}` 的 junction，分别指向本地 mathlib4 及 `mathlib4\.lake\packages\<name>`，然后 `cd lean; lake build`。

## CI 可行性评估

**现状**：`.github/workflows/tests.yml` 是 Python 3.10–3.14 的五路矩阵，单 job `timeout-minutes: 20`，只做安装、ruff、mypy、unittest+coverage、CLI 冒烟、compileall。`pages.yml` / `publish.yml` 各司其职。

**不建议把 Lean 塞进 `tests.yml`**：Lean 需要单独安装 toolchain、拉 mathlib 与依赖、下载数 GB 预编译缓存；放进现有每个 matrix job 会把每个 Python job 都拖慢并放大失败面。正确形态是独立的 `lean.yml`（不影响 tests.yml 的 20 分钟预算）。

**CI 必然需要的联网步骤**（本次未执行，因为任务要求不联网）：

1. ubuntu-latest 不预装 Lean 4.36.0：需要 elan 或 Lean action 安装工具链（约几十 MB）。
2. 拉取 mathlib4 `v4.36.0` 及 8 个依赖：`lakefile.toml` + `lake-manifest.json` 已把 rev 全部钉死，`lake build` 会自动 clone 缺失包。
3. 预编译 `.olean`：只 clone 不带缓存的 mathlib 需要从源码编译数小时，**必须**运行 `lake exe cache get`（在 `lean/` 下）。本机解压后的 mathlib `.lake/build` 约 6.34 GB、8731 个 `.olean`；GitHub 托管 runner 的磁盘约 14 GB，理论够用，但下载流量大，首次有超时风险（估计 5–15 分钟，未实测）。
4. 依赖缓存：mathlib 的 `lake exe cache get` 默认缓存到 `~/.cache/mathlib`；可用 `actions/cache` 按 `lake-manifest.json` 哈希缓存，二次运行显著加快（同样未实测）。

**实际障碍 / 未验证项**：

- 本次按指示不联网：没有验证 mathlib `v4.36.0` 的 olean 缓存在 CI 网络下是否可下载、耗时多少、runner 磁盘余量；
- 没有触发任何 GitHub Actions，没有在 Linux 上实跑；
- 仓库惯例要求第三方 action 固定到 commit SHA（见 `RELEASE_CHECKLIST.md`“CI 加固”），本机没网拿不到新 action 的 SHA，所以草案里用 `<pin>` 占位，没有写进仓库以免留下未验证、未钉 SHA 的 workflow；
- 本机 mathlib4 是 Windows 构建，CI 是 Linux，缓存不通用，只在 CI 内 `lake exe cache get`。

## 给 lead 的建议（按优先级）

1. **先做一次联网冒烟**（不改仓库即可）：
   ```powershell
   cd lean
   lake exe cache get
   lake build
   ```
   确认 v4.36.0 的缓存可下载、耗时和磁盘占用。这一步通过之后，才值得加 CI。
2. 冒烟通过后，添加独立的 `.github/workflows/lean.yml`：`timeout-minutes: 45`（保守 60），只在 `lean/**` 或依赖相关路径变化时触发（也可全量触发），并给 `lean/.lake/packages`（或 `~/.cache/mathlib`）加 `actions/cache`。草案：
   ```yaml
   name: lean

   on:
     push:
     pull_request:
     workflow_dispatch:

   permissions:
     contents: read

   jobs:
     lean:
       runs-on: ubuntu-latest
       timeout-minutes: 45
       steps:
         - uses: actions/checkout@<pin>
           with:
             persist-credentials: false
         - name: Install Lean toolchain
           run: |
             curl -sSfL https://elan.lean-lang.org/elan-init.sh -o /tmp/elan-init.sh
             sh /tmp/elan-init.sh -y --default-toolchain none
             echo "$HOME/.elan/bin" >> "$GITHUB_PATH"
         - name: Build Lean modules
           working-directory: lean
           run: |
             lake exe cache get
             lake build
   ```
   注意：`actions/checkout` 可复用现有 workflow 里已经钉好的 SHA；`<pin>` 以及是否改用 `leanprover/lean-action`（更省事但同样要钉 SHA）需 lead 在联网环境决定；加完后建议再跑一次 `actionlint`。若想再加 `actions/cache`，同理需钉 SHA。
3. 如果暂时不想承担缓存下载的波动：**保持现状**（Lean 手动本地验证）也完全自洽——本次已让本地构建只需 `cd lean; lake build`（有 mathlib 缓存时约 19 s），且 `lean/NEXT` 草案随时可启用。
4. **文档同步（2026-12-19 已处理）**：
   - `PROOF_LEDGER.md`：有限层一行可注明幂等元/可逆元、仿射闭包已有 Lean 证明；第 19 条“Frobenius 阶与固定子域”可从“Python 测试”改为“Lean（`lean/Frobenius.lean`）+ Python 测试”；
   - `AXIOMS.md`、`BUILD_REPORT.md`、`RELEASE_CHECKLIST.md`、`CHANGELOG.md`、根 `README.md` 里“Lean 只覆盖有限层核心 / 未进 CI / 9 个 theorem”等计数与描述需要核对更新（新文件 `Frobenius.lean` 与 Lake 文件也应在目录树/清单里）；
   - 本次未改 `PROOF_LEDGER.md` 等文件是严格按可写范围执行。

## 后续 Lean 目标（按性价比）

1. **“有限 Frobenius 不属于 L”**（`NOTES.md` 第 2 条）：**已完成形式化**，见 `lean/FrobeniusNotInL.lean` 和 `FROBENIUS_NOT_IN_L_RESEARCH.md`；对任意双射 `State ≃ GaloisField 2 6`，传输后的 Frobenius 都不在由 `rho, mu` 生成的六元幺半群 `L` 中。
2. **2 进提升 Frobenius 阶为 6**（`NOTES.md` 第 3 条）：**阶为 6 的部分已完成形式化**，见 `lean/FrobeniusLift.lean` 与 `FROBENIUS_LIFT_RESEARCH.md`（含 R_k、α 阶 63、Hensel 根和 σ_k 的阶）；“σ_k 不属于提升的 rho,mu 生成的幺半群”这一后半句仍未形式化。
3. **图/路径/凸包价格定理**：需要 \(\mathbb R^2\) 欧氏距离、凸包、有限图 API；如需 Lean 化，先从纯有限组合版本（固定小图或纯三角不等式）入手，避免一次性引入太多分析库。
4. **域层 log/antilog 表正确性**：本质是具体算法实现的验证，Python 测试更合适。

## 本次实际改动文件

- `lean/F2Toy.lean`：窄导入 + 幂等元/单位/仿射闭包定理；
- `lean/Frobenius.lean`：新增；
- `lean/lakefile.toml`、`lean/lean-toolchain`、`lean/lake-manifest.json`：新增；
- `lean/README.md`：更新；
- `LEAN_NEXT_STEPS.md`：本文件。
