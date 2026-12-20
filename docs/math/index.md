# 数学层与 toy 边界

这一页把"实现了什么、没实现什么"一次说清。各层的定义、公式与可复算示例分在对应的子页面里。

## 先记住三句话

1. **f2toy 是 toy。** 它是一组有限、可计算、可用测试复算的数学对象；不是算术张量几何（ATG）的实现，不声称与任何数论猜想或占卜有实质关系。
2. **借用的名字只代表借用了定义的某个片段。** 例如周期环 toy 层并不等于 $B_{\mathrm{dR}}$；"filtered φ-模"只实现两个可判定的特例；adéle 层只处理有理数的局部数据。
3. **"有测试"不等于"已形式化"。** 有限层核心和域层 Frobenius 子域定理有 Lean 4 + Mathlib 形式化，以及 [NOTES.md](https://github.com/l9i98672/f2toy/blob/main/NOTES.md) 中的手写证明；其余层是可运行实现 + 测试/计算验证。

## 分层总览

| 层 | 模块 | 实际实现（可复算） | 明确边界 |
|---|---|---|---|
| 有限层 | `finite.py` | $V=\mathbb F_2^d$ 上的线性/仿射映射、生成幺半群、不动点、线性方程；$d=6$ 的 $\mu$ 与仿射闭包 | $\mu$ 只在 $d=6$ 定义；其他 $d$ 的线性幺半群只由 $\rho$ 生成，$\mu$ 字段返回空，不伪造 |
| 域层 | `field.py` | $\mathbb F_{2^d}$（多项式基）、Rabin 不可约判定、Frobenius、子域 | 默认是多项式基而不是正规基；这是有限域层本身 |
| 2 进层 | `lift2.py` | $R_k=(\mathbb Z/2^k)[x]/(f)$、逆、Hensel/Newton 提升的 Frobenius、线性映射提升 | 截断环；没有完备化、拓扑或一般 p 进域运算 |
| Hodge toy 层 | `hodge.py` | $\mathbb Q_p$ 上对角、特征值互异的 filtered φ-模的穷举弱可容许判定；从有理可对角化矩阵换基；非分歧 2 进扩张上 rank-one 判定 | 不是一般半线性 φ、分歧扩张、一般 $K$-滤过、admissible 表示或一般弱可容许理论 |
| 周期环 toy 层 | `period.py` | $\mathbb Q[t]/(t^N)$、有限 Laurent 多项式 $\mathbb Q[t,t^{-1}]$、$t$ 进滤过、$C_2$ 作用 $t\mapsto -t$、toy Frobenius $t\mapsto pt$ | 不是 $B_{\mathrm{dR}}/B_{\mathrm{cris}}/B_{\mathrm{st}}$；没有 $\mathbb C_p$、拓扑/完备化、真正 Galois 作用、比较定理 |
| 阿贝尔 / 分圆层 | `abelian.py` | 单位群循环因子分解、CRT、Dirichlet 特征（精确指数表示）、导子、本原特征、$\mathbb Q(\zeta_n)$ 的组合数据 | 不做代数数域的整数环、素理想、类群等运算 |
| 有理 adéle / 高度层 | `adelic.py` | 归一化局部绝对值、乘积公式、标准高度 $H(x)=\max(\lvert a\rvert,\lvert b\rvert)$、局部高度公式 | 不是完整 adele 环；没有 p 进数域上的高精度局部运算，也没有 height–price 对接 |
| 标签层 | `labels.py` | $\mathbb Z/n\mathbb Z$、仿射映射 $x\mapsto ax+b$、五行循环（生 $i\mapsto i+1$、克 $i\mapsto i+2\bmod 5$）、60 环 | 只是有限标签结构；不声称与卜筮实践有实质关系 |
| 代价层 | `cost.py` | 二维凸包、周长、二值/多值共享标签价格、混合宽度访问结构定价 | 不求解最小布局或价格下界；与高度语言的对接未做 |
| 极坐标代价测度 | `polar.py` | 角度区间上的向量值测度 $\mu(E)=(\int_E p_O\,d\nu,\ \int_E p_C\,d\nu)$，其中 $p_O=r\log_2 q$、$p_C=\pi p_O$；测度可选归一化或原始角测度 $d\theta$，或弧长测度 $ds=\sqrt{r^2+r'^2}\,d\theta$（归一化时除以全域总弧长 $L$）；$r'$ 可由 `radial_prime` 给出或走四阶有限差分；标准库 Simpson 数值积分（默认 1024 区间，`quadrature_n` 可调） | 辅助 toy 构造，不是 ATG 原始张量价格，也不是 Shannon 信息量；两分量恒成比例，不是独立的信息方向；不做半径推前、逐点独立标签或符号微分/积分；弧长模式用数值导数而非精度认证，归一化子区间仍以全域 $L$ 为分母；半径须有限非负，定义域外报错 |
| 带价格张量图 | `tensor_graph.py` | 顶点布局 + `SharedIndex(parties, bits)`；按 $\tfrac12\operatorname{perimeter}(\operatorname{conv}\{p_v:v\in e\})\cdot\text{bits}$ 缓存逐指标价格与总价；二方指标导出邻接、邻居、度与度序列，全部指标保留为超边和关联表；增删指标、移动顶点按指标粒度增量重算，结构查询按需缓存、拓扑变化时失效 | 带几何/标签装饰的图对象；价格只是额外不变量，不是完备图不变量；三方以上超边只保存在 `hyperedges()`，不自动展开成团；多重边在 `adjacency()` 合并但 `prices()` 分别保留；不是通用动态凸包，受影响指标仍会重算凸包 |
| 固定两点的最小布局 | `layout.py` | 固定两不同顶点距离为 1、其余自由：二方指标时最小总价 = 最小边割容量（`anchored_min_cut`，平行边容量相加）；允许任意方指标时 = 超图最小 $s$-$t$ 割（`anchored_hypergraph_min_cut`，点分裂网络）；不预选锚点、只固定点集直径为 1 时 = 全局最小割（`global_min_cut` / `minimum_diameter_price`）；均用 Edmonds–Karp 最大流求解 | `anchored_min_cut` / `minimum_anchored_price` 仍只接受二方指标，三方及以上抛 `ValueError`（超边请用 `anchored_hypergraph_min_cut`）；只覆盖上述归一化，不固定锚点或直径会整体塌缩到总价 0，三个及以上固定锚点、其他距离约束与一般几何优化不在内；只给出最小值和一个割塌缩布局，不刻画全部最优布局；是 toy 价格泛函的初等命题，不是 ATG 一般定理；6 个函数都已从顶层 `f2toy` 导出 |
| 多锚点最小布局 | `layout_anchors.py` | 三锚点星形 Fermat–Weber 公式（≥120° 顶点情形与 <120° 公式）、四锚点严格凸四边形星形 = 两对角线和、任意图/锚点集的锚点凸包下界、单自由点嵌套三分搜索数值 toy | 三/四锚点公式是初等几何经典结果；数值 toy 只给可行布局价格上界近似，不是解析全局证书，也不保证误差界；多自由点/加权三锚点/非规则多锚点无闭式；是 toy 价格泛函命题，不声称 ATG 一般定理 |
| 图的价格族 | `price_profile.py` | 逐指标价格多重集、边子集价格多重集、割容量谱、带标签诱导价格及其 Möbius 反演、诱导/连通价格多重集；显式 10 顶点非同构树碰撞 | 枚举随顶点/指标数指数增长，只供小图；除带标签诱导价格外均为重命名不变量；诱导/连通多重集已被 10 顶点树碰撞，不是完备图同构不变量；平行指标只保留总和 |
| 软规则簿 | `soft.py` | 有限词 `{r,m}` 重写、六元正常形、有限状态观测 | 只覆盖有限核心；对象层不预设 ZFC/PA，但**不**声称"无任何元语言假设" |
| 自指代价 | `selfref.py` | 有限参考图、简单环、奇负环记为 $\infty$、`degree`、阈值接受 | 一种可调模型；权重、极性、阈值政策不是唯一选择，不宣称捕获语义真理 |
| 语义自指实验 | `truth.py` | 有限系统的经典二值真值方程解枚举、强 Kleene 最小不动点 | 有限语义实验；不是完整真理理论，不绕行 Tarski/Gödel 障碍 |

## toy 与正式理论的区别

- **有限参数，明确写死。** toy 的对象带有限参数：$d=6$、截断 $N$、精度 $k$、有限词、有限图、有限点集、有限句子系统。代码给出的是这些有限对象上的精确计算。
- **"未实现"是结果的一部分。** 例如一般 $\varphi$（尤其分歧 $K$）、一般滤过、admissible 表示、真正的周期环、类域论式的数域运算、一般 adele 环都不在包里；`README.md` 的"尚未实现 / 可扩展"和本页表格逐条列出。
- **"已证"的层次要分清：**
    - 手写证明 + 可复算：有限层幺半群结构、$\mathbb F_{64}$ 的 Frobenius 不属于 $L$、任意精度 $k\ge1$ 的提升 Frobenius 阶恰为 6、仿射闭包大小、秩一非分歧弱可容许判据等（[NOTES.md](https://github.com/l9i98672/f2toy/blob/main/NOTES.md)）；全部证明索引与边界见 [PROOF_LEDGER.md](https://github.com/l9i98672/f2toy/blob/main/PROOF_LEDGER.md)。
    - 机器检查：Lean 4 + Mathlib 的 [F2Toy.lean](https://github.com/l9i98672/f2toy/blob/main/lean/F2Toy.lean) 形式化有限层核心（含幂等元、可逆元、仿射闭包），[Frobenius.lean](https://github.com/l9i98672/f2toy/blob/main/lean/Frobenius.lean) 形式化 Frobenius 阶与固定子域（定理 19），[NumberTheory.lean](https://github.com/l9i98672/f2toy/blob/main/lean/NumberTheory.lean) 提供 Fermat/Euler/Wilson/Euler 判据 5 个 Mathlib 包装入口，FrobeniusFixedField/FrobeniusFixedFieldK/QuadraticResidues/WilsonGeneral/WilsonTwo/WilsonComposite/FrobeniusNotInL/FrobeniusLift（共 493 个 theorem/lemma 声明（含辅助与证书检查器））；不覆盖 2 进层、Hodge、abelian、adelic、truth、selfref、polar、tensor_graph、layout 或公理系统全文。Lean 已有独立 `.github/workflows/lean.yml`（mathlib cache + lake build），运行成功（见 [LEAN_NEXT_STEPS.md](https://github.com/l9i98672/f2toy/blob/main/LEAN_NEXT_STEPS.md)）。
    - 其余是"已实现 + 测试/计算验证"的探索性结论（[CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md) 记了若干小猜想的陈述与证明）。
- **外部参考测试不是背书。** 它们只把 OEIS/UNB 的数值取作期望值，核对若干具体计算（见[外部参考测试](../external-reference.md)）。

!!! note "toy 定理也不许吹大"

    [NOTES.md](https://github.com/l9i98672/f2toy/blob/main/NOTES.md) 里的结论是有限结构/2 进提升的小定理。它没有证明任何数论猜想，也不应被说成算术张量几何的定理。

## 先看几个结果

- $L=\langle\rho,\mu\rangle$ 是交换幺半群，恰有六个元素：
  $L=\{I,\rho,\mu,\mu\rho,\mu^2,\mu^3\}$，且 $\rho^2=I$、$\rho\mu=\mu\rho$、$\mu^4=\mu^2$、$\rho\mu^2=\mu^3$。
- $d=6$ 时：状态数 64，线性幺半群大小 6，仿射幺半群大小 384；$\mu$ 的秩 4、核维 2、核基 `{e1, e6}`（整数 1、32）、像大小 16、不动点数 2。
- $\mathbb F_{64}$ 的 Frobenius 不属于 $L$；提升后的 Frobenius 在任意截断精度 $k\ge 1$ 下阶恰为 6。
- 正六边形六方共享 6 bit 的价格是 18.0，对顶点两方是 12.0，单方是 0；共线六层（步长 1）共享 6 bit 是 30.0。

## 逐层阅读

<div class="grid cards" markdown>

-   **有限层与域层**

    ---

    $\mathbb F_2^d$ 的线性/仿射映射、$\rho$ 与 $\mu$、生成幺半群、不动点；$\mathbb F_{2^d}$、Frobenius、子域与 d=6 报告表。

    [进入页面](finite-fields.md)

-   **2 进、Hodge 与周期环**

    ---

    $R_k=(\mathbb Z/2^k)[x]/(f)$ 与提升 Frobenius；两类 filtered φ-模内核；$\mathbb Q[t]/(t^N)$、Laurent toy、滤过、$C_2$、toy Frobenius。

    [进入页面](padic-hodge-period.md)

-   **阿贝尔、adéle 与代价**

    ---

    单位群分解与 Dirichlet 特征、导子与本原特征；有理局部绝对值、乘积公式与高度；标签环；凸包定价。

    [进入页面](abelian-adelic-cost.md)

-   **极坐标代价、带价格张量图与最小布局**

    ---

    角度区间上的向量值极坐标代价测度（角测度与弧长测度、Simpson 数值积分）；带几何/标签价格的张量图、结构缓存与增量调价；固定两点/固定直径的最小布局 = 边割、超图割与全局最小割。

    [极坐标代价测度](polar-measure.md) · [带价格的张量图](tensor-graph.md) · [固定两点的最小布局](layout.md)

-   **软基础、自指与公理化**

    ---

    有限规则簿、有限参考图代价、经典二值 vs 强 Kleene；两次公理化尝试与 Lean 形式化的准确范围。

    [进入页面](soft-selfref-truth.md)

</div>
