# API 与模块导览

本页是 `f2toy 0.49.0` 的公共 API 速查。所有模块都可以 `from f2toy.<模块> import ...`；多数常用名字同时从顶层
`from f2toy import ...` 导出（当前 97 个，列在下表）。各层的数学含义和边界在"数学层"各页，本页只讲"有什么、怎么调"。

没有第三方运行依赖；包带 `py.typed`（PEP 561）。输入校验较严格：非法参数通常抛 `ValueError`，
把属于别的环/域的对象混用会抛 `TypeError`。

## 顶层公共导出（`f2toy.__all__`，97 个）

| 来源模块 | 可从顶层 `f2toy` 导入的名字 |
|---|---|
| `finite` | `AffineMap`, `LinearMap`, `affine_fixed_point_count`, `affine_fixed_points`, `affine_monoid`, `describe_finite_layer`, `generated_affine_monoid`, `generated_linear_monoid`, `solve_linear` |
| `field` | `GF2Field`, `find_irreducible`, `is_irreducible`, `poly_gcd`, `poly_mod`, `poly_mul` |
| `lift2` | `Z2Element`, `Z2Extension` |
| `hodge` | `QpFilteredPhiModule`, `RankOneUnramifiedFilteredPhiModule`, `vp_fraction` |
| `period` | `LaurentPeriodElement`, `LaurentPeriodRing`, `PeriodElement`, `TruncatedBdRPlus` |
| `polar` | `PolarCostMeasure` |
| `tensor_graph` | `SharedIndex`, `TensorGraph` |
| `abelian` | `DirichletCharacter`, `UnitGroup`, `character_table`, `crt`, `cyclotomic_data`, `dirichlet_characters`, `divisors`, `factorint`, `mobius`, `primitive_character_count`, `primitive_characters`, `totient`, `unit_group` |
| `adelic` | `abs_at_inf`, `abs_at_prime`, `height`, `height_via_places`, `local_height_factors`, `product_formula`, `support_primes`, `vp` |
| `layout_anchors` | `anchor_hull_lower_bound`, `four_anchor_star_min_price`, `four_anchor_star_minimizer`, `numeric_single_free_min_price`, `three_anchor_star_min_price`, `three_anchor_star_minimizer` |
| `price_profile` | `connected_price_multiset`, `cut_capacity`, `cut_capacity_spectrum`, `induced_price`, `induced_price_multiset`, `induced_price_profile`, `price_multiset`, `subset_price_multiset` |
| `layout` | `anchored_hypergraph_min_cut`, `anchored_min_cut`, `global_min_cut`, `minimum_anchored_hypergraph_price`, `minimum_anchored_price`, `minimum_diameter_price` |
| `labels` | `CyclicRing`, `ZNAffine`, `five_element_maps` |
| `cost` | `PriceModel`, `convex_hull`, `perimeter`, `price_bits`, `price_values` |
| `soft` | `NORMAL_FORMS`, `RELATIONS`, `apply_word`, `multiply`, `normal_form`, `soft_states` |
| `selfref` | `Cycle`, `Reference`, `SelfReferenceGraph` |
| `truth` | `Value`, `acyclic_solve`, `classical_truth_solutions`, `conj_expr`, `const`, `dependency_graph`, `disj_expr`, `is_acyclic_system`, `kleene_fixed_point`, `neg_expr`, `solve_truth_system`, `var` |

版本号：`f2toy.__version__ == "0.49.0"`。命令行入口在 `f2toy.__main__` / `f2toy.demo:main`。

**只在子模块里、不在顶层 `__all__` 的公共名字：**

- `f2toy.field`：`poly_pow_mod`
- `f2toy.adelic`：`log_height`
- `f2toy.soft`：`apply_letter`、`rewrite_once`、`words_up_to`（以及常量 `LETTERS`、`STATE_LENGTH`）
- `f2toy.truth`：`neg`、`conj`、`disj`、`imp`、`imp_expr`、`evaluate_kleene`、`variables_in`、`evaluate_classical`
- `f2toy.labels`：`sexagenary_ring`、`quotient_map`
- `f2toy.cost`：`regular_hexagon`、`equilateral_triangle`、`collinear`
- `f2toy.demo`：`build_report`、`summary_lines`、`main`

## `f2toy.finite` — 有限层

