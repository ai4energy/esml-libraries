# 变更日志（CHANGELOG）

本文件记录 **Ai4Energy ESML 开源社区标准模型库（`esml-libraries`）** 的主要版本演进与不兼容迁移说明。

## [3.0.1] - 2027-01-01（重大换代 · BREAKING CHANGE）

### 重大架构换代说明（v1 → v3.0.1）

1. **下线 v1 Maven 坐标体系**：
   - 旧版 `packages/{core,domains,systems,prototypes}`、`<use library>` 语法、`registry/index.tsv`、BOM 清单与 `tools/resolve.py` 已整体下线。
   - 换代原因：旧版 71 个 v1 XML（`xmlns="https://www.ai4energy.cn/esml/v1"`）在现行社区运行库 `libesml_public 3.0.1`（ABI 3）上校验失败 70/71，已与 ESML v3 规范脱节。
   - 历史版本归档：完整 v1 内容永久保留在 Git 标签 `archive/v1-maven-final` 中（该历史标签下的文件继续适用其发布时的 MIT 许可证）。

2. **许可证切换为 Apache License 2.0**：
   - 自 `v3.0.1` 起，本开源社区标准库统一切换为 **Apache License 2.0**（见 `LICENSE` 与 `NOTICE`），与 `pylura`、`Lura.jl`、`Lura.m`、`Lura.ts` 四大官方语言 SDK 协议保持一致。
   - 预编译本地社区运行库（`libesml_public`）不包含在本仓库中，其独立免费社区运行库条款见 `RUNTIME_LICENSE.md`。

3. **新增 v3.0.1 标准模型与六大工科覆盖**：
   - 完整交付 12 个标准编号域（`00-core` 至 `11-biopharma`），全面覆盖能源与动力、电气电力、化学工程、生物制药、水处理、暖通空调六大工科及跨学科底座，全部组件均在 `libesml_public 3.0.1` 上 100% 通过语法量纲校验、`fmt` 文本↔XML 四向往返与全任务实跑收敛。
   - 同步交付派生总索引 `catalog.json`（`esml.library-catalog/v1`）、3NF 域清单 `DOMAIN_MANIFEST.json`（`esml.domain-manifest/v4`）、3NF GUI 视觉绑定 `visual-3nf.json`（`ai4e-visual-3nf/v2`）与跨壳一致性测试夹具 `tests/conformance/library_cases.json`。

### v1 → v3.0.1 迁移指引

- **XML 命名空间**：由 `xmlns="https://www.ai4energy.cn/esml/v1"` 迁移至 `xmlns="https://www.ai4energy.cn/esml/v3"`（`version="3.0.1"`）；推荐以紧凑文本 `.esml` 作为手写真源，由 `esml_public_fmt` 自动生成规范 `.esml.xml`。
- **组件定位方式**：不再使用 Maven 风格 `<use library="cn.ai4energy.esml:..." />`；改用标准目录路径与唯一连接键 `component_id`（形如 `<域>/<子包>/<文件主名>:<模型名>`），通过根目录 `catalog.json` 检索。
- **多语言统一加载 API**：
  - Python（`pylura`）：`library.search(...)` / `library.load(component_id)` / `comp.run(task=..., backend="auto")`
  - Julia（`Lura.jl`）：`Lura.Library.search(...)` / `Lura.Library.load(component_id)` / `run(comp; task=..., backend=:auto)`
  - MATLAB（`Lura.m`）：`Lura.library_search(...)` / `Lura.library_load(component_id)` / `Lura.library_run(c, task, 'auto')`
  - TypeScript / Web（`Lura.ts`）：`lib.search(...)` / `await lib.load(component_id)` / `toStudioCatalogEntry(comp)`
