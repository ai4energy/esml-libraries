#!/usr/bin/env python3
"""ESML v3.0.1 开源社区标准库全量验证脚本（check / fmt 四向往返 / 全任务实跑 / 跨壳一致性夹具）。

本脚本独立运行于开源社区库根目录，不依赖任何外部私有仓库文件。
"""

from __future__ import annotations

import argparse
import concurrent.futures
import glob
import hashlib
import json
import math
import os
import pathlib
import sys
import time
from typing import Any, Optional

import jsonschema

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_ESML_PUBLIC_SHA256 = (
    "d31147fd50dde923f77925f7a50bfef26a4e2514db5f0f8219eb1d54b508cfef"
)

_WORKER_NATIVE: Any = None


def _sha256_file(path: str | os.PathLike[str]) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def _load_pinned_native(expected_sha256: Optional[str] = None) -> tuple[Any, str, str, int]:
    try:
        from esml import runtime as esml_runtime  # type: ignore
    except Exception as exc:
        print(
            f"[LURA-LIB-004] 无法导入 esml.runtime，请先安装 pylura 或配置 PYTHONPATH：{exc}",
            file=sys.stderr,
        )
        sys.exit(2)

    try:
        native = esml_runtime._get_native(None)
    except Exception as exc:
        print(f"[LURA-LIB-004] 加载本地 libesml_public 运行库失败：{exc}", file=sys.stderr)
        sys.exit(2)

    if native is None:
        print(
            "[LURA-LIB-004] 未找到本地 libesml_public 运行库；请安装运行库或设置 ESML_PUBLIC_LIB。",
            file=sys.stderr,
        )
        sys.exit(2)

    so_path = str(pathlib.Path(native.path).resolve())
    expected = (
        expected_sha256
        if expected_sha256 is not None
        else os.environ.get("ESML_PUBLIC_SHA256", DEFAULT_ESML_PUBLIC_SHA256)
    ).strip().lower()
    actual = _sha256_file(so_path)
    if not expected or actual != expected:
        print(
            "[LURA-LIB-004] 运行库 SHA-256 校验不符，已拒绝执行：\n"
            f"  文件：{so_path}\n"
            f"  期望：{expected or '(空)'}\n"
            f"  实际：{actual}",
            file=sys.stderr,
        )
        sys.exit(2)

    return native, actual, str(native.version()), int(native.abi_version())


def _init_worker(expected_sha256: str) -> None:
    global _WORKER_NATIVE
    _WORKER_NATIVE, _, _, _ = _load_pinned_native(expected_sha256=expected_sha256)


def _eval_component(
    args: tuple[str, dict[str, Any]],
) -> tuple[dict[str, Any], dict[str, dict[str, float]]]:
    repo_root_str, comp = args
    native = _WORKER_NATIVE
    if native is None:
        native, _, _, _ = _load_pinned_native()

    root = pathlib.Path(repo_root_str)
    cid = str(comp["component_id"])
    esml_rel = str(comp["esml_path"])
    xml_rel = str(comp["xml_path"])
    esml_file = root / esml_rel
    xml_file = root / xml_rel
    errors: list[str] = []

    if not esml_file.is_file():
        errors.append(f"缺少 ESML 源文件：{esml_rel}")
        return {"component_id": cid, "ok": False, "errors": errors, "tasks_pass": 0, "tasks_total": len(comp.get("tasks", []))}, {}
    if not xml_file.is_file():
        errors.append(f"缺少配对 XML 文件：{xml_rel}")
        return {"component_id": cid, "ok": False, "errors": errors, "tasks_pass": 0, "tasks_total": len(comp.get("tasks", []))}, {}

    esml_bytes = esml_file.read_bytes()
    xml_bytes = xml_file.read_bytes()
    src = esml_bytes.decode("utf-8")
    xml_disk = xml_bytes.decode("utf-8")

    # SPDX 许可头与哈希核对
    first_lines = src.splitlines()[:3]
    if not any("SPDX-License-Identifier: Apache-2.0" in ln for ln in first_lines):
        errors.append("文件头缺少 SPDX-License-Identifier: Apache-2.0")
    if hashlib.sha256(esml_bytes).hexdigest().lower() != comp.get("sha256_esml"):
        errors.append("sha256_esml 与 catalog.json 不一致")
    if hashlib.sha256(xml_bytes).hexdigest().lower() != comp.get("sha256_xml"):
        errors.append("sha256_xml 与 catalog.json 不一致")

    # 1) check 语法/类型/量纲
    chk = native.check(src)
    check_ok = bool(chk.get("ok"))
    if not check_ok:
        errors.append(f"check 失败：{chk.get('code')} {chk.get('message')}")
    elif int(chk.get("variables", -1)) != int(comp.get("variables", -2)):
        errors.append(
            f"实测变量数 {chk.get('variables')} 与 catalog.json 声明 {comp.get('variables')} 不一致"
        )

    # 2) fmt 四向往返
    fmt_ok = True
    r_canon = native.fmt(src, to_xml=False)
    if not (r_canon.get("ok") and str(r_canon["text"]) == src):
        fmt_ok = False
        errors.append("fmt(文本→规范文本) 与源文件不一致")

    r_xml = native.fmt(src, to_xml=True)
    if not (r_xml.get("ok") and str(r_xml["text"]) == xml_disk):
        fmt_ok = False
        errors.append("fmt(文本→XML) 与磁盘 .esml.xml 存在字节差异")
    else:
        r_rt = native.fmt(str(r_xml["text"]), to_xml=False)
        if not (r_rt.get("ok") and str(r_rt["text"]) == src):
            fmt_ok = False
            errors.append("fmt(文本→XML→文本) 未达到不动点")

    r_back = native.fmt(xml_disk, to_xml=False)
    if not (r_back.get("ok") and str(r_back["text"]) == src):
        fmt_ok = False
        errors.append("fmt(磁盘XML→文本) 与源 .esml 不一致")

    # 3) 全任务实跑
    tasks = comp.get("tasks", [])
    tasks_pass = 0
    obs_map: dict[str, dict[str, float]] = {}
    for t in tasks:
        tname = str(t["name"])
        run_res = native.run(src, tname)
        if run_res.get("ok"):
            tasks_pass += 1
            raw_obs = run_res.get("observables") or {}
            obs_map[f"{cid}::{tname}"] = {str(k): float(v) for k, v in raw_obs.items()}
        else:
            errors.append(f"任务 {tname} 运行失败：{run_res.get('code')} {run_res.get('message')}")

    return (
        {
            "component_id": cid,
            "check_ok": check_ok,
            "fmt_ok": fmt_ok,
            "tasks_pass": tasks_pass,
            "tasks_total": len(tasks),
            "ok": check_ok and fmt_ok and tasks_pass == len(tasks) and not errors,
            "errors": errors,
        },
        obs_map,
    )


