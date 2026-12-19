# 贡献与发布

f2toy 是小型的教学/研究 toy 项目：**正确性、对边界的诚实**比"看起来更大的主张"重要。完整开发约定见仓库根目录的
[CONTRIBUTING.md](https://github.com/l9i98672/f2toy/blob/main/CONTRIBUTING.md)；本页是面向文档站读者的摘要与发布/部署说明。

## 参与开发

- 修改小而聚焦；每个 bug fix 带回归测试；保留现有 `unittest` 套件（属性测试在 `tests/test_properties.py`，需要 dev extra）。
- 不声称超出实现与测试的定理、p 进 Hodge 构造或形式化。某一层是 toy 或受限制内核，就在 docstring 与文档里说清楚，并同步更新本页对应的"明确边界"列。
- 行为、公共 API 或测试数量变化时，更新 `README.md` 与 `CHANGELOG.md`；文档站相应页面（`docs/`）也要跟着改。
- 数学 bug 请给出最小复现、期望值，以及期望值所用的来源/参考。
- 范围边界：不实现真正的 $B_{\mathrm{dR}}/B_{\mathrm{cris}}/B_{\mathrm{st}}$ 或比较同构（见 [PERIOD.md](https://github.com/l9i98672/f2toy/blob/main/PERIOD.md) 与 [AXIOMS.md](https://github.com/l9i98672/f2toy/blob/main/AXIOMS.md)）；`lean/F2Toy.lean` 只覆盖有限层核心；未经讨论不要给核心包加网络调用或第三方运行依赖。
- 报告问题用 [GitHub issue 模板](https://github.com/l9i98672/f2toy/tree/main/.github/ISSUE_TEMPLATE)；名称/来源问题见 [PROVENANCE.md](https://github.com/l9i98672/f2toy/blob/main/PROVENANCE.md) 与 [PUBLIC_CHECK.md](https://github.com/l9i98672/f2toy/blob/main/PUBLIC_CHECK.md)。

### 本地检查

在仓库根目录、装好 dev extra（`pip install -e ".[dev]"`）后：

```bash
python -m ruff check f2toy tests
python -m mypy f2toy
python -m unittest discover -s tests -v
python -m coverage run -m unittest discover -s tests
python -m coverage report
```

- `pyproject.toml` 配置 Ruff（E4/E7/E9/F/I）、mypy、branch coverage 与 `fail_under = 85`；0.23.0 发布时本地覆盖率为 88%。套件含 5 个 Hypothesis 属性测试与 4 个外部参考测试；测试总数与当前覆盖率随开发变化，以实际运行/CI 输出为准。
- 不依赖网络的外部对照在 [外部参考测试](external-reference.md) 有专门说明。

## 本地构建与预览文档站 {#docs-preview}

文档站用 **MkDocs + Material for MkDocs**，数学公式用 `pymdownx.arithmatex` 输出 `\(...\)`/`\[...\]`，由 MathJax 3 渲染。
构建依赖固定在 [`docs/requirements.txt`](https://github.com/l9i98672/f2toy/blob/main/docs/requirements.txt)（当前为 `mkdocs==1.6.1`、`mkdocs-material==9.8.3`、`pymdown-extensions==14.0`），
它们**不是** `f2toy` 的运行或开发依赖。建议装在临时 venv 里，不要提交 venv、`site/` 或缓存。

Windows（PowerShell，`python` 换成你机器上可用的 Python ≥ 3.10）：

```powershell
python -m venv "$env:TEMP\f2toy-docs-venv"
& "$env:TEMP\f2toy-docs-venv\Scripts\python.exe" -m pip install -r docs\requirements.txt
# 本地预览：http://127.0.0.1:8000/
& "$env:TEMP\f2toy-docs-venv\Scripts\python.exe" -m mkdocs serve
# 严格构建：警告即错误；输出到仓库外的临时目录，避免留下 site/
& "$env:TEMP\f2toy-docs-venv\Scripts\python.exe" -m mkdocs build --strict -d "$env:TEMP\f2toy-site"
```

Linux / macOS：

```bash
python3 -m venv /tmp/f2toy-docs-venv
/tmp/f2toy-docs-venv/bin/python -m pip install -r docs/requirements.txt
/tmp/f2toy-docs-venv/bin/python -m mkdocs serve
/tmp/f2toy-docs-venv/bin/python -m mkdocs build --strict -d /tmp/f2toy-site
```

说明：

- `mkdocs.yml` 里已设 `strict: true`，命令行再加 `--strict`；任何构建警告（坏链接、缺页面、无法解析的配置）都会让构建失败。
- 本地快速验证用 `mkdocs build --strict` 即可；`site/` 目前不在 `.gitignore` 里，建议像上面一样用 `-d` 输出到仓库外，或构建后自行清理，不要提交构建产物。
- 渲染数学公式需要浏览器能访问 MathJax 3 的 CDN（`https://unpkg.com/mathjax@3/es5/tex-mml-chtml.js`，配置在 `mkdocs.yml` 的 `extra_javascript`）；离线或 CDN 不可达时公式会退化为 TeX 源码，正文仍可读。主题设了 `font: false`，不加载 Google Fonts。
- 写页面时：数学用 `$...$`（行内）或 `$$...$$`（独立成行）；表格单元格里避免在公式中使用未转义的 `|`；新增页面要加入 `mkdocs.yml` 的 `nav`；指向仓库根目录文档（如 `CHANGELOG.md`）用 GitHub 绝对 URL，不要用会失效的相对路径。
- 文档站只在 GitHub Pages 上发布，不进 PyPI 包；`MANIFEST.in`、`pyproject.toml` 未因文档站改动。

## 发布说明

- **版本号**以 `pyproject.toml`、`f2toy/__init__.py` 与 `CHANGELOG.md` 最新条目为准；当前 0.40.0。更名（f2net → f2toy）自 0.23.0 起生效，见 [CHANGELOG.md](https://github.com/l9i98672/f2toy/blob/main/CHANGELOG.md)。
- **PyPI**：`.github/workflows/publish.yml` 在推送 `v*` 标签时构建 wheel/sdist 并用 PyPI Trusted Publishing（OIDC）上传；该 workflow 的权限是 `contents: read` + job 级 `id-token: write`。已发布页：<https://pypi.org/project/f2toy/0.23.0/>。
- **发布前清单**：[RELEASE_CHECKLIST.md](https://github.com/l9i98672/f2toy/blob/main/RELEASE_CHECKLIST.md) 记录了本地验证与待决项（含一些历史快照说明，以当前 main 复跑结果为准）；引用信息见 [CITATION.cff](https://github.com/l9i98672/f2toy/blob/main/CITATION.cff)；许可见 [LICENSE](https://github.com/l9i98672/f2toy/blob/main/LICENSE)（MIT）。
- **CI**：`.github/workflows/tests.yml` 在 Python 3.10–3.14 上跑安装、Ruff、mypy、unittest + coverage、CLI 冒烟与 `compileall`；目前不编译 Lean，也不构建文档站（文档站由单独的 `pages.yml` 负责）。

## GitHub Pages 部署（文档站）

文档站由 [`.github/workflows/pages.yml`](https://github.com/l9i98672/f2toy/blob/main/.github/workflows/pages.yml) 发布，目标地址是
<https://l9i98672.github.io/f2toy/>（与 `mkdocs.yml` 的 `site_url` 一致）。

### 工作流做什么

- **触发**：推送到 `main` 且改动涉及 `docs/**`、`mkdocs.yml` 或 `.github/workflows/pages.yml`；也支持在 Actions 页手动 `workflow_dispatch`。
- **build job**（`contents: read`）：检出 → Python 3.12 → `pip install -r docs/requirements.txt` → `mkdocs build --strict` → `actions/upload-pages-artifact@v3` 上传 `site/`。
- **deploy job**（仅此 job 有 `pages: write` 与 `id-token: write`）：使用 `github-pages` environment 与 `actions/deploy-pages@v4` 部署，不需要 `gh-pages` 分支、Personal Access Token 或仓库 secrets。
- 顶层权限只有 `contents: read`；`concurrency.group: pages` 且 `cancel-in-progress: false`，不会取消进行中的部署。

### 需要维护者在 GitHub 上做的一次性操作

1. 打开仓库 **Settings → Pages**。
2. 在 **Build and deployment → Source** 选择 **GitHub Actions**（不是 "Deploy from a branch"），如出现提示则保存/确认。
3. 推送包含 `docs/`、`mkdocs.yml`、`.github/workflows/pages.yml` 的提交到 `main`，或在 **Actions → pages → Run workflow** 手动运行一次。
4. 首次部署后，在 Actions 运行记录或 `github-pages` environment 中确认部署成功，然后访问 <https://l9i98672.github.io/f2toy/>。

补充：

- 如果 Pages 未开启 Source=GitHub Actions，`deploy-pages` 会因为拿不到 Pages 站点而失败；按上面第 2 步开启后重跑失败的 job 即可，不需要改代码。
- `github-pages` environment 一般会自动创建；若仓库规则要求人工审批，需要在 Actions 页面批准一次部署。
- 公开仓库使用 GitHub Pages 无需额外付费；私有仓库是否可用 Pages 取决于 GitHub 套餐。
- 若仓库或组织限制了 workflow 权限，确保允许 GitHub Pages 部署（`pages: write`、`id-token: write` 由本 workflow 的 deploy job 显式申请）。
