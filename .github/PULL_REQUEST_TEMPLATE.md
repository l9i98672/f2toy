## What changed / 改了什么

<!-- 一两句话说明这个 PR 做了什么、为什么。关联 issue：Fixes #... -->

## How was it tested? / 怎么验证的

<!-- 写清实际跑过的命令与结果；没跑的项说明原因。 -->

- [ ] `python -m ruff check f2toy tests`
- [ ] `python -m mypy f2toy`
- [ ] `python -m coverage run -m unittest discover -s tests -v`
- [ ] `python -m coverage report`
- [ ] CLI smoke test（`f2toy --version`、`python -m f2toy --version`、`python -m f2toy --text`），如涉及 CLI / 入口

## Checklist

- [ ] 改动小而聚焦；bug fix 带回归测试，数学错误给出最小复现、期望值与来源。
- [ ] 没有夸大成“一般定理 / 完整实现”；toy 或受限范围在 docstring 与文档中写明。
- [ ] 行为、公开 API 或测试数变化时，更新了 `README.md` / `CHANGELOG.md`（以及受影响的 docs）。
- [ ] 核心包没有新增第三方运行依赖或网络请求。
- [ ] 如改了 `.github/workflows/**`：action 固定到完整 commit SHA 并保留版本注释，`permissions` 保持最小化。
