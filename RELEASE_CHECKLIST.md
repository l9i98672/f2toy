# 发布检查清单（f2toy 0.23.0）

整理日期：2026-12-17。本文件记录发布文档审计时已完成的本地检查、仍未决的事项，以及公开前建议的步骤。“已完成”只代表本机当日结果，公开发布前请重跑。

> 本地环境说明：这台机器的 PATH 上 `python` 只有 WindowsApps 占位符（实际不可用），下面的 Python 验证用的是 DSH 运行时自带的 Python 3.12.14。其他机器按 README 的 `python -m venv` 步骤即可；GitHub Actions 计划覆盖 Python 3.10–3.14。

## 已完成的本地检查

| 项目 | 结果 | 证据 / 命令 |
|---|---|---|
| 版本一致 | ✅ 0.23.0 | `f2toy/__init__.py`、`pyproject.toml`、`CHANGELOG.md` 最新条目、`f2toy --version` 四处一致 |
| 测试 | ✅ 88 个通过 | `python -m unittest discover -s tests -v` → `Ran 88 tests ... OK`（代码审计后新增 13 个回归测试，再加 4 个 OEIS/UNB 外部参考测试；详见 [README.md](README.md)） |
| 可编辑安装 | ✅ | 全新临时 venv 中 `pip install -e .` 成功；`pip show f2toy` 显示 `Version: 0.23.0`、`License-Expression: MIT` |
| CLI | ✅ | `f2toy --version` 与 `python -m f2toy --version` 均输出 `f2toy 0.23.0`；`python -m f2toy --text` 正常打印摘要 |
| README 示例 | ✅ | README“快速用法”Python 代码块整体执行，退出码 0 |
| README 链接 | ✅ | 所有相对链接目标存在（含本文件） |
| 旧名残留 | ✅ | 旧名只出现在 README 更名说明、CHANGELOG 0.23.0，以及 PROVENANCE.md / PUBLIC_CHECK.md 的名称与来源记录 |
| 构建产物 | ✅ | `python -m build` 成功生成 wheel + sdist；wheel 含 `f2toy/*.py` 与 `dist-info/licenses/LICENSE`，元数据有 `License-Expression: MIT`、`License-File: LICENSE`、`Requires-Python: >=3.10`；最终代码重建的 wheel 在全新 venv 中安装，导入/CLI 正常。构建快照时复制出去的测试跑出 `Ran 84 tests ... OK`；随后只追加了 `tests/test_external_reference.py`（不进 wheel），当前源码测试 88 个全部通过 |
| CI YAML | ⚠️ 语法通过，未在 GitHub 实跑 | PyYAML 可解析；矩阵 Python 3.10–3.14，步骤含可编辑安装、测试、CLI 冒烟、字节码编译 |
| 发布 workflow | ✅ 文件已备，未实跑 | `.github/workflows/publish.yml`：`v*` tag 触发，构建 wheel/sdist，经 OIDC 上传 PyPI；需要在 PyPI 配好 Trusted Publisher，且提交/tag 必须包含此文件 |
| Lean | ✅ | Lean 4.36.0 + mathlib4 v4.36.0：`lake env lean ...\lean\F2Toy.lean` 无输出通过（exit 0，约 31 秒） |
| 名称复核（当日快照） | ✅ 当日空位 | PyPI `f2toy` 404；GitHub 用户/组织 `f2toy` 404；仓库搜索 `f2toy in:name` 为 0 条（详见 [PROVENANCE.md](PROVENANCE.md)） |

## 未决项（需要维护者决定或操作）

