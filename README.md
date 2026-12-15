# ESL v2.0 — ESML Standard Library（ESML 开源标准库）

> **ESML Standard Library (`ESL`, MIT License)** — The open-source, canonical multi-domain physical modeling standard library for **ESML (Energy System Modeling Language)**, positioned alongside Modelica MSL 4.0.
>
> **ESML 开源标准库（`ESL v2.0`，MIT 许可）** — 面向多能物理系统建模语言 ESML 的开源标准组件与教科书级教学算例库，与闭源商业工业库 **`ESML Pro`**（`esml-libraries` v2.0）保持 **100% 同树同标、共享同一套 `00-core/` 单位/类型/端口契约**，实现从开源教学原型到商业工业资产的 **零重写平滑升级**。

---

## Key Highlights / 核心特性

- **181 canonical `.esml` assets** across **10 orthogonal physical domains** (`00-core/` .. `10-multi-energy/`), **109 `registry.tsv` GAV coordinates**, **0 duplicates / 0 empty shells / 0 tautologies**.
- **100% Shared `00-core/` Contract**: Exact same SI units (`00-core/units/`), variable/abstract types (`00-core/types/`), global port contracts (`00-core/ports/port-types.esml`), and base primitives (`00-core/primitives/`) as commercial `ESML Pro`.
- **Verified with `esml` Engine**: Every single `.esml` file passes `esml check -L .` with `errors=0`, plus runnable `esml solve` and `esml simulate` benchmarks across all domains.
- **MIT Licensed**: Free for academia, education, open research, and commercial integration.

---

## Directory Structure (`ESL v2.0` Clean Taxonomy) / 目录结构

| Top-Level Domain | Assets | Scope & Standard Subpackages / 核心职责与标准子包 |
|---|---:|---|
| `00-core/` | 31 | Shared foundation (`units/`, `types/`, `ports/`, `primitives/`) — 100% identical base contract with `ESML Pro` |
| `01-power-grid/` | 22 | Textbook electrical & power-grid components (`components/`: bus/generator/line/transformer/powerflow; `benchmarks/`: IEEE 9/14, DC circuit, grid-forming VSG microgrid) |
| `02-thermal-power/` | 23 | Classic Rankine, Brayton, refrigeration, heat exchangers & steam-network teaching prototypes (`components/`, `cycles/`) |
| `03-fluid-network/` | 24 | Darcy-Haaland pipes, pumps, valves, reservoirs, check-valves, EPANET Net1, compressed-air & water-network benchmarks (`components/`, `water/`, `benchmarks/`) |
| `04-chemical-hydrogen/` | 10 | Simplified CSTR, Robertson stiff kinetics, alkaline electrolyzer & fuel-cell basics (`reactors/`, `hydrogen/`) |
| `05-energy-storage/` | 12 | Simplified Li-ion battery, flywheel, CAES, pumped hydro & sensible/latent/ice thermal storage (`thermal/`, `systems/`) |
| `06-buildings-hvac/` | 22 | 5R1C building envelopes, simplified R134a heat pump, HVAC coils/valves & PID controls (`envelopes/`, `hvac/`, `controls/`) |
| `07-nuclear/` | 5 | Simplified PWR point-kinetics, decay heat & reactivity feedback teaching models (`components/`, `systems/`) |
| `09-control-automation/` | 20 | PID/anti-windup, FOPDT, state-space/transfer-function blocks, TCLab & constrained MPC buffer (`blocks/`, `systems/`) |
| `10-multi-energy/` | 12 | Single-diode PV, pitch-controlled wind turbine, microgrid & multi-energy hub teaching models (`renewable/`, `park/`) |
| `assets/icons/` | 151 | Standard SVG icons referenced by `ESL v2.0` components |
| `registry.tsv` | 109 | Engine `-L` GAV coordinate index (`group:artifact:version` ↔ `*.esml`) |
| `modules.json` | 10 | Machine-readable `esml.library-modules/v2` manifest (`tier: open_standard`) |
| `scripts/check-library.sh` | — | End-to-end verification gate (`check`, `solve`, `simulate`, closure & cleanliness audit) |

---

## Quick Start / 快速上手

Use the repository root directly as `-L` / `ESML_LIBROOT` (no secondary libroot needed):

