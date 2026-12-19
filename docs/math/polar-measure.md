# 极坐标径向代价测度

这是一个受 ATG“共享标签价格”启发的辅助构造，不是 ATG 的原始张量价格，也不声称是 Shannon 信息量。

## 定义

设极坐标曲线

\[
r=r(\theta)\ge0,\qquad \theta\in[\theta_{\min},\theta_{\max}],
\]

标签有 \(q\) 个可能取值，令 \(b=\log_2 q\)。对每个角 \(\theta\)：

\[
p_O(\theta)=r(\theta)b,\qquad
p_C(\theta)=\pi r(\theta)b.
\]

在角度区间上取测度 \(\nu\)，定义向量值测度

\[
\mu(E)=
\left(
\int_E p_O(\theta)\,d\nu(\theta),\
\int_E p_C(\theta)\,d\nu(\theta)
\right).
\]

其中 \(p_O\) 是点与原点的代价，\(p_C\) 是以原点为圆心的同心圆的代价。对同一个标签大小始终有 \(p_C=\pi p_O\)，因此两个分量成比例，并非两个独立的信息方向。

**注意：** \(p_O,p_C\) 始终是**关于角 \(\theta\) 的密度**（每单位 \(d\theta\)），与 `measure` 的选择无关；`point_density`、`circle_density`、`vector_density` 返回的也是角密度。弧长权重只由测度方法（`*_measure` / `*_total`）施加。

### 角测度（默认，`measure="angle"`）

- `normalized=True`：\(d\nu=d\theta/(\theta_{\max}-\theta_{\min})\)，即除以角度区间长度；
- `normalized=False`：\(d\nu=d\theta\)。