def _validate_structure(repo_root: pathlib.Path) -> tuple[dict[str, Any], list[str]]:
    errors: list[str] = []
    lic_path = repo_root / "LICENSE"
    if not lic_path.is_file() or "Apache License" not in lic_path.read_text(encoding="utf-8").splitlines()[0]:
        errors.append("根目录 LICENSE 缺失或非 Apache License 2.0")

    cat_path = repo_root / "catalog.json"
    if not cat_path.is_file():
        return {}, [f"缺少 {cat_path}"]
    catalog = json.loads(cat_path.read_text(encoding="utf-8"))

    cat_schema_path = repo_root / "schemas" / "catalog.v1.schema.json"
    if cat_schema_path.is_file():
        jsonschema.validate(instance=catalog, schema=json.loads(cat_schema_path.read_text(encoding="utf-8")))
    else:
        errors.append("缺少 schemas/catalog.v1.schema.json")

    mf_schema_path = repo_root / "schemas" / "domain-manifest.v4.schema.json"
    mf_schema = json.loads(mf_schema_path.read_text(encoding="utf-8")) if mf_schema_path.is_file() else None
    if mf_schema is None:
        errors.append("缺少 schemas/domain-manifest.v4.schema.json")

    if "pro" in catalog.get("counts", {}):
        errors.append("开源仓 catalog.json 不得包含 counts.pro 字段")

    manifest_cids: set[str] = set()
    for mf_str in sorted(glob.glob(str(repo_root / "[0-9][0-9]-*" / "DOMAIN_MANIFEST.json"))):
        mf_path = pathlib.Path(mf_str)
        mf_data = json.loads(mf_path.read_text(encoding="utf-8"))
        if mf_schema is not None:
            jsonschema.validate(instance=mf_data, schema=mf_schema)
        if "license_sku" in mf_data:
            errors.append(f"{mf_path.relative_to(repo_root)}: 开源仓清单不得包含 license_sku")
        for c in mf_data.get("components", []):
            cid = str(c["component_id"])
            if c.get("tier") != "community":
                errors.append(f"{mf_path.relative_to(repo_root)}: 非 community 组件 {cid}")
            manifest_cids.add(cid)

    cat_cids: set[str] = set()
    for c in catalog.get("components", []):
        cid = str(c["component_id"])
        if c.get("tier") != "community":
            errors.append(f"catalog.json 含非 community 组件 {cid}")
        cat_cids.add(cid)

    if manifest_cids != cat_cids:
        errors.append(
            f"DOMAIN_MANIFEST.json ({len(manifest_cids)}) 与 catalog.json ({len(cat_cids)}) 组件集合不一致"
        )

    disk_esmls = sorted(
        p.relative_to(repo_root).as_posix()
        for p in repo_root.glob("[0-9][0-9]-*/**/*.esml")
        if p.is_file()
    )
    cat_esmls = sorted(str(c["esml_path"]) for c in catalog.get("components", []))
    if disk_esmls != cat_esmls:
        errors.append(
            f"磁盘 .esml 文件集 ({len(disk_esmls)}) 与 catalog.json ({len(cat_esmls)}) 不一致"
        )

    return catalog, errors


