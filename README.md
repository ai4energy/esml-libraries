# ESML Libraries — ESML 开源示例与数字孪生原型模型库

ESML 的开放模型库、数字孪生原型场景与坐标注册系统（MIT License）。

模型不是一段脚本，而是可以被引用、组合、版本化的**包**。本仓用一套 Maven 风格的坐标（`groupId:artifactId:version`）给每个模型包一个稳定地址，用注册表记录「有哪些包、依赖谁、哪个版本、校验和是多少」。

## 四层包组织

| 层级 | 目录 | 定位与代表包 |
|---|---|---|
| 核心基础层 | `packages/core/` | 单位体系（`units`）、物理端口连接器（`connectors`）、物性接口（`properties`） |
| 专业域组件层 | `packages/domains/` | `thermal` · `fluid` · `electrical` · `control` · `chemical` · `hvac` · `renewable` · `storage` · `tclab` |
| 系统集成层 | `packages/systems/` | `energy` · `hvac` · `process` |
| 数字孪生与原型场景层 | `packages/prototypes/` | 压缩空气（`compressed-air`）、供水管网（`water-network`）、止回与正流减压供水（`pipe-cv-prv-water`）、蒸汽管网（`steam-network`）、热泵（`heat-pump`）、刚性动力学基准（`stiff-benchmark`）、构网微网（`grid-forming-microgrid`）、电-热-氢综合能源枢纽（`multi-energy-hub`）、带约束 MIMO MPC 蓄热储能（`constrained-mpc-buffer`）及 6 套可运行基础教学原型 |

## 三层元数据结构

| 层 | 回答什么 | 位置 |
|---|---|---|
| 坐标 | 这个包叫什么、哪个版本 | `docs/coordinates.md` |
| 注册 | 这个包在哪、依赖谁、是否可信 | `registry/index.tsv` 与 `registry.tsv` |
| 包 | 里面有什么模型、导出什么类型 | `packages/<layer>/<name>/` |

## 目录

```text
docs/            架构、坐标、注册、分层与治理规范
registry/        坐标索引与命名空间分配
registry.tsv     引擎 `-L` 解析入口（坐标 ↔ 导出文件）
packages/        四层开放模型包（core / domains / systems / prototypes）
scripts/         全仓门禁检查脚本（check-library.sh）
tools/           注册表校验与依赖解析
```

## 快速开始

```sh
python3 tools/validate_registry.py
python3 tools/resolve.py cn.ai4energy.esml:esml-thermal:0.1.0
bash scripts/check-library.sh
```

在 ESML 文档里引用包（显式三段坐标）：

```xml
<use library="cn.ai4energy.esml:esml-thermal:0.1.0"/>
```

## 官方与社区

- **官方包**：`groupId = cn.ai4energy.esml`，`artifactId` 以 `esml-` 开头，代码在本仓 `packages/`，命名空间由维护者分配。
- **社区包**：使用作者自己的 `groupId`，代码可在任何 Git 仓；通过 PR 在注册表登记坐标、仓库、commit 与校验和，不复制代码进本仓。

## 原创边界

本仓的坐标、注册表、包结构、端口语义与模型均为原创实现；不复制任何现有建模库的源码、注释或命名体系。

## 许可

官方包 MIT；社区包必须是 OSI 认可的许可证，并登记在注册表中。

## 边界

本仓只组织开放模型、数字孪生原型与坐标，不包含求解器或编译器。