这与 0.34.0 的行为一致；角度模式不计算 \(r'\)，也不额外调用 `arc_length_density`。

### 弧长测度（`measure="arc_length"`）

曲线的弧长元为

\[
ds=\sqrt{r(\theta)^2+r'(\theta)^2}\,d\theta,\qquad r'(\theta)=\frac{dr}{d\theta}.
\]

- `normalized=False`（raw）：\(d\nu=ds\)，即

\[
\mu_{\mathrm{raw}}(E)=
\left(
\int_E p_O(\theta)\sqrt{r^2+r'^2}\,d\theta,\
\int_E p_C(\theta)\sqrt{r^2+r'^2}\,d\theta
\right).
\]

- `normalized=True`：\(d\nu=ds/L\)，其中

\[
L=\int_{\theta_{\min}}^{\theta_{\max}}\sqrt{r^2+r'^2}\,d\theta
\]

是**整个定义域**上曲线的总弧长，因此

\[
\mu_{\mathrm{norm}}(E)=
\frac{1}{L}
\left(
\int_E p_O\,ds,\
\int_E p_C\,ds
\right).
\]

对 \(b=1\)，`point_total()` 就是 \(r\) 关于弧长的加权平均：对单位圆它等于 1，对焦点在原点的椭圆 \(r=a(1-e^2)/(1+e\cos\theta)\) 它等于半长轴 \(a\)。

⚠️ 归一化因子始终是**全定义域**的总弧长 \(L\)，不是子区间 \([a,b]\) 上的弧长。因此子区间上的归一化值一般不等于“子区间 raw 值 / 子区间弧长”。`point_measure(a, b)` 的分子只积 \([a,b]\)，分母仍是 \(L\)；`normalized=False` 时没有分母。`arc_length(a=None, b=None)` 始终返回 raw 弧长，不受 `normalized` 和 `measure` 影响。

### \(r'\) 的来源

1. **推荐：显式传入 `radial_prime`**（可调用对象，接收 \(\theta\)，返回 \(r'(\theta)\)）。它只在 `measure="arc_length"` 时允许非 `None`；显式传入时不做数值微分，精度取决于调用者提供的函数。
2. **未传入时使用四阶有限差分**（仅弧长模式）：
   - 步长 \(h=(\theta_{\max}-\theta_{\min})\times10^{-4}\)；
   - 内部点用五点中心差分

     \[
     r'(\theta)\approx
     \frac{r(\theta-2h)-8r(\theta-h)+8r(\theta+h)-r(\theta+2h)}{12h};
     \]

   - 靠近左右端点、中心模板会越出定义域的点，改用五点单边差分（前向/后向），所有取值都留在 \([\theta_{\min},\theta_{\max}]\) 内；
   - 截断误差 \(O(h^4)\)，舍入误差 \(O(\varepsilon/h)\)；对典型光滑曲线（圆、椭圆、心形线、\(r=\theta\)），测试中与解析导数的积分结果相差约 \(10^{-11}\) 量级。它不是符号微分，也不做精度认证；对不光滑、导数奇异或要求解析精度的曲线请传 `radial_prime`。
   - 有限差分每个求值点都要多调用几次 `radial`（经 `radius` 做定义域与非负性校验），所以弧长模式计算量高于角度模式；总弧长 \(L\) 在第一次需要归一化（或调用 `arc_length()`）时计算一次并缓存。

`radial_derivative(theta)` 返回实际使用的 \(r'(\theta)\)（显式值或数值近似），`arc_length_density(theta)` 返回 \(\sqrt{r^2+r'^2}\)。

## 用法

```python
import math
from f2toy import PolarCostMeasure

# 1 bit 的单位圆（角度测度，默认）
unit = PolarCostMeasure(lambda t: 1.0, 0.0, 2 * math.pi)
unit.vector_total()       # 归一化：近似 (1.0, pi)

# 焦点在原点、e=0.6、a=1 的椭圆（角度测度）
e, a = 0.6, 1.0
ell = a * (1 - e * e)
ellipse = PolarCostMeasure(
    lambda t: ell / (1 + e * math.cos(t)), 0.0, 2 * math.pi
)
ellipse.point_total()     # 半短轴 b = 0.8

# 单位圆的弧长测度：总弧长 2*pi；r' = 0 可显式给出，也可省略走数值差分
arc_unit = PolarCostMeasure(
    lambda t: 1.0, 0.0, 2 * math.pi,
    measure="arc_length",
    radial_prime=lambda t: 0.0,
)
arc_unit.arc_length()                          # 2*pi
arc_unit.point_total()                         # 1.0（弧长平均半径）
arc_unit.point_measure(0.0, math.pi / 2)       # 1/4（分母是总弧长 L）

# raw 弧长：不做归一化
raw_arc = PolarCostMeasure(
    lambda t: 1.0, 0.0, 2 * math.pi,
    measure="arc_length", normalized=False,
)
raw_arc.point_total()     # 2*pi
```

## 经典结果

角度测度（默认）：

- 单位圆：1 bit 的归一化向量测度是 \((1,\pi)\)。
- 过原点的圆 \(r=2a\cos\theta\)：平均点代价 \(4a/\pi\)，平均圆代价 \(4a\)。
- 焦点在原点的椭圆 \(r=a(1-e^2)/(1+e\cos\theta)\)：平均点代价 \(b=a\sqrt{1-e^2}\)，平均圆代价 \(\pi b\)。
- 心形线 \(r=1+\cos\theta\)：平均向量为 \((1,\pi)\)。
- 抛物线/双曲线的完整无限分支：\(r(\theta)\) 在端点发散，积分发散，只有截取有限弧段才有限。

弧长测度（1 bit）：

- 半径 \(R\) 的圆：\(L=2\pi R\)；`normalized=True` 时 `point_total() = R`、`circle_total() = πR`；`normalized=False` 时分别为 \(2\pi R^2\)、\(2\pi^2R^2\)。
- 过原点的圆 \(r=2a\cos\theta\)（\(\theta\in[-\pi/2,\pi/2]\)）：\(ds=2a\,d\theta\)，\(L=2\pi a\)，raw `point_total()` 为 \(8a^2\)，归一化 `point_total() = 4a/\pi`，`circle_total() = 4a`。
- 阿基米德螺线 \(r=\theta\)（\(\theta\in[0,T]\)）：\(L=\frac12\left(T\sqrt{T^2+1}+\operatorname{arsinh}T\right)\)，raw \(\int r\,ds=\frac13\left((T^2+1)^{3/2}-1\right)\)。
- 心形线 \(r=1+\cos\theta\)：\(L=8\)，raw `point_total()` \(=\int r\,ds=32/3\)，归一化 `point_total()` \(=4/3\)。
- 焦点在原点的椭圆（半长轴 \(a\)、半短轴 \(b\)、\(e=\sqrt{1-b^2/a^2}\)）：归一化 `point_total()` \(=a\)（弧长平均的焦半径等于半长轴），与角度测度的 \(b\) 不同；\(e=0.6,a=1\) 时 \(L\approx5.6723335778\)。
- 抛物线/双曲线无限分支的弧长同样发散；弧长模式下端点附近的数值导数也可能很大，需截取有限弧段或显式给出 `radial_prime`。

## 平均半径与面积

对 \(r(\theta)\ge0\) 的星形区域，面积为

\[
A=\frac12\int_0^{2\pi}r(\theta)^2\,d\theta.
\]

在**角度测度**下，1 bit 归一化点代价就是平均半径

\[
\bar p_O=\frac1{2\pi}\int_0^{2\pi}r(\theta)\,d\theta.
\]

由 Cauchy–Schwarz，

\[
\bar p_O^2\le \frac{A}{\pi},
\]

等号当且仅当 \(r\) 是常数（以原点为圆心的圆）。椭圆 \(r=a(1-e^2)/(1+e\cos\theta)\) 的角度平均点代价是半短轴 \(b=a\sqrt{1-e^2}\)。

在弧长测度下上述面积不等式不适用；`point_total()` 是弧长加权的平均半径。例如单位圆仍为 1，但椭圆的弧长平均半径为半长轴 \(a\)，不是 \(b\)。

## 边界

- 实现的是**一维角度参数区间上的向量值测度**：角度测度（归一化或 raw）与由曲线 \(r(\theta)\) 诱导的弧长测度（归一化或 raw）。没有实现按半径推前、多个独立标签、一般二维点集或参数化曲线的其他测度。
- 半径必须有限且非负；定义域外的 \(\theta\)、非有限的积分端点、\(a>b\) 都会抛 `ValueError`。`theta_min`、`theta_max` 必须有限且 `theta_min < theta_max`。
- `measure` 只接受 `"angle"`（默认）或 `"arc_length"`，其他值抛 `ValueError`。
- `radial_prime` 必须是可调用对象或 `None`（否则抛 `TypeError`）；在 `measure="angle"` 时传入非 `None` 的 `radial_prime` 会抛 `ValueError`（避免误以为已启用弧长）。
- 显式 `radial_prime` 返回非有限值会抛 `ValueError`；它可以是负数（半径下降的曲线），只要有限。数值差分在定义域内取值，任一取值不合法（如负半径）同样抛 `ValueError`。
- `normalized=True` 的弧长模式下，如果全定义域总弧长 \(L=0\)（例如恒为 0 的半径），归一化无定义，抛 `ValueError`；`normalized=False` 时返回 0。空区间 \([a,a]\) 的测度恒为 0。
- 积分使用标准库数值 Simpson 法（默认 1024 个区间；经典光滑曲线误差约 \(10^{-12}\) 量级），可通过 `quadrature_n` 调整；这不是符号积分器。弧长模式的 \(r'\) 是有限差分近似（除非传入 `radial_prime`），误差分析见上。
- 不同 \(\theta\) 可能产生同一点的同一个圆；按不同圆计数需要推前测度，本模块不自动处理。

测试见 `tests/test_polar_measure.py`。
