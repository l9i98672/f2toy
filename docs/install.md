# 安装

## 环境要求

- Python **≥ 3.10**（CI 矩阵覆盖 3.10–3.14；本地发布验证记录见
  [RELEASE_CHECKLIST.md](https://github.com/l9i98672/f2toy/blob/main/RELEASE_CHECKLIST.md)）。
- 运行库**没有第三方依赖**（`pyproject.toml` 中 `dependencies = []`）。
- 支持 Windows、Linux、macOS；包带 `py.typed` 标记（PEP 561）。

## 从 PyPI 安装

```bash
python -m pip install f2toy
```

固定到某个版本（本站对应 0.62.0）：

```bash
python -m pip install f2toy==0.62.0
```

PyPI 项目页：<https://pypi.org/project/f2toy/>。

## 从源码以可编辑模式安装

在仓库根目录执行。Windows（PowerShell）：

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m unittest discover -s tests -v
.venv\Scripts\python -m f2toy --text
.venv\Scripts\f2toy.exe --version
```

Linux / macOS：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m f2toy --text
.venv/bin/f2toy --version
```

- `pip install -e .` 只装运行库，仍然没有第三方运行依赖。
- `pip install -e ".[dev]"` 额外安装 `hypothesis`、`coverage[toml]`、`ruff`、`mypy`，用于属性测试、覆盖率、lint 与类型检查。
- 没有 dev extra 时，测试套件的属性测试模块会跳过，其余测试照常运行。

## 验证安装

```bash
f2toy --version          # f2toy 0.62.0
python -m f2toy --version
python -m f2toy --text   # 简短人类可读摘要
```

在源码仓库里还可以跑完整测试（套件包含主测试、4 个外部参考测试与 5 个 Hypothesis 属性测试；无 dev extra 时属性测试跳过，测试总数以实际输出为准）：

```bash
python -m unittest discover -s tests -v
```

## 命令行（CLI）

安装后可用 `f2toy`，也可用 `python -m f2toy`。入口是 `f2toy.demo:main`。

| 选项 | 默认值 | 作用 |
|---|---|---|
| `--d` | `6` | $\mathbb F_2$ 上的次数 $d$（必须 ≥ 2）；完整模型只在 $d=6$ 定义，见下文 |
| `--precision` | `8` | 2 进截断精度 $k$（模 $2^k$） |
| `--text` | 关 | 打印简短、人类可读的摘要 |
| `--json` | 默认行为 | 以 JSON 输出完整报告（显式写出也兼容脚本） |
| `--version` | — | 打印 `f2toy 0.62.0` 并退出 |

不传 `--text` 时默认输出完整报告的 JSON；同一份报告也可在 Python 中通过
`f2toy.demo.build_report(d=6, precision=8)` 得到（返回 `dict`）。

`--d` 只影响可以一般化的层：当 $d\ne 6$ 时，`describe_finite_layer` 诚实返回
`mu_available=False`、所有 `mu_*` 为 `None`，线性幺半群只由反序 $\rho$ 生成，
不伪造 $\mu$。报告里其余依赖 $d=6$ 约定的字段也是按实际可用内容给出的。

## 文档站的依赖

本站的构建依赖单独放在 [`docs/requirements.txt`](https://github.com/l9i98672/f2toy/blob/main/docs/requirements.txt)
（`mkdocs`、`mkdocs-material`、`pymdown-extensions`），**不写入** `pyproject.toml` 的运行或开发依赖，
也不随 PyPI 包分发。本地构建方法见[贡献与发布](contributing.md#docs-preview)。
