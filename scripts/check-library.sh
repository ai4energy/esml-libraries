#!/usr/bin/env bash
# Author: Mingtao Li <mingtao@xjtu.edu.cn>
# Copyright (c) 2026 Ai4Energy
# MIT License — See LICENSE
#
# Full verification gate for ESL v2.0 (ESML Standard Library, ai4energy/esml-libraries):
#   1. Registry & modules.json integrity (all coordinates exist, 0 dangling paths, tier=open_standard)
#   2. Full `esml check -L .` across 100% of ESL v2.0 `.esml` files
#   3. Representative `esml solve` & `esml simulate` execution across domains
#   4. Cleanliness & open/closed boundary audit (0 legacy packages/, 0 duplicates, 0 empty shells,
#      0 tautologies, 0 commercial IP or proprietary header leakage)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

ESML="${ESML_BIN:-/home/ai4e-hermes/bin/esml}"
if [[ ! -x "$ESML" ]]; then
    ESML="esml"
fi

echo "════ 1. Registry, modules.json & DOMAIN_MANIFEST.json integrity ════"
python3 - <<'PY'
import json, pathlib, sys

root = pathlib.Path(".")
assert not (root / "packages").exists(), "Legacy packages/ directory must not exist in ESL v2.0"
assert not (root / "08-wastewater").exists(), "Commercial 08-wastewater/ must not exist in ESL v2.0"

