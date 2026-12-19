# BUILD_REPORT — f2toy 0.23.0 打包 / 安装 / Lean 验证

> **快照说明（最终整合时补）**：本报告记录的是 2026-12-17 约 22:45 的中间快照（当时 71 个测试、PEP 639 元数据升级前）。之后代码审计新增 13 个回归测试（共 **84** 个），又追加 4 个外部参考测试（发布时 **88** 个），当前 main 另有 5 个 Hypothesis 属性测试和 23 个覆盖加固测试（共 **116** 个）；文档/元数据侧升级到 `setuptools>=77` 与 `license = "MIT"`，并重新构建验证（README、RELEASE_CHECKLIST.md 有最终记录）。本文件保留作过程审计；以 [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) 的最终状态为准。

- 日期：2026-12-17
- 执行人：build-validate（共享任务 task-3）
- 源码快照：`<workspace>\f2toy-model` 于约 22:45 复制到临时目录后验证（含 22:42 的文档/pyproject 状态）。
- 原则：未在原项目内构建或安装；所有构建产物与临时 venv 都在 `%TEMP%\f2toy-build-validate`。原项目只新增了本报告。

## 结论一览

| 项目 | 结果 |
|---|---|
| 构建 sdist + wheel（setuptools 84.2.1 / build 1.6.1） | ✅ 成功，只有弃用警告 |
| 全新 venv 安装 wheel（`--no-index --no-deps`） | ✅ 成功 |
| wheel 安装后导入 / `python -m f2toy --version` / 控制台脚本 `f2toy --version` | ✅ 全部 `f2toy 0.23.0`，退出码 0 |
| 从 sdist 重新构建并安装（`--no-build-isolation`） | ✅ 成功 |
| 元数据（Name/Version/Requires-Python/License/entry point） | ✅ 正确；`pip check` 无缺失 |
| `python -m unittest discover -s tests -q`（源码副本） | ✅ Ran 71 tests, OK |
| 同一套测试针对已安装 wheel（测试文件复制到无源码目录） | ✅ Ran 71 tests, OK |
| Lean 4.36.0 + mathlib4 编译 `lean/F2Toy.lean` | ✅ 退出码 0，无输出，32.2 s |

## 1. Python / 打包工具发现

- PATH 上的 `python` 只有 WindowsApps 别名，无可用版本；`py`、`pip`、`pip3` 未找到。
- `<test-venv>\Scripts\python.exe`：Python 3.12.14，但 `pip` / `setuptools` / `wheel` / `build` 均不可导入，`Scripts` 下只有 `python.exe`、`pythonw.exe`。
- 运行时 Python：`<runtime-python>`（3.12.14），带 pip 26.2.1，但没有 `setuptools` / `wheel` / `build`。
- 处理：在临时目录用运行时 Python 新建 venv，并联网安装构建工具（网络很慢，约 21.5 kB/s，耗时 64.2 s）：

```powershell
$rt = '<runtime-python>'
$root = Join-Path $env:TEMP 'f2toy-build-validate'
Copy-Item '<workspace>\f2toy-model' (Join-Path $root 'src') -Recurse
& $rt -m venv (Join-Path $root 'venv')
& "$root\venv\Scripts\python.exe" -m pip install --disable-pip-version-check --no-input 'setuptools>=61' wheel build
```

安装结果：setuptools 84.2.1、wheel 0.48.0、build 1.6.1（连同 packaging 26.4、pyproject_hooks 1.3.3、colorama 0.4.6）。

## 2. 打包（wheel / sdist）

在临时源码副本里执行（`--no-isolation` 是因为构建依赖已预装，避免重复联网；输出目录在临时目录）：

```powershell
& "$root\venv\Scripts\python.exe" -m build --no-isolation --sdist --wheel --outdir "$root\dist" "$root\src"
```

结果：退出码 0，3 秒完成。

- `dist\f2toy-0.23.0-py3-none-any.whl`：44,218 字节，SHA256 `0436C7ECAE0B85D09DCC152618E9BCC61A4261199DE3862AD92A1F4562F28F28`
- `dist\f2toy-0.23.0.tar.gz`：55,935 字节，SHA256 `3891D5AE16F23DB3A4D9764C2F4FDE2A1263D434CB5DE2B82730DEC7F4C5FF94`

sdist 内容：`LICENSE`、`README.md`、`pyproject.toml`、`f2toy/*.py`（15 个模块）、`f2toy.egg-info/*`、`tests/test_f2toy.py`。注意：`lean/`、`CHANGELOG.md` 等其他文档不在 sdist 中（setuptools 默认行为，是否要随包发布由项目决定）。

## 3. 安装与入口验证

全新 venv，仅安装 wheel（离线、不拉依赖，`dependencies = []`）：

```powershell
& $rt -m venv "$root\checkvenv"
& "$root\checkvenv\Scripts\python.exe" -m pip install --disable-pip-version-check --no-input --no-index --no-deps "$root\dist\f2toy-0.23.0-py3-none-any.whl"
```

