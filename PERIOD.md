# 截断周期环 toy：Q[t]/(t^N)

`f2toy/period.py` 实现了 de Rham 正周期环的一个**有限截断 toy**：
\[
R_N=\mathbb Q[t]/(t^N),\qquad
\mathrm{Fil}^kR_N=t^kR_N\ (0\le k\le N).
\]
其中形式生成元 \(t\) 扮演“周期/一致化子”的角色，满足 \(t^N=0\)；`filtration_level` 是 t 进赋值（零元取值为 \(N\)）。

## 已经实现并可验证

- 元素是 \(\mathbb Q[t]/(t^N)\) 的系数向量；支持加、减、乘、负元、幂、逆（常数项非零时）。
- 滤过递减：\(\mathrm{Fil}^k\supseteq\mathrm{Fil}^{k+1}\)；乘法满足
  \(\mathrm{Fil}^i\cdot\mathrm{Fil}^j\subseteq\mathrm{Fil}^{i+j}\)。
- \(t^N=0\)、\(t^{N-1}\ne0\)；以及 \((1+t)\cdot(1-t+t^2-\cdots+(-t)^{N-1})=1\)。
- 测试见 `TestPeriodRing`。

## 没有实现（必须说清）

这不是完整的 \(B_{\mathrm{dR}}\)：

- 没有 \(\mathbb C_p\) 系数域、没有完备化/拓扑；
- 没有 \(G_K\) 作用、没有 Frobenius；
- 没有负幂 \(t^{-1}\) 的完整 Laurent 侧（只做正侧截断）；
- 没有 \(B_{\mathrm{cris}}, B_{\mathrm{st}}\)、没有比较同构/周期计算；
- 与 `hodge.py` 的 filtered φ-模目前只是并列的两个 toy 层，还没有实现真正的周期比较定理。

下一步若继续：可以加一个“形式 \(G\)-作用”（有限群）或 Laurent 侧的选择，或者把截断环作为系数环 tensoring 到 filtered φ-模上——但那需要明确声明是玩具构造，不能冒充真正的 p 进 Hodge 理论。

## 追加：Laurent 侧与 C2 作用

`LaurentPeriodRing` 给出另一个 toy：
\[
R'=\mathbb Q[t,t^{-1}],\qquad \mathrm{Fil}^kR'=t^kR'\ (k\in\mathbb Z).
\]
这里 \(t\) 可逆，所以 \(k\le0\) 时 \(\mathrm{Fil}^k=R'\)；\(k>0\) 时 \(\mathrm{Fil}^k\) 是“最低次数至少为 k”的有限 Laurent 多项式。它是有限 Laurent 多项式环，不是完备的 Laurent 级数域；逆元只实现了单项式 \(ct^n\) 的逆。

- `t_power(k)` 支持负指数；`valuation` 给最低次数（零元为 None）；`in_filtration` 实现上述整数滤过。
- `sign_action` 实现 C2 作用 \(t\mapsto -t\)（偶次数不变、奇次数取负），是环自同构，阶为 2；明确不是 Galois 作用。
- 测试见 `TestPeriodRing.test_laurent_ring_and_sign_action`。

## 追加：玩具 Frobenius（t -> p t）

两个周期环 toy 都有一个 `frobenius` 方法：系数固定，形式周期映射为
\[
\varphi(t)=p\,t.
\]
它满足乘法/加法同态；在截断环上 \(t^N=0\) 保持一致，在 Laurent 环上负指数按 \(p^e\) 缩放（例如 \(\varphi(t^{-1})=p^{-1}t^{-1}\)）。这是玩具级"Frobenius 缩放"，**不是** \(B_{\mathrm{cris}}/B_{\mathrm{st}}\) 的 Frobenius：没有 \(\sigma\)-半线性、没有分圆系数、没有比较定理。测试见 `test_toy_frobenius`。

## 追加：截断环上的 C2 作用和 Laurent 单位

- `TruncatedBdRPlus.sign_action` 同样实现 \(t\mapsto-t\) 的 C2 环自同构；测试验证它与玩具 Frobenius 交换、二者都保持 \(\mathrm{Fil}^k\)。
- `LaurentPeriodRing.is_unit` 说明单位恰为单项式 \(ct^n\)；`inverse` 对非单项式（如 \(1+t\)）报 `ZeroDivisionError`，不再说"未实现一般逆"。
- 测试见 `test_period_actions_and_filtration` 与 `test_laurent_ring_and_sign_action`。

## 完成度声明

这个 toy 层能诚实做到的正侧截断、负幂 Laurent 多项式、C2 作用、t 缩放 Frobenius、滤过、单位与其逆，已经做完并测试。以下**不是**本 toy 能诚实完成的，需要真正的 p 进 Hodge 理论、\(\mathbb C_p\) 完备化和比较定理；本项目不声称实现：

- \(\mathbb C_p\) 系数域（不可数完备域）与 p 进拓扑/完备化；
- 几何 Galois 作用（目前只有 C2 toy 作用）；
- 真正的 \(B_{\mathrm{cris}},B_{\mathrm{st}}\) 与其 Frobenius；
- 周期间比较同构 / 一般 \((B_{\mathrm{dR}}\otimes V)^{G_K}\) 计算。
