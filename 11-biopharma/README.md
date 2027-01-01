# 11-biopharma · 生物制药过程与无菌工艺标准库（开源社区版）

> 本文件由确定性导出流水线自动生成，严禁手工修改。

## 域概览

| 属性 | 值 |
|---|---|
| 域目录 | `11-biopharma` |
| ESML 规范版本 | `v3.0.1` |
| 默认学科 | `biopharma`（生物制药工程） |
| 开源社区组件数 | **2**（全部遵循 Apache-2.0 许可） |
| 验证任务总数 | **7** |

## 开源社区组件清单

| 组件标识（`component_id`） | 学科 | 任务数 | 变量数 | 运行档位 | 内置工质 | 物理方法依据 |
|---|---|---:|---:|---|---|---|
| `11-biopharma/sterilization/sip-thermal-sterilization:SipSterilizationVessel` | 生物制药工程 | 3 | 37 | 本地社区内核 | `water` | PDA TR1 湿热灭菌原理、双集总热容传热能量平衡、F0 微生物致死率积分与 IAPWS-IF97 饱和蒸汽物性 |
| `11-biopharma/upstream/fedbatch-fermenter:FedBatchFermenter` | 生物制药工程 | 4 | 74 | 本地社区内核 | 无（纯解析/常物性） | 大肠杆菌补料分批发酵 Monod 生长与基质代谢动力学、气液氧传质闭合及夹套 PI 控温热平衡（生化工程经典教材） |

> **商业版扩展说明**：本域另含面向工业生产的商业旗舰组件与大规模求解支持，如需授权或 `.esmlx` 交付包请联系 `mingtao@xjtu.edu.cn`。

---

返回 [总库概览](../README.md) · [开源协议](../LICENSE) · [运行库许可](../RUNTIME_LICENSE.md)
