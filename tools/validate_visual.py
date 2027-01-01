#!/usr/bin/env python3
"""ESML v3.0.1 开源社区标准库 3NF 视觉绑定校验脚本（ai4e-visual-3nf/v2 Schema + R1–R8）。

本脚本独立运行于开源社区库根目录，不依赖私有仓库模块或黑名单文件。
"""

from __future__ import annotations

import argparse
import glob
import json
import pathlib
import re
import sys
from dataclasses import dataclass, field
from typing import Any, Optional

import jsonschema

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]

_RE_ZH = re.compile(r"[\u4e00-\u9fff]")
_STUDIO_T7_PENDING_ICONS = {"Pipe", "Vessel"}

_RE_BLOCK_START = re.compile(
    r"^(model|system)\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:\([^)]*\))?\s*\{"
)
_RE_PARAM = re.compile(
    r"^param\s+([A-Za-z_][A-Za-z0-9_]*)\s*:\s*([A-Za-z_][A-Za-z0-9_]*)"
    r"\s*(?:\[([^\]]+)\])?\s*=\s*(.+)$"
)
_RE_VAR = re.compile(
    r"^(?:(state)\s+)?var\s+([A-Za-z_][A-Za-z0-9_]*)\s*:\s*([A-Za-z_][A-Za-z0-9_]*)"
    r"\s*(?:\[([^\]]+)\])?(?:\s+(?:init|guess)\s+(.+))?$"
)
_RE_PORT = re.compile(
    r"^port\s+(?:(in|out|bidir)\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*:\s*([A-Za-z_][A-Za-z0-9_]*)$"
)
_RE_INST = re.compile(
    r"^inst\s+([A-Za-z_][A-Za-z0-9_]*)\s*:\s*([A-Za-z_][A-Za-z0-9_]*)$"
)


@dataclass(frozen=True)
class _ParamDecl:
    name: str
    unit: Optional[str]
    default: Optional[float]


@dataclass(frozen=True)
class _VarDecl:
    name: str
    unit: Optional[str]


@dataclass(frozen=True)
class _PortDecl:
    name: str
    port_type: str


@dataclass
class _BlockDecls:
    name: str
    kind: str
    params: dict[str, _ParamDecl] = field(default_factory=dict)
    vars: dict[str, _VarDecl] = field(default_factory=dict)
    ports: dict[str, _PortDecl] = field(default_factory=dict)
    insts: dict[str, str] = field(default_factory=dict)


@dataclass
class _ParsedEsml:
    models: dict[str, _BlockDecls] = field(default_factory=dict)
    systems: dict[str, _BlockDecls] = field(default_factory=dict)

    def get_block(self, name: str) -> Optional[_BlockDecls]:
        return self.models.get(name) or self.systems.get(name)


def _strip_line_comment(line: str) -> str:
    in_str = False
    escaped = False
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "/" and i + 1 < n and line[i + 1] == "/":
                return line[:i].strip()
        i += 1
    return line.strip()


def _brace_delta(code: str) -> int:
    in_str = False
    escaped = False
    delta = 0
    for ch in code:
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "{":
                delta += 1
            elif ch == "}":
                delta -= 1
    return delta


def _parse_esml(src: str) -> _ParsedEsml:
    res = _ParsedEsml()
    depth = 0
    cur: Optional[_BlockDecls] = None
    for raw_line in src.splitlines():
        code = _strip_line_comment(raw_line)
        if not code:
            continue
        if depth == 0:
            m_blk = _RE_BLOCK_START.match(code)
            if m_blk:
                kind, name = m_blk.group(1), m_blk.group(2)
                blk = _BlockDecls(name=name, kind=kind)
                if kind == "model":
                    res.models[name] = blk
                else:
                    res.systems[name] = blk
                cur = blk
        elif depth == 1 and cur is not None:
            if code.startswith("param "):
                m = _RE_PARAM.match(code)
                if m:
                    try:
                        dval: Optional[float] = float(m.group(4).strip())
                    except ValueError:
                        dval = None
                    cur.params[m.group(1)] = _ParamDecl(
                        name=m.group(1),
                        unit=m.group(3).strip() if m.group(3) else None,
                        default=dval,
                    )
            elif code.startswith("var ") or code.startswith("state "):
                m = _RE_VAR.match(code)
                if m:
                    cur.vars[m.group(2)] = _VarDecl(
                        name=m.group(2),
                        unit=m.group(4).strip() if m.group(4) else None,
                    )
            elif code.startswith("port "):
                m = _RE_PORT.match(code)
                if m:
                    cur.ports[m.group(2)] = _PortDecl(name=m.group(2), port_type=m.group(3))
            elif code.startswith("inst "):
                m = _RE_INST.match(code)
                if m:
                    cur.insts[m.group(1)] = m.group(2)
        depth += _brace_delta(code)
        if depth <= 0:
            depth = 0
            cur = None
    return res