| 名字 | 说明 |
|---|---|
| `LinearMap(images)` | $\mathbb F_2^d$ 线性自同态；`images[j]` 是基向量 $2^j$ 的像。方法：`apply`、`compose`/`@`、`rank()`、`kernel_basis()`、`image_size()`、`is_invertible()`、`is_idempotent()`、`fixed_points()`、`fixed_point_count()`、`rows()`、`is_equal(other)`、属性 `d`。类方法：`identity(d)`、`reversal(d=6)`、`mu(d=6)`（仅 $d=6$）、`from_rows(rows, d=None)` |
| `AffineMap(linear, shift)` | 仿射映射 $x\mapsto Ax\oplus b$；`apply`、`compose`/`@`、`d`；类方法 `translation(d, shift)` |
| `solve_linear(images, rhs, d=None)` | 解 $\sum_j x_j\,\text{images}[j]=\text{rhs}$；返回 `(particular_solution, kernel_basis)` 或 `None` |
| `affine_fixed_points(aff)` / `affine_fixed_point_count(aff)` | 仿射映射的不动点列表 / 个数 |
| `generated_linear_monoid(generators, limit=1_000_000)` | 生成元在合成下的闭包（BFS），按 `images` 排序；超限抛 `RuntimeError` |
| `generated_affine_monoid(generators, limit=1_000_000)` | 仿射生成元的闭包 |
| `affine_monoid(d=6, linear_monoid=None)` | 所有平移与给定线性幺半群（默认由 $\rho$ 与 $d=6$ 的 $\mu$ 生成）组合出的仿射幺半群；$d=6$ 时 384 个 |
| `describe_finite_layer(d=6)` | 返回不变量字典：`d`、`state_count`、`linear_monoid_size`、`affine_monoid_size`、`linear_monoid`、`rho_squared_is_id`、`rho_fixed_points`、`complement_fixed_points`、`complement_rho_fixed_points`、`idempotents`、`invertibles`、`mu_available`、`mu_rank`、`mu_kernel_dim`、`mu_kernel_basis`、`mu_image_size`、`mu_fixed_points`。$d\ne6$ 时所有 `mu_*` 为 `None`/`False` |

## `f2toy.field` — 域层

| 名字 | 说明 |
|---|---|
| `GF2Field(degree=6, modulus=None)` | $\mathbb F_{2^d}$。属性：`degree`、`modulus`、`size`、`zero`、`one`。方法：`add`、`sub`、`neg`、`mul`、`pow`、`inv`、`div`、`frobenius`、`frobenius_power(a, k)`、`frobenius_order()`、`frobenius_images()`、`multiplicative_order(a)`、`fixed_field_size(k)`、`subfield(k)`、`to_poly(a)`、`from_poly(coeffs)` |
| `poly_mul(a, b)`、`poly_mod(a, modulus)`、`poly_gcd(a, b)`、`poly_pow_mod(base, exponent, modulus)` | 位掩码多项式运算 |
| `is_irreducible(modulus)`、`find_irreducible(degree)` | Rabin 不可约判定 / 搜索不可约多项式 |

$d=6$ 默认 $x^6+x+1$（`0b1000011`）；$d\ne6$ 默认自动找不可约多项式。

## `f2toy.lift2` — 2 进截断环

| 名字 | 说明 |
|---|---|
| `Z2Extension(degree=6, precision=8, polynomial=None, field=None)` | $R_k=(\mathbb Z/2^k)[x]/(f)$。方法：`element(coeffs)`、`constant(n)`、`zero()`、`one()`、`alpha()`、`lift_residue(v)`、`reduce_mod2(el)`、`is_zero(el)`、`add`、`sub`、`neg`、`mul`、`pow`、`inverse`、`eval_f`、`eval_df`、`frobenius_alpha()`、`frobenius(el)`、`frobenius_power(el, k)`、`frobenius_order()`、`apply_linear(lin, el)`、`translate(el, v)` |
| `Z2Element(ring, coeffs)` | 环元素；支持 `+ - * **`（可与 `int` 混合）、`==`、`hash`；属性 `c`（系数元组）、`ring` |

## `f2toy.hodge` — Hodge toy 层

| 名字 | 说明 |
|---|---|
| `QpFilteredPhiModule(phi_entries, filtration, p=2)` | $\mathbb Q_p$ 上对角、特征值两两不同的 filtered φ-模；`filtration` 是 `dict[int, list[list]]`。类方法 `rank_one(entry, weight, p=2)`、`from_matrix(matrix, filtration, p=2)`（有理可对角化、特征值互异时）。方法：`weakly_admissible()`、`t_H()`、`t_N()`、`twist(lam)` |
| `RankOneUnramifiedFilteredPhiModule(ring, c, weight)` | 非分歧 2 进扩张上秩一对象；方法：`weakly_admissible()`、`t_H()`、`t_N()`、`determinant_valuation()`、`phi(x)` |
| `vp_fraction(x, p=2)` | 非零有理数的 $p$ 进赋值（$v_p(0)$ 抛 `ZeroDivisionError`） |

## `f2toy.period` — 周期环 toy 层

