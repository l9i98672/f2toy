# 公开名称与内容复查（PUBLIC_CHECK）

> **快照说明（最终整合时补）**：本文件是 2026-12-17 22:45–22:55 的独立审计快照。之后项目已初始化本地 git 仓库（commit + tag）、添加 `.github/workflows/publish.yml`、脱敏本文件与 `BUILD_REPORT.md` 中的个人路径；因此文中“尚未 git init / 没有 remote”等描述仅指当时。最终状态以 [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) 为准。

检查时间：2026-12-17 22:45–22:55（Asia/Shanghai）。
检查方式：只读的公开网络查询；**没有**发布、没有 `git init`、没有修改本文件以外的项目文件。并发说明：检查期间其他协作者在改发布文档/`pyproject.toml` 等，本文件记录的是我这一轮的独立结果，行号类细节可能随后变动。

## 结论摘要

1. **名称 `f2toy` 当前可用**：PyPI JSON 返回 404；GitHub 无同名仓库、无 `f2toy` 用户或组织（均为 404 / `total_count=0`）。这只是 2026-12-17 的快照，**不是永久保证**；名称先到先得，建议尽快注册仓库/组织，首次发布时占住 PyPI 名。
2. **旧名 `f2net` 确实有公开撞车**：GitHub 上 `f2net` 用户/组织存在（API 200），多个 `F2Net`/`f2net` 仓库也存在（API 200），与 `PROVENANCE.md` 的记录一致；项目内 `f2net` 只剩**更名/来源记录**（见第 3 节），代码、测试、Lean、文件名里都没有残留。
3. **内容雷同风险：未发现相同实现的证据，风险低但非零。** 对 `QpFilteredPhiModule`、`RankOneUnramifiedFilteredPhiModule`、`TruncatedBdRPlus`、`SelfReferenceGraph`、`primitive_character_count` 做了公开检索：0 条相同代码命中；命中的是**通用数学定义**（filtered φ-模、弱可容许性、t 进滤过、截断 de Rham 环等）或**通用命名**（例如 OpenCog 路线图 C++ 里的成员变量名 `SelfReferenceGraph`）。这不是法律意义上的查重（见第 2 节限制）。
4. **发布工具未就绪**：`git` 可用但项目还不是 git 仓库、没有配置提交身份、`~/.gitconfig` 里的代理指向已关闭的 `127.0.0.1:1080`；`gh` 未安装、无令牌；PATH 上的 `python` 是 Microsoft Store 占位符，真 Python 在 DSH runtime；`build`/`twine`/`setuptools` 未装；无 PyPI 凭据。详见第 4 节。

## 1. 名称检查（含候选名）

查询接口（未认证；2026-12-17 22:45–22:53）：

- PyPI：`GET https://pypi.org/pypi/<name>/json`（404 = 未注册该名字）
- GitHub 用户/组织：`GET https://api.github.com/users/<name>`、`GET https://api.github.com/orgs/<name>`
- GitHub 仓库：`GET https://api.github.com/search/repositories?q=<name>&per_page=10`
- GitHub 用户搜索：`GET https://api.github.com/search/users?q=<name>&per_page=10`
- 附加：`GET https://api.github.com/search/repositories?q=<name>+in:readme`（README 提及）

| 名称 | PyPI | GitHub 同名仓库（`q=<name>`） | `/users/<name>` | `/orgs/<name>` | 用户搜索 |
|---|---|---|---|---|---|
| `f2toy` | **404** | `total_count=0` | **404** | **404** | `total_count=0` |
| `f2toybox` | **404** | 0 | 404 | 404 | 0 |
| `f2net-toy` | **404** | 0 | 404 | 404 | 0 |
| `f2net`（旧名） | 404 | 未重跑（旧名已弃用） | **200** | **200** | — |

README 提及补充（`in:readme`）：

