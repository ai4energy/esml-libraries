# Ai4Energy 教育与社区运行库专有许可（RUNTIME_LICENSE · 非开源协议）

本说明划分 **开源社区模型库** 与 **专有求解运行库及内核** 的法律与商业边界：

## 1. 开源部分（Apache License 2.0）
本仓库内的全部 ESML v3.0.1 模型源码（`.esml` / `.esml.xml`）、领域清单（`DOMAIN_MANIFEST.json`）、3NF 视觉绑定（`visual-3nf.json`）、目录索引（`catalog.json`）、一致性测试用例与校验脚本，均遵循 **Apache License 2.0** 协议开源（见根目录 `LICENSE` 与 `NOTICE`）。

## 2. 预编译社区运行库（专有免费许可，非 Apache-2.0）
运行本仓库模型所需的预编译动态库（文件名统一采用“版本-日期”标签，如 `libesml-3.0.1-20270102-linux-x86_64.so` / `esml-3.0.1-20270102-windows-x86_64.dll`）**不包含在本仓库中**，亦**不适用 Apache License 2.0**，由 Ai4Energy 通过 `https://www.ai4energy.cn/esml/v3/runtime/` 单独发布，并遵循以下条款：

1. **允许使用范围**：免费授予个人学习、高校教学、学术研究与企业内部非生产性评估使用（内置社区规模上限：≤ 256 变量/方程、≤ 32 优化决策变量与 6 种基础教学工质）。
2. **禁止事项**：未经 Ai4Energy 书面授权，禁止对预编译运行库进行逆向工程、反编译、破解规模上限，禁止将其打包嵌入第三方商业软件对外销售，亦禁止基于本运行库对外搭建收费云求解服务。
3. **知识产权归属**：运行库二进制及其底层求解算法、物性模型均归 Ai4Energy 专有，不构成 Apache-2.0 下的源码开源或专利授权承诺。
4. **商业版与旗舰内核**：用于工业生产、解除规模限制、OEM 集成或使用 `.esmlx` 加密模型与大规模旗舰四核（**Flux 流核 · Apex 极核 · Nexus 枢核 · Calor 热核**），须签署正式商业授权协议（支持本地化/内网部署）。

商务与授权联系：`mingtao@xjtu.edu.cn` ｜ 官网：[https://www.ai4energy.cn/esml/v3/](https://www.ai4energy.cn/esml/v3/)
