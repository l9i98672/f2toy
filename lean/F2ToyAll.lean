import F2Toy
import Frobenius
import NumberTheory
import FrobeniusFixedField
import QuadraticResidues
import WilsonGeneral
import WilsonTwo
import FrobeniusNotInL
import WilsonComposite
import FrobeniusFixedFieldK
import FrobeniusLift
import FrobeniusLiftMembership
import GenericCertificates
import PrimitiveRoots
import QuadraticCharacterSums
import SetCost
import TuringCost

/-!
# `F2ToyAll` — 统一入口

导入 `lean/` 下 17 个核心数学模块，作为整包形式化结果的单一入口。
去重后部分模块会 import 依赖（如 `FrobeniusNotInL` → `F2Toy`），但在
`F2Toy`、`FrobeniusLift`、`FrobeniusNotInL` 等命名空间中兼容共存。
详见仓库根目录的 `LEAN_MODULE_MAP.md`。
-/
