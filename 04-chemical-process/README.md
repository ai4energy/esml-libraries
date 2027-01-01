# 04-chemical-process · 化工过程与氢能合成模型库（开源社区版）

> 本文件由确定性导出流水线自动生成，严禁手工修改。

## 域概览

| 属性 | 值 |
|---|---|
| 域目录 | `04-chemical-process` |
| ESML 规范版本 | `v3.0.1` |
| 默认学科 | `chemical`（化学工程与工艺） |
| 开源社区组件数 | **3**（全部遵循 Apache-2.0 许可） |
| 验证任务总数 | **14** |

## 开源社区组件清单

| 组件标识（`component_id`） | 学科 | 任务数 | 变量数 | 运行档位 | 内置工质 | 物理方法依据 |
|---|---|---:|---:|---|---|---|
| `04-chemical-process/reactors/exothermic-cstr-thermal-runaway:ExothermicCstrJacketReactor` | 化学工程与工艺 | 4 | 41 | 本地社区内核 | 无（纯解析/常物性） | 连续搅拌釜式放热反应器（CSTR）Arrhenius 动力学、夹套传热能量平衡与 Van Heerden / Semenov 热稳定性判据 |
| `04-chemical-process/separations/binary-distillation-column-shortcut:BinaryDistillationShortcutColumn` | 化学工程与工艺 | 5 | 60 | 本地社区内核 | 无（纯解析/常物性） | Fenske-Underwood-Gilliland（FUG）二元精馏简捷设计方程与 Souders-Brown 泛塔气速边界 |
| `04-chemical-process/separations/binary-flash-separator:BinaryFlashDrum` | 化学工程与工艺 | 5 | 50 | 本地社区内核 | 无（纯解析/常物性） | Antoine 饱和蒸气压与 Raoult 理想汽液相平衡（Rachford-Rice 闪蒸方程）及 Kirchhoff 焓衡算 |

## 历史标识兼容映射（`replaces`）

| 当前 `component_id` | 历史替代标识 |
|---|---|
| `04-chemical-process/reactors/exothermic-cstr-thermal-runaway:ExothermicCstrJacketReactor` | `04-chemical-hydrogen/reactors/exothermic-cstr-thermal-runaway:ExothermicCstrJacketReactor` |
| `04-chemical-process/separations/binary-distillation-column-shortcut:BinaryDistillationShortcutColumn` | `04-chemical-hydrogen/separations/binary-distillation-column-shortcut:BinaryDistillationShortcutColumn` |
| `04-chemical-process/separations/binary-flash-separator:BinaryFlashDrum` | `04-chemical-hydrogen/separations/binary-flash-separator:BinaryFlashDrum` |

> **商业版扩展说明**：本域另含面向工业生产的商业旗舰组件与大规模求解支持，如需授权或 `.esmlx` 交付包请联系 `mingtao@xjtu.edu.cn`。

---

返回 [总库概览](../README.md) · [开源协议](../LICENSE) · [运行库许可](../RUNTIME_LICENSE.md)