```bash
# 1. Check any single model or library component
esml check 01-power-grid/benchmarks/ieee14.esml -L .
esml check 03-fluid-network/benchmarks/epanet-net1.esml -L .

# 2. Solve steady-state benchmarks (pure native, zero external FFI)
esml solve 01-power-grid/components/three-bus-ac-powerflow.esml -L . --json
esml solve 02-thermal-power/components/counterflow-hx-ntu-lmtd.esml -L . --json
esml solve 03-fluid-network/benchmarks/net1-pda.esml -L . --json
esml solve 04-chemical-hydrogen/reactors/cstr.esml -L . --json
esml solve 10-multi-energy/park/hub-dispatch.esml -L . --json

# 3. Simulate dynamic teaching models
esml simulate 09-control-automation/systems/tclab.comp.esml --system Demo -L . --tspan 0,60 --json
esml simulate 09-control-automation/systems/constrained-mpc-buffer.esml -L . --tspan 0,60 --json
esml simulate 04-chemical-hydrogen/reactors/robertson-stiff.esml -L . --tspan 0,60 --json

# 4. Run full repository verification gate (181/181 check + solve/simulate + audit)
bash scripts/check-library.sh
```

Reference standard library packages via explicit GAV coordinates in your `.esml` models:

```xml
<use library="cn.ai4energy.esml.base:common:0.1"/>
<use library="cn.ai4energy.esml:esml-units:0.1.0"/>
<use library="cn.ai4energy.esml.power.grid:powerflow:0.1"/>
```

---

## Open vs. Commercial (`ESL` ↔ `ESML Pro`) Zero-Rewrite Upgrade / 开闭源边界与零重写升级

Because **`ESL v2.0`** and commercial **`ESML Pro`** (`esml-libraries` v2.0) share the **exact same `00-core/` contract** (units, variable types, global ports, primitives) and the **exact same `00-core/` .. `10-multi-energy/` directory taxonomy**, any model built on open-source `ESL` upgrades to `ESML Pro` simply by pointing `-L` to the `ESML Pro` library root — **zero code rewrites, zero port changes**.

| Capability / Domain | `ESL v2.0` (Open Standard · MIT) | `ESML Pro` (Commercial Industrial · Proprietary) |
|---|---|---|
| **`00-core/`** (SI units, types, ports, primitives) | **100% Included** (shared single source) | **100% Identical** |
| **`01-power-grid/`** | Basic components, IEEE 9/14, DC circuit, VSG microgrid | + 24h Spot Market LMP (`market/`), 43-lecture transient/AGC/relay (`dynamics/`), EMT/MTDC, IEEE 30/57/118/PEGASE |
| **`02-thermal-power/`** | Classic Rankine/Brayton/HX/steam-network basics | + 6-ring U-tube maldistribution HX & dew-point corrosion (`heat-transfer/`), supercritical boilers, industrial combustion & district heating |
| **`03-fluid-network/`** | Darcy pipe/pump/valve/reservoir, EPANET Net1, compressed-air | + Full EPANET Net2–Net4 & KY suites, specialty gas/centrifugal compressor Oracle benchmarks |
| **`04-chemical-hydrogen/`** | Simplified CSTR, Robertson stiff, alkaline electrolyzer & fuel-cell basics | + Multi-component distillation, MDEA acid-gas capture, ammonia/methanol/syngas process flowsheets (`separations/`, `reactors/`, `flowsheets/`) |
| **`05-energy-storage/`** | Simplified battery, flywheel, CAES, pumped hydro, sensible/latent TES | + Electrochemical SPM/P2D thermal-aging & PEM electrolyzer degradation (`electrochem/`) |
| **`06-buildings-hvac/`** | 5R1C envelopes, simplified R134a heat pump, basic HVAC & PID | + Full DHC stations, borefield geothermal heat pumps, detailed AHU/chiller/wet-coil packs |
| **`07-nuclear/`** | Simplified PWR point-kinetics & decay heat teaching models | + Full PWR primary loop, pressurizer & U-tube steam generator systems |
| **`08-wastewater/`** | *(Commercial only)* | Full IWA `ASM1` / `ASM2d` / `ASM3` kinetics & BSM full-plant wastewater library |
| **`09-control-automation/`** | PID/anti-windup, FOPDT, signal blocks, TCLab, constrained MPC | + Full industrial multi-loop control & plant automation suites |
| **`10-multi-energy/`** | PV/wind basics, simplified microgrid & multi-energy hub | + EU CBAM `(EU) 2023/956` & RFNBO hourly green-H₂ audit (`carbon-cbam/`), datacenter DT, multi-scale MHMPC optimization |
| **Thermophysical Properties** | Built-in ideal / simplified properties | + High-barrier `MMProps R6` specialty multi-phase thermophysical FFI library |

---

## License / 许可

`ESL v2.0` (`ai4energy/esml-libraries`) is released under the **MIT License**. See [LICENSE](LICENSE) for details.