def _resolve_ref(parsed: _ParsedEsml, root_name: str, ref: str) -> Optional[tuple[str, Any]]:
    if not ref:
        return None
    parts = ref.split(".")
    blk = parsed.get_block(root_name)
    if blk is None:
        return None
    for seg in parts[:-1]:
        sub = blk.insts.get(seg)
        if sub is None:
            return None
        blk = parsed.get_block(sub)
        if blk is None:
            return None
    leaf = parts[-1]
    if leaf in blk.ports:
        return ("port", blk.ports[leaf])
    if leaf in blk.params:
        return ("param", blk.params[leaf])
    if leaf in blk.vars:
        return ("var", blk.vars[leaf])
    return None


def _expected_domain_guard_refs(parsed: _ParsedEsml, model_name: str) -> set[str]:
    found: set[str] = set()
    for cand in ("domain_violation_alarm", "domainViolationAlarm"):
        res = _resolve_ref(parsed, model_name, cand)
        if res is not None and res[0] == "var":
            found.add(cand)
    blk = parsed.get_block(model_name)
    if blk is not None and blk.kind == "system":
        for iname in blk.insts:
            for cand in ("domain_violation_alarm", "domainViolationAlarm"):
                ref = f"{iname}.{cand}"
                res = _resolve_ref(parsed, model_name, ref)
                if res is not None and res[0] == "var":
                    found.add(ref)
    return found


def _load_studio_icon_keys(studio_icons_path: pathlib.Path) -> set[str]:
    src = studio_icons_path.read_text(encoding="utf-8")
    m = re.search(r"export\s+const\s+ISO_ICONS\s*=\s*\{(.*?)\n\};", src, re.S)
    if not m:
        raise RuntimeError(f"无法在 {studio_icons_path} 中解析 ISO_ICONS 导出块")
    keys = set(re.findall(r"^\s{2}([A-Za-z_][A-Za-z0-9_]*)\s*:\s*`", m.group(1), re.M))
    if not keys:
        raise RuntimeError(f"{studio_icons_path} 中 ISO_ICONS 键集合为空")
    return keys


