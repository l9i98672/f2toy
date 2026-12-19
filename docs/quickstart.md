# 快速开始

本页的代码都在仓库根目录、Python ≥ 3.10 下实际运行过；注释里的值就是运行结果（浮点处标为 ≈）。
如果还没安装，先看[安装](install.md)。

整体边界（哪些是 toy、哪些没实现）见[数学层与 toy 边界](math/index.md)，本页只演示"能跑什么"。

## 有限层

```python
from f2toy import LinearMap, generated_linear_monoid, describe_finite_layer

rho = LinearMap.reversal(6)             # x_i -> x_{7-i}
mu = LinearMap.mu(6)                    # (x1..x6) -> (x2, x3, x4, x3, x4, x5)
L = generated_linear_monoid([rho, mu])
len(L)                                  # 6

mu.rank(), mu.kernel_basis(), mu.fixed_point_count()
# (4, [1, 32], 2)

mu4 = mu.compose(mu).compose(mu).compose(mu)
mu4 == mu.compose(mu)                   # True：μ^4 = μ^2

info = describe_finite_layer(6)
info["state_count"], info["linear_monoid_size"], info["affine_monoid_size"]
# (64, 6, 384)

describe_finite_layer(4)["mu_available"]   # False：μ 只在 d=6 定义，不伪造
```

$\langle\rho,\mu\rangle$ 恰有六个元素、交换，且 $\rho^2=I$、$\rho\mu=\mu\rho$、$\mu^4=\mu^2$、$\rho\mu^2=\mu^3$。
证明与更多不变量见[有限层与域层](math/finite-fields.md)。

## 域层：有限域 GF(2^d)

```python
from f2toy import GF2Field

F = GF2Field(6)                         # 默认模多项式 x^6 + x + 1
F.modulus, bin(F.modulus)               # (67, '0b1000011')
F.mul(0b101101, 0b110011)               # 35
F.inv(0b101101)                         # 30
F.multiplicative_order(2)               # 63：α = x 是本原元
F.frobenius_order()                     # 6
F.frobenius(0b101101)                   # 34
F.fixed_field_size(3)                   # 8：Frobenius^3 的不动点构成 F_8
```

元素用整数位掩码表示（bit $i$ 是 $\alpha^i$ 的系数），默认是多项式基而不是正规基。
`GF2Field(d)` 在 $d\ne 6$ 时自动找一个不可约多项式；也可以显式传入 `modulus`。

## 2 进层

```python
from f2toy import Z2Extension

R = Z2Extension(6, precision=8)         # R_8 = (Z/2^8)[x]/(x^6 + x + 1)
a = R.lift_residue(0b101101)
R.reduce_mod2(a * R.inverse(a))         # 1
R.reduce_mod2(R.frobenius(a))           # 34（与 GF2Field(6).frobenius(0b101101) 一致）
R.frobenius_order()                     # 6
```

`Z2Element` 支持 `+ - * **`、比较与哈希；`inverse`、`frobenius` 用 Hensel/Newton 提升实现。
$R_k$ 是**截断**环，不是完整的 2 进整数域。

## Hodge toy 层

```python
from f2toy import QpFilteredPhiModule, RankOneUnramifiedFilteredPhiModule

QpFilteredPhiModule.rank_one(2, 1).weakly_admissible()   # True
QpFilteredPhiModule.rank_one(2, 0).weakly_admissible()   # False

M = QpFilteredPhiModule.from_matrix(
    [[2, -1], [0, 1]], {0: [[1, 0], [0, 1]], 1: [[1, 0]]}
)
M.weakly_admissible()                                   # True

R = Z2Extension(6, precision=8)
RankOneUnramifiedFilteredPhiModule(R, R.constant(2), 1).weakly_admissible()  # True
```

两类对象都只是受限制的内核，不是一般 filtered φ-模或 p 进 Hodge 理论；边界见
[2 进、Hodge 与周期环](math/padic-hodge-period.md)。

## 周期环 toy 层

```python
from f2toy import TruncatedBdRPlus, LaurentPeriodRing

P = TruncatedBdRPlus(precision=6)       # Q[t]/(t^6)
t = P.t_power(1)
t ** 6                                  # PeriodElement(0)
P.element([1, 2, 3])                    # PeriodElement(1*t^0 + 2*t^1 + 3*t^2)
P.frobenius(t)                          # PeriodElement(2*t^1)：toy Frobenius t -> 2t
P.sign_action(P.element([1, 0, 3]))     # PeriodElement(1*t^0 + 3*t^2)：t -> -t

L = LaurentPeriodRing(p=2)              # Q[t, t^{-1}]
x = L.element({-1: 1, 0: 2})            # t^{-1} + 2
L.valuation(x)                          # -1
L.frobenius(x)                          # LaurentPeriodElement(1/2*t^-1 + 2*t^0)
```

这不是真正的 $B_{\mathrm{dR}}$、$B_{\mathrm{cris}}$ 或 $B_{\mathrm{st}}$：没有 $\mathbb C_p$、拓扑、真正 Galois 作用或比较定理。

## 阿贝尔 / 分圆层与有理 adéle / 高度层

