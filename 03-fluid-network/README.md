# 03-fluid-network · 流体输配与管网水力模型库（开源社区版）

> 本文件由确定性导出流水线自动生成，严禁手工修改。

## 域概览

| 属性 | 值 |
|---|---|
| 域目录 | `03-fluid-network` |
| ESML 规范版本 | `v3.0.1` |
| 默认学科 | `core`（跨学科底座） |
| 开源社区组件数 | **5**（全部遵循 Apache-2.0 许可） |
| 验证任务总数 | **23** |

## 开源社区组件清单

| 组件标识（`component_id`） | 学科 | 任务数 | 变量数 | 运行档位 | 内置工质 | 物理方法依据 |
|---|---|---:|---:|---|---|---|
| `03-fluid-network/components/centrifugal-pump-darcy-pipe-loop:CentrifugalPumpDarcyLoop` | 跨学科底座 | 3 | 43 | 本地社区内核 | 无（纯解析/常物性） | 离心泵水力特性曲线、Haaland 显式摩阻系数与并联管网基尔霍夫水力节点平衡 |
| `03-fluid-network/components/centrifugal-pump-npsh-cavitation:CentrifugalPumpNpshUnit` | 跨学科底座 | 5 | 45 | 本地社区内核 | `water` | 离心泵转速相似律、有效/必需汽蚀余量（NPSHa/NPSHr）校核与 IAPWS-IF97 饱和蒸气压物性 |
| `03-fluid-network/components/check-valve:UnidirectionalCheckValve` | 跨学科底座 | 5 | 28 | 本地社区内核 | 无（纯解析/常物性） | 单向止回阀孔口压降-流量方程、开启死区密封与机械耗散平衡 |
| `03-fluid-network/components/fluid-component-control-valve:CompressibleControlValve` | 跨学科底座 | 5 | 65 | 本地社区内核 | `water` | IEC 60534-2-1 可压缩流体调节阀 Cv/Kv 壅塞流计算方法与 IAPWS-IF97 蒸汽热物性 |
| `03-fluid-network/components/standard-pipe-darcy-hw:StandardPressurePipe` | 跨学科底座 | 5 | 39 | 本地社区内核 | `water` | Darcy-Weisbach 沿程摩阻公式、Hazen-Williams 经验水力公式与 IAPWS-IF97 清水密度物性 |

> **商业版扩展说明**：本域另含面向工业生产的商业旗舰组件与大规模求解支持，如需授权或 `.esmlx` 交付包请联系 `mingtao@xjtu.edu.cn`。

---

返回 [总库概览](../README.md) · [开源协议](../LICENSE) · [运行库许可](../RUNTIME_LICENSE.md)
