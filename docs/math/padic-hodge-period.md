# 2 进、Hodge 与周期环

对应模块：`f2toy.lift2`、`f2toy.hodge`、`f2toy.period`。
这一页的三个对象都只是有限片段：2 进层是截断环，Hodge 层是两类受限制的可判定内核，周期环层是纯代数的截断 toy。

## 2 进层：截断环 R_k

设 $f\in\mathbb F_2[x]$ 首一不可约、次数 $d$。环

$$
R_k=(\mathbb Z/2^k\mathbb Z)[x]/(f)
$$

是 $\mathbb Q_2$ 的 $d$ 次非分歧扩张的整数环模 $2^k$ 的截断；模 2 约化把 $R_k/2R_k$ 识别为 $\mathbb F_{2^d}$。
`Z2Extension(degree=6, precision=8, polynomial=None, field=None)` 构造 $R_k$，`Z2Element` 是其中元素。

- 元素：`element(coeffs)`（低次到高次，整数/Fraction 系数取模 $2^k$）、`constant(n)`、`zero()`、`one()`、`alpha()`。
- 提升与约化：`lift_residue(v)` 把 $\mathbb F_2$-向量（整数位掩码）提升为 0/1 系数多项式；`reduce_mod2(el)` 返回模 2 的位掩码。
- 运算：`add`/`sub`/`neg`/`mul`/`pow`/`inverse`，元素支持 `+ - * **` 与整数混合运算（整数被解释为常数），支持 `==` 与 `hash`。
- Frobenius：$\sigma_k$ 是固定 $\mathbb Z_2$、模 2 等于 $x\mapsto x^2$ 的唯一自同构；`frobenius_alpha()` 用 Hensel/Newton 提升求出 $\alpha$ 的 Frobenius 像（模 2 等于 $\alpha^2$ 的唯一根），`frobenius(el)`、`frobenius_power(el, k)`、`frobenius_order()`。
- 与有限层衔接：`apply_linear(lin, el)` 把 $\mathbb F_2$-线性映射 $\rho,\mu$ 等作用在提升元素上；`translate(el, v)` 加一个 $0/1$ 平移；`eval_f`、`eval_df` 计算 $f$ 与 $f'$ 在元素处的值（Hensel 步骤使用）。

```python
from f2toy import Z2Extension

R = Z2Extension(6, precision=8)           # 模 2^8，f = x^6 + x + 1
a = R.lift_residue(0b101101)
R.reduce_mod2(a * R.inverse(a))           # 1
R.reduce_mod2(R.frobenius(a))             # 34，与有限域 Frobenius 相容
R.frobenius_order()                       # 6
```

**边界：** 只有截断环 $R_k$ 与有限精度的精确运算；没有完备化、2 进拓扑/收敛、一般 $p$ 进域运算或分歧扩张。`frobenius_order()` 等结论只在已实现的小次数/精度范围内由计算和证明支持；文档中提到的"任意精度 $k\ge1$ 下阶恰为 6"专指 $f=x^6+x+1$（见 [NOTES.md](https://github.com/l9i98672/f2toy/blob/main/NOTES.md)）。

## Hodge toy 层：两类 filtered φ-模

先固定定义（与 NOTES.md 一致）。设 $K_0$ 是 $p$ 进域，$D$ 是有限维 $K_0$-空间，带 $\sigma$-半线性双射 $\varphi$，
$D_K=D\otimes_{K_0}K$ 带滤过。对 $\varphi$-稳定子空间 $D'\subseteq D$：

$$
t_H(D')=\sum_{i\in\mathbb Z} i\dim_K \operatorname{gr}^i(D'_K),\qquad
t_N(D')=v_p\bigl(\det \varphi|_{D'}\bigr).
$$

