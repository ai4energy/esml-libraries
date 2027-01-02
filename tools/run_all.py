#!/usr/bin/env python3
"""ESML v3.0.1 开源社区标准库全量验证脚本（check / fmt 四向往返 / 全任务实跑 / 跨壳一致性夹具）。

本脚本独立运行于开源社区库根目录，仅使用 ``pylura`` 官方公共 API，支持 Linux 与 Windows 跨平台运行。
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

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]

#: 官方 v3.0.1 社区运行库发布物按平台钉死的 SHA-256 指纹
RUNTIME_SHA256_BY_PLATFORM: dict[str, str] = {
    "linux": "eb6ede4dd6d21df8b22d2b5949350545e5544bca2556f7b3bffb8f356749b3a3",
    "win32": "2d7c17ab5c12375e679b8f7dde8be2ef0a948c7d123153fe5794e27d84758151",
}
DEFAULT_ESML_PUBLIC_SHA256 = RUNTIME_SHA256_BY_PLATFORM["linux"]

_WORKER_READY: bool = False


def _import_jsonschema() -> Any:
    """按需导入 jsonschema，缺失时输出清晰中文安装提示并退出。"""
    try:
        import jsonschema  # type: ignore
    except ImportError:
        print(
            "[LURA-LIB-005] 缺少校验依赖 `jsonschema`，无法校验 catalog.json 与 DOMAIN_MANIFEST.json。\n"
            "  请先安装后再重新运行：\n"
            "    pip install jsonschema\n"
            "  或在本仓库根目录执行：\n"
            "    pip install -r tools/requirements.txt",
            file=sys.stderr,
        )
        sys.exit(2)
    return jsonschema


def _resolve_expected_sha256(
    expected_sha256: Optional[str] = None,
    *,
    platform_name: Optional[str] = None,
) -> str:
    """按优先级解析期望的社区运行库 SHA-256：显式参数 -> ESML_PUBLIC_SHA256 -> 按 sys.platform 自动匹配。"""
    if expected_sha256 is not None and expected_sha256.strip():
        return expected_sha256.strip().lower()

    env_sha = os.environ.get("ESML_PUBLIC_SHA256", "").strip()
    if env_sha:
        return env_sha.lower()

    plat = (platform_name or sys.platform).lower()
    if plat.startswith("win"):
        return RUNTIME_SHA256_BY_PLATFORM["win32"]
    if plat.startswith("linux"):
        return RUNTIME_SHA256_BY_PLATFORM["linux"]

    try:
        from pylura.stdlib import DEFAULT_RUNTIME_SHA256 as pylura_default_sha
    except Exception:
        pylura_default_sha = ""
    return str(pylura_default_sha or "").strip().lower()


def _verify_pinned_runtime(
    expected_sha256: Optional[str] = None,
) -> tuple[str, str, int]:
    """仅通过 pylura 公共 API 校验本地社区运行库 SHA-256 并返回 (sha256, version, abi_version)。"""
    try:
        import pylura
        from pylura import EsmlError
        from pylura.stdlib import LibraryError, verify_runtime_sha256
    except Exception as exc:
        print(
            "[LURA-LIB-004] 无法导入 pylura 公共 API，请先安装 pylura (>=0.2.0) 或配置 PYTHONPATH：\n"
            f"  详情：{exc}\n"
            "  安装示例：pip install pylura",
            file=sys.stderr,
        )
        sys.exit(2)

    expected = _resolve_expected_sha256(expected_sha256)
    if not expected:
        print(
            f"[LURA-LIB-004] 当前平台 ({sys.platform}) 无内置默认运行库 SHA-256，"
            "请显式设置环境变量 ESML_PUBLIC_SHA256 后重试。",
            file=sys.stderr,
        )
        sys.exit(2)

    try:
        actual_sha = verify_runtime_sha256(expected_sha256=expected)
    except (LibraryError, EsmlError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
    except Exception as exc:
        print(f"[LURA-LIB-004] 校验本地社区运行库失败：{exc}", file=sys.stderr)
        sys.exit(2)

    rt_ver = f"pylura-{getattr(pylura, '__version__', 'unknown')}"
    rt_abi = 3
    runtime_info_fn = getattr(pylura, "runtime_info", None)
    if callable(runtime_info_fn):
        try:
            info = runtime_info_fn()
            rt_ver = str(info.get("version") or rt_ver)
            rt_abi = int(info.get("abi_version") or rt_abi)
        except Exception as exc:
            print(f"[LURA-LIB-004] 读取本地社区运行库元信息失败：{exc}", file=sys.stderr)
            sys.exit(2)

    return actual_sha, rt_ver, rt_abi


def _init_worker(expected_sha256: str) -> None:
    global _WORKER_READY
    _verify_pinned_runtime(expected_sha256=expected_sha256)
    _WORKER_READY = True


def _eval_component(
    args: tuple[str, dict[str, Any]],
) -> tuple[dict[str, Any], dict[str, dict[str, float]]]:
    repo_root_str, comp = args
    if not _WORKER_READY:
        _verify_pinned_runtime()

    from pylura import EsmlError, load_esml, load_xml

    root = pathlib.Path(repo_root_str)
    cid = str(comp["component_id"])
    esml_rel = str(comp["esml_path"])
    xml_rel = str(comp["xml_path"])
    esml_file = root / esml_rel
    xml_file = root / xml_rel
    errors: list[str] = []

    if not esml_file.is_file():
        errors.append(f"缺少 ESML 源文件：{esml_rel}")
        return {
            "component_id": cid,
            "check_ok": False,
            "fmt_ok": False,
            "ok": False,
            "errors": errors,
            "tasks_pass": 0,
            "tasks_total": len(comp.get("tasks", [])),
        }, {}
    if not xml_file.is_file():
        errors.append(f"缺少配对 XML 文件：{xml_rel}")
        return {
            "component_id": cid,
            "check_ok": False,
            "fmt_ok": False,
            "ok": False,
            "errors": errors,
            "tasks_pass": 0,
            "tasks_total": len(comp.get("tasks", [])),
        }, {}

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

    doc = load_esml(src)

    # 1) check 语法/类型/量纲（纯 pylura 公共 API）
    check_ok = False
    try:
        chk = doc.check()
        check_ok = bool(chk.get("ok"))
        if not check_ok:
            errors.append(f"check 失败：{chk.get('code')} {chk.get('message')}")
        elif int(chk.get("variables", -1)) != int(comp.get("variables", -2)):
            check_ok = False
            errors.append(
                f"实测变量数 {chk.get('variables')} 与 catalog.json 声明 {comp.get('variables')} 不一致"
            )
    except EsmlError as exc:
        errors.append(f"check 失败：{exc.code} {exc}")

    # 2) fmt 四向往返（纯 pylura 公共 API）
    fmt_ok = True
    try:
        canon_text = doc.to_esml()
        if canon_text != src:
            fmt_ok = False
            errors.append("fmt(文本->规范文本) 与源文件不一致")
    except EsmlError as exc:
        fmt_ok = False
        errors.append(f"fmt(文本->规范文本) 失败：{exc.code} {exc}")

    try:
        xml_text = doc.to_xml()
        if xml_text != xml_disk:
            fmt_ok = False
            errors.append("fmt(文本->XML) 与磁盘 .esml.xml 存在字节差异")
        else:
            rt_text = load_xml(xml_text).to_esml()
            if rt_text != src:
                fmt_ok = False
                errors.append("fmt(文本->XML->文本) 未达到不动点")
    except EsmlError as exc:
        fmt_ok = False
        errors.append(f"fmt(文本->XML) 失败：{exc.code} {exc}")

    try:
        back_text = load_xml(xml_disk).to_esml()
        if back_text != src:
            fmt_ok = False
            errors.append("fmt(磁盘XML->文本) 与源 .esml 不一致")
    except EsmlError as exc:
        fmt_ok = False
        errors.append(f"fmt(磁盘XML->文本) 失败：{exc.code} {exc}")

    # 3) 全任务实跑（纯 pylura 公共 API）
    tasks = comp.get("tasks", [])
    tasks_pass = 0
    obs_map: dict[str, dict[str, float]] = {}
    for t in tasks:
        tname = str(t["name"])
        try:
            run_res = doc.run(task=tname)
            if run_res.get("ok"):
                tasks_pass += 1
                raw_obs = run_res.get("observables") or {}
                obs_map[f"{cid}::{tname}"] = {str(k): float(v) for k, v in raw_obs.items()}
            else:
                errors.append(f"任务 {tname} 运行失败：{run_res}")
        except EsmlError as exc:
            errors.append(f"任务 {tname} 运行失败：{exc.code} {exc}")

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


def _validate_structure(repo_root: pathlib.Path, jsonschema_mod: Any) -> tuple[dict[str, Any], list[str]]:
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
        jsonschema_mod.validate(instance=catalog, schema=json.loads(cat_schema_path.read_text(encoding="utf-8")))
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
            jsonschema_mod.validate(instance=mf_data, schema=mf_schema)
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
    parser.add_argument(
        "--sha256",
        default=None,
        help="可选：显式指定期望的社区运行库 SHA-256（优先级高于 ESML_PUBLIC_SHA256 与按平台自动匹配）",
    )
    args = parser.parse_args(argv)

    jsonschema_mod = _import_jsonschema()

    t0 = time.monotonic()
    rt_sha, rt_ver, rt_abi = _verify_pinned_runtime(expected_sha256=args.sha256)

    repo_root = pathlib.Path(args.repo).resolve()
    catalog, struct_errors = _validate_structure(repo_root, jsonschema_mod)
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
        f"[run_all] 运行库 {rt_ver} (ABI {rt_abi}, {rt_sha[:8]}...) | "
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