| 名字 | 说明 |
|---|---|
| `TruncatedBdRPlus(precision=8, p=2)` | $\mathbb Q[t]/(t^N)$。方法：`element(coeffs)`、`scalar(c)`、`add`、`sub`、`neg`、`mul`、`pow`、`inverse`、`t_power(k)`、`filtration_level(a)`、`in_filtration(a, k)`、`frobenius(a)`、`sign_action(a)` |
| `PeriodElement(ring, coeffs)` | 截断环元素；支持 `+ - * **`、`==`、`hash`、与有理数混合 |
| `LaurentPeriodRing(p=2)` | $\mathbb Q[t,t^{-1}]$ 的有限 Laurent 多项式。方法：`element(terms)`（`{指数: 系数}` 或可迭代的 `(指数, 系数)`）、`scalar(c)`、`add`、`sub`、`neg`、`mul`、`pow`、`inverse`、`is_unit`、`t_power(k)`、`valuation(a)`、`in_filtration(a, k)`、`sign_action`、`frobenius` |
| `LaurentPeriodElement(ring, terms)` | Laurent 元素；`terms` 是 `dict[int, Fraction]`（零系数被去掉） |

## `f2toy.abelian` — 阿贝尔 / 分圆层

| 名字 | 说明 |
|---|---|
| `factorint(n)`、`divisors(n)`、`totient(n)`、`mobius(n)`、`primitive_character_count(n)` | 基础数论函数 |
| `crt(residues, moduli)` | 广义 CRT（模数不必互素）；无解抛 `ValueError` |
| `UnitGroup(n)` | 单位群循环分解。属性：`n`、`order`、`generators`、`orders`、`elements`、`index`、`character_count`。方法：`log(a)`、`character(exponents)`、`characters()`、`primitive_characters()`、`character_table(exact=False)` |
| `DirichletCharacter(group, exponents)` | 特征（精确指数数据）。方法：`exponent_on(a)`、`value(a)`、`order()`、`is_principal()`、`conductor()`、`is_primitive()`、`inverse()`，支持 `*`、`**k`、`~` |
| `unit_group(n)`、`dirichlet_characters(n)`、`primitive_characters(n)`、`character_table(n, exact=False)` | 便捷封装 |
| `cyclotomic_data(n)` | 返回 `dict`：`n`、`degree`（$=\varphi(n)$）、`unit_group_order`、`generators`（`[(g, order)]`）、`character_count`、`unit_group` |

## `f2toy.adelic` — 有理 adéle / 高度层

| 名字 | 说明 |
|---|---|
| `vp(x, p)` | 非零有理数的 $p$ 进赋值 |
| `abs_at_prime(x, p)`、`abs_at_inf(x)` | 归一化 $p$ 进绝对值 $p^{-v_p(x)}$、无穷位绝对值 |
| `support_primes(x)` | 分子或分母的素因子（有序列表） |
| `product_formula(x)` | 所有相关位绝对值的乘积，恒为 `Fraction(1)` |
| `height(x)` | 既约 $x=a/b$ 的标准高度 $H(x)=\max(\lvert a\rvert,\lvert b\rvert)$ |
| `local_height_factors(x)` | 局部因子 $\max(1,\lvert x\rvert_v)$，键为 `"inf"` 或素数 |
| `height_via_places(x)` | 局部因子乘积（`Fraction`，等于 `height(x)`） |
| `log_height(x)`（子模块） | $\log H(x)$ 的浮点值 |

## `f2toy.soft` — 软规则簿

| 名字 | 说明 |
|---|---|
| `NORMAL_FORMS`、`RELATIONS`（及 `LETTERS`、`STATE_LENGTH`） | 六个正常形、四条定向规则、字母表、状态长度 |
| `normal_form(word)`、`multiply(u, v)` | 归约到正常形、拼接后归约 |
| `soft_states()`、`apply_letter(state, letter)`、`apply_word(state, word)` | 64 个六位状态词、单字母作用、按词自左向右作用 |
| `rewrite_once(word, lhs, rhs)`、`words_up_to(length)` | 单步重写结果、长度 0..`length` 的全部词 |

## `f2toy.selfref` — 自指代价

| 名字 | 说明 |
|---|---|
| `Reference(target, cost=Fraction(1), negative=False)` | 一条引用边：目标、非负有理代价、负极性的标记 |
| `Cycle(nodes, weight, odd_negative)` | 简单环；`effective_cost` 奇负环为 `None`（$\infty$），否则为 `weight` |
| `SelfReferenceGraph(nodes, edges, cycle_limit=10_000)` | 有限参考图；`nodes` 不可重复，`edges` 映射到 `Reference` 列表（同一对节点至多一条边，未知目标抛 `ValueError`）。方法：`cycles()`、`profile()`、`strongly_connected_components()`、`is_acyclic()`、`odd_negative_cycle_exists()`、`degree()`、`acceptable(threshold)`（严格小于阈值） |