- `f2toy`：`total_count=1`，仓库 [`necesitoplataokgracias-hue/DMvs-script`](https://github.com/necesitoplataokgracias-hue/DMvs-script)。人工看了一眼：README 是一段混淆过的 Lua 脚本，`f2toy` 只是编码串里的随机子串 `F2ToY`（大小写混合），仓库无描述、无语言标注；**不是包/项目重名**，不构成撞车。
- `f2toybox`：0；`f2net-toy`：0。

旧名撞车的复核证据（用于确认 `PROVENANCE.md` 来源记录仍然成立）：

- `GET /users/f2net` → 200，`GET /orgs/f2net` → 200
- `GET /repos/taozh2017/F2Net`、`/repos/liudaizong/F2Net`、`/repos/easm002/F2Net`、`/repos/sxvvv/f2net` → 均 200

结论与边界：

- `f2toy` 在已查渠道中没有占用；候选名 `f2toybox`、`f2net-toy` 同样干净，但**首选仍是 `f2toy`**（更短，且项目文档已统一到它）。
- 未认证 API 有速率限制（结束时可用的 core 额度 39/60、search 10/10），且 GitHub 名称是全局唯一、先到先得；**公开前应重跑以上查询**。
- 未查 npm、crates.io、域名、商标；本次只覆盖任务要求的 PyPI + GitHub 仓库/用户/组织（含两个候选名）。

## 2. 内容雷同风险

### 2.1 特征类名/短语检索

方法：Bing/DuckDuckGo 直连在本网络下被拦或返回异常，主要用 web 搜索工具 + GitHub issues/PR 搜索（`GET /search/issues?q="<identifier>"`）+ PyPI/GitHub 仓库查询。逐项结果：

| 标识符 | 检索结果 | 性质判断 |
|---|---|---|
| `QpFilteredPhiModule` | GitHub issues/PR：`total_count=0`；web 无相同命中 | 只出现通用 filtered φ-模定义（arXiv、HAL、MIT 讲义等里的 `filtered φ-module` 常规定义）；**未见同名类或实现** |
| `RankOneUnramifiedFilteredPhiModule` | GitHub issues/PR：0；web 无命中 | 未见相同实现 |
| `TruncatedBdRPlus` | GitHub issues/PR：0；web 无命中 | 未见相同实现；命中的是 `B_dR^+` 的通用数学定义与截断讨论 |
| `SelfReferenceGraph` | GitHub issues/PR：0；web 出现 1 个无关命中 | OpenCog 路线图文档里的 C++ 成员名 `SelfReferenceGraph reference_graph_;`（类 `SelfReferentialProjector`），属于**通用描述性命名的巧合**，与 Python 实现/API 无关 |
| `primitive_character_count` | GitHub issues/PR：0；web 无命中 | 名称是通用数学说法；本原 Dirichlet 特征计数公式 ∑_{d|n} μ(n/d)φ(d) 是教科书内容，可能以别的名字出现在别的库里；**未见同名函数/实现** |

其他命中（均不是同实现证据）：

- filtered φ-模搜索结果里有 [TauCetiProject/TauCetiRoadmap](https://github.com/TauCetiProject/TauCetiRoadmap) 的 Lean 记号 `FilteredPhiNModule`、`IsWeaklyAdmissible`；这是标准数学对象与弱可容许性定义，和本项目的 toy API 不同名不同构。本项目 Lean 文件只覆盖有限层核心，不含 Hodge 层。
- 搜索 `"f2toy"` 时出现的 [EpsilonEridani 文档](https://eic.github.io/EpsilonEridani/docs/EpsilonEridani/Generator/CrossSection.html)里的 `f2Toy` 是物理 toy parton density 记号，与本包无关；`pypi hearthglyph` 等为零结果噪声。
- 抽查了 README/`pyproject.toml` 里的描述性短语（如 `"Dependency-free Python toy toolkit" "finite F2 layers"` 等），没有发现相同句子被公开复制。

### 2.2 通用数学 vs 代码雷同（结论口径）

- **通用/标准定义（不算雷同）**：有限域、Frobenius、Dirichlet 特征、filtered φ-模与弱可容许性、`B_dR^+`、t 进滤过、convex hull 周长、强 Kleene 三值不动点、自指图等，都是教科书/标准论文里的概念。不同实现共享这些数学定义是正常的；`Reference`、`Cycle`、`Value`、`LinearMap`、`UnitGroup`、`DirichletCharacter`、`GF2Field` 等类名也偏通用，本来就可能撞名。
- **代码雷同（未发现）**：在上述特征标识符的公开检索里，没有找到同名类、同名函数或相同实现；没有发现本项目代码/文字被公开复制的证据。
- **不能据此下的结论**：这只能说明"在本次可用的公开检索中没有找到相同实现"，**不能证明与全世界代码无重合**。

### 2.3 本次查不了/没做的

- GitHub **代码搜索**需要登录：`GET /api.github.com/search/code?q=...` 返回 401 `Requires authentication`；网页版 `github.com/search?type=code` 在本网络下连接被重置。因此**没有做全站代码索引查重**。
- `grep.app` 返回 HTTP 429 Vercel 安全挑战；`sourcegraph.com` 返回防火墙拦截页；`searchcode.com` API 404；DuckDuckGo HTML 无响应、Bing 返回被截断。这些代码搜索渠道本轮都不可用。
- 没有做许可证/依赖扫描（SPDX、FOSSA 之类）、没有做法务查重、没有做商标检索。
- 未对 `lean/F2Toy.lean` 单独做文本查重（其中的数学定义与策略来自 Lean/Mathlib 标准库）。

风险评级（主观，供参考）：**名称风险低（当前未占用）；内容雷同风险低（无相反证据）；程序性风险（代码搜索缺位、法律审查缺位）仍在**。对外表述建议维持 `PROVENANCE.md` 的"尽力而为的公开检索"口径，不写"全球唯一原创/无任何雷同"。

## 3. 旧名 `f2net` 残留检查

对项目根目录做递归、大小写不敏感扫描（排除 `__pycache__` 的二进制误报后）：

| 文件 | 出现情况 | 判断 |
|---|---|---|
| `README.md` | 1 行更名说明（"项目原名 `f2net`，因公开库撞车改名 `f2toy`"） | 来源记录，保留合理 |
| `CHANGELOG.md` | 0.23.0 条目：包名/目录/Lean 文件改名 | 变更日志，保留合理 |
| `PROVENANCE.md` | 旧名撞车记录、候选名表、改名理由 | 来源记录，保留合理 |
| `f2toy.egg-info/PKG-INFO` | 拷贝了 README 的更名说明（生成物） | **构建产物**，`.gitignore` 已含 `*.egg-info/`，不要提交 |

- `f2toy/*.py`、`tests/*.py`、`lean/*.lean`、`lean/README.md`：**0 处** `f2net`。
- 文件名递归扫描：**0 个**文件名包含 `f2net`；`f2toy/__pycache__/*.pyc` 的 ASCII 字符串扫描：**0 处**。
- 结论：旧名残留只是更名/来源记录（外加自动生成的 egg-info 元数据），**没有代码/包名/模块名依赖旧名**，不需要再改。建议：提交/打包时不要带 `f2toy.egg-info/`（已被 `.gitignore` 忽略，但注意 `git add -f` 之类的误操作）。

## 4. 发布工具就绪度

| 工具 | 状态 | 证据 / 备注 |
|---|---|---|
| `git` | ✅ 可用 | `git version 2.56.1.windows.1`（MinGit，`<git-bin>\\git.exe`） |
| git 仓库 | ❌ 未初始化 | 项目根目录无 `.git`（按要求没有初始化） |
| git 提交身份 | ❌ 未配置 | `git config --show-origin --get-all user.name` / `user.email` 在各作用域均为空；直接 `git commit` 会失败 |
| git 网络代理 | ⚠️ 悬空 | `~/.gitconfig`：`http.proxy = http://127.0.0.1:1080`；实测该端口 **CLOSED**。curl 直连 PyPI/GitHub 正常；但 git 走配置的代理 push/fetch 可能失败，需要临时 `git -c http.proxy=` 或修代理配置 |
| `gh` | ❌ 未安装 | `Get-Command gh` 无结果；`%APPDATA%\GitHub CLI`、`~/.config/gh` 均不存在；`winget` 可用（若要装） |
| GitHub 令牌 | ❌ 无 | `GITHUB_TOKEN`、`GH_TOKEN` 环境变量均未设置 |
| `python`（PATH） | ⚠️ 占位符 | `where python` 只有 `WindowsApps\python.exe`；`python --version` 报 "Python was not found..."（Microsoft Store 别名）。README 里的 `python -m venv .venv` 在本机默认 PATH 下**跑不通** |
| 真 Python | ✅ 可用 | Python 3.12.14：`<runtime-python>`；`pip 26.2.1` |
| `build` / `twine` | ❌ 未装 | DSH runtime Python 里 `importlib.util.find_spec` 对 `build`、`twine` 均为 False；`setuptools` 也未装（PEP 517 构建需要现装） |
| `pytest` | ❌ 未装 | 项目用 `unittest`，不影响；仅记录 |
| PyPI 凭据 | ❌ 无 | `TWINE_USERNAME`/`TWINE_PASSWORD` 未设置；`~/.pypirc` 不存在；无 `pip.ini` |
| PyPI/GitHub 网络 | ✅ 可达 | `curl` 直连 `pypi.org`、`api.github.com` 均成功返回（没有 proxy 环境变量） |
| `lean` / `lake` | ✅ 可用 | Lean 4.36.0、Lake 5.0.0（不是发布工具，仅说明形式化工具链在位） |

没有做（按任务要求）：未实际发布、未 `git init`、未创建远程、未 `gh auth login`、未上传 PyPI、未改其他文件。

## 5. 建议（发布前）

1. **占名**：先建 GitHub 仓库/组织（`f2toy`），首次 PyPI 发布时占住 `f2toy`；PyPI 无预留机制，名称先到先得。发布前按第 1 节重跑查询。
2. **Git 配置**：设置 `user.name`/`user.email`；处理 `~/.gitconfig` 里失效的 `http.proxy`（当前 1080 端口关闭），否则 push/fetch 会失败。
3. **GitHub 自动化**：`gh` 未装且无令牌；要么 `winget install GitHub.cli` 后 `gh auth login`，要么用网页手动建仓库再 `git remote add`（并配置凭据助手）。
4. **构建/上传**：在干净 venv 里装 `build twine`（以及带 `setuptools>=77`），`python -m build` → `twine check dist/*` → `twine upload dist/*`；PyPI 令牌走环境变量（`TWINE_USERNAME=__token__`）或 keyring，**不要写进仓库**。
5. **Python 入口**：本机 PATH 的 `python` 是 Store 占位符；README 的快速开始在本机会失败。用 DSH runtime 的真实 Python，或安装/登记系统 Python（这是本机环境问题，不是项目问题；本轮未改 README）。
6. **内容表述**：对外只说"做了公开检索、未发现相同公开实现"；不承诺全球唯一原创。代码搜索、许可证扫描、法律/商标审查仍是空缺，如需更强保证应另行安排。
7. **打包清洁**：不要提交 `f2toy.egg-info/`、`__pycache__/`、`dist/`、`build/` 等生成物（`.gitignore` 已覆盖主要项）。

## 6. 复现命令（本轮实际用过的查询）

```powershell
# PyPI：404 表示未注册
foreach ($n in 'f2toy','f2toybox','f2net-toy','f2net') {
  curl.exe -sS -o NUL -w "$n => %{http_code}`n" "https://pypi.org/pypi/$n/json"
}

# GitHub 用户/组织（404 = 不存在）
foreach ($n in 'f2toy','f2toybox','f2net-toy') {
  foreach ($k in 'users','orgs') {
    curl.exe -sS -o NUL -w "$k/$n => %{http_code}`n" -A "f2toy-name-check/1.0" "https://api.github.com/$k/$n"
  }
}

# GitHub 仓库 / 用户 / issues 搜索（未认证有速率限制）
curl.exe -sS -A "f2toy-name-check/1.0" "https://api.github.com/search/repositories?q=f2toy&per_page=10"
curl.exe -sS -A "f2toy-name-check/1.0" "https://api.github.com/search/users?q=f2toy&per_page=10"
curl.exe -sS -A "f2toy-name-check/1.0" -H "Accept: application/vnd.github+json" `
  "https://api.github.com/search/issues?q=%22QpFilteredPhiModule%22&per_page=5"

# 旧名撞车复核（200 = 存在）
foreach ($u in 'users/f2net','orgs/f2net','repos/taozh2017/F2Net','repos/liudaizong/F2Net','repos/easm002/F2Net','repos/sxvvv/f2net') {
  curl.exe -sS -o NUL -w "$u => %{http_code}`n" -A "f2toy-name-check/1.0" "https://api.github.com/$u"
}
```

Web 搜索侧使用的短语：`"QpFilteredPhiModule"`、`"RankOneUnramifiedFilteredPhiModule"`、`"TruncatedBdRPlus"`、`"SelfReferenceGraph"`、`"primitive_character_count"`、`"f2toy" pypi`、`f2toy github repository` 等（结果与判断见第 2 节）。
