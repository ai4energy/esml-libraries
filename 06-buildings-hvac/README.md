# 06-buildings-hvac · 建筑暖通与冷热站模型库（开源社区版）

> 本文件由确定性导出流水线自动生成，严禁手工修改。

## 域概览

| 属性 | 值 |
|---|---|
| 域目录 | `06-buildings-hvac` |
| ESML 规范版本 | `v3.0.1` |
| 默认学科 | `hvac`（暖通空调） |
| 开源社区组件数 | **4**（全部遵循 Apache-2.0 许可） |
| 验证任务总数 | **21** |

## 开源社区组件清单

| 组件标识（`component_id`） | 学科 | 任务数 | 变量数 | 运行档位 | 内置工质 | 物理方法依据 |
|---|---|---:|---:|---|---|---|
| `06-buildings-hvac/hvac/building-5r1c-dynamic-tasks:Building5R1CDynamicHP` | 暖通空调 | 4 | 69 | 本地社区内核 | 无（纯解析/常物性） | ISO 13790:2008 附录 C 完整 5R1C 建筑动态热网络模型与空气源热泵 PI 闭环供暖控制 |
| `06-buildings-hvac/hvac/electric-eir:ElectricEirChiller` | 暖通空调 | 6 | 41 | 本地社区内核 | 无（纯解析/常物性） | DOE-2 通用双二次 CapFT/EIRFT 与二次 EIRFPLR 冷水机组三曲线回归形式（方案估算样本系数） |
| `06-buildings-hvac/hvac/erv-fresh-air-heat-recovery:EnthalpyRecoveryVentilator` | 暖通空调 | 6 | 93 | 本地社区内核 | 无（纯解析/常物性） | ASHRAE Standard 84 能量回收效能法、ASHRAE Standard 62.1 室内 CO2 通风稀释与 Magnus-Tetens 湿空气物性 |
| `06-buildings-hvac/hvac/stratified-thermal-storage-tank:StratifiedHotWaterTank` | 暖通空调 | 5 | 71 | 本地社区内核 | 无（纯解析/常物性） | EN 12977-3 / ASHRAE 温度分层蓄热水箱 5 层等质量水平离散能量守恒模型 |

> **商业版扩展说明**：本域另含面向工业生产的商业旗舰组件与大规模求解支持，如需授权或 `.esmlx` 交付包请联系 `mingtao@xjtu.edu.cn`。

---

返回 [总库概览](../README.md) · [开源协议](../LICENSE) · [运行库许可](../RUNTIME_LICENSE.md)
