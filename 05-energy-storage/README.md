# 05-energy-storage · 电化学与热力学储能模型库（开源社区版）

> 本文件由确定性导出流水线自动生成，严禁手工修改。

## 域概览

| 属性 | 值 |
|---|---|
| 域目录 | `05-energy-storage` |
| ESML 规范版本 | `v3.0.1` |
| 默认学科 | `energy`（能源与动力工程） |
| 开源社区组件数 | **2**（全部遵循 Apache-2.0 许可） |
| 验证任务总数 | **8** |

## 开源社区组件清单

| 组件标识（`component_id`） | 学科 | 任务数 | 变量数 | 运行档位 | 内置工质 | 物理方法依据 |
|---|---|---:|---:|---|---|---|
| `05-energy-storage/systems/pumped-hydro-hydraulic-cycle:ReversiblePumpTurbineUnit` | 能源与动力工程 | 4 | 61 | 本地社区内核 | 无（纯解析/常物性） | 抽水蓄能电站压力钢管 Darcy-Weisbach 水力损失与可逆水泵水轮机双向机电能量转换方程 |
| `05-energy-storage/thermal/sensible-thermal-storage:SensibleThermalTank` | 能源与动力工程 | 4 | 55 | 本地社区内核 | 无（纯解析/常物性） | 承压显热储热罐（TES）集中参数能量守恒微分方程与热边界光滑限幅模型 |

> **商业版扩展说明**：本域另含面向工业生产的商业旗舰组件与大规模求解支持，如需授权或 `.esmlx` 交付包请联系 `mingtao@xjtu.edu.cn`。

---

返回 [总库概览](../README.md) · [开源协议](../LICENSE) · [运行库许可](../RUNTIME_LICENSE.md)