def _validate_conformance(
    repo_root: pathlib.Path,
    all_obs: dict[str, dict[str, float]],
) -> tuple[int, list[str]]:
    conf_path = repo_root / "tests" / "conformance" / "library_cases.json"
    if not conf_path.is_file():
        return 0, ["缺少跨壳一致性夹具 tests/conformance/library_cases.json"]
    data = json.loads(conf_path.read_text(encoding="utf-8"))
    cases = data.get("cases", [])
    if not cases:
        return 0, ["tests/conformance/library_cases.json 用例列表为空"]

    errors: list[str] = []
    for case in cases:
        cid = str(case["component_id"])
        task = str(case["task"])
        rtol = float(case.get("rtol", 1e-9))
        atol = float(case.get("atol", 1e-12))
        key = f"{cid}::{task}"
        actual_obs = all_obs.get(key)
        if actual_obs is None:
            errors.append(f"一致性夹具未找到实跑结果：{key}")
            continue
        for vname, expected_val in case.get("observables", {}).items():
            if vname not in actual_obs:
                errors.append(f"一致性夹具 {key} 缺少观测量 {vname}")
                continue
            actual_val = actual_obs[vname]
            exp_f = float(expected_val)
            if not (math.isfinite(actual_val) and math.isfinite(exp_f)):
                errors.append(f"一致性夹具 {key}.{vname} 出现非有限值")
                continue
            diff = abs(actual_val - exp_f)
            tol = max(atol, rtol * abs(exp_f))
            if diff > tol:
                errors.append(
                    f"一致性夹具 {key}.{vname} 偏差超限：期望={exp_f:.12g}，实际={actual_val:.12g}，误差={diff:.3e}"
                )
    return len(cases), errors


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="ESML v3.0.1 开源社区标准库全量验证（check / fmt 往返 / 全任务实跑 / 一致性夹具）"
    )
    parser.add_argument("--repo", default=str(REPO_ROOT), help="开源社区库根目录")
    parser.add_argument(
        "--workers",
        type=int,
        default=min(8, os.cpu_count() or 1),
        help="并发进程数（默认 min(8, CPU 核数)）",
    )
    args = parser.parse_args(argv)

    t0 = time.monotonic()
    _, rt_sha, rt_ver, rt_abi = _load_pinned_native()

    repo_root = pathlib.Path(args.repo).resolve()
    catalog, struct_errors = _validate_structure(repo_root)
    if struct_errors:
        for e in struct_errors:
            print(f"  [FAIL] {e}", file=sys.stderr)
        print(f"[run_all] FAIL：结构校验发现 {len(struct_errors)} 项错误", file=sys.stderr)
        return 1

    components = catalog.get("components", [])
    work_items = [(str(repo_root), comp) for comp in components]
    results: list[dict[str, Any]] = []
    all_obs: dict[str, dict[str, float]] = {}

    if args.workers <= 1:
        _init_worker(rt_sha)
        for item in work_items:
            res, obs = _eval_component(item)
            results.append(res)
            all_obs.update(obs)
    else:
        with concurrent.futures.ProcessPoolExecutor(
            max_workers=args.workers,
            initializer=_init_worker,
            initargs=(rt_sha,),
        ) as ex:
            for res, obs in ex.map(_eval_component, work_items):
                results.append(res)
                all_obs.update(obs)

    check_pass = sum(1 for r in results if r.get("check_ok"))
    fmt_pass = sum(1 for r in results if r.get("fmt_ok"))
    tasks_total = sum(int(r.get("tasks_total", 0)) for r in results)
    tasks_pass = sum(int(r.get("tasks_pass", 0)) for r in results)

    errors: list[str] = []
    for r in results:
        for e in r.get("errors", []):
            errors.append(f"{r['component_id']}: {e}")

    conf_count, conf_errors = _validate_conformance(repo_root, all_obs)
    errors.extend(conf_errors)

    dt = time.monotonic() - t0
    print(
        f"[run_all] 运行库 {rt_ver} (ABI {rt_abi}, {rt_sha[:8]}…) | "
        f"check {check_pass}/{len(components)} | fmt四向 {fmt_pass}/{len(components)} | "
        f"实跑 {tasks_pass}/{tasks_total} | 一致性夹具 {conf_count} 项 | 耗时 {dt:.2f}s"
    )
    if errors:
        for e in errors[:40]:
            print(f"  [FAIL] {e}", file=sys.stderr)
        if len(errors) > 40:
            print(f"  ... 另有 {len(errors) - 40} 项错误", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
