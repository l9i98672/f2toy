# Lean 形式化

`F2Toy.lean` 用 Lean 4 + Mathlib 形式化了有限层核心：

- 状态空间 `State = Fin 6 → Bool`；
- 反序 `rho`、复制映射 `mu`；
- 六个正常形映射 `sixMap : Fin 6 → State → State`；
- `six_closed`（闭包）、`six_distinct`（互异）；
- `word_into_six` / `six_into_word`（任意 `rho, mu` 词恰落到这六个映射）；
- 总结定理 `finite_layer_exactly_six`。

**范围**：只形式化了有限层核心；没有形式化域层、2 进层、Hodge、abelian、truth、selfref 或公理系统全文。证明只用 Lean/Mathlib 的定义和定理，没有新增公理。

## 编译

用 Lean 4 + Mathlib（测试环境：Lean 4.36.0、mathlib4 v4.36.0）编译。把本目录加入一个含 Mathlib 依赖的 Lake 项目，或在 mathlib4 目录中运行：

```powershell
lake env lean path/to/f2toy-model/lean/F2Toy.lean
```

无输出即通过。

**验证状态（2026-12-17，本地）：** 在 Lean 4.36.0 + mathlib4 v4.36.0 下用上述命令编译 `lean/F2Toy.lean`，无输出通过。GitHub Actions（`.github/workflows/tests.yml`）目前只跑 Python 测试与安装/CLI 冒烟，不编译 Lean；这项形式化暂未被 CI 自动验证。