## `f2toy.truth` — 语义自指实验

| 名字 | 说明 |
|---|---|
| `Value` | 三值枚举：`FALSE`、`UNKNOWN`、`TRUE` |
| `const(v)`、`var(name)`、`neg_expr(e)`、`conj_expr(a, b)`、`disj_expr(a, b)`、`imp_expr(a, b)` | 表达式（嵌套元组）构造器 |
| `evaluate_kleene(expr, env)`、`neg`、`conj`、`disj`、`imp` | 强 Kleene 求值与运算（后四个在子模块） |
| `kleene_fixed_point(definitions, max_iter=None)` | 最小不动点；返回 `(env, strict_updates)`，默认迭代上限为变量数 + 1 |
| `variables_in(expr)`、`dependency_graph(definitions)`、`is_acyclic_system(definitions)`、`acyclic_solve(definitions)`、`solve_truth_system(definitions)` | 依赖分析、无环求解、一般求解（无环走拓扑，否则走不动点） |
| `evaluate_classical(expr, env)`、`classical_truth_solutions(definitions, max_variables=20)` | 二值求值与所有经典解；变量数超过上限抛 `ValueError` |

## `f2toy.labels` — 标签层

| 名字 | 说明 |
|---|---|
| `CyclicRing(n)` | $\mathbb Z/n\mathbb Z$：`add`、`sub`、`mul`、`neg`、`elements()`、`is_unit`、`units()`、`unit_group_order()` |
| `ZNAffine(n, a=1, b=0)` | $x\mapsto ax+b\bmod n$：`apply`、`compose`、`iterates(x, k)`、`cycle(x)` |
| `five_element_maps()` | 返回 `{"sheng": ZNAffine(5, 1, 1), "ke": ZNAffine(5, 1, 2)}`（生 $i\mapsto i+1$、克 $i\mapsto i+2$） |
| `sexagenary_ring()`（子模块） | `CyclicRing(60)` |
| `quotient_map(n, m)`（子模块） | $m\mid n$ 时返回 $\mathbb Z/n\mathbb Z\to\mathbb Z/m\mathbb Z$ 的映射函数 |

## `f2toy.cost` — 代价层

| 名字 | 说明 |
|---|---|
| `convex_hull(points)` | 逆时针凸包顶点（Andrew 单调链，去重） |
| `perimeter(points)` | 凸包周长；退化情形：≤1 点 0，共线/两点为 2 倍首尾距离 |
| `price_values(points, num_values)`、`price_bits(points, bits)` | $\tfrac12\operatorname{per}\cdot\log_2(\text{num\_values})$、$\tfrac12\operatorname{per}\cdot\text{bits}$ |
| `PriceModel(layout)` | 布局映射 `party -> (x, y)`。方法：`points(parties)`、`price(parties, bits=None, values=None)`（`bits`/`values` 至多一个；默认二值）、`shared(parties, bits=1)`、`total(access, bits=1)`、`per_bit_total(access)`、`total_mixed(access)`（`access[label] = (parties, bits, values)`，`bits`/`values` 恰有一个非 `None`） |
| `regular_hexagon(side=1.0)`、`equilateral_triangle(side=1.0)`、`collinear(count, step=1.0)`（子模块） | 布局辅助：`p0..p5` 正六边形、`p0..p2` 正三角形、`p0..p{n-1}` 共线点 |

## `f2toy.demo` — 报告与 CLI 实现

| 名字 | 说明 |
|---|---|
| `build_report(d=6, precision=8)` | 生成标准报告字典（`--d ≥ 2`） |
| `summary_lines(report)` | 把报告转成 `--text` 的摘要行列表 |
| `main(argv=None)` | 命令行入口（`f2toy` 脚本指向 `f2toy.demo:main`） |

## 最小用法

```python
import f2toy
from f2toy import GF2Field, LinearMap, PriceModel, Z2Extension, normal_form
from f2toy.cost import regular_hexagon

print(f2toy.__version__)                        # 0.49.0
print(LinearMap.mu(6).rank())                   # 4
print(GF2Field(6).mul(0b101101, 0b110011))      # 35
R = Z2Extension(6, precision=8)
print(R.reduce_mod2(R.frobenius(R.lift_residue(0b101101))))  # 34
print(normal_form("rmmmmmm"))                   # mmm
print(PriceModel(regular_hexagon(1.0)).shared([f"p{k}" for k in range(6)], 6))  # 18.0
```

更多可运行片段按层见[快速开始](quickstart.md)；每层的定义与明确未实现项见[数学层与 toy 边界](math/index.md)。