def validate_visual(
    repo_root: pathlib.Path,
    studio_icons_path: Optional[pathlib.Path] = None,
) -> tuple[list[str], dict[str, int]]:
    errors: list[str] = []
    schema_path = repo_root / "schemas" / "visual-3nf.v2.schema.json"
    vocab_path = repo_root / "schemas" / "visual-vocab.v2.json"
    if not schema_path.is_file():
        return [f"缺少 Schema 文件：{schema_path}"], {}
    if not vocab_path.is_file():
        return [f"缺少词表文件：{vocab_path}"], {}

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    vocab = json.loads(vocab_path.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)

    valid_media = set(vocab.get("media", {}).keys())
    valid_icons = set(vocab.get("icon_keys", {}).keys())
    valid_symbols_25d = set(vocab.get("symbols_25d", []))
    display_units = vocab.get("display_units", {})

    for ikey, imeta in vocab.get("icon_keys", {}).items():
        sym = imeta.get("symbol_25d")
        if sym is not None and sym not in valid_symbols_25d:
            errors.append(f"schemas/visual-vocab.v2.json: icon_keys.{ikey}.symbol_25d='{sym}' 未登记")

    studio_keys: Optional[set[str]] = None
    if studio_icons_path is not None:
        studio_keys = _load_studio_icon_keys(studio_icons_path)
        expected = studio_keys | _STUDIO_T7_PENDING_ICONS
        if valid_icons - expected:
            errors.append(f"visual-vocab.v2.json 含未登记图标键：{sorted(valid_icons - expected)}")
        if studio_keys - valid_icons:
            errors.append(f"visual-vocab.v2.json 遗漏图标键：{sorted(studio_keys - valid_icons)}")

    manifest_paths = sorted(glob.glob(str(repo_root / "[0-9][0-9]-*" / "DOMAIN_MANIFEST.json")))
    if not manifest_paths:
        return [f"未在 {repo_root} 下找到任何 DOMAIN_MANIFEST.json"], {}

    stats = {"domains": 0, "bindings": 0, "ports": 0, "badges": 0, "params": 0}
    seen_cids: set[str] = set()

    for mf_str in manifest_paths:
        mf_path = pathlib.Path(mf_str)
        domain_dir = mf_path.parent
        domain_name = domain_dir.name
        vis_path = domain_dir / "visual-3nf.json"
        rel_vis = vis_path.relative_to(repo_root).as_posix()
        stats["domains"] += 1

        if not vis_path.is_file():
            errors.append(f"{domain_name}: 缺少 {rel_vis}")
            continue

        mf_data = json.loads(mf_path.read_text(encoding="utf-8"))
        manifest_comps = {str(c["component_id"]): c for c in mf_data.get("components", [])}
        vis_data = json.loads(vis_path.read_text(encoding="utf-8"))

        for se in sorted(validator.iter_errors(vis_data), key=lambda e: list(e.path)):
            loc = ".".join(str(p) for p in se.path) or "<root>"
            errors.append(f"{rel_vis}: Schema 校验失败 @ {loc}: {se.message}")

        if vis_data.get("domain") != domain_name:
            errors.append(f"{rel_vis}: domain='{vis_data.get('domain')}' 与目录名 '{domain_name}' 不一致")

        bindings = vis_data.get("bindings", [])
        vis_cids = [str(b.get("component_id", "")) for b in bindings]
        for cid in vis_cids:
            if cid in seen_cids:
                errors.append(f"{rel_vis}: component_id 重复：{cid}")
            seen_cids.add(cid)

        if set(vis_cids) != set(manifest_comps.keys()):
            errors.append(f"{rel_vis}: R1 失败：visual-3nf.json 与 DOMAIN_MANIFEST.json 组件集合不一致")

        for b in bindings:
            cid = str(b.get("component_id", ""))
            if cid not in manifest_comps:
                continue
            tier = str(manifest_comps[cid].get("tier", ""))
            stem, model_name = cid.split(":", 1)
            esml_abs = repo_root / f"{stem}.esml"
            if not esml_abs.is_file():
                errors.append(f"{rel_vis} [{cid}]: 源文件不存在 {stem}.esml")
                continue

            parsed = _parse_esml(esml_abs.read_text(encoding="utf-8"))
            stats["bindings"] += 1

            ikey = str(b.get("icon_key", ""))
            if ikey not in valid_icons:
                errors.append(f"{rel_vis} [{cid}]: R4 失败：未知 icon_key '{ikey}'")

            for fn in ("display_name", "short_desc"):
                if not _RE_ZH.search(str(b.get(fn, ""))):
                    errors.append(f"{rel_vis} [{cid}]: R7 失败：{fn} 缺少中文")

            has_acausal = False
            seen_pids: set[str] = set()
            for p in b.get("ports", []):
                stats["ports"] += 1
                pid = str(p.get("id", ""))
                if pid in seen_pids:
                    errors.append(f"{rel_vis} [{cid}]: 端口 id 重复 '{pid}'")
                seen_pids.add(pid)
                pkind = str(p.get("kind", ""))
                pref = str(p.get("esml_ref", ""))
                if str(p.get("medium", "")) not in valid_media:
                    errors.append(f"{rel_vis} [{cid}]: R4 失败：端口 '{pid}' 未知介质 '{p.get('medium')}'")
                if not _RE_ZH.search(str(p.get("label", ""))):
                    errors.append(f"{rel_vis} [{cid}]: R7 失败：端口 '{pid}' label 缺少中文")
                resolved = _resolve_ref(parsed, model_name, pref)
                if pkind == "acausal":
                    has_acausal = True
                    if resolved is None or resolved[0] != "port":
                        errors.append(f"{rel_vis} [{cid}]: R2 失败：acausal 端口 '{pid}' 未解析到 ESML port")
                    elif p.get("port_type") != resolved[1].port_type:
                        errors.append(f"{rel_vis} [{cid}]: R3 失败：acausal 端口 '{pid}' port_type 不一致")
                elif pkind == "signal_in":
                    if resolved is None or resolved[0] != "param":
                        errors.append(f"{rel_vis} [{cid}]: R2 失败：signal_in 端口 '{pid}' 未解析到 ESML param")
                    if p.get("dir") != "in":
                        errors.append(f"{rel_vis} [{cid}]: R2 失败：signal_in 端口 '{pid}' dir 必须为 'in'")
                elif pkind == "signal_out":
                    if resolved is None or resolved[0] != "var":
                        errors.append(f"{rel_vis} [{cid}]: R2 失败：signal_out 端口 '{pid}' 未解析到 ESML var")
                    if p.get("dir") != "out":
                        errors.append(f"{rel_vis} [{cid}]: R2 失败：signal_out 端口 '{pid}' dir 必须为 'out'")

            if bool(b.get("composable", False)) != has_acausal:
                errors.append(f"{rel_vis} [{cid}]: R3 失败：composable 与 acausal 端口存在性不一致")

            alarm_badges: list[dict[str, Any]] = []
            for bg in b.get("badges", []):
                stats["badges"] += 1
                bref = str(bg.get("esml_ref", ""))
                bunit = str(bg.get("unit", ""))
                resolved = _resolve_ref(parsed, model_name, bref)
                if resolved is None or resolved[0] != "var":
                    errors.append(f"{rel_vis} [{cid}]: R2 失败：浮标 '{bref}' 未解析到 ESML var")
                else:
                    esml_unit = resolved[1].unit or ""
                    if bunit != esml_unit:
                        errors.append(
                            f"{rel_vis} [{cid}]: R4 失败：浮标 '{bref}' 单位 '{bunit}' 与 ESML '{esml_unit}' 不一致"
                        )
                    du = bg.get("display_unit")
                    if du is not None and du != bunit and du not in display_units.get(bunit, {}):
                        errors.append(f"{rel_vis} [{cid}]: R4 失败：浮标 '{bref}' display_unit '{du}' 未登记")
                if not _RE_ZH.search(str(bg.get("label", ""))):
                    errors.append(f"{rel_vis} [{cid}]: R7 失败：浮标 '{bref}' label 缺少中文")
                if bg.get("slot") == "alarm":
                    alarm_badges.append(bg)

            if len(alarm_badges) != 1:
                errors.append(f"{rel_vis} [{cid}]: R6 失败：alarm 浮标数必须为 1，实际 {len(alarm_badges)}")
            else:
                guards = _expected_domain_guard_refs(parsed, model_name)
                if guards and alarm_badges[0].get("esml_ref") not in guards:
                    errors.append(f"{rel_vis} [{cid}]: R6 失败：alarm 浮标未引用模型域守卫 {sorted(guards)}")

            params = b.get("params", [])
            seen_prefs: set[str] = set()
            for pr in params:
                stats["params"] += 1
                pref = str(pr.get("esml_ref", ""))
                if pref in seen_prefs:
                    errors.append(f"{rel_vis} [{cid}]: 参数 '{pref}' 重复")
                seen_prefs.add(pref)
                punit = str(pr.get("unit", ""))
                resolved = _resolve_ref(parsed, model_name, pref)
                if resolved is None or resolved[0] != "param":
                    errors.append(f"{rel_vis} [{cid}]: R2 失败：参数 '{pref}' 未解析到 ESML param")
                else:
                    pdecl = resolved[1]
                    esml_unit = pdecl.unit or ""
                    if punit != esml_unit:
                        errors.append(
                            f"{rel_vis} [{cid}]: R4 失败：参数 '{pref}' 单位 '{punit}' 与 ESML '{esml_unit}' 不一致"
                        )
                    du = pr.get("display_unit")
                    if du is not None and du != punit and du not in display_units.get(punit, {}):
                        errors.append(f"{rel_vis} [{cid}]: R4 失败：参数 '{pref}' display_unit '{du}' 未登记")
                    lo, hi, step = float(pr["min"]), float(pr["max"]), float(pr["step"])
                    if not (lo < hi) or step <= 0:
                        errors.append(f"{rel_vis} [{cid}]: R5 失败：参数 '{pref}' 区间或步长非法")
                    elif pdecl.default is None or not (lo <= float(pdecl.default) <= hi):
                        errors.append(
                            f"{rel_vis} [{cid}]: R5 失败：参数 '{pref}' 默认值 {pdecl.default} 超出 [{lo}, {hi}]"
                        )
                for fn in ("label", "short_label", "hint"):
                    if not _RE_ZH.search(str(pr.get(fn, ""))):
                        errors.append(f"{rel_vis} [{cid}]: R7 失败：参数 '{pref}' {fn} 缺少中文")

            min_p = 3 if tier == "community" else 1
            if len(params) < min_p:
                errors.append(f"{rel_vis} [{cid}]: R8 失败：{tier} 参数数 {len(params)} < {min_p}")

    return errors, stats


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="ESML 开源社区标准库 3NF 视觉绑定校验（v2）")
    parser.add_argument("--repo", default=str(REPO_ROOT), help="开源社区库根目录")
    parser.add_argument("--studio-icons", default=None, help="可选：Studio icons.js 路径")
    args = parser.parse_args(argv)

    repo_root = pathlib.Path(args.repo).resolve()
    studio_icons = pathlib.Path(args.studio_icons).resolve() if args.studio_icons else None
    errors, stats = validate_visual(repo_root, studio_icons_path=studio_icons)
    if errors:
        for e in errors[:50]:
            print(f"  [FAIL] {e}", file=sys.stderr)
        if len(errors) > 50:
            print(f"  ... 另有 {len(errors) - 50} 项错误", file=sys.stderr)
        print(f"[validate_visual] FAIL：共发现 {len(errors)} 项 3NF 视觉契约错误", file=sys.stderr)
        return 1

    print(
        f"[validate_visual] PASS：{stats['domains']} 域 ai4e-visual-3nf/v2 Schema + R1–R8 全通过 | "
        f"绑定 {stats['bindings']} | 端口 {stats['ports']} | 浮标 {stats['badges']} | 参数 {stats['params']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
