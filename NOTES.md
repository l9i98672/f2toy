# 小猜想与证明（含 Hodge toy 层）

这里记一个由 f2toy 的计算先发现的 toy theorem。它不是关于算术张量几何或数论猜想的命题；它是一个有限结构 + 2 进提升的小定理，证明完全可复算。

## 记号

令 \(V=\mathbb F_2^6\)，坐标 \(x_1,\dots,x_6\)（bit 0..5）。定义两个线性映射

\[
\rho(x_1,\dots,x_6)=(x_6,x_5,x_4,x_3,x_2,x_1),
\qquad
\mu(x_1,\dots,x_6)=(x_2,x_3,x_4,x_3,x_4,x_5).
\]

令 \(L=\langle \rho,\mu\rangle\subset \mathrm{End}_{\mathbb F_2}(V)\) 是由它们生成的线性幺半群。

## 猜想（现在已证）

1. \(L\) 是**交换**幺半群，恰有 6 个元素：
   \[
   L=\{I,\ \rho,\ \mu,\ \mu\rho,\ \mu^2,\ \mu^3\},
   \]
   且满足关系
   \[
   \rho^2=I,\qquad \rho\mu=\mu\rho,\qquad
   \mu^4=\mu^2,\qquad \rho\mu^2=\mu^3.
   \]
2. 设 \(\sigma:x\mapsto x^2\) 是 \(\mathbb F_{64}\) 的 Frobenius 自同构（把 \(V\) 装成 \(\mathbb F_{64}\)）。则 \(\sigma\notin L\)。
3. 对任意精度 \(k\ge 1\)，令 \(R_k=(\mathbb Z/2^k)[x]/(x^6+x+1)\)，\(\sigma_k\) 是其上提升的 Frobenius 自同构。则 \(\sigma_k\) 的阶恰为 6，且 \(\sigma_k\) 不在由提升的 \(\rho,\mu\) 生成的幺半群中。

## 工具给的第一手证据

`python -m f2toy` 与测试给出：

- `generated_linear_monoid([rho, mu])` 恰有 6 个元素；乘法表对称（交换）。
- 关系 \(\rho^2=I\)、\(\rho\mu=\mu\rho\)、\(\mu^4=\mu^2\)、\(\rho\mu^2=\mu^3\) 全部逐项成立。
- 六个元素的秩为 \(6,6,4,4,2,2\)；\(\mathbb F_{64}\) 的 Frobenius 是秩 6 的线性映射，但不在 \(L\) 中。
- `Z2Extension.frobenius_order()` 对 \(k=3,8,14\) 等返回 6；`frobenius_power(alpha,6)==alpha`，而 \(m<6\) 时不等。

## 证明

### 1. 六个元素与交换性

直接按坐标计算（逐位代入即可）：

\[
\rho\mu(x)=(\mu\rho)(x)=(x_5,x_4,x_3,x_4,x_3,x_2),
\]
故 \(\rho\mu=\mu\rho\)，生成元交换，所以 \(L\) 中任意元素可写成 \(\rho^a\mu^b\)（\(a\in\{0,1\}\)；\(\rho^2=I\)）。

再算幂：

\[
\mu^2(x)=(x_3,x_4,x_3,x_4,x_3,x_4),\qquad
\mu^3(x)=(x_4,x_3,x_4,x_3,x_4,x_3),
\]
\[
\mu^4(x)=\mu(\mu^3)(x)=(x_3,x_4,x_3,x_4,x_3,x_4)=\mu^2(x),
\qquad
\rho\mu^2=\mu^3,\quad \rho\mu^3=\mu^2.
\]

因此任一 \(\rho^a\mu^b\) 归约到 \(\{I,\rho,\mu,\mu\rho,\mu^2,\mu^3\}\) 中之一，所以 \(|L|\le 6\)。

六个候选互不相同：\(I,\rho\) 秩 6 且 \(I\ne\rho\)；\(\mu,\mu\rho\) 秩 4 且像不同；\(\mu^2,\mu^3\) 秩 2 且像不同。故 \(|L|=6\)。

### 2. 有限 Frobenius 不属于 \(L\)

\(\sigma\) 是域自同构，故秩为 6。由上面，\(L\) 中秩 6 的元素只有 \(I,\rho\)。但 \(\sigma\ne I\)（例如 \(\sigma(\alpha)=\alpha^2\ne\alpha\)，\(\alpha\) 的乘法阶为 63），\(\sigma\ne\rho\)（\(\sigma(1)=1\)，而 \(\rho(1)=e_6=32\)）。所以 \(\sigma\notin L\)。

### 3. 提升 Frobenius 的阶

