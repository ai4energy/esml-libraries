# 10-multi-energy · 多能互补与园区综合能源库（开源社区版）

> 本文件由确定性导出流水线自动生成，严禁手工修改。

## 域概览

| 属性 | 值 |
|---|---|
| 域目录 | `10-multi-energy` |
| ESML 规范版本 | `v3.0.1` |
| 默认学科 | `energy`（能源与动力工程） |
| 开源社区组件数 | **3**（全部遵循 Apache-2.0 许可） |
| 验证任务总数 | **13** |

## 开源社区组件清单

| 组件标识（`component_id`） | 学科 | 任务数 | 变量数 | 运行档位 | 内置工质 | 物理方法依据 |
|---|---|---:|---:|---|---|---|
| `10-multi-energy/optimization/cchp-tri-generation-hub:CchpHubAuditor` | 能源与动力工程 | 4 | 65 | 本地社区内核 | 无（纯解析/常物性） | 园区冷热电三联供（CCHP）燃气轮机-余热锅炉-吸收式/电制冷机多能流耦合与一次能源节约率（PER）审计模型 |
| `10-multi-energy/renewable/pv-single-diode-kc200gt:SingleDiodePv200WModule` | 电气工程（电力） | 4 | 39 | 本地社区内核 | 无（纯解析/常物性） | Villalva (2009) 光伏组件五参数单二极管非线性等效电路方程与精确最大功率点（dP/dV=0）联立模型 |
| `10-multi-energy/renewable/wind-turbine-pitch-cp:WindTurbineAeroRotor` | 电气工程（电力） | 5 | 41 | 本地社区内核 | 无（纯解析/常物性） | IEC 61400 水平轴变速变桨风电机组四区功率曲线、叶尖速比气动 Cp 特性与 Betz 极限安全裕度校核 |

> **商业版扩展说明**：本域另含面向工业生产的商业旗舰组件与大规模求解支持，如需授权或 `.esmlx` 交付包请联系 `mingtao@xjtu.edu.cn`。

---

返回 [总库概览](../README.md) · [开源协议](../LICENSE) · [运行库许可](../RUNTIME_LICENSE.md)