```python
from fractions import Fraction
from f2toy import (
    UnitGroup, dirichlet_characters, primitive_characters,
    height_via_places, product_formula, cyclotomic_data,
)

u60 = UnitGroup(60)                     # 阶 16，C2 × C2 × C4
u60.generators, u60.orders              # ([31, 41, 37], [2, 2, 4])
len(dirichlet_characters(60))           # 16
len(primitive_characters(60))           # 3
height_via_places(Fraction(12, 25))     # 25
product_formula(Fraction(12, 25))       # 1
cyclotomic_data(5)["degree"]            # 4 = φ(5)
```

Dirichlet 特征用循环因子的指数精确表示，取值时才转成复数值（`character_table(exact=True)` 给精确分数指数）。
adéle 层只做有理数的局部绝对值、乘积公式与高度，不是完整 adele 环。

## 软规则簿与自指实验

```python
from f2toy import (
    Value, Reference, SelfReferenceGraph,
    apply_word, classical_truth_solutions,
    kleene_fixed_point, neg_expr, normal_form, var,
)

normal_form("rmmmmmm")                  # "mmm"
apply_word("001011", "rm")              # "101010"（先 r 后 m）

g = SelfReferenceGraph(["x"], {"x": [Reference("x", 1)]})
g.degree(), g.acceptable(2), g.is_acyclic()
# (Fraction(1, 1), True, False)

env, rounds = kleene_fixed_point({"x": neg_expr(var("x"))})
env["x"] is Value.UNKNOWN               # True（说谎者的最小部分模型）
rounds                                  # 0：UNKNOWN 一开始就是不动点
classical_truth_solutions({"x": neg_expr(var("x"))})   # []
```

规则簿只覆盖有限核心；自指代价是模型而非语义真理；强 Kleene 实验不构成完整真理理论。

## 凸包代价层

```python
from f2toy import PriceModel
from f2toy.cost import regular_hexagon

hexa = regular_hexagon(1.0)             # 键 p0..p5 的正六边形
m = PriceModel(hexa)
m.shared(hexa.keys(), 6)                # 18.0：六方共享 6 bit
m.shared(["p0", "p3"], 6)               # 12.0：对顶点两方
m.shared(["p0"], 6)                     # 0.0
m.price(["p0", "p1"], values=4)         # ≈ 2.0（4 个取值的标签）
m.total_mixed({                         # 混合宽度访问结构
    "one_bit": (["p0", "p1"], 1, None),
    "four_values": (["p0", "p1"], None, 4),
})                                      # ≈ 3.0
```

定价公式是

$$
\pi(S,A)=\tfrac12\,\operatorname{per}\bigl(\operatorname{conv} S\bigr)\log_2|A|,
$$

其中 $\operatorname{per}$ 是凸包周长，$|A|$ 是共享标签的取值数；二值标签每 bit 的 $\log_2|A|=1$。
共线、重合点按退化凸包处理（周长分别为 2 倍距离、0）。价格比较用 `math.isclose` 或 `assertAlmostEqual`，
不要用浮点精确相等。

## 命令行：看完整报告

默认输出完整 JSON 报告；`--text` 输出 0.23.0 的摘要如下（实际内容取决于版本与参数）：

```text
$ f2toy --text
finite layer d=6: states=64, linear monoid=6, affine monoid=384
  mu: rank=4, kernel_dim=2, image_size=16, fixed=2
field GF(2^6) modulus=0b1000011, frobenius order=6, frobenius in linear monoid=False
2-adic lift R_k with k=8: frobenius order=6
hodge checks: qp_rank1_phi2_weight1=True, qp_rank1_phi2_weight0=False, qp_dim2_line_e1=True, qp_dim2_line_e2=False, qp_dim2_line_e1_plus_e2=True, rank1_unramified_c2_weight1=True, rank1_unramified_c3_weight1=False
abelian: U(60) order=16, factor orders=[2, 2, 4], Dirichlet characters=16, primitive=3
adelic: product formula=1,1, heights=25,7
period ring toy: Q[t]/(t^6), t^6 zero=True
cost: equilateral_price_1bit=1.5, equilateral_price_2values=1.5, hexagon_all_six_bits=18, hexagon_opposite_pair_six_bits=12, hexagon_all_one_bit=3, hexagon_collocated_six_bits=0, collinear_six_layers_six_bits=30
```

其他选项：

```bash
python -m f2toy --d 4 --precision 6 --text   # 一般化层按 d=4、精度 6 计算
python -m f2toy --json > report.json         # 默认就是 JSON，可显式写出
```

## 复算与测试 {#tests}

在源码仓库根目录、装好 dev extra 后：

```bash
python -m ruff check f2toy tests
python -m mypy f2toy
python -m unittest discover -s tests -v
python -m coverage run -m unittest discover -s tests
python -m coverage report
```

- 套件包含主测试、4 个外部参考测试与 5 个 Hypothesis 属性测试；测试总数随开发演进，以 `unittest` 实际输出为准。
- `pyproject.toml` 配置了 branch coverage 和 `fail_under = 85`（0.23.0 发布时本地覆盖率为 88%）；当前实际覆盖率以本地或 CI 输出为准。
- 外部参考测试是离线快照，详见[外部参考测试](external-reference.md)。
