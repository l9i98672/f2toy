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

在角度区间上取归一化角测度 \(\nu\)（或关闭 `normalized` 使用原始 \(d\theta\)），定义向量值测度

\[
\mu(E)=
\left(
\int_E p_O(\theta)\,d\nu(\theta),\
\int_E p_C(\theta)\,d\nu(\theta)
\right).
\]

其中 \(p_O\) 是点与原点的代价，\(p_C\) 是以原点为圆心的同心圆的代价。对同一个标签大小始终有 \(p_C=\pi p_O\)，因此两个分量成比例，并非两个独立的信息方向。

## 用法

```python
import math
from f2toy import PolarCostMeasure

# 1 bit 的单位圆
unit = PolarCostMeasure(lambda t: 1.0, 0.0, 2 * math.pi)
unit.vector_total()       # 归一化：近似 (1.0, pi)

# 焦点在原点、e=0.6、a=1 的椭圆
e, a = 0.6, 1.0
ell = a * (1 - e * e)
ellipse = PolarCostMeasure(
    lambda t: ell / (1 + e * math.cos(t)), 0.0, 2 * math.pi
)
ellipse.point_total()     # 半短轴 b = 0.8
```

## 经典结果

- 单位圆：1 bit 的归一化向量测度是 \((1,\pi)\)。
- 过原点的圆 \(r=2a\cos\theta\)：平均点代价 \(4a/\pi\)，平均圆代价 \(4a\)。
- 焦点在原点的椭圆 \(r=a(1-e^2)/(1+e\cos\theta)\)：平均点代价 \(b=a\sqrt{1-e^2}\)，平均圆代价 \(\pi b\)。
- 心形线 \(r=1+\cos\theta\)：平均向量为 \((1,\pi)\)。
- 抛物线/双曲线的完整无限分支：\(r(\theta)\) 在端点发散，积分发散，只有截取有限弧段才有限。

## 平均半径与面积

对 \(r(\theta)\ge0\) 的星形区域，面积为

\[
A=\frac12\int_0^{2\pi}r(\theta)^2\,d\theta.
\]

1 bit 归一化点代价就是平均半径

\[
\bar p_O=\frac1{2\pi}\int_0^{2\pi}r(\theta)\,d\theta.
\]

由 Cauchy–Schwarz，

\[
\bar p_O^2\le \frac{A}{\pi},
\]

等号当且仅当 \(r\) 是常数（以原点为圆心的圆）。椭圆 \(r=a(1-e^2)/(1+e\cos\theta)\) 的平均点代价是半短轴 \(b=a\sqrt{1-e^2}\)。

## 边界

- 目前实现的是**角度区间上的向量值测度**；没有实现弧长测度、按半径推前、多个独立标签或一般二维点集。
- 半径必须有限且非负；定义域外调用会抛 `ValueError`。
- 积分使用标准库数值 Simpson 法（默认 1024 个区间；经典光滑曲线误差约 \(10^{-12}\) 量级），可通过 `quadrature_n` 调整；这不是符号积分器。
- 不同 \(\theta\) 可能产生同一点的同一个圆；按不同圆计数需要推前测度，本模块不自动处理。

测试见 `tests/test_polar_measure.py`。
