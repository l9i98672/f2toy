# Security Policy / 安全政策

f2toy is a small, MIT-licensed toy math toolkit. The core `f2toy/` package has
no third-party runtime dependencies and makes no network calls. Security fixes
and release hardening still matter to us.

f2toy 是一个纯 Python 的玩具数学工具包。下面说明支持的版本、如何私下报告
安全问题，以及哪些问题属于本政策的范围。

## Supported versions / 受支持版本

只有最新发布的 0.x 版本会收到安全修复；更早的版本请先升级到最新版再复现。

| Version | Supported |
| ------- | --------- |
| latest 0.x (currently 0.43.0) | ✅ |
| older releases | ❌ |

## Reporting a vulnerability / 报告漏洞

**请不要在公开 issue 里披露可利用细节。**

首选渠道是通过 GitHub 私密漏洞报告提交：
<https://github.com/l9i98672/f2toy/security/advisories/new>
（仓库页面 Security → Report a vulnerability）。

如果这个入口不可用，请开一个**不含漏洞细节**的 issue，只说明需要私下联系，
维护者会再给出后续渠道。

报告里尽量包含：受影响的版本或 commit、复现步骤或最小 PoC、影响范围；
如果你有修复建议也欢迎一并附上。中文或英文报告都可以。

## What to expect / 处理说明

- 这是个人维护的志愿者项目，不提供 SLA、漏洞赏金或法律保证；维护者会尽力
  确认、修复并发布新版本。
- 修复发布后会在 GitHub Security Advisory 中说明；经你同意可以署名致谢。

## Scope / 范围

**在范围内**

- `f2toy` 包在安装、导入或运行时，由恶意输入触发的代码执行、崩溃或资源
  耗尽（例如超大参数导致的内存/时间爆炸）。
- 发布与 CI 供应链：`publish.yml` 的 PyPI Trusted Publishing（OIDC）配置、
  GitHub Actions 的权限与 action 固定版本、`pyproject.toml` 及构建配置。

**不在范围内**

- 数学结论本身的对错、toy 层的已知限制（截断的 2-adic 环、有限层、受限的
  滤过模等）。这些请按普通 bug 报告：<https://github.com/l9i98672/f2toy/issues>
- 仅影响开发依赖（`hypothesis`、`coverage`、`mypy`、`ruff`）的问题，请优先
  报告给对应上游；如果它影响本仓库的 CI，也欢迎告诉我们。

## Hardening notes / 已有防护

- `f2toy/` 没有第三方运行依赖，也不发起网络请求（见 `pyproject.toml`、
  `CONTRIBUTING.md`）。
- CI（`.github/workflows/tests.yml`）顶层 `permissions: contents: read`，
  checkout 使用 `persist-credentials: false`，并设置任务超时。
- 发布（`.github/workflows/publish.yml`）只在 `v*` tag 触发，通过 PyPI
  Trusted Publishing（`id-token: write`）发布，不保存长期 PyPI Token。
- workflow 里引用的 action 固定到完整 commit SHA，并保留版本注释；
  `.github/dependabot.yml` 每周检查 `github-actions` 与 `pip` 依赖更新。