\(R_k=(\mathbb Z/2^k)[x]/(f)\)，\(f=x^6+x+1\)，是 \(\mathbb Q_2\) 的 6 次非分歧扩张整数环的截断；\(\alpha=x\) 在剩余域 \(\mathbb F_{64}\) 中的乘法阶是 63。提升的 Frobenius \(\sigma_k\) 满足

\[
\sigma_k(\alpha)\equiv \alpha^2 \pmod 2.
\]

若 \(1\le m<6\)，则 \(2^m-1\in\{1,3,7,15,31\}\)，都不被 63 整除，所以 \(\alpha^{2^m}\ne\alpha\) 于 \(\mathbb F_{64}\)，从而 \(\sigma_k^m\ne\mathrm{id}\)。另一方面 \(\sigma_k^6(\alpha)\equiv \alpha^{2^6}=\alpha\pmod 2\)；而 \(\sigma_k^6(\alpha)\) 和 \(\alpha\) 都是 \(f\) 的根。因为 \(f'(x)=6x^5+1\equiv1\pmod2\) 在 \(R_k\) 中可逆，同一模 2 剩余类中的根唯一（Hensel 唯一性），故 \(\sigma_k^6(\alpha)=\alpha\)。\(\sigma_k\) 固定常数，所以 \(\sigma_k^6=\mathrm{id}\)，阶恰为 6。

最后，若 \(\sigma_k\) 属于由提升的 \(\rho,\mu\) 生成的幺半群，则模 2 之后 \(\sigma\) 属于由 \(\rho,\mu\) 生成的 \(L\)，与第 2 条矛盾。证毕。

## 备注

- 这是一个小定理，价值在于：工具枚举给出了可读的结构规律，证明再用矩阵/域论把它锁死；不是“算出有限个例子就宣称对所有情形成立”。
- 它没有证明任何数论猜想；请不要把 toy theorem 说成算术张量几何的定理。

### 仿射层的闭包（已证，测试复算）

设 \(M\) 是由所有平移 \(\tau_b\) 以及 \(\rho,\mu\) 生成的 \(V=\mathbb F_2^6\) 上的仿射幺半群。
则
\[
M=\{x\mapsto Ax+b : A\in L,\ b\in V\},
\]
因此 \(|M|=|L|\cdot 2^6=6\cdot64=384\)。

证明：任意 \(A\in L,b\in V\)，\(\tau_b\circ A=(A,b)\)（先 \(A\) 后平移），所以
\(\{A x+b\}\subseteq M\)；反之 \(M\) 中任意合成仍是线性部分在 \(L\)、平移在 \(V\) 的仿射映射，
故反向包含成立。计数得 384。`generated_affine_monoid` 与测试
`TestMiscImprovements.test_affine_monoid_generated` 把整个闭包枚举出来核对。

## Hodge toy 层：定义与一个小定理

这里把“弱可容许 filtered φ-模”按标准定义实现了两个可计算的特例。它们只覆盖 toy 范围。

### 约定

- 设 \(K_0\) 是 \(p\) 进域，\(\varphi\) 是 \(\sigma\)-半线性的双射，\(D\) 是有限维 \(K_0\)-空间；
  \(D_K=D\otimes_{K_0}K\) 带一个下降滤过 \(\mathrm{Fil}^\bullet\)。
- 定义
  \[
  t_H(D')=\sum_{i\in\mathbb Z} i\dim_K \mathrm{gr}^i(D'_K),
  \qquad
  t_N(D')=v_p\bigl(\det \varphi|_{D'}\bigr)
  \]
  （在 \(\varphi\)-稳定子对象上；对任意基，\(t_N\) 的定义与基无关）。
