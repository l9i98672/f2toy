# 发布检查清单（f2toy 0.63.0）

整理日期：2026-12-17。本文件记录发布文档审计时已完成的本地检查、仍未决的事项，以及公开前建议的步骤。“已完成”只代表本机当日结果，公开发布前请重跑。

> 本地环境说明：这台机器的 PATH 上 `python` 只有 WindowsApps 占位符（实际不可用），下面的 Python 验证用的是 DSH 运行时自带的 Python 3.12.14。其他机器按 README 的 `python -m venv` 步骤即可；GitHub Actions 计划覆盖 Python 3.10–3.14。

## 已完成的本地检查

| 项目 | 结果 | 证据 / 命令 |
|---|---|---|
| 版本一致 | ✅ 0.63.0 | `f2toy/__init__.py`、`pyproject.toml`、`CHANGELOG.md` 最新条目、`f2toy --version` 四处一致 |
| 测试 | ✅ 0.63.0 发布时 116 个 | 0.63.0 发布时为 116 个（含 13 个回归、4 个 OEIS/UNB 外部参考、5 个属性测试、23 个覆盖加固测试；详见 [README.md](README.md)） |
| 可编辑安装 | ✅ | 全新临时 venv 中 `pip install -e .` 成功；`pip show f2toy` 显示 `Version: 0.63.0`、`License-Expression: MIT` |
| CLI | ✅ | `f2toy --version` 与 `python -m f2toy --version` 均输出 `f2toy 0.63.0`；`python -m f2toy --text` 正常打印摘要 |
| README 示例 | ✅ | README“快速用法”Python 代码块整体执行，退出码 0 |
| README 链接 | ✅ | 仓库内链接已改为 GitHub 绝对 URL；外部 OEIS/UNB 链接保留 |
| 旧名残留 | ✅ | 旧名只出现在 README 更名说明、CHANGELOG 0.63.0，以及 PROVENANCE.md / PUBLIC_CHECK.md 的名称与来源记录 |
| 构建产物 | ✅ | `python -m build` 成功生成 wheel + sdist；wheel 含 `f2toy/*.py` 与 `dist-info/licenses/LICENSE`，元数据有 `License-Expression: MIT`、`License-File: LICENSE`、`Requires-Python: >=3.10`；最终代码重建的 wheel 在全新 venv 中安装，导入/CLI 正常。发布时 sdist 尚未包含 `lean/` 与全部文档；后续已加 `MANIFEST.in`，当前 main 重新构建的 sdist 已确认包含 `lean/`、`CHANGELOG.md`、`CONTRIBUTING.md`、`CITATION.cff`、`tests/test_properties.py` |
| 覆盖率和属性测试 | ✅ | Hypothesis 属性测试 5 个；`coverage run -m unittest discover -s tests` + `coverage report`：当前总覆盖率 95%，`fail_under=90` 通过 |
| 静态检查 | ✅ | `ruff check f2toy tests` 通过（E4/E7/E9/F/I）；`mypy f2toy` 通过（20 个源文件） |
| 文档站 | ✅ 已上线 | MkDocs Material + MathJax，16 个内容页；`mkdocs build --strict` 通过；GitHub Pages 已启用（Source: GitHub Actions），`https://l9i98672.github.io/f2toy/` 返回 HTTP 200，pages workflow 成功 |
| Benchmark | ✅ | `benchmarks/bench.py` 44 项基准（26 主 + 18 辅）；结果与解读见 [BENCHMARKS.md](BENCHMARKS.md)；baseline.json 已脱敏 |
| CI 加固 | ✅ | tests/publish action 固定到 commit SHA；Dependabot、SECURITY.md、PR 模板已加；actionlint 通过 |
| CI 实跑 | ✅ | GitHub Actions `tests` 已在 `main` 与 tag 上通过（含 `5161dda`，run 50632929980；Python 3.10–3.14 矩阵、安装、测试、CLI 冒烟、compileall） |
| 发布 workflow | ✅ 已成功执行 | `.github/workflows/publish.yml` 在 tag `v0.63.0` 上运行成功（run 50632929921）：构建 wheel/sdist 并经 OIDC 上传 PyPI |
| Lean | ✅ | Lean 4.36.0 + mathlib4 v4.36.0：`lake env lean ...\lean\F2Toy.lean` 无输出通过（exit 0，约 31 秒） |
| 名称复核（当日快照） | ✅ 当日空位 | PyPI `f2toy` 404；GitHub 用户/组织 `f2toy` 404；仓库搜索 `f2toy in:name` 为 0 条（详见 [PROVENANCE.md](PROVENANCE.md)） |

## 未决项（需要维护者决定或操作）

