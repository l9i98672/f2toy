# 相关项目与外部阅读

f2toy 是一个独立的数学 toy 工具包，不是 OpenAI 的算术张量几何（ATG）官方实现，
也与下面列出的外部项目没有隶属或背书关系。外部项目中的证明性主张尚未经过
本项目审计，引用时请回到原始论文或代码。

## ATG 原始来源与后续

- [OpenAI Math: Arithmetic tensor geometry（2026-12-11）](https://github.com/openai/math/tree/main/preprints/Arithmetic-tensor-geometry-December-11-2026)
  — f2toy 中“ATG 有限 toy”所参照的原始论文目录；104 页。
- [OpenAI Math: Simultaneous adelic comparison and arithmetic tensor geometry（2026-12-14）](https://github.com/openai/math/tree/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026)
  — 官方后续，162 页，Theorem 1.3 给出同时的几何—局部比较。
- [arXiv:2612.21913 — Arithmetic Tensor Geometry and the Cost of Sharing Information](https://arxiv.org/abs/2612.21913)
  — Pengbin Feng 的独立整理与应用扩展，非 OpenAI 官方稿。

## 中文入门与可视化

- [LitchiCore: 算术张量几何](https://github.com/LitchiCore/arithmetic-tensor-geometry-cn)
  — 四卷中文自学读本与 900 页合订本。
- [goldengrape: 算术张量几何入门](https://github.com/goldengrape/arithmetic-tensor-geometry-zh)
  — 距离、整除与共享一个比特的代价；附 Python / Manim / Wolfram 实验。
- [csimw999: 算术张量几何导读](https://github.com/csimw999/arithmetic-tensor-geometry)
  — 12 章中英双语导读。
- [kaiwenyang0513-cell: 算术张量几何面面观](https://github.com/kaiwenyang0513-cell/arithmetic-tensor-geometry)
  — 中文交互笔记与 28 幅交互图。
- [OmniCAS: Arithmetic Tensor Geometry](https://github.com/OmniCAS/arithmetic-tensor-geometry)
  — 研究知识库、数值实验和 Lean 4 audit index。

## Lean / 形式化参考

- [burcgokden/PLDR-LLM-Tensor-Geometry](https://github.com/burcgokden/PLDR-LLM-Tensor-Geometry)
  — 将 ATG 与 Power Law Graph Attention 连接的 Lean 4 + Mathlib 项目，带
  `correspondence.json` 风格的论文陈述—Lean 声明映射。
- [nemonesciat/Arithmetic-Tensor-Geometry](https://github.com/nemonesciat/Arithmetic-Tensor-Geometry)
  — 开放教材、研究稿、theorem catalogue 与 Lean proofs；规模较大，未审计。
- [shuiyue-cmyk/arithmetic-tensor-geometry](https://github.com/shuiyue-cmyk/arithmetic-tensor-geometry)
  — 四份手稿与 conditional Lean 4 proofs；未审计。

## Python 数学工具

- [galois](https://pypi.org/project/galois/) — NumPy 驱动的有限域库，适合需要
  高性能和丰富代数功能的场景；f2toy 不依赖 NumPy。
- [pyadic](https://github.com/GDeLaurentis/pyadic) — p-adic 数运算。
- [SageMath](https://www.sagemath.org/) — 通用开源数学系统。
- [SymPy](https://www.sympy.org/) — 符号数学库。

## f2toy 的定位

f2toy 不比性能，也不替代通用 CAS。它的特点是：

- 无第三方运行依赖；
- 一组可以安装、演示、复算的有限数学 toy；
- 测试、文档、Lean 核心与明确的范围声明；
- 对 ATG 只做有限接口实验，不声称证明任何大定理。