- **弱可容许**：对每个 \(\varphi\)-稳定子空间 \(D'\subseteq D\)，
  \(t_H(D')\le t_N(D')\)，且对 \(D'=D\) 取等号。

### 特例 A：\(K=K_0=\mathbb Q_p\)，对角 \(\varphi\)，特征值互异

`QpFilteredPhiModule` 处理：\(\varphi=\mathrm{diag}(c_1,\dots,c_n)\)，\(c_i\in\mathbb Q_p^\times\)，
且 \(c_i\) 两两不同（不要求斜率 \(s_i=v_p(c_i)\) 不同）；滤过是有理旗。

\(\varphi\) 是特征值互异的对角化算子；由拉格朗日插值，
任何 \(\varphi\)-稳定子空间是若干坐标子空间的直和。因此只需检查所有 \(2^n\) 个坐标子空间，
检查就是完备的。代码中的 `weakly_admissible()` 做的正是这件事。

**已证的小猜想（判定假设的放宽）。** 原来的实现要求斜率 \(v_p(c_i)\) 两两不同；
实际上只要特征值 \(c_i\) 两两不同就够。证明：对互异特征值 \(c_1,\dots,c_n\)，令
\(P_i(\varphi)=\prod_{j\ne i}(\varphi-c_j)/(c_i-c_j)\) 为到第 \(i\) 个特征线的投影；
任何 \(\varphi\)-稳定子空间 \(W\) 都在这些投影下稳定，故 \(W=\bigoplus_i (W\cap\mathbb Q_p e_i)\)。
于是 \(\varphi\)-稳定子空间仍恰为坐标子空间。测试见 `TestHodgeKernel` 里的
`diag(2,6)` 例子（斜率相同、特征值互异）。

### 特例 B：秩一、非分歧 2 进扩张

设 \(K/\mathbb Q_2\) 是 \(d\) 次非分歧扩张，\(K=K_0\)，\(\sigma\) 是 Frobenius，\(c\in K^\times\)。
令 \(D=K\)（秩一），
\[
\varphi(x)=c\,\sigma(x),\qquad
\mathrm{Fil}^w D=D,\ \mathrm{Fil}^{w+1}D=0.
\]

**定理.** \(D\) 弱可容许当且仅当 \(w=v_2(c)\)。

**证明.** 秩一 \(D\) 的 \(\varphi\)-稳定子空间只有 \(0\) 和 \(D\)。对 \(0\)，两边 \(t_H=t_N=0\)。
对 \(D\)，由定义
\[
t_H(D)=\sum_i i\dim \mathrm{gr}^i(D)=w,\qquad
t_N(D)=v_2(\det\varphi)=v_2(c)
\]
（\(\sigma\) 是 \(K\) 的自同构，作为半线性映射其行列式赋值为 0）。弱可容许要求对 \(D\) 取等号，
故 \(w=v_2(c)\)；此时不等式对 \(D\) 取等号，对 \(0\) 自动成立。证毕。

`RankOneUnramifiedFilteredPhiModule` 实现了这个判定：输入截模 \(2^k\) 的 \(c\) 与整数 \(w\)；
若 \(c=0\bmod 2^k\)，说明当前精度无法确定 \(v_2(c)\)，代码会报错而不会乱判。验证见
`TestHodgeKernel.test_rank_one_unramified`。

### 边界

- `QpFilteredPhiModule` 不是一般 filtered φ-模：\(\varphi\) 被限制为对角且特征值互异（斜率可以相同）；一般半线性（尤其分歧）\(\varphi\) 未实现。
- `RankOneUnramifiedFilteredPhiModule` 只处理秩一、一步滤过；它写的是 toy kernel，不是 Fontaine 的周期环。
- 没有实现 admissible 表示与 \(B_{cris},B_{dR}\) 周期比较；不要把 toy 检查说成 p 进 Hodge 理论的一般结论。

补充：`QpFilteredPhiModule.from_matrix` 现在接受在 \(\mathbb Q\) 上可对角化、特征值互异且全为有理数的矩阵：先求特征多项式、有理根和特征向量，把滤过基变换到特征基，再走同一个判定。特征值重复或非有理时明确报 `NotImplementedError`；它不是一般矩阵的弱可容许算法。

## 阿贝尔 / 有理高度层的小验证

- `UnitGroup(n)` 给出 \(U(n)\) 的循环因子分解。对 \(n=60\)：
  \[
  U(60)\cong U(4)\times U(3)\times U(5)\cong C_2\times C_2\times C_4,
  \]
  阶为 16，`dirichlet_characters(60)` 给出 16 个特征；特征值用精确指数 \(e^{2\pi i\,\mathrm{exponent}}\) 表示，测试验证了乘法同态与正交关系。
- 对非零有理数 \(x=a/b\)（既约），局部绝对值取 \(|x|_p=p^{-v_p(x)}\)、\(|x|_\infty=|x|\)。乘积公式
  \[
  \prod_v |x|_v = 1
  \]
  在 `product_formula(x)` 中精确验证。
- 标准高度 \(H(x)=\max(|a|,|b|)\)。恒等式
  \[
  H(x)=\prod_v \max(1,|x|_v)
  \]
  的证明：分子素因子处 \(|x|_p<1\)，分母素因子处 \(|x|_p>1\)，它们的乘积为 \(|b|\)；无穷位因子为 \(\max(1,|a|/b)\)，乘起来就是 \(\max(|a|,|b|)\)。代码 `height_via_places` 用 Fraction 精确核对，测试见 `TestAbelianAndAdelic`。
