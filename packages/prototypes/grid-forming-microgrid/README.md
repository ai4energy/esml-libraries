# `esml-grid-forming-microgrid`

- 坐标：`cn.ai4energy.esml:esml-grid-forming-microgrid:0.1.0`
- 命名空间：`GridFormingMicrogrid`
- 许可：MIT

## 内容

- `src/grid-forming-microgrid.comp.esml`：构网型虚拟同步机（`VirtualSynchronousGenerator`）与感性并网联络线（`SyncPowerNetwork`）组件，显式建模虚拟惯量摇摆方程、一次调频阻尼与无功-电压下垂。
- `scenarios/vsg-step-response.esml`：可执行微网构网并网稳态与动态惯量响应场景（含仿真与灵敏度任务）。