- [ ] **作者/版权人**：`LICENSE`、`pyproject.toml` 的 authors、`PROVENANCE.md` 目前都写 `f2toy contributors`。若要署真实姓名/组织，三处同步修改；保留 `f2toy contributors` 也自洽。
- [ ] **仓库地址与 `[project.urls]`**：目前没有 git 仓库、远程 URL，也没有 Homepage/Repository/Issues。建仓后补进 `pyproject.toml`。
- [ ] **PyPI 上的 README 链接**：README 现在使用相对链接（如 `AXIOMS.md`），在 PyPI 长描述页无法解析；发布到 PyPI 前改成仓库绝对 URL，或确认只在 GitHub 阅读。
- [x] **本地 git 仓库 / 初始提交 / 标签**：已在本地 `git init -b main`、提交全部 35 个文件并打 `v0.23.0` 标签。提交身份是占位符 `f2toy contributors <f2toy@localhost>`；公开前请改成真实作者并 amend，或保留占位符并说明。
- [ ] **远程仓库 / 首次推送**：还没有 remote URL、没有 push；本机 `~/.gitconfig` 的 `http.proxy` 指向已关闭的 `127.0.0.1:1080`，push 前需清代理或开节点。
- [ ] **PyPI 发布**：没有上传，也没有注册。发布前重查 PyPI/GitHub 名称；建议用 PyPI Trusted Publishing，发布后在全新 venv 里安装并跑一次 CLI。
- [ ] **CI 首次运行**：workflow 未在 GitHub 实跑。首次 push 后确认 3.10–3.14 全绿；若某个新版本失败，同步调整矩阵、pyproject classifiers（必要时 `requires-python`）或修代码。
- [ ] **Lean 未进 CI**：GitHub Actions 只跑 Python；Lean 形式化目前靠本地手动编译验证。是否加 Lean job（需要 Mathlib 缓存）由维护者决定。
- [ ] **sdist 内容**：sdist 目前主要包含 `README.md`、`LICENSE`、`pyproject.toml`、`f2toy/`、`tests/`（以及 setuptools 自动生成的元数据），不含 `lean/`、`CHANGELOG.md` 等文档。若要完整源码包，可加 `MANIFEST.in` 或 `[tool.setuptools]` 配置。
- [ ] **内部审计文件去留**：`BUILD_REPORT.md`、`PUBLIC_CHECK.md`（若最终保留）是本轮审计的过程记录。留或删由维护者定；若删除，同步更新 README 文件树和本清单。
- [ ] **审计记录的快照**：`BUILD_REPORT.md` 基于 PEP 639 升级前、测试数还是 71 的源码快照生成，其中“License-Expression 为空”“Ran 71 tests”等描述已过时（当前 88 个测试）；以本清单与重新构建/重跑的结果为准。若保留该文件，建议在文件内注明快照时间或更新它。
- [ ] **实测版本范围**：本地只实测了 Python 3.12.14；`requires-python = ">=3.10"` 的其余版本依赖 CI 或维护者本机补测。
- [ ] **发布工具/环境（本机）**：git 已装并已做本地提交（仓库级占位身份 `f2toy contributors <f2toy@localhost>`）；`~/.gitconfig` 的 `http.proxy` 指向 `127.0.0.1:1080`，该端口当前是关闭的（push 前要清代理或开节点）；`gh` 未安装、无 `GITHUB_TOKEN` / `GH_TOKEN`；`build` / `twine` 未装在系统 Python 里；没有 `~/.pypirc`。详见 [PUBLIC_CHECK.md](PUBLIC_CHECK.md)。

## 建议的发布步骤（尚未执行）

```powershell
# 1. 本地仓库、初始提交、v0.23.0 标签已建立（当前 checklist 状态）
#    公开前建议：设真实 git 身份后 git commit --amend --no-edit 并重打标签

# 2. 建好 GitHub 仓库后填入 <仓库 URL>
#    （本机 ~/.gitconfig 的 http.proxy 指向已关闭的 127.0.0.1:1080，push 前先处理）
git remote add origin <仓库 URL>
git push -u origin main --tags

# 3. 等 CI 首次运行全绿

# 4. 在 PyPI 配 Trusted Publisher：
#    project=f2toy, owner=<GitHub 用户名>, repo=f2toy, workflow=publish.yml, environment 留空
#    确认最终提交/标签包含 .github/workflows/publish.yml 后再推 tag
git tag -f -a v0.23.0 -m "f2toy 0.23.0"
git push origin v0.23.0
#    tag 触发 publish.yml：构建 wheel/sdist 并通过 OIDC 上传 PyPI
```

## 发布前最后复查

- [ ] 全仓库搜旧名（见 PROVENANCE.md）：只剩更名说明与来源记录
- [ ] 版本号（`pyproject.toml`、`f2toy/__init__.py`、CHANGELOG）、测试数、README 文件树与实际仓库一致
- [ ] `python -m unittest discover -s tests -v` 全绿，数量与 README 一致
- [ ] `pip install -e .`、`f2toy --version`、`python -m f2toy --text` 正常
- [ ] `LICENSE`、`pyproject.toml` authors、`PROVENANCE.md` 的版权人一致
- [ ] 没有 `.venv`、构建产物、临时文件、个人路径进入提交
- [ ] GitHub Actions 首次运行通过
- [ ] PyPI 上传后从全新环境安装一次并跑 CLI
