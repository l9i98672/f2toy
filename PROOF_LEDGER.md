# 证明台账

本文件回答一个问题：**f2toy 里明确写出的 toy 命题，哪些有证明，证明在哪里，哪些不是“待证猜想”而是范围边界？**

结论：截至 0.38.0，仓库里以“猜想/命题/引理/定理”标出的 toy 陈述都有手写证明或 Lean 形式化（目前 30 条）；没有把公开数论大猜想、ATG 核心定理或未实现结构混进来。

## 已证内容

| 层 | 已证内容 | 证明位置 | 复算/形式化 |
|---|---|---|---|
| 有限层 | \(L=\langle\rho,\mu\rangle\) 是六元交换幺半群；Frobenius 不属于 \(L\)；仿射闭包大小 384；幂等元/可逆元分类 | [NOTES.md](https://github.com/l9i98672/f2toy/blob/main/NOTES.md)、[CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 5 条 | Lean 4 + Mathlib（[F2Toy.lean](https://github.com/l9i98672/f2toy/blob/main/lean/F2Toy.lean), [FrobeniusNotInL.lean](https://github.com/l9i98672/f2toy/blob/main/lean/FrobeniusNotInL.lean)）；Python 测试 |
| 域层 | \(\mathbb F_{2^d}\) 的基本域运算；log/antilog 表的正确性与回退路径；Frobenius 阶为 \(d\)、固定子域大小为 \(2^{\gcd(d,k)}\) | [CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 16、19 条 | Python 测试逐元素核对；Lean（[Frobenius.lean](https://github.com/l9i98672/f2toy/blob/main/lean/Frobenius.lean)）覆盖定理 19 |
| 2 进层 | 截断环 \(R_k\) 基本定义；提升 Frobenius 的阶恰为 6；提升 Frobenius 不属于提升的 ρ,μ 生成的幺半群 | [NOTES.md](https://github.com/l9i98672/f2toy/blob/main/NOTES.md) | Python 测试（含精度 3,8,14 等）；Lean（[FrobeniusLift.lean](https://github.com/l9i98672/f2toy/blob/main/lean/FrobeniusLift.lean), [FrobeniusLiftMembership.lean](https://github.com/l9i98672/f2toy/blob/main/lean/FrobeniusLiftMembership.lean)） |
| Hodge toy 层 | 对角、特征值互异时稳定子空间为坐标子空间；twist 不改变弱可容许性；秩一非分歧判据 \(w=v_2(c)\) | [NOTES.md](https://github.com/l9i98672/f2toy/blob/main/NOTES.md)、[CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 2 条 | Python 测试 |
| 周期环 toy 层 | \(R_N=\mathbb Q[t]/(t^N)\) 的逆与可逆判据；Laurent 环的单位恰为非零单项式；\(v(ab)=v(a)+v(b)\)；符号作用 \(\sigma^2=\mathrm{id}\)、toy Frobenius \(t\mapsto pt\) 为自同构 | [CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 17、21 条 | Python 测试（精确 Fraction） |
| 阿贝尔/adelic 层 | 单位群循环因子分解；特征数 \(\varphi(n)\)；本原特征计数公式 \(\sum_{d|n}\mu(n/d)\varphi(d)\)；乘积公式；高度局部公式 | [NOTES.md](https://github.com/l9i98672/f2toy/blob/main/NOTES.md)、[CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 4、20 条 | Python 测试 + 外部参考 |
| 标签层 | 有限循环环与仿射映射定义 | 定义本身，不含待证结构定理 | Python 测试 |
| 代价层 | 凸包价格公式；超边价格包含单调性；正多边形/共线点公式；路径/环下界 | [CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 11–13、15 条 | Python 测试 |
| 极坐标测度 toy | 平均半径–面积不等式；椭圆平均代价 \(=b\)；抛物线截断积分；过原点圆环平均 | [CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 6–8、14 条 | Python 数值/解析核对 |
| 自指代价 | SCC 分解定理；奇负环的奇偶二重覆盖判据；奇负环检测 | [SELFREF.md](https://github.com/l9i98672/f2toy/blob/main/SELFREF.md)、[CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 1 条 | Python 测试（含随机小图） |
| 语义自指实验 | 无环强 Kleene 系统确定；Kleene 迭代至多 \(n\) 步 | [TRUTH.md](https://github.com/l9i98672/f2toy/blob/main/TRUTH.md)、[CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 3 条 | Python 测试；迭代界有紧例 |
| 最小布局 | 固定两点的最小总价等于最小 s-t 割；任意方超边的固定锚点最小价等于超图最小割；直径归一化最小价等于全局最小割 | [CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 22–24 条、[LAYOUT_RESEARCH.md](https://github.com/l9i98672/f2toy/blob/main/LAYOUT_RESEARCH.md) | Python 测试（加权路径、超图穷举割值、全局/直径归一化、校验） |
| 多锚点布局 | 三锚点星形 Fermat–Weber 公式、四锚点严格凸四边形星形=两对角线和、锚点凸包下界；数值单自由点 toy 只给上界近似 | [CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 25–27 条、[MULTIANCHOR_RESEARCH.md](https://github.com/l9i98672/f2toy/blob/main/MULTIANCHOR_RESEARCH.md) | Python 测试 + 文档证明 |
| 价格族 | 割容量谱与树的非空边子集和有关；诱导价格剖面的 Möbius 反演；10 顶点非同构树在诱导/连通价格多重集上碰撞 | [CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 28–30 条、[PRICE_PROFILE_RESEARCH.md](https://github.com/l9i98672/f2toy/blob/main/PRICE_PROFILE_RESEARCH.md) | Python 测试（含穷举核对） |
| 张量图 toy | 路径/星形同价不同构；直线上细分保价；路径下界；闭合环至少两倍直径；价格包含单调性；价格缓存和结构缓存一致性 | [CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 第 9–13、18 条 | Python 测试（含增量缓存/重建对照） |

## 证明与验证的边界

- **手写证明**：上表的数学陈述。证明只使用有限维线性代数、初等微积分、欧氏三角不等式、Cauchy 宽度公式、有限域/环的基本性质等标准事实。
- **Lean 形式化**：覆盖有限层核心与 Frobenius 不属于 L（F2Toy.lean, FrobeniusNotInL.lean）、Frobenius 阶/固定子域（Frobenius.lean, FrobeniusFixedField.lean）、数论入口/二次剩余/广义 Wilson（NumberTheory.lean, QuadraticResidues.lean, WilsonGeneral.lean, WilsonTwo.lean）；不覆盖 2 进提升、Hodge、abelian、adelic、truth、selfref、polar、tensor_graph、layout 等。
- **测试**：测试检查有限实例和数值精度，不能替代全称证明；代码覆盖率是软件指标，不是数学证明。
- **数值积分**：`PolarCostMeasure` 使用 Simpson 法；精度是数值误差，不是符号恒等式。椭圆、圆、抛物线的解析结果单独给出了证明。

## 没有证明、也不在 toy 命题范围内的东西

以下不是“漏证的猜想”，而是明确未实现或范围外的内容：

- 算术张量几何（ATG）的一般定理、完整无限维版本、图论完备不变量；
- abc、扩展 Riemann 假设、Schanuel 猜想等公开数论猜想；
- 完整 \(B_{\mathrm{dR}}/B_{\mathrm{cris}}\)、admissible 表示、一般 Hodge 理论、完整 adele 环；
- 一般 filtered \(\varphi\)-模、分歧扩张、一般 \(\varphi\)-稳定子空间；
- 自指图的语义真理、完整真理理论、Tarski/Gödel 障碍的绕行；
- 任何“点本身的信息量”或把 ATG price 当作完整图结构的声明。

## 状态

- 安装 dev extra 时当前测试数：408（默认跳过 6 个需要 Lean 的集成测试）；未安装 dev extra 时 Hypothesis 属性模块整体跳过，发现器报告 404 个测试、7 个 skipped（见 [README.md](https://github.com/l9i98672/f2toy/blob/main/README.md)）；
- 总覆盖率：97%（`fail_under=90`）；
- 形式化：有限层核心（F2Toy.lean）+ Frobenius 阶/固定子域（Frobenius.lean）+ 数论入口/固定子域/二次剩余/广义 Wilson/Frobenius 不属于 L（NumberTheory.lean, FrobeniusFixedField.lean, FrobeniusFixedFieldK.lean, QuadraticResidues.lean, WilsonGeneral.lean, WilsonTwo.lean, WilsonComposite.lean, FrobeniusNotInL.lean, FrobeniusLift.lean）的 Lean 4 + Mathlib；共 499 个 theorem/lemma 声明（含辅助与证书检查器）；已进入独立 `lean.yml` CI（运行成功）；
- 本台账会随新证明更新；若新增声明没有证明或明确标为未决，不应算入“已证”。
