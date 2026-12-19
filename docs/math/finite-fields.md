# 有限层与域层

对应模块：`f2toy.finite`、`f2toy.field`。

## 有限层：F₂^d 上的映射

### 表示约定

- 状态是 `d` 位整数，坐标 $x_1,\dots,x_d$ 依次对应 bit $0,\dots,d-1$。
- `LinearMap(images)`：`images[j]` 是基向量 $e_j=2^j$ 的像；`apply(x)` 按置位 bit 做异或。
- `AffineMap(linear, shift)` 表示 $x\mapsto \text{linear}(x)\oplus\text{shift}$。
- `compose(other)` 或 `@` 表示先作用 `other` 再作用 `self`。
- 构造器：`LinearMap.identity(d)`、`LinearMap.reversal(d=6)`、`LinearMap.mu(d=6)`、`LinearMap.from_rows(rows, d=None)`、`AffineMap.translation(d, shift)`。
- 查询：`rank()`、`kernel_basis()`、`image_size()`、`is_invertible()`、`is_idempotent()`、`fixed_points()`、`fixed_point_count()`、`rows()`、`is_equal(other)`。
- 线性方程：`solve_linear(images, rhs, d=None)` 求解 $\sum_j x_j\cdot\text{images}[j]=\text{rhs}$，返回 `(particular_solution, kernel_basis)`；无解返回 `None`。
- 闭包：`generated_linear_monoid(generators, limit=1_000_000)`、`generated_affine_monoid(generators, limit=1_000_000)` 用 BFS 枚举合成闭包，超过 `limit` 抛 `RuntimeError`；`affine_monoid(d=6, linear_monoid=None)` 给出"所有平移 + 线性幺半群"的仿射幺半群。

### rho、mu 与六元幺半群

令 $V=\mathbb F_2^6$：

$$
\rho(x_1,\dots,x_6)=(x_6,x_5,x_4,x_3,x_2,x_1),\qquad
\mu(x_1,\dots,x_6)=(x_2,x_3,x_4,x_3,x_4,x_5).
$$

其中 $\rho$ 就是 `LinearMap.reversal(6)`，$\mu$ 是 `LinearMap.mu(6)`。
$L=\langle\rho,\mu\rangle$ 的结构（证明见 [NOTES.md](https://github.com/l9i98672/f2toy/blob/main/NOTES.md)）：

$$
L=\{I,\ \rho,\ \mu,\ \mu\rho,\ \mu^2,\ \mu^3\},\qquad
\rho^2=I,\quad \rho\mu=\mu\rho,\quad \mu^4=\mu^2,\quad \rho\mu^2=\mu^3.
$$

也就是说 $L$ 是恰有 6 个元素的交换幺半群。六个元素的秩是 $6,6,4,4,2,2$；
$\mathbb F_{64}$ 的 Frobenius 自同构作为 $\mathbb F_2$-线性映射秩为 6，但不在 $L$ 中。

!!! warning "μ 只在 d = 6 定义"

    `LinearMap.mu(d)` 在 $d\ne 6$ 时抛 `ValueError`。`describe_finite_layer(d)` 与 `affine_monoid(d)` 在 $d\ne 6$ 时只用 $\rho$ 生成线性部分，并让
    `mu_available=False`、`mu_rank`/`mu_kernel_dim`/`mu_kernel_basis`/`mu_image_size`/`mu_fixed_points` 全部为 `None`（不伪造）。
    例如 `describe_finite_layer(4)["linear_monoid_size"] == 2`。

### `describe_finite_layer(6)` 的字段

| 字段 | 值 | 含义 |
|---|---|---|
| `d` / `state_count` | 6 / 64 | 维数与状态数 |
| `linear_monoid_size` | 6 | $\lvert L\rvert$ |
| `affine_monoid_size` | 384 | $6\times 2^6$，由所有平移与 $L$ 生成的仿射幺半群大小 |
| `rho_squared_is_id` | `True` | $\rho^2=I$ |
| `rho_fixed_points` | 8 | 回文状态数 |
| `complement_fixed_points` | 0 | 取反 $x\mapsto x\oplus 111111$ 没有不动点 |
| `complement_rho_fixed_points` | 8 | 取反后再反序的不动点数 |
| `idempotents` / `invertibles` | 各 2 个 | $L$ 中的幂等元与可逆元（按 `images` 列出） |
| `mu_available` | `True` | 仅 $d=6$ |
| `mu_rank` / `mu_kernel_dim` | 4 / 2 | $\mu$ 的秩与核维 |
| `mu_kernel_basis` | `[1, 32]` | 核基 $\{e_1,e_6\}$ 的整数表示 |
| `mu_image_size` | 16 | 像大小 $2^4$ |
| `mu_fixed_points` | 2 | 不动点数 |

以 64 个平移和 $\rho,\mu$ 为生成元，`generated_affine_monoid` 枚举出的闭包与 `affine_monoid(6)` 完全一致，共 384 个仿射映射；
手写证明见 NOTES.md 的"仿射层的闭包"。

## 域层：有限域 GF(2^d)

`GF2Field(degree=6, modulus=None)` 用整数位掩码表示元素：整数 $0\le a<2^d$ 的 bit $i$ 是 $\alpha^i$ 的系数，
运算模一个首一不可约多项式。默认约定：

- $d=6$ 且未传 `modulus` 时，默认模多项式为 $x^6+x+1$，即 `0b1000011`（本原多项式）；$\alpha=x$ 的乘法阶是 63（本原元）。
- $d\ne 6$ 且未传 `modulus` 时自动调用 `find_irreducible(degree)`；显式传入的 `modulus`（任何 $d$）会检查次数与不可约性。
- 这是**多项式基**（$1,\alpha,\dots,\alpha^{d-1}$），不是正规基。
- 加法/减法/取负都是异或；`mul`/`div`/`inv`/`pow` 做多项式乘后取模；`inv` 按需缓存。

主要方法：`mul`、`inv`、`div`、`pow`、`frobenius`（$a\mapsto a^2$）、`frobenius_power(a, k)`、`frobenius_order()`、
`frobenius_images()`、`multiplicative_order(a)`、`fixed_field_size(k)`、`subfield(k)`、`to_poly(a)`、`from_poly(coeffs)`。

模块级多项式工具：`poly_mul`、`poly_mod`、`poly_gcd`、`poly_pow_mod`、`is_irreducible`（Rabin 判定）、`find_irreducible(degree)`。

### d = 6 核对值

| 项 | 值 |
|---|---|
| 模多项式 | $x^6+x+1$ = `0b1000011` = 67 |
| $\alpha=x$ 的乘法阶 | 63（本原） |
| Frobenius 阶 | 6 |
| Frobenius 固定的子域大小 $k=1,2,3,6$ | 2、4、8、64 |
| Frobenius 是否属于线性幺半群 $L$ | 否（但 Frobenius 本身是 $\mathbb F_2$-线性的） |
| `GF2Field(6).mul(0b101101, 0b110011)` | 35（`0b100011`） |
| `GF2Field(6).inv(0b101101)` | 30 |
| `GF2Field(6).frobenius(0b101101)` | 34 |

边界：域层本身是标准有限域计算，不涉及一般数域或代数闭包的构造；高阶计算（如枚举子域）按元素遍历完成，适合 toy 规模。

下一步：看 2 进层如何把 $R_k$ 的模 2 剩余与 $\mathbb F_{2^d}$ 对齐，见[2 进、Hodge 与周期环](padic-hodge-period.md)。
