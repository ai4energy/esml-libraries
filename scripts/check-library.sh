#!/usr/bin/env bash
# Author: Mingtao Li <mingtao@xjtu.edu.cn>
# Copyright (c) 2026 Ai4Energy
# MIT License — See LICENSE
#
# Full verification gate for ai4energy/esml-libraries:
#   1. Registry integrity (coordinates, namespaces, exports, SHA-256 digests, DAG deps)
#   2. Coordinate closure resolution for system & prototype entrypoints
#   3. Engine `esml check` across every component library & scenario in packages/
#   4. Execution smoke (`esml solve` / `esml simulate`) on runnable prototypes
#   5. Naming conventions (kebab-case package directories and .esml filenames)
#   6. Cleanliness audit (zero foreign-library traces, stale BOM/paths, or non-MIT notes)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

ESML="${ESML_BIN:-esml}"

echo "════ 1. Registry validation ════"
python3 tools/validate_registry.py

echo "════ 2. Coordinate closure resolution ════"
python3 tools/resolve.py \
    cn.ai4energy.esml:esml-systems-energy:0.1.0 \
    cn.ai4energy.esml:esml-systems-hvac:0.1.0 \
    cn.ai4energy.esml:esml-systems-process:0.1.0 \
    cn.ai4energy.esml:esml-compressed-air:0.1.0 \
    cn.ai4energy.esml:esml-water-network:0.1.0 \
    cn.ai4energy.esml:esml-heat-pump:0.1.0 \
    cn.ai4energy.esml:esml-steam-network:0.1.0

echo "════ 3. Schema & model checks (esml check -L .) ════"
checked=0
while IFS= read -r f; do
    "$ESML" check "$f" -L "$ROOT" >/dev/null
    checked=$((checked + 1))
done < <(find packages \( -name '*.comp.esml' -o -path '*/scenarios/*.esml' \) | sort)
echo "PASS: $checked .esml files passed esml check"

echo "════ 4. Runnable prototype solve / simulate checks ════"
SOLVE_SCENARIOS=(
    "packages/prototypes/compressed-air/scenarios/three-machine.esml"
    "packages/prototypes/water-network/scenarios/net1-pda.esml"
    "packages/prototypes/heat-pump/scenarios/r134a-cycle.esml"
    "packages/prototypes/steam-network/scenarios/header3-loss.esml"
    "packages/prototypes/steam-network/scenarios/prv.esml"
    "packages/prototypes/electrical-dc-circuit/scenarios/dc-circuit.esml"
    "packages/prototypes/energy-microgrid/scenarios/microgrid.esml"
    "packages/prototypes/chemical-cstr/scenarios/cstr.esml"
)
for s in "${SOLVE_SCENARIOS[@]}"; do
    "$ESML" solve "$s" -L "$ROOT" --json >/dev/null
    echo "  solve OK: $s"
done

"$ESML" simulate "packages/domains/tclab/src/tclab.comp.esml" --system Demo -L "$ROOT" --tspan 0,60 >/dev/null
echo "  simulate OK: packages/domains/tclab/src/tclab.comp.esml (--system Demo)"

SIM_SCENARIOS=(
    "packages/prototypes/thermal-two-capacities/scenarios/two-capacities.esml"
    "packages/prototypes/fluid-two-tank/scenarios/two-tank.esml"
    "packages/prototypes/storage-battery-charge/scenarios/battery-charge.esml"
)
for s in "${SIM_SCENARIOS[@]}"; do
    "$ESML" simulate "$s" -L "$ROOT" --tspan 0,60 >/dev/null
    echo "  simulate OK: $s"
done

echo "════ 5. Naming check (kebab-case) ════"
python3 - <<'PY'
import pathlib, re, sys
root = pathlib.Path("packages")
pat = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
bad = []
for p in sorted(root.rglob("*")):
    if p.name == "README.md":
        continue
    if p.is_dir():
        if not pat.match(p.name):
            bad.append(f"dir: {p}")
    elif p.suffix == ".esml":
        stem = p.name[:-len(".comp.esml")] if p.name.endswith(".comp.esml") else p.stem
        if not pat.match(stem):
            bad.append(f"file: {p}")
if bad:
    print("FAIL kebab naming:\n  " + "\n  ".join(bad))
    sys.exit(1)
print("PASS: all package directories and .esml filenames follow kebab-case")
PY

echo "════ 6. Cleanliness audit ════"
python3 - <<'PY'
import pathlib, re, sys

root = pathlib.Path(".")
patterns = [
    r"\bgml\b|_gml|gml-",
    r"\bgproms\b|\bmodelica\b|\bmsl\b|\bmtk\b|\bomlib\b|\bascend\b",
    r"\bdaetools\b|\bgfssp\b|\bthermosyspro\b|\bclara\b|\bmo2esml\b",
    r"\bees\b|\bwwsc\b|\bgreet\b|\bbom\b",
    r"ModelicaByExample",
    r"\bproprietary\b|鼎拓",
    r"libraries/esml-",
]
rx = re.compile("|".join(patterns), re.IGNORECASE)
hits = []
for p in sorted(root.rglob("*")):
    if not p.is_file() or ".git" in p.parts:
        continue
    if p.as_posix() == "scripts/check-library.sh":
        continue
    txt = p.read_text(encoding="utf-8", errors="ignore")
    for idx, line in enumerate(txt.splitlines(), 1):
        if rx.search(line):
            hits.append(f"{p}:{idx}: {line.strip()[:120]}")
if hits:
    print("FAIL cleanliness hits:\n  " + "\n  ".join(hits))
    sys.exit(1)
print("PASS: zero trace, BOM, stale path, or proprietary license hits")
PY

echo "════ ALL GATES GREEN ════"
