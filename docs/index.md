# f2toy

**有限 F₂ 张量层 · 2 进算术 · 凸包代价 —— 一个可复算、无第三方运行依赖的 Python toy 工具包。**

[GitHub 仓库](https://github.com/l9i98672/f2toy) ·
[PyPI](https://pypi.org/project/f2toy/) ·
[变更记录](https://github.com/l9i98672/f2toy/blob/main/CHANGELOG.md) ·
[MIT 许可](https://github.com/l9i98672/f2toy/blob/main/LICENSE)

!!! warning "先读边界"

    f2toy 是**数学 toy / 教学与研究探索工具**，不是算术张量几何（ATG）的实现，也不声称与任何数论猜想或占卜有实质关系。
    Hodge 层只实现受限制的最小内核，周期环层只是截断的代数 toy，二者都不是一般理论。
    逐层说明见[数学层与 toy 边界](math/index.md)。

!!! info "视频介绍"

    B站视频：[大肥鱼制作｜一个零依赖的数学玩具箱 f2toy](https://www.bilibili.com/video/BV16pUozeE8x)。
    视频演示了有限域 GF(64)、2-adic 提升、自指和凸包价格四个小玩具。

## 它是什么

f2toy 把一组可计算的有限数学对象做成自包含的库和 CLI，所有结论都能用测试复算：

- **有限层**：$V=\mathbb F_2^d$ 上的线性/仿射映射、生成幺半群、不动点、线性方程；
- **域层**：$\mathbb F_{2^d}$、Frobenius、子域；
- **2 进层**：$(\mathbb Z/2^k)[x]/(f)$（非分歧 2 进扩张整数环的截断）及提升的 Frobenius；
- **Hodge toy 层**：两类受限制的 filtered φ-模弱可容许判定；
- **周期环 toy 层**：$\mathbb Q[t]/(t^N)$ 与有限 Laurent 多项式上的滤过、$C_2$ 作用和 toy Frobenius；
- **阿贝尔 / 分圆层**：单位群分解、Dirichlet 特征表、导子、本原特征；
- **有理 adéle / 高度层**：局部绝对值、乘积公式、标准高度 $H(x)=\max(|a|,|b|)$；
- **标签层**：$\mathbb Z/n\mathbb Z$ 与仿射映射（五行循环、60 环）；
- **代价层**：平面布局上的凸包共享标签定价；
- **软基础 / 自指 / 语义自指实验**：有限规则簿、有限参考图代价、经典二值 vs 强 Kleene 真值方程。

## 安装

需要 Python ≥ 3.10，运行库无第三方依赖：

```bash
python -m pip install f2toy
```

更多安装方式（源码可编辑安装、开发依赖、CLI 选项）见[安装](install.md)。

## 先跑一行

```python
from f2toy import GF2Field, LinearMap, normal_form

mu = LinearMap.mu(6)
print(mu.rank(), mu.fixed_point_count(), mu.kernel_basis())  # 4 2 [1, 32]
print(normal_form("rmmmmmm"))                               # mmm
print(GF2Field(6).mul(0b101101, 0b110011))                  # 35
```

完整示例（域层、2 进层、Hodge、周期环、自指、代价）见[快速开始](quickstart.md)。

## 文档地图

| 想做什么 | 去哪里 |
|---|---|
| 安装、CLI、验证安装 | [安装](install.md) |
| 照着可运行示例过一遍各层 | [快速开始](quickstart.md) |
| 搞清楚每层实现了什么、没实现什么 | [数学层与 toy 边界](math/index.md) |
| 查模块、公共导出与函数签名 | [API 与模块导览](api.md) |
| 看外部数值对照（OEIS、UNB） | [外部参考测试](external-reference.md) |
| 看 ATG 官方后续、中文读本、Lean 项目与同类 Python 工具 | [相关项目与外部阅读](related.md) |
| 参与开发、发布流程、构建文档站 | [贡献与发布](contributing.md) |

## 状态与名称

- 当前版本 **0.63.0**（`f2toy.__version__` 与 `pyproject.toml` 一致）；文档随仓库 `main` 分支更新。
- 项目原名 `f2net`；因公开名称撞车，自 0.23.0 起更名为 `f2toy`。名称与来源检查见
  [PROVENANCE.md](https://github.com/l9i98672/f2toy/blob/main/PROVENANCE.md)。
- 仓库里另有几份详细长文，本站在相关页面给出链接：
  [AXIOMS.md](https://github.com/l9i98672/f2toy/blob/main/AXIOMS.md)、
  [NOTES.md](https://github.com/l9i98672/f2toy/blob/main/NOTES.md)、
  [CONJECTURES.md](https://github.com/l9i98672/f2toy/blob/main/CONJECTURES.md)、
  [PERIOD.md](https://github.com/l9i98672/f2toy/blob/main/PERIOD.md)、
  [SOFT.md](https://github.com/l9i98672/f2toy/blob/main/SOFT.md)、
  [SELFREF.md](https://github.com/l9i98672/f2toy/blob/main/SELFREF.md)、
  [TRUTH.md](https://github.com/l9i98672/f2toy/blob/main/TRUTH.md)。
- 形式化状态：Lean 4 + Mathlib 的 `lean/F2Toy.lean` 覆盖有限层核心（含幂等元、可逆元、仿射闭包），`lean/Frobenius.lean` 形式化 Frobenius 阶为 \(d\)、固定子域大小为 \(2^{\gcd(d,k)}\)，`lean/NumberTheory.lean` 提供 Fermat/Euler/Wilson/Euler 判据 5 个 Mathlib 包装入口，FrobeniusFixedField/FrobeniusFixedFieldK/QuadraticResidues/WilsonGeneral/WilsonTwo/WilsonComposite/FrobeniusNotInL/FrobeniusLift（共 499 个 theorem/lemma 声明（含辅助与证书检查器））；其余部分目前是手写证明 + 测试。Lean 有独立 `lean.yml` CI。
