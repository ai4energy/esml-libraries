# 09-control-automation · 工业控制与自动化策略库（开源社区版）

> 本文件由确定性导出流水线自动生成，严禁手工修改。

## 域概览

| 属性 | 值 |
|---|---|
| 域目录 | `09-control-automation` |
| ESML 规范版本 | `v3.0.1` |
| 默认学科 | `core`（跨学科底座） |
| 开源社区组件数 | **4**（全部遵循 Apache-2.0 许可） |
| 验证任务总数 | **14** |

## 开源社区组件清单

| 组件标识（`component_id`） | 学科 | 任务数 | 变量数 | 运行档位 | 内置工质 | 物理方法依据 |
|---|---|---:|---:|---|---|---|
| `09-control-automation/blocks/feedforward-ratio-controller:FeedforwardRatioControlLoop` | 跨学科底座 | 4 | 46 | 本地社区内核 | 无（纯解析/常物性） | 工业前馈-比值复合控制、抗饱和 PI 微调、执行器速率限幅与混合母管组分质量守恒（过程控制经典教材） |
| `09-control-automation/blocks/pid-antiwindup-fopdt-loop:PidAntiWindupThermalLoop` | 跨学科底座 | 3 | 25 | 本地社区内核 | 无（纯解析/常物性） | 反计算抗积分饱和 PI 控制与一阶热容惯性对象（FOPDT）热力学第一定律闭环模型 |
| `09-control-automation/blocks/smith-predictor-deadtime-controller:SmithPredictorDeadtimeUnit` | 跨学科底座 | 4 | 34 | 本地社区内核 | 无（纯解析/常物性） | 大纯滞后过程 Smith 预估器与 Padé(2,2) 滞后状态空间近似抗饱和鲁棒控制模型 |
| `09-control-automation/blocks/split-range-override-selector:SplitRangeOverridePressureLoop` | 跨学科底座 | 3 | 31 | 本地社区内核 | 无（纯解析/常物性） | 分程双阀（氮封补气/放空泄压）与防超压高选无扰超驰控制（外部反馈抗饱和）压力缓冲罐模型 |

> **商业版扩展说明**：本域另含面向工业生产的商业旗舰组件与大规模求解支持，如需授权或 `.esmlx` 交付包请联系 `mingtao@xjtu.edu.cn`。

---

返回 [总库概览](../README.md) · [开源协议](../LICENSE) · [运行库许可](../RUNTIME_LICENSE.md)
