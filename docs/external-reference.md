# 外部参考测试

`tests/test_external_reference.py` 用**离线快照**把 2026-12-17 查到的公开参考值嵌入为期望值，共 4 个测试。
测试**不联网、不执行外部代码**，只把外部数据当作期望值使用。

它是"实现算得对不对"的外部对照，不是对本项目数学主张的背书，也不构成任何数论猜想的证据。

## 核对了什么

| 测试 | 参考来源 | 核对范围 | 被检验的 API |
|---|---|---|---|
| `test_oeis_a000010_totient_prefix` | [OEIS A000010](https://oeis.org/A000010)（Euler φ）b-file | $n=1..60$ 的 60 项 | `totient(n)` |
| `test_oeis_a008683_mobius_prefix` | [OEIS A008683](https://oeis.org/A008683)（Möbius μ）b-file | $n=1..60$ 的 60 项 | `mobius(n)` |
| `test_oeis_a007431_primitive_dirichlet_character_counts` | [OEIS A007431](https://oeis.org/A007431)（模 $n$ 本原 Dirichlet 特征个数）b-file | $n=2..60$ 的 59 项 | `primitive_character_count(n)` |
| `test_unb_gf64_multiplication_vectors` | [UNB ECE4253 GF(2^m) 表，GF(64)，$P(x)=x^6+x+1$](http://www.ee.unb.ca/cgi-bin/tervo/galois3.pl?p=12&A=0) | 8 组乘法向量 + 模多项式断言 | `GF2Field(6).mul(a, b)`、`field.modulus` |

说明：

- 三个 OEIS 测试的期望值来自对应 b-file（测试文件头记录了 URL：`b000010.txt`、`b008683.txt`、`b007431.txt`），逐项相等比较。
- UNB 的 GF(64) 乘法测试核对的 8 组 $(a,b,a\cdot b)$ 为：
  `(2,32,3)`、`(3,3,5)`、`(3,20,60)`、`(4,4,16)`、`(4,32,6)`、`(5,5,17)`、`(5,31,32)`、`(6,6,20)`，
  并断言编码器使用的模多项式是 $x^6+x+1$（`0b1000011`）。
- 测试文件头还记录了 [docs.rs anyd 的 `gf.rs`](https://docs.rs/anyd/0.1.1/src/anyd/codes/maxicode/gf.rs.html) 作为 GF(64) 约定（$x^6+x+1$、生成元 2）的旁证；它不在 README 的四个来源列表里，也不是断言的数据来源。

## 怎么重跑

装好包（源码可编辑安装或普通安装；这 4 个测试不需要 dev extra）：

```bash
python -m unittest discover -s tests -p "test_external_reference.py" -v
```

或者运行整个测试套件（属性测试需要 dev extra 中的 `hypothesis`）：

```bash
python -m unittest discover -s tests -v
```

`python -m unittest tests.test_external_reference -v` 也可以，只要 `tests/` 在导入路径上（在仓库根目录通常成立）。
这 4 个测试不需要 dev extra；文档整理时本地复跑结果为 `Ran 4 tests ... OK`。

## 快照的局限

- **是快照，不是在线核对。** 参考值在 2026-12-17 抓取；之后 OEIS/UNB 页面若更新，测试不会自动跟随。要更新快照，必须重新核对来源并在提交说明里记录日期与 URL。
- **范围很小。** 只覆盖若干 OEIS 前缀与一个 GF(64) 乘法表；没有覆盖 Hodge、周期环、2 进提升、自指、代价等层，也不覆盖大参数。
- **参考数据不构成背书。** 这些页面只是公开数值表；它们的作者与机构没有审阅或认可 f2toy，外部数值一致也不证明关于算术张量几何或数论猜想的任何主张。

## 新增外部参考测试的约定

1. 把参考值直接写进测试文件（或仓库内的数据文件），保持离线、确定性、无网络、无外部代码执行。
2. 在测试文件头记录来源 URL、访问日期、具体表/版本，以及期望值如何取得。
3. 只把外部数据当期望值，不把它当作 API 的输入执行；测试失败信息应能定位到具体下标/子用例（可用 `subTest`）。
4. 若外部页面本身有约定（如多项式基、生成元、位序），把约定也断言下来（例如模多项式）。
5. 在 README（外部参考测试一节）与贡献说明中同步记录来源和范围。

相关：[贡献与发布](contributing.md)、[快速开始](quickstart.md#tests)。
