# 架构：坐标、注册表与包

## 1. 目标

给每个模型包一个**稳定地址**，让引用、组合与升级不依赖文件路径。

三件事必须同时成立：

1. 坐标唯一：同一个 `groupId:artifactId:version` 只能指向一份内容；
2. 依赖可解析：给定一组坐标，工具能算出完整的包集合；
3. 内容可校验：每个包有指纹，内容变了指纹就变。

## 2. 三层

### 2.1 坐标层

坐标写作：

```text
<groupId>:<artifactId>:<version>
cn.ai4energy.esml:esml-thermal:0.1.0
```

`groupId` 是组织边界，`artifactId` 是包名，`version` 是语义化版本。发布后坐标不可变；改内容必须升版本。

### 2.2 注册表层

`registry/index.tsv` 一行一个发布坐标，记录：

- 坐标、命名空间、包路径；
- 仓库与 commit（本仓包为 `local`）；
- 内容指纹（sha256）；
- 状态（`stable` / `experimental` / `deprecated`）；
- 许可证与依赖。

注册表**只登记**，不复制代码。官方包在本仓；社区包可以在任何 Git 仓。

### 2.3 包层

每个学科库落在 `00-core/` .. `10-multi-energy/` 规范目录中（见根目录 `modules.json` 与 `registry.tsv`）：

```text
02-thermal-power/
  library.toml          模块声明（tier = "open_standard"）
  DOMAIN_MANIFEST.json  域资产清单与端口契约
  components/*.esml     标准组件模型
  cycles/*.esml         可运行经典循环与教学算例
```

`package.esml` 的根是 `<package>`，与模型文档的 `<esml>` 根分开；工具按根元素识别，不混用。

## 3. 四层组织与领域分层

```text
core:        esml-units → esml-connectors / esml-properties
                  ↑
domains:     esml-thermal / esml-fluid / esml-electrical / esml-control / esml-tclab
             → esml-hvac / esml-renewable / esml-storage / esml-chemical
                  ↑
systems:     esml-systems-energy / esml-systems-hvac / esml-systems-process
                  ↑
prototypes:  esml-compressed-air / esml-water-network / esml-steam-network / esml-heat-pump
             thermal-two-capacities / fluid-two-tank / electrical-dc-circuit / ...
```

依赖只允许**向下**：领域包依赖核心包（连接器、物性与单位），系统包依赖领域包，原型场景包依赖系统包或领域包；同层基础包之间不互相依赖，避免成环。

## 4. 引用与解析

ESML 文档通过显式三段坐标引用包：

```xml
<use library="cn.ai4energy.esml:esml-thermal:0.1.0"/>
```

解析器按注册表定位包，校验指纹，展开导出文件（跨文档引用必须写全三段坐标 `groupId:artifactId:version`）。

## 5. 生命周期

| 阶段 | 动作 | 判据 |
|---|---|---|
| 提案 | 分配命名空间与坐标 | 命名空间未占用；坐标格式合法 |
| 开发 | 本地包 + `experimental` | 包可解析；依赖存在 |
| 发布 | 注册表登记 + tag | 指纹匹配；版本不可变 |
| 弃用 | 状态改 `deprecated` | 给出替代坐标 |
| 删除 | 不删注册行 | 历史坐标仍可解析（只读） |

## 6. 不做什么

- 不做包管理器运行时：解析由工具与引擎完成；
- 不托管社区代码：注册表只记录地址与指纹；
- 不做模型语义检查：那属于编译器的职责，本仓只保证坐标与依赖的一致性。
