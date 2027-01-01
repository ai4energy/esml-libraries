# 01-power-grid · 电力系统与电磁暂态模型库（开源社区版）

> 本文件由确定性导出流水线自动生成，严禁手工修改。

## 域概览

| 属性 | 值 |
|---|---|
| 域目录 | `01-power-grid` |
| ESML 规范版本 | `v3.0.1` |
| 默认学科 | `electric`（电气工程（电力）） |
| 开源社区组件数 | **3**（全部遵循 Apache-2.0 许可） |
| 验证任务总数 | **14** |

## 开源社区组件清单

| 组件标识（`component_id`） | 学科 | 任务数 | 变量数 | 运行档位 | 内置工质 | 物理方法依据 |
|---|---|---:|---:|---|---|---|
| `01-power-grid/components/facts-svc-reactive-control:SvcVoltageDroopController` | 电气工程（电力） | 6 | 65 | 本地社区内核 | 无（纯解析/常物性） | IEEE Std 1031 静止无功补偿器（TCR+FC）交流非线性潮流与电压-无功下垂控制特性 |
| `01-power-grid/components/three-bus-ac-powerflow:ThreeBusACPowerFlow` | 电气工程（电力） | 4 | 47 | 本地社区内核 | 无（纯解析/常物性） | 极坐标节点功率方程与基尔霍夫交流潮流守恒（电力系统分析经典教材） |
| `01-power-grid/dynamics/smib-swing-eac-cct:SMIBSwingGenerator` | 电气工程（电力） | 4 | 81 | 本地社区内核 | 无（纯解析/常物性） | 单机无穷大母线二阶经典摇摆方程、等面积定则（EAC）与势能边界面（PEBS）暂态稳定分析方法 |

> **商业版扩展说明**：本域另含面向工业生产的商业旗舰组件与大规模求解支持，如需授权或 `.esmlx` 交付包请联系 `mingtao@xjtu.edu.cn`。

---

返回 [总库概览](../README.md) · [开源协议](../LICENSE) · [运行库许可](../RUNTIME_LICENSE.md)
