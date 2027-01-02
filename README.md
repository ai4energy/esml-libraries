# Ai4Energy ESML v3.0.1 开源社区标准模型库（`esml-libraries`）

> 本仓库为 **ESML v3.0.1 开源社区标准库**，全部模型源码、3NF 视觉绑定与校验脚本均遵循 **Apache License 2.0** 协议开源；预编译社区求解运行库（`libesml_public`）的独立免费条款见 [RUNTIME_LICENSE.md](./RUNTIME_LICENSE.md)。

## 一分钟快速开始（多语言官方 SDK 统一接口）

### Python（`pylura`）
```python
from pylura import library
library.fetch("3.0.1")
hits = library.search("冷水机组", discipline="hvac")
comp = library.load("06-buildings-hvac/hvac/electric-eir:ElectricEirChiller")
res = comp.run(task="verify_steady", backend="auto")
# 返回字典键：ok / backend / observables / objective / details / raw
print(res["ok"], res["backend"], res["observables"])
```

### Julia（`Lura.jl`）
```julia
using Lura
Lura.Library.fetch("3.0.1")
hits = Lura.Library.search("冷水机组"; discipline="hvac")
comp = Lura.Library.load("06-buildings-hvac/hvac/electric-eir:ElectricEirChiller")
res = run(comp; task="verify_steady", backend=:auto)
```

### MATLAB（`Lura.m`）
```matlab
Lura.library_fetch('3.0.1');
hits = Lura.library_search('冷水机组', 'discipline', 'hvac');
comp = Lura.library_load('06-buildings-hvac/hvac/electric-eir:ElectricEirChiller');
res  = Lura.library_run(comp, 'verify_steady', 'auto');
disp(res.observables);
```

### TypeScript / Web（`Lura.ts`）
```ts
import { LuraLibrary, toStudioCatalogEntry } from "lura-ts";
const lib = new LuraLibrary("/library");
const hits = await lib.search("冷水机组", { discipline: "hvac" });
const comp = await lib.load("06-buildings-hvac/hvac/electric-eir:ElectricEirChiller");
const entry = toStudioCatalogEntry(comp);
```

## 基线规模与本地校验

| 指标 | 实测基线 |
|---|---|
| 发布版本 / ESML 规范 | `v3.0.1` / `v3.0.1` |
| 覆盖标准域 | **12** 个编号域 |
| 开源社区标准组件 | **36** 个（100% 本地社区内核可运行） |
| 验证任务总数 | **157** 个（`steady` + `simulate` 全收敛） |
| 钉死运行库 SHA-256（Linux x86_64 `.so`） | `eb6ede4dd6d21df8b22d2b5949350545e5544bca2556f7b3bffb8f356749b3a3` |
| 钉死运行库 SHA-256（Windows x86_64 `.dll`） | `2d7c17ab5c12375e679b8f7dde8be2ef0a948c7d123153fe5794e27d84758151` |

本地一键自检（需先安装 `pylura>=0.2.0`、对应平台的 `libesml_public` 运行库以及校验依赖 `jsonschema`；`tools/run_all.py` 会按当前操作系统自动匹配上述 Linux/Windows SHA-256，亦可通过环境变量 `ESML_PUBLIC_SHA256` 覆写）：

```bash
pip install -r tools/requirements.txt   # 安装 jsonschema
python3 tools/run_all.py
python3 tools/validate_visual.py
```

## 六大工科与跨学科底座导航

| 学科键（`discipline`） | 学科中文名 | 对应专业方向 | 开源社区组件数 | 验证任务数 |
|---|---|---|---:|---:|
| `energy` | 能源与动力工程 | 能源与动力工程 | 6 | 26 |
| `electric` | 电气工程（电力） | 电气工程及其自动化 | 5 | 23 |
| `chemical` | 化学工程与工艺 | 化学工程与工艺 | 3 | 14 |
| `biopharma` | 生物制药工程 | 生物制药 / 制药工程 | 2 | 7 |
| `water` | 水处理工程 | 给排水科学与工程 / 环境工程 | 6 | 26 |
| `hvac` | 暖通空调 | 建筑环境与能源应用工程 | 4 | 21 |
| `core` | 跨学科底座 | 通用控制、管网水力与基础原语 | 10 | 40 |
| **合计** | **六科通吃 + 底座** | — | **36** | **157** |

## 标准域目录导航

| 域目录 | 中文名称 | 默认学科 | 社区组件数 | 验证任务数 |
|---|---|---|---:|---:|
| [`00-core`](./00-core/README.md) | 核心基础与通用原语库 | `core` | 1 | 3 |
| [`01-power-grid`](./01-power-grid/README.md) | 电力系统与电磁暂态模型库 | `electric` | 3 | 14 |
| [`02-thermal-power`](./02-thermal-power/README.md) | 火电与热力系统模型库 | `energy` | 2 | 9 |
| [`03-fluid-network`](./03-fluid-network/README.md) | 流体输配与管网水力模型库 | `core` | 5 | 23 |
| [`04-chemical-process`](./04-chemical-process/README.md) | 化工过程与氢能合成模型库 | `chemical` | 3 | 14 |
| [`05-energy-storage`](./05-energy-storage/README.md) | 电化学与热力学储能模型库 | `energy` | 2 | 8 |
| [`06-buildings-hvac`](./06-buildings-hvac/README.md) | 建筑暖通与冷热站模型库 | `hvac` | 4 | 21 |
| [`07-nuclear`](./07-nuclear/README.md) | 核能热工与二回路模型库 | `energy` | 1 | 5 |
| [`08-water-treatment`](./08-water-treatment/README.md) | 水处理与膜分离动力学库 | `water` | 6 | 26 |
| [`09-control-automation`](./09-control-automation/README.md) | 工业控制与自动化策略库 | `core` | 4 | 14 |
| [`10-multi-energy`](./10-multi-energy/README.md) | 多能互补与园区综合能源库 | `energy` | 3 | 13 |
| [`11-biopharma`](./11-biopharma/README.md) | 生物制药过程与无菌工艺标准库 | `biopharma` | 2 | 7 |

## 社区版规模边界与商业版升级

- **本地免费社区运行库（`libesml_public`）**：单模型支持 **≤ 256 变量/方程**、**≤ 32 优化决策变量**与 **6 种基础教学工质**（`water`、`air`、`co2`、`r134a`、`nh3`、`ch4`），本仓库全部开源社区组件均可零配置在本地离线运行。
- **商业版与旗舰内核**：商业版另含面向工业生产的行业旗舰组件、解除规模限制的满血四核（**Flux 流核 · Apex 极核 · Nexus 枢核 · Calor 热核**）与加密模型交付包（`.esmlx`）。可通过配置 `ESML_SERVER_URL` / `ESML_API_KEY` 平滑切换至远端商业内核，或联系 `mingtao@xjtu.edu.cn` 获取本地化部署授权。

## 规范文档与许可

- 开源代码与模型许可：[LICENSE](./LICENSE)（Apache License 2.0）与 [NOTICE](./NOTICE)
- 社区运行库条款：[RUNTIME_LICENSE.md](./RUNTIME_LICENSE.md)
- 版本变更与 v1 迁移指南：[CHANGELOG.md](./CHANGELOG.md)
- 参与贡献与回灌流程：[CONTRIBUTING.md](./CONTRIBUTING.md)
- 派生元数据总索引：[catalog.json](./catalog.json) · 契约定义：[schemas/](./schemas/)