- [ ] **作者/版权人**：`LICENSE`、`pyproject.toml` 的 authors、`PROVENANCE.md` 目前都写 `f2toy contributors`。若要署真实姓名/组织，三处同步修改；保留 `f2toy contributors` 也自洽。
- [x] **仓库地址与 `[project.urls]`**：已建 GitHub 仓库 `https://github.com/l9i98672/f2toy`，并写入 Homepage / Repository / Issues。
- [x] **PyPI 上的 README 链接**：README 的仓库内链接已改成 `https://github.com/l9i98672/f2toy/blob/main/...` 绝对 URL。
- [x] **本地 git 仓库 / 初始提交 / 标签**：本地 `git init -b main`、提交并打 `v0.63.0` 标签；提交身份已设为 GitHub 账号 `l9i98672 <l9i98672@users.noreply.github.com>`。
- [x] **远程仓库 / 首次推送**：`origin` 已指向 `https://github.com/l9i98672/f2toy.git`，`main` 与 tag `v0.63.0` 均已 push。
- [x] **PyPI 发布**：已通过 Trusted Publishing 发布 0.63.0；`https://pypi.org/project/f2toy/0.63.0/` 可访问；PyPI 提供 `f2toy-0.63.0-py3-none-any.whl` 与 `f2toy-0.63.0.tar.gz`；全新 venv 从 PyPI 安装后 `python -m f2toy --version` 与 `f2toy --version` 均为 `f2toy 0.63.0`。
- [x] **CI 首次运行**：`tests` workflow 已通过（最新 run 50632929980）；后续文档提交仍会触发新 run，以 GitHub 页面为准。
- [x] **Lean CI**：已添加独立 `.github/workflows/lean.yml`（actions/checkout 固定 SHA；elan + mathlib cache + lake build；timeout 60 分钟）；首次运行成功（run 50501748596 / 50502197806 / 50503191505 / 50503823878 / 50504389788 / 50506893320 / 50573282998 / 50573287042 / 50573940129 / 50573944473 / 50574730742 / 50574733697 / 50575900335 / 50575905429 / 50577116022 / 50577119634 / 50578578624 / 50580739329 / 50586590754 / 50586594722 / 50587959772 / 50587964698 / 50588604801 / 50605525795 / 50605529585 / 50607555352 / 50607559785 / 50614013114 / 50614016851 / 50626341844 / 50627558735 / 50629028854 / 50629694917 / 50630583979 / 50631540595 / 50631549875 / 50632923026 / 50632929902，cache 下载/解压约 2 分钟，`lake build` 4213 jobs 通过）。
- [x] **sdist 内容**：`MANIFEST.in` 已包含 `docs/`、`benchmarks/`、`lean/`、全部根文档、测试与 `py.typed`；0.63.0 sdist 已在本地重新构建并确认包含这些文件。
- [ ] **内部审计文件去留**：`BUILD_REPORT.md`、`PUBLIC_CHECK.md`（若最终保留）是本轮审计的过程记录。留或删由维护者定；若删除，同步更新 README 文件树和本清单。
- [ ] **审计记录的快照**：`BUILD_REPORT.md` 基于 PEP 639 升级前、测试数还是 71 的源码快照生成，其中“License-Expression 为空”“Ran 71 tests”等描述已过时（当前 main 共 226 个测试）；以本清单与重新构建/重跑的结果为准。若保留该文件，建议在文件内注明快照时间或更新它。
- [ ] **实测版本范围**：本地只实测了 Python 3.12.14；`requires-python = ">=3.10"` 的其余版本依赖 CI 或维护者本机补测。
- [x] **发布工具/环境（本机）**：sing-box 代理已开启（127.0.0.1:1080 监听）；git push main/tag 均成功；PyPI Trusted Publisher 已配置；发布与全新环境安装均已验证。`gh` 仍未安装（不影响发布）。

## 发布步骤（已执行）

```powershell
# 1. 本地仓库、初始提交、v0.63.0 标签已建立
#    提交身份已设为 GitHub 账号 l9i98672 <l9i98672@users.noreply.github.com>

# 2. GitHub 仓库已建好，origin 已配置，main 已 push
#    （tag 还没推；确认 PyPI Trusted Publisher 后再推）

# 3. 等 CI 首次运行全绿

# 4. 在 PyPI 配 Trusted Publisher：
#    project=f2toy, owner=l9i98672, repo=f2toy, workflow=publish.yml, environment 留空
#    确认最终提交/标签包含 .github/workflows/publish.yml 后再推 tag
git tag -f -a v0.63.0 -m "f2toy 0.63.0"
git push origin v0.63.0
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