# Check registry.tsv
reg_lines = [l for l in (root / "registry.tsv").read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
seen_coords = set()
for line in reg_lines:
    parts = line.split("\t")
    assert len(parts) == 2, f"Malformed registry.tsv row: {line!r}"
    coord, rel = parts
    assert coord not in seen_coords, f"Duplicate coordinate: {coord}"
    seen_coords.add(coord)
    assert (root / rel).is_file(), f"Broken registry.tsv link: {coord} -> {rel}"

# Check modules.json & DOMAIN_MANIFEST.json
mods = json.loads((root / "modules.json").read_text(encoding="utf-8"))
assert mods["schema"] == "esml.library-modules/v2"
assert mods["tier"] == "open_standard"
all_esml = sorted(p.relative_to(root).as_posix() for p in root.glob("[0-9][0-9]-*/**/*.esml"))
manifest_total = 0
for m in mods["modules"]:
    assert m["tier"] == "open_standard", f"Non-open_standard module: {m['module']}"
    dm_path = root / m["domain_manifest"]
    assert dm_path.is_file(), f"Missing manifest: {dm_path}"
    dm = json.loads(dm_path.read_text(encoding="utf-8"))
    assert dm["tier"] == "open_standard"
    assert (root / m["path"] / "library.toml").is_file(), f"Missing library.toml in {m['path']}"
    for asset in dm["assets"]:
        assert (root / asset).is_file(), f"Missing asset in manifest: {asset}"
    manifest_total += len(dm["assets"])

assert manifest_total == len(all_esml), f"Manifest total {manifest_total} != actual {len(all_esml)}"
assert mods["summary"]["total_esml"] == len(all_esml)
assert mods["summary"]["total_registry_coordinates"] == len(seen_coords)
print(f"PASS: {len(all_esml)} .esml files, {len(mods['modules'])} open_standard modules, {len(seen_coords)} registry.tsv coordinates (0 broken links)")
PY

echo "════ 2. Full esml check -L . across all ESL v2.0 .esml files ════"
python3 - "$ESML" "$ROOT" <<'PY'
import pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

esml_bin, root_str = sys.argv[1], sys.argv[2]
root = pathlib.Path(root_str)
files = sorted(root.glob("[0-9][0-9]-*/**/*.esml"))

def check_one(f):
    r = subprocess.run([esml_bin, "check", str(f), "-L", root_str], capture_output=True, text=True)
    return (f.relative_to(root).as_posix(), r.returncode, r.stdout.strip(), r.stderr.strip())

with ThreadPoolExecutor(max_workers=16) as ex:
    results = list(ex.map(check_one, files))

fails = [x for x in results if x[1] != 0]
if fails:
    for rel, rc, out, err in fails[:20]:
        print(f"FAIL {rel} (rc={rc}): {err or out}")
    sys.exit(1)
print(f"PASS: {len(results)}/{len(results)} .esml files passed `esml check -L .` (100%)")
PY

echo "════ 3. Representative esml solve & esml simulate smoke checks ════"
SOLVE_SCENARIOS=(
    "01-power-grid/benchmarks/dc-circuit.esml"
    "01-power-grid/benchmarks/vsg-step-response.esml"
    "01-power-grid/components/three-bus-ac-powerflow.esml"
    "02-thermal-power/components/counterflow-hx-ntu-lmtd.esml"
    "02-thermal-power/cycles/brayton.esml"
    "03-fluid-network/benchmarks/net1-pda.esml"
    "03-fluid-network/benchmarks/booster-prv-check.esml"
    "03-fluid-network/benchmarks/compressed-air-three-machine.esml"
    "04-chemical-hydrogen/reactors/cstr.esml"
    "06-buildings-hvac/hvac/building-5r1c-envelope.esml"
    "10-multi-energy/park/energy-microgrid.esml"
    "10-multi-energy/park/hub-dispatch.esml"
)
for s in "${SOLVE_SCENARIOS[@]}"; do
    out_json="$("$ESML" solve "$s" -L "$ROOT" --json 2>/dev/null)"
    python3 -c 'import json, sys; j = json.loads(sys.stdin.read()); assert j["meta"]["converged"] is True, j["meta"]' <<<"$out_json"
    echo "  solve OK: $s"
done

SIM_SCENARIOS=(
    "02-thermal-power/cycles/two-capacities.esml|"
    "03-fluid-network/benchmarks/two-tank.esml|"
    "04-chemical-hydrogen/reactors/robertson-stiff.esml|"
    "05-energy-storage/systems/battery-charge.esml|"
    "06-buildings-hvac/hvac/heat-pump-building-mpc.esml|HP"
    "09-control-automation/systems/tclab.comp.esml|Demo"
    "09-control-automation/systems/constrained-mpc-buffer.esml|"
)
for entry in "${SIM_SCENARIOS[@]}"; do
    f="${entry%%|*}"
    sys_arg="${entry#*|}"
    if [[ -n "$sys_arg" ]]; then
        "$ESML" simulate "$f" --system "$sys_arg" -L "$ROOT" --tspan 0,60 --json >/dev/null
    else
        "$ESML" simulate "$f" -L "$ROOT" --tspan 0,60 --json >/dev/null
    fi
    echo "  simulate OK: $f${sys_arg:+ (--system $sys_arg)}"
done

echo "════ 4. Quality & Open/Closed IP Boundary Audit ════"
python3 - <<'PY'
import hashlib, pathlib, re, sys

root = pathlib.Path(".")
esml_files = sorted(root.glob("[0-9][0-9]-*/**/*.esml"))

# 4a. Zero duplicate file contents, zero empty shells, zero tautologies
hashes = {}
dups = []
empty = []
tautologies = []
taut_rx = re.compile(r"<equation[^>]*>\s*([A-Za-z_][A-Za-z0-9_.]*)\s*=\s*\1\s*</equation>")
for f in esml_files:
    txt = f.read_text(encoding="utf-8")
    if len(txt.strip()) < 40 or not re.search(r"<(modelType|system|portType|variableTypes|units|function|abstractType)\b", txt):
        empty.append(f.as_posix())
    h = hashlib.sha256(txt.encode("utf-8")).hexdigest()
    if h in hashes:
        dups.append((hashes[h], f.as_posix()))
    else:
        hashes[h] = f.as_posix()
    for m in taut_rx.finditer(txt):
        tautologies.append(f"{f.as_posix()}: {m.group(0)}")

assert not empty, f"Empty shell files: {empty}"
assert not dups, f"Duplicate files: {dups}"
assert not tautologies, f"Tautology equations: {tautologies}"

# 4b. Zero commercial IP / proprietary leakage inside .esml files
forbidden_esml = re.compile(
    r"鼎拓|\bproprietary\b|\bconfidential\b|\br6_specialty\b|mmprops[\._-]r6|\bcbam\b|\brfnbo\b|maldistribution|\basm2d\b|\basm3\b|\bmdea\b",
    re.IGNORECASE,
)
leaks = []
for f in esml_files:
    txt = f.read_text(encoding="utf-8", errors="ignore")
    for idx, line in enumerate(txt.splitlines(), 1):
        if forbidden_esml.search(line):
            leaks.append(f"{f.as_posix()}:{idx}: {line.strip()[:120]}")

assert not leaks, "Commercial/proprietary leaks in .esml:\n  " + "\n  ".join(leaks)
print("PASS: 0 duplicates, 0 empty shells, 0 tautologies, 0 commercial IP/proprietary leaks")
PY

echo "════ ALL ESL v2.0 GATES GREEN ════"
