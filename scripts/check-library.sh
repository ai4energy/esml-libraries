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

echo "════ 2. Coordinate closure resolution (all registered packages) ════"
mapfile -t ALL_COORDS < <(awk -F'\t' 'NR>1 && NF>=3 {print $1 ":" $2 ":" $3}' registry/index.tsv)
python3 tools/resolve.py "${ALL_COORDS[@]}"

echo "════ 3. Schema, unit, & typing checks (esml check / check-units -L .) ════"
checked=0
while IFS= read -r f; do
    "$ESML" check "$f" -L "$ROOT" >/dev/null
    "$ESML" check-units "$f" -L "$ROOT" >/dev/null
    checked=$((checked + 1))
done < <(find packages \( -name '*.comp.esml' -o -path '*/scenarios/*.esml' \) | sort)
python3 - <<'PY'
import pathlib, sys, xml.etree.ElementTree as ET
bad = []
for f in sorted(pathlib.Path("packages").rglob("*.esml")):
    if f.name == "package.esml":
        continue
    root = ET.parse(f).getroot()
    ns = root.tag.split("}")[0] + "}" if root.tag.startswith("{") else ""
    for tag in ("parameter", "variable", "portVariable"):
        for el in root.findall(f".//{ns}{tag}"):
            if el.get("type") == "real":
                bad.append(f"{f}: untyped {tag} {el.get('name')!r} (type='real')")
if bad:
    print("FAIL untyped declarations:\n  " + "\n  ".join(bad))
    sys.exit(1)
print("PASS: zero untyped type=\"real\" declarations")
PY
echo "PASS: $checked .esml files passed esml check + check-units"

echo "════ 4. Runnable prototype inspect / solve / simulate / tasks checks ════"
SOLVE_SCENARIOS=(
    "packages/prototypes/compressed-air/scenarios/three-machine.esml"
    "packages/prototypes/water-network/scenarios/net1-pda.esml"
    "packages/prototypes/heat-pump/scenarios/r134a-cycle.esml"
    "packages/prototypes/steam-network/scenarios/header3-loss.esml"
    "packages/prototypes/steam-network/scenarios/prv.esml"
    "packages/prototypes/electrical-dc-circuit/scenarios/dc-circuit.esml"
    "packages/prototypes/energy-microgrid/scenarios/microgrid.esml"
    "packages/prototypes/chemical-cstr/scenarios/cstr.esml"
    "packages/prototypes/grid-forming-microgrid/scenarios/vsg-step-response.esml"
    "packages/prototypes/multi-energy-hub/scenarios/hub-dispatch.esml"
    "packages/prototypes/pipe-cv-prv-water/scenarios/booster-prv-check.esml"
)
for s in "${SOLVE_SCENARIOS[@]}"; do
    "$ESML" inspect "$s" -L "$ROOT" >/dev/null
    err_file="$(mktemp)"
    out_json="$("$ESML" solve "$s" -L "$ROOT" --json 2>"$err_file")"
    if grep -q "verify_dimensions\[I27\]" "$err_file"; then
        echo "FAIL I27 dimensional warning in solve: $s"
        cat "$err_file"
        rm -f "$err_file"
        exit 1
    fi
    rm -f "$err_file"
    python3 -c 'import json, sys; j = json.loads(sys.stdin.read()); assert j["meta"]["converged"] is True and j["meta"]["unitCoverage"]["complete"] is True, j["meta"]' <<<"$out_json"
    echo "  solve OK (0 I27, 100% units): $s"
done

run_sim() {
    local file="$1"
    local sys_arg="${2:-}"
    local err_file out_json
    err_file="$(mktemp)"
    if [[ -n "$sys_arg" ]]; then
        "$ESML" inspect "$file" --system "$sys_arg" -L "$ROOT" >/dev/null
        out_json="$("$ESML" simulate "$file" --system "$sys_arg" -L "$ROOT" --tspan 0,60 --json 2>"$err_file")"
    else
        "$ESML" inspect "$file" -L "$ROOT" >/dev/null
        out_json="$("$ESML" simulate "$file" -L "$ROOT" --tspan 0,60 --json 2>"$err_file")"
    fi
    if grep -q "verify_dimensions\[I27\]" "$err_file"; then
        echo "FAIL I27 dimensional warning in simulate: $file"
        cat "$err_file"
        rm -f "$err_file"
        exit 1
    fi
    rm -f "$err_file"
    python3 -c 'import json, sys; j = json.loads(sys.stdin.read()); assert j["meta"]["unitCoverage"]["complete"] is True, j["meta"]' <<<"$out_json"
    echo "  simulate OK (0 I27, 100% units): $file${sys_arg:+ (--system $sys_arg)}"
}

run_sim "packages/domains/tclab/src/tclab.comp.esml" "Demo"
run_sim "packages/prototypes/thermal-two-capacities/scenarios/two-capacities.esml"
run_sim "packages/prototypes/fluid-two-tank/scenarios/two-tank.esml"
run_sim "packages/prototypes/storage-battery-charge/scenarios/battery-charge.esml"
run_sim "packages/prototypes/heat-pump/scenarios/building-mpc.esml" "HP"
run_sim "packages/prototypes/stiff-benchmark/scenarios/robertson-stiff.esml"
run_sim "packages/prototypes/grid-forming-microgrid/scenarios/vsg-step-response.esml"
run_sim "packages/prototypes/multi-energy-hub/scenarios/hub-dispatch.esml"
run_sim "packages/prototypes/constrained-mpc-buffer/scenarios/buffer-mpc.esml"
"$ESML" inspect "packages/prototypes/heat-pump/scenarios/building-mpc.esml" --system HP_cold -L "$ROOT" >/dev/null

TASK_SCENARIOS=(
    "packages/prototypes/compressed-air/scenarios/three-machine.esml"
    "packages/prototypes/heat-pump/scenarios/building-mpc.esml"
    "packages/prototypes/steam-network/scenarios/header3-loss.esml"
    "packages/prototypes/stiff-benchmark/scenarios/robertson-stiff.esml"
    "packages/prototypes/grid-forming-microgrid/scenarios/vsg-step-response.esml"
    "packages/prototypes/multi-energy-hub/scenarios/hub-dispatch.esml"
    "packages/prototypes/constrained-mpc-buffer/scenarios/buffer-mpc.esml"
    "packages/prototypes/pipe-cv-prv-water/scenarios/booster-prv-check.esml"
)
for s in "${TASK_SCENARIOS[@]}"; do
    err_file="$(mktemp)"
    "$ESML" tasks "$s" -L "$ROOT" --json >/dev/null 2>"$err_file"
    if grep -q "verify_dimensions\[I27\]" "$err_file"; then
        echo "FAIL I27 dimensional warning in tasks: $s"
        cat "$err_file"
        rm -f "$err_file"
        exit 1
    fi
    rm -f "$err_file"
    echo "  tasks OK (0 I27): $s"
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
