# 名称与内容检查记录

日期：2026-12-17（检查结果是当时快照，公开前需复查）。

## 名称检查与改名

旧名 `f2net`：

- PyPI `f2net` 查询返回 404（未注册），但 GitHub 上存在多个同名 F2Net 项目，以及一个 `f2net` 组织/账号：
  - https://github.com/taozh2017/F2Net
  - https://github.com/liudaizong/F2Net
  - https://github.com/easm002/F2Net
  - https://github.com/f2net/fattura-elettronica
  - https://github.com/sxvvv/f2net
- 结论：公开后容易与机器学习/视频分割/其他 F2Net 混淆，因此改名为 **`f2toy`**。

改名前的候选检查（2026-12-17）：

| 名称 | PyPI | GitHub 同名仓库 |
|---|---|---|
| `f2toy` | 404（未占用） | 0 |
| `f2net-toy` | 404 | 0 |
| `f2toybox` | 404 | 0 |
| `f2net-model` | 404 | 未单独查（含旧名前缀，不推荐） |
| `f2net-math` | 404 | 未单独查 |

选 `f2toy`：简短、唯一、贴合 toy 定位；GitHub 用户/组织 `f2toy` 也不存在。注意：这些只是当时查询，不是永久保证；名称先到先得，发布前应再查 PyPI/GitHub，并尽快注册仓库。

发布文档整理时复核（2026-12-17）：PyPI `f2toy` 仍返回 404；GitHub 用户/组织 `f2toy` 返回 404，GitHub 仓库搜索 `f2toy in:name` 为 0 条结果。仍只是当日快照，不构成永久保证。

## 内容原创性检查

- 代码全部为本项目内编写，运行依赖只有 Python 标准库；没有第三方库、没有网络/文件写入逻辑、没有外部二进制。
- 对特征类名/字符串（`QpFilteredPhiModule`、`TruncatedBdRPlus`、`SelfReferenceGraph`、`primitive_character_count` 等）做了公开网络检索：没有找到相同实现代码；命中的是通用数学定义（如 filtered φ-module 的常规定义）或无关项目的同名概念。
- 数学定义（有限域、Frobenius、Dirichlet 特征、filtered φ-模、\(B_{\mathrm{dR}}\) 的截断 toy、自指图）是标准概念/教科书定义；本项目用的是自己的实现与文字。无法保证"与全世界的所有代码/文字无重合"——那需要专业检索与法律审查；这里只能做尽力而为的公开检查。
- `lean/F2Toy.lean` 是独立形式化，使用 Lean/Mathlib 的标准定义与策略。
- 第三方引用/归属：无（除 Lean/Mathlib 由用户本地安装，不在本仓库内）。MIT LICENSE 的版权人暂写“f2toy contributors”，与 `pyproject.toml` 的 authors 一致；发布前可改成实际作者/组织。

## 未做/边界

- 没有做代码许可证扫描（如 SPDX/FOSSA）或正式查重；没有做商标检索。
- 没有初始化 git 仓库或远程 URL；CI 文件已备但未在 GitHub 实跑。
- 数学内容仍是 toy：不等同于 OpenAI 的算术张量几何；不能声称证明数论猜想。
- 本地验证（2026-12-17，发布文档整理时）：`python -m unittest discover -s tests` 跑完 84 个测试且通过；随后追加 4 个外部参考测试，发布时共 88 个全部通过（见 [README.md](README.md) 的“外部参考测试”）；在临时隔离 venv 中 `pip install -e .` 成功，`f2toy --version` 输出 `f2toy 0.23.0`；`lean/F2Toy.lean` 在 Lean 4.36.0 + mathlib4 v4.36.0 下编译通过。当前 main 另有 5 个 Hypothesis 属性测试和 23 个覆盖加固测试，共 133 个测试；命令与未决项见 [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md)。