若对所有 $\varphi$-稳定子空间 $D'\subseteq D$ 都有 $t_H(D')\le t_N(D')$，且 $D'=D$ 时取等号，则称 $D$ **弱可容许**。

### QpFilteredPhiModule：Q_p 上对角、特征值互异

`QpFilteredPhiModule(phi_entries, filtration, p=2)` 处理 $K=K_0=\mathbb Q_p$、$\varphi$ 在标准基下对角且特征值 $c_1,\dots,c_n\in\mathbb Q_p^\times$ **两两不同**（允许斜率 $v_p(c_i)$ 相同）的情形；
`filtration` 是任意有理旗，格式为 `dict[int, list[list]]`：层级 $i$ 映射到 $\mathrm{Fil}^i D$ 的一组基（行向量列表）；给出的层级必须连续，低于最低层按 $D$、高于最高层按 $0$ 处理。

- `rank_one(entry, weight, p=2)`：秩一、一步滤过的快捷构造。
- `from_matrix(matrix, filtration, p=2)`：接受在 $\mathbb Q$ 上可对角化、特征值互异且全为有理数的非对角矩阵；先求特征多项式、有理根、特征向量，把滤过换到特征基后再走同一判定。特征值重复或非有理时抛 `NotImplementedError`。
- `weakly_admissible()`、`t_H()`、`t_N()`、`twist(lam)`。

**为什么穷举是完备的：** 特征值互异的对角化算子的任意不变子空间都是若干坐标子空间的直和（用拉格朗日插值投影 $P_i(\varphi)$ 可证），
所以只需检查全部 $2^n$ 个坐标子空间；代码做的正是这件事。
最初版本要求斜率互异，后来把条件放宽到"特征值互异"即可，证明见 NOTES.md。

```python
from f2toy import QpFilteredPhiModule

QpFilteredPhiModule.rank_one(2, 1).weakly_admissible()          # True
QpFilteredPhiModule.rank_one(2, 0).weakly_admissible()          # False
QpFilteredPhiModule.from_matrix(
    [[2, -1], [0, 1]], {0: [[1, 0], [0, 1]], 1: [[1, 0]]}
).weakly_admissible()                                           # True
```

### `RankOneUnramifiedFilteredPhiModule`：秩一、非分歧

`RankOneUnramifiedFilteredPhiModule(ring, c, weight)`：$K/\mathbb Q_2$ 是非分歧扩张，$D=K$ 秩一，
$\varphi(x)=c\,\sigma(x)$，滤过为 $\mathrm{Fil}^w D=D$、$\mathrm{Fil}^{w+1}D=0$。
**判据：** $D$ 弱可容许当且仅当 $w=v_2(c)$（证明见 NOTES.md）。若 $c\equiv0\pmod{2^k}$，当前截断精度无法确定 $v_2(c)$，代码会报错而不是乱判。

```python
from f2toy import RankOneUnramifiedFilteredPhiModule, Z2Extension

R = Z2Extension(6, precision=8)
m = RankOneUnramifiedFilteredPhiModule(R, R.constant(2), 1)
m.weakly_admissible()      # True
m.t_H(), m.t_N()           # (1, 1)
```

**边界（Hodge 层）：** 不是一般 filtered φ-模。没有实现一般半线性 $\varphi$（尤其分歧 $K$）、一般 $K$-滤过、admissible 表示、真正的周期环、弱可容许的一般理论；
不要把这里的判定说成 $p$ 进 Hodge 理论的一般结论。

## 周期环 toy 层：截断多项式与有限 Laurent 多项式

### `TruncatedBdRPlus`

`TruncatedBdRPlus(precision=8, p=2)` 实现

$$
R_N=\mathbb Q[t]/(t^N),\qquad \mathrm{Fil}^k R_N=t^k R_N\ (0\le k\le N).
$$

形式生成元 $t$ 扮演 de Rham 周期/一致化子的角色，$t^N=0$。`PeriodElement` 用系数元组（低次到高次）表示元素，支持 `+ - * **` 与有理数混合运算。

- `element(coeffs)`、`scalar(c)`、`add`/`sub`/`neg`/`mul`/`pow`/`inverse`、`t_power(k)`。
- `filtration_level(a)`：最小非零系数的次数；零元素的层级为 `precision`。`in_filtration(a, k)` 判断 $a\in\mathrm{Fil}^k$。
- `frobenius(a)`：toy Frobenius，$t\mapsto p\,t$、系数不动（保持 $t$ 进滤过）。
- `sign_action(a)`：$C_2$ 作用 $t\mapsto -t$。

### `LaurentPeriodRing`

`LaurentPeriodRing(p=2)` 实现有限 Laurent 多项式 $\mathbb Q[t,t^{-1}]$（带负幂侧）。元素 `LaurentPeriodElement` 用 `{指数: 系数}` 的有限项表示。

- `element(terms)`、`scalar(c)`、环运算、`t_power(k)`（任意整数 $k$）、`valuation(a)`（最低次数；零为 `None`）、`in_filtration(a, k)`（$k\le0$ 时为整环）。
- `is_unit(a)`：单项非零系数（即 $c\,t^k$，$c\ne0$）；`inverse(a)` 对单位求逆，非单位报错。
- `sign_action`（$t\mapsto -t$）与 `frobenius`（$t\mapsto p\,t$）。

```python
from f2toy import LaurentPeriodRing, TruncatedBdRPlus

P = TruncatedBdRPlus(precision=6)               # Q[t]/(t^6)
t = P.t_power(1)
t ** 6                                          # PeriodElement(0)
P.filtration_level(P.element([0, 1, 1]))        # 1
P.sign_action(P.element([1, 0, 3]))             # 1 + 3t^2（t -> -t）
P.frobenius(t)                                  # 2t

L = LaurentPeriodRing(p=2)
x = L.element({-1: 1, 0: 2})                    # t^{-1} + 2
L.valuation(x)                                  # -1
L.is_unit(L.t_power(-3))                        # True
L.frobenius(x)                                  # (1/2)t^{-1} + 2
```

**边界（周期环层）：** 这是有限、纯代数的 toy。**没有** $\mathbb C_p$ 系数、拓扑/完备化、真正 Galois 作用、真正的 Frobenius、$B_{\mathrm{dR}}$ 的完整构造、$B_{\mathrm{cris}}/B_{\mathrm{st}}$ 或比较同构；
$C_2$ 作用与 $t\mapsto pt$ 都只是玩具对称。完整边界与动机见 [PERIOD.md](https://github.com/l9i98672/f2toy/blob/main/PERIOD.md)。