- 安装退出码 0。
- 在源码目录之外导入：`f2toy.__file__` 指向 `checkvenv\Lib\site-packages\f2toy\__init__.py`，`f2toy.__version__ == "0.23.0"`。
- `python -m f2toy --version` → `f2toy 0.23.0`（退出码 0）。
- `checkvenv\Scripts\f2toy.exe --version` → `f2toy 0.23.0`（退出码 0）。
- `python -m f2toy --help` 正常列出 `--d/--precision/--json/--text/--version`。
- 元数据：Name `f2toy`，Version `0.23.0`，Requires-Python `>=3.10`，License `MIT`（来自旧的 License 字段，License-Expression 为空），entry point `f2toy = f2toy.demo:main`，Summary 正常；`pip check` → `No broken requirements found.`
- sdist 再构建安装：`venv\Scripts\python.exe -m pip install --no-index --no-deps --no-build-isolation --force-reinstall "$root\dist\f2toy-0.23.0.tar.gz"` → 退出码 0，生成 44,218 字节 wheel，随后 `python -m f2toy --version` → `f2toy 0.23.0`。

## 4. 单元测试

```powershell
cd "$root\src"
& "$root\checkvenv\Scripts\python.exe" -m unittest discover -s tests -q
# Ran 71 tests in 0.273s — OK，退出码 0
```

另外把 `tests/test_f2toy.py` 单独复制到一个不含源码的临时目录，用装有 wheel 的 checkvenv 运行 `python -m unittest discover -s . -q`：`Ran 71 tests in 0.264s — OK`（验证 wheel 包内容完整、测试不依赖源码树）。测试文件里的 `def test_` 数量为 71，与运行数一致。

注：PowerShell 会把 unittest 的进度点/横幅当作 stderr 报 `NativeCommandError`，但 `$LASTEXITCODE` 均为 0。

## 5. Lean 形式化

环境：

```powershell
$env:PATH = '<lean-bin>;<git-bin>;' + $env:PATH
$env:MATHLIB_CACHE_DIR = '<workspace>\lean\.cache\mathlib'
cd '<workspace>\lean\mathlib4'
lake env lean '<workspace>\f2toy-model\lean\F2Toy.lean'
```

结果：退出码 0，耗时 32.2 s，输出日志 0 字节（无警告、无错误、无 `sorry`）。

- Lean 4.36.0（commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9，x86_64-w64-windows-gnu），Lake 5.0.0-src+611c117；mathlib4 的 `lean-toolchain` 为 `leanprover/lean4:v4.36.0`。
- `lean/` 目录下没有 `lakefile` / `lean-toolchain`，因此按 `lean/README.md` 的方式在 mathlib4 的 Lake 项目里用 `lake env lean` 编译。
- `lean/F2Toy.lean` 中共 9 个 `theorem`，静态检索无 `sorry`、`admit`、`axiom` 关键字（未额外跑 `#print axioms` 内核检查）。
- 未修改 `lean/F2Toy.lean` 或 mathlib4 的任何文件。

## 6. 警告、异常观察与未决项

1. **setuptools 弃用警告（不阻塞构建）**：setuptools 84.2.1 对 `pyproject.toml` 报
   - `project.license` 使用 TOML 表已弃用 → 建议改成 SPDX 字符串 `license = "MIT"`（需要 setuptools>=77，因此 `build-system.requires` 宜同步升到 `setuptools>=77`），并按需使用 `license-files`；
   - `License :: OSI Approved :: MIT License` 分类器已弃用，建议移除。
   - 警告写明 **2027-02-18 之后**旧写法将不再被支持。
   - 按任务约束未改 `pyproject.toml`（该文件归 docs-release 任务）；若后续改动，需重新跑一次本报告第 2–3 节验证。
2. **默认隔离构建未测**：因网络很慢，用 `--no-isolation` + 预装构建依赖构建；网络本身可达（pip 下载成功），默认隔离模式预计可用但未实测。
3. **观察到的并发副产物**：验证期间原项目根出现了 `f2toy.egg-info/`（创建于 22:47:56，内容与本任务临时副本的 egg-info 一致），不是本任务命令产生的（本任务所有构建都在 `%TEMP%`）。`.gitignore` 已忽略 `*.egg-info/`，但发布前建议确认并清理。另有 `f2toy/__pycache__`、`tests/__pycache__`（并行任务跑测试所致）。
4. **sdist 未包含 `lean/` 与其余 Markdown 文档**：见第 2 节；如需要，可在 `pyproject.toml` / `MANIFEST.in` 里显式加入（未改）。
5. 未做：PyPI 上传、`pip install` 在线解析（依赖为空）、其他 Python 版本（仅 3.12.14）验证、wheel 内容签名审计。

## 7. 复现命令汇总

```powershell
# 工具准备
$rt = '<runtime-python>'
$root = Join-Path $env:TEMP 'f2toy-build-validate'
Copy-Item '<workspace>\f2toy-model' "$root\src" -Recurse
& $rt -m venv "$root\venv"
& "$root\venv\Scripts\python.exe" -m pip install 'setuptools>=61' wheel build

# 构建
& "$root\venv\Scripts\python.exe" -m build --no-isolation --sdist --wheel --outdir "$root\dist" "$root\src"

# 安装 + 入口
& $rt -m venv "$root\checkvenv"
& "$root\checkvenv\Scripts\python.exe" -m pip install --no-index --no-deps "$root\dist\f2toy-0.23.0-py3-none-any.whl"
& "$root\checkvenv\Scripts\python.exe" -m f2toy --version
& "$root\checkvenv\Scripts\f2toy.exe" --version

# 测试
cd "$root\src"; & "$root\checkvenv\Scripts\python.exe" -m unittest discover -s tests -q

# Lean
$env:PATH = '<lean-bin>;<git-bin>;' + $env:PATH
$env:MATHLIB_CACHE_DIR = '<workspace>\lean\.cache\mathlib'
cd '<workspace>\lean\mathlib4'
lake env lean '<workspace>\f2toy-model\lean\F2Toy.lean'
```
