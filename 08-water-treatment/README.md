# 08-water-treatment · 水处理与膜分离动力学库（开源社区版）

> 本文件由确定性导出流水线自动生成，严禁手工修改。

## 域概览

| 属性 | 值 |
|---|---|
| 域目录 | `08-water-treatment` |
| ESML 规范版本 | `v3.0.1` |
| 默认学科 | `water`（水处理工程） |
| 开源社区组件数 | **6**（全部遵循 Apache-2.0 许可） |
| 验证任务总数 | **26** |

## 开源社区组件清单

| 组件标识（`component_id`） | 学科 | 任务数 | 变量数 | 运行档位 | 内置工质 | 物理方法依据 |
|---|---|---:|---:|---|---|---|
| `08-water-treatment/membranes/ro-membrane-desalination:RoMembraneModule` | 水处理工程 | 6 | 53 | 本地社区内核 | 无（纯解析/常物性） | 反渗透（RO）膜溶解-扩散传质方程、水温修正系数（TCF）、浓差极化与最小分离功热力学第二定律校核 |
| `08-water-treatment/plants/aeration-basin-asm-do:ActivatedSludgeAerationBasin` | 水处理工程 | 3 | 32 | 本地社区内核 | 无（纯解析/常物性） | IWA ASM1 活性污泥好氧 COD 降解与氨氮硝化动力学及溶解氧（DO）闭环曝气控制 |
| `08-water-treatment/plants/chemical-phosphorus-precipitation:ChemicalPhosphorusPrecipitationUnit` | 水处理工程 | 5 | 45 | 本地社区内核 | 无（纯解析/常物性） | 三氯化铁（FeCl3）化学除磷化学计量、3 eq/mol 碱度衡算与化学污泥产率稳态模型 |
| `08-water-treatment/plants/secondary-clarifier-takacs:SecondaryClarifierTakacs5Layer` | 水处理工程 | 4 | 81 | 本地社区内核 | 无（纯解析/常物性） | IWA BSM1 口径 Takacs 双指数沉降通量 5 层二沉池固体质量守恒动力学模型 |
| `08-water-treatment/plants/sludge-dewatering-centrifuge:SludgeDewateringCentrifugeUnit` | 水处理工程 | 3 | 40 | 本地社区内核 | 无（纯解析/常物性） | 卧螺离心机 Ambler Sigma 沉降因子、PAM 絮凝固体回收与湿泥/干固质量双守恒模型 |
| `08-water-treatment/plants/uv-chlorine-disinfection-ct:UvChlorineDisinfectionUnit` | 水处理工程 | 5 | 64 | 本地社区内核 | 无（纯解析/常物性） | 紫外 UV-C 剂量响应与次氯酸钠折点加氯/氯胺 CT 双屏障消毒对数灭活率（LRV）及副产物控制模型 |

## 历史标识兼容映射（`replaces`）

| 当前 `component_id` | 历史替代标识 |
|---|---|
| `08-water-treatment/membranes/ro-membrane-desalination:RoMembraneModule` | `08-wastewater/membranes/ro-membrane-desalination:RoMembraneModule` |
| `08-water-treatment/plants/aeration-basin-asm-do:ActivatedSludgeAerationBasin` | `08-wastewater/plants/aeration-basin-asm-do:ActivatedSludgeAerationBasin` |
| `08-water-treatment/plants/chemical-phosphorus-precipitation:ChemicalPhosphorusPrecipitationUnit` | `08-wastewater/plants/chemical-phosphorus-precipitation:ChemicalPhosphorusPrecipitationUnit` |
| `08-water-treatment/plants/secondary-clarifier-takacs:SecondaryClarifierTakacs5Layer` | `08-wastewater/plants/secondary-clarifier-takacs:SecondaryClarifierTakacs5Layer` |
| `08-water-treatment/plants/sludge-dewatering-centrifuge:SludgeDewateringCentrifugeUnit` | `08-wastewater/plants/sludge-dewatering-centrifuge:SludgeDewateringCentrifugeUnit` |
| `08-water-treatment/plants/uv-chlorine-disinfection-ct:UvChlorineDisinfectionUnit` | `08-wastewater/plants/uv-chlorine-disinfection-ct:UvChlorineDisinfectionUnit` |

> **商业版扩展说明**：本域另含面向工业生产的商业旗舰组件与大规模求解支持，如需授权或 `.esmlx` 交付包请联系 `mingtao@xjtu.edu.cn`。

---

返回 [总库概览](../README.md) · [开源协议](../LICENSE) · [运行库许可](../RUNTIME_LICENSE.md)
