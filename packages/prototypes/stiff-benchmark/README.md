# `esml-stiff-benchmark`

- 坐标：`cn.ai4energy.esml:esml-stiff-benchmark:0.1.0`
- 命名空间：`StiffBenchmark`
- 许可：MIT

## 内容

- `src/stiff-benchmark.comp.esml`：三组分刚性化学反应动力学组件（`RobertsonKinetics`），以 $k_1 = 0.04\ \text{s}^{-1}$、$k_2 = 10^4\ \text{s}^{-1}$、$k_3 = 3\times 10^7\ \text{s}^{-1}$ 构成时间尺度跨越 $10^8$ 的经典刚性索引-1 DAE（两组分微分方程 + 总摩尔分数守恒代数方程 $y_1 + y_2 + y_3 = 1$）。
- `scenarios/robertson-stiff.esml`：可执行基准场景与仿真/灵敏度计算任务。
