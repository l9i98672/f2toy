# 阿贝尔、adéle 与代价

对应模块：`f2toy.abelian`、`f2toy.adelic`、`f2toy.labels`、`f2toy.cost`。
这一页覆盖有限算术层（单位群、Dirichlet 特征、分圆组合数据）、有理高度层、标签环和凸包定价模型。

## 阿贝尔 / 分圆层

`abelian.py` 是自包含的有限算术层，不导入任何域或特征表。

- 基础数论：`factorint(n)`（素因数分解）、`divisors(n)`、`totient(n)`、`mobius(n)`、`crt(residues, moduli)`（模数不必互素，无解抛 `ValueError`）、`primitive_character_count(n)`。
- `UnitGroup(n)`：把 $U(n)$ 分解成显式循环因子，属性包括 `order`、`generators`、`orders`、`elements`、`index`；方法 `log(a)`（离散对数到指数元组）、`character(exponents)`、`characters()`、`primitive_characters()`、`character_table(exact=False)`、`character_count`。
- `DirichletCharacter`：以指数数据精确保存，方法 `exponent_on(a)`（返回 `Fraction` 指数）、`value(a)`（转成复数 $e^{2\pi i\cdot\text{exponent}}$）、`order()`、`is_principal()`、`conductor()`、`is_primitive()`，支持 `*`、`inverse()`、`**k`。
- 模块级便捷函数：`unit_group(n)`、`dirichlet_characters(n)`、`primitive_characters(n)`、`character_table(n, exact=False)`。
- `cyclotomic_data(n)`：返回 $\mathbb Q(\zeta_n)$ 的基本组合数据：`n`、`degree`（$=\varphi(n)$）、`unit_group_order`、`generators`（`[(生成元, 阶)]`）、`character_count`、`unit_group`。

$n=60$ 的核对值：$U(60)\cong C_2\times C_2\times C_4$，阶 16，`generators=[31, 41, 37]`、`orders=[2, 2, 4]`；
`dirichlet_characters(60)` 共 16 个，其中本原特征 3 个；这 16 个特征的导子取值集合是 `{1, 3, 4, 5, 12, 15, 20, 60}`。
`cyclotomic_data(5)` 的 `degree` 为 4、`generators` 为 `[(2, 4)]`、`character_count` 为 4。

**边界：** 只做有限单位群、Dirichlet 特征与 $\mathbb Q(\zeta_n)$ 的组合数据；没有实现分圆域的实际数域/整数环/素理想运算或更高层的 adéle 结构。

## 有理 adéle / 高度层

`adelic.py` 处理非零有理数 $x=a/b$（既约）的局部数据：

- `vp(x, p)`：$v_p(x)$；`abs_at_prime(x, p)`：$|x|_p=p^{-v_p(x)}$；`abs_at_inf(x)`：$|x|$。
- `support_primes(x)`：分子或分母的素因子（有序列表）。
- `product_formula(x)`：$\prod_v |x|_v$，含无穷位与所有相关素位，精确返回 `Fraction(1)`。
- `height(x)`：标准高度 $H(x)=\max(|a|,|b|)$（返回 `int`）。
- `local_height_factors(x)`：以 `'inf'` 或素数 $p$ 为键的局部因子 $\max(1,|x|_v)$；`height_via_places(x)` 为这些因子的乘积，精确等于 `height(x)`。
- `log_height(x)`（在 `f2toy.adelic` 模块中，未从顶层包导出）：$\log H(x)$，$H(0)=1$ 时返回 0.0（只作数值辅助）。

核对：`height_via_places(Fraction(12, 25)) == 25`，`product_formula(Fraction(12, 25)) == 1`。
恒等式 $H(x)=\prod_v\max(1,|x|_v)$ 的证明见 [NOTES.md](https://github.com/l9i98672/f2toy/blob/main/NOTES.md)。

**边界：** 这不是完整 adele 环。只有有理数在有限素位加无穷位上的局部绝对值、乘积公式与高度 toy；$p$ 进数域上的高精度局部运算与 height–price 对接尚未实现。

## 标签层

- `CyclicRing(n)`：环 $\mathbb Z/n\mathbb Z$，`add`/`sub`/`mul`/`neg`/`elements()`/`is_unit`/`units()`/`unit_group_order()`。
- `ZNAffine(n, a=1, b=0)`：$x\mapsto ax+b\bmod n$，`apply(x)`、`compose(other)`、`iterates(x, k)`、`cycle(x)`。
- `five_element_maps()`：五个元素的两种循环映射，把 $0,1,2,3,4$ 对应木、火、土、金、水，生为 $i\mapsto i+1$、克为 $i\mapsto i+2\pmod 5$（返回 `{"sheng": ZNAffine(5,1,1), "ke": ZNAffine(5,1,2)}`）。
- `sexagenary_ring()`：`CyclicRing(60)`；`quotient_map(n, m)`：当 $m\mid n$ 时给出 $\mathbb Z/n\mathbb Z\to\mathbb Z/m\mathbb Z$ 的映射。

**边界：** 只是有限标签结构；项目不声称与卜筮实践有实质关系。

## 代价层：凸包共享标签定价

对平面点集 $S$ 与共享标签取值集合 $A$，定义

$$
\pi(S,A)=\tfrac12\,\operatorname{per}\bigl(\operatorname{conv} S\bigr)\log_2|A|.
$$

二值标签取 $|A|=2^{\text{bits}}$，于是对数因子就是 `bits`。实现（`cost.py`）：

- `convex_hull(points)`：Andrew 单调链，返回逆时针凸包顶点；`perimeter(points)` 返回凸包周长。
- `price_values(points, num_values)` 按取值个数计价；`price_bits(points, bits)` 按 bit 数计价。
- 退化情形：≤1 个点周长 0；2 个点（含全部共线点）周长为 2 倍首尾距离；重合点先去重。
- 布局辅助：`regular_hexagon(side=1.0)`（键 `p0..p5`，逆时针）、`equilateral_triangle(side=1.0)`（`p0` 在原点）、`collinear(count, step=1.0)`。
- `PriceModel(layout)`：
    - `points(parties)`、`price(parties, bits=None, values=None)`（`bits` 与 `values` 至多给一个，都不给按二值标签）；
    - `shared(parties, bits=1)`、`total(access, bits=1)`、`per_bit_total(access)`；
    - `total_mixed(access)`：`access` 把标签名映射到 `(parties, bits, values)`，其中 `bits` 与 `values` 恰有一个非 `None`。

边长为 1 的核对值：

| 情形 | 价格 |
|---|---|
| 正三角形三方共享 1 bit | 1.5 |
| 正六边形六方共享 1 bit | 3.0 |
| 正六边形六方共享 6 bit | 18.0 |
| 对顶点两方（`p0`、`p3`）共享 6 bit | 12.0 |
| 单方（`p0`）共享 6 bit | 0.0 |
| 六点全部重合、共享 6 bit | 0.0 |
| 共线六层（步长 1）共享 6 bit | 30.0 |
| `price(["p0","p1"], values=4)`（≈，浮点） | 2.0 |

**边界：** 这是一个**定义出来的定价模型**，不是优化器：给约束求最小布局、访问结构下的价格下界、与高度语言的对接都没做。
几何计算用 `float`，比较价格请用容差（例如 `math.isclose`），不要用精确相等。
