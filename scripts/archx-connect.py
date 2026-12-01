#!/usr/bin/env python3
"""1-Click Universal AI Host Connector for ArchX MCP (zero external dependencies).

Supports macOS and Windows across Codex (App & CLI), Claude Code, Claude Desktop, Cursor,
Antigravity and VS Code / GitHub Copilot. By default installs a permanent launcher copy into
ArchX's data directory (so moving or deleting a checkout never breaks connected AI hosts),
installs ArchX skills/rules for supported hosts, backs up every config file atomically before
modifying it, and preserves all unrelated keys and TOML comments.

Usage:
  python3 scripts/archx-connect.py status [--json]
  python3 scripts/archx-connect.py connect [--host all|codex|claude-code|claude-desktop|cursor|antigravity|vscode] [--variant archx|archx-en] [--in-place] [--no-skills] [--verify] [--dry-run]
  python3 scripts/archx-connect.py disconnect [--host all|...] [--dry-run]
  python3 scripts/archx-connect.py doctor [--variant archx|archx-en] [--json]
"""

import argparse
import datetime
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import uuid
from typing import Any, Dict, List, Optional, Tuple

WINDOWS = sys.platform == "win32"
HOST_IDS = ("codex", "claude-code", "claude-desktop", "cursor", "antigravity", "vscode")


def home_dir() -> str:
    return os.path.expanduser(os.environ.get("ARCHX_CONNECT_HOME") or "~")


def app_data_dir(home: str) -> str:
    return os.environ.get("APPDATA") or os.path.join(home, "AppData", "Roaming")


def local_app_data_dir(home: str) -> str:
    return os.environ.get("LOCALAPPDATA") or os.path.join(home, "AppData", "Local")


def archx_data_dir(home: str) -> str:
    override = os.environ.get("ARCHX_DATA_DIRECTORY")
    if override:
        return override
    if WINDOWS:
        return os.path.join(app_data_dir(home), "ArchiGPT")
    return os.path.join(home, "Library", "Application Support", "ArchiGPT")


def has_mac_app(home: str, bundle: str) -> bool:
    if sys.platform != "darwin":
        return False
    override = os.environ.get("ARCHX_CONNECT_APPS_DIR")
    dirs = [d for d in override.split(os.pathsep) if d] if override is not None else ["/Applications", os.path.join(home, "Applications")]
    return any(os.path.isdir(os.path.join(base, bundle)) for base in dirs)


def host_specs(home: str) -> List[Dict[str, Any]]:
    appdata = app_data_dir(home)
    local_appdata = local_app_data_dir(home)
    return [
        {
            "id": "codex",
            "name": "Codex (App & CLI)",
            "format": "toml",
            "json_key": "mcpServers",
            "config_path": os.path.join(home, ".codex", "config.toml"),
            "installed": os.path.isdir(os.path.join(home, ".codex")) or has_mac_app(home, "Codex.app"),
        },
        {
            "id": "claude-code",
            "name": "Claude Code",
            "format": "json",
            "json_key": "mcpServers",
            "config_path": os.path.join(home, ".claude.json"),
            "installed": os.path.isfile(os.path.join(home, ".claude.json")) or os.path.isdir(os.path.join(home, ".claude")),
        },
        {
            "id": "claude-desktop",
            "name": "Claude Desktop",
            "format": "json",
            "json_key": "mcpServers",
            "config_path": os.path.join(appdata, "Claude", "claude_desktop_config.json") if WINDOWS
            else os.path.join(home, "Library", "Application Support", "Claude", "claude_desktop_config.json"),
            "installed": (os.path.isdir(os.path.join(appdata, "Claude")) or os.path.isdir(os.path.join(local_appdata, "AnthropicClaude"))) if WINDOWS
            else (os.path.isdir(os.path.join(home, "Library", "Application Support", "Claude")) or has_mac_app(home, "Claude.app")),
        },
        {
            "id": "cursor",
            "name": "Cursor",
            "format": "json",
            "json_key": "mcpServers",
            "config_path": os.path.join(home, ".cursor", "mcp.json"),
            "installed": os.path.isdir(os.path.join(home, ".cursor")) or has_mac_app(home, "Cursor.app"),
        },
        {
            "id": "antigravity",
            "name": "Antigravity",
            "format": "json",
            "json_key": "mcpServers",
            "config_path": os.path.join(home, ".gemini", "antigravity", "mcp_config.json"),
            "installed": os.path.isdir(os.path.join(home, ".gemini", "antigravity")) or has_mac_app(home, "Antigravity.app"),
        },
        {
            "id": "vscode",
            "name": "VS Code / GitHub Copilot",
            "format": "json",
            "json_key": "servers",
            "include_type": True,
            "config_path": os.path.join(appdata, "Code", "User", "mcp.json") if WINDOWS
            else os.path.join(home, "Library", "Application Support", "Code", "User", "mcp.json"),
            "installed": os.path.isdir(os.path.join(appdata, "Code")) if WINDOWS
            else (os.path.isdir(os.path.join(home, "Library", "Application Support", "Code")) or has_mac_app(home, "Visual Studio Code.app")),
        },
    ]


def plugin_root_dir() -> str:
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def default_launcher(variant: str) -> str:
    return os.path.join(plugin_root_dir(), variant, "scripts", "archx-mcp.cmd" if WINDOWS else "archx-mcp")


def install_stable_launcher(home: str, variant: str, dry_run: bool) -> str:
    source_dir = os.path.join(plugin_root_dir(), variant, "scripts")
    target_dir = os.path.join(archx_data_dir(home), "plugin", "bin", variant)
    target_cmd = os.path.join(target_dir, "archx-mcp.cmd" if WINDOWS else "archx-mcp")
    if dry_run:
        return target_cmd
    os.makedirs(target_dir, exist_ok=True)
    for name in ("archx-mcp", "archx-mcp.cmd", "archx_mcp_relay.py"):
        src = os.path.join(source_dir, name)
        dst = os.path.join(target_dir, name)
        if not os.path.isfile(src):
            continue
        with open(src, "rb") as fh:
            raw = fh.read()
        existing = None
        if os.path.isfile(dst):
            with open(dst, "rb") as fh:
                existing = fh.read()
        if existing != raw:
            tmp = os.path.join(target_dir, f".{name}.{uuid.uuid4().hex}.tmp")
            with open(tmp, "wb") as fh:
                fh.write(raw)
            if not WINDOWS and name == "archx-mcp":
                os.chmod(tmp, stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)
            os.replace(tmp, dst)
        elif not WINDOWS and name == "archx-mcp":
            os.chmod(dst, stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)
    return target_cmd


def skill_dir_for(host_id: str, home: str) -> Optional[str]:
    if host_id == "codex":
        return os.path.join(home, ".codex", "skills")
    if host_id == "claude-code":
        return os.path.join(home, ".claude", "skills")
    if host_id == "antigravity":
        return os.path.join(home, ".agents", "skills")
    return None


def install_host_skills(host_id: str, home: str, variant: str, dry_run: bool) -> List[str]:
    skills_src = os.path.join(plugin_root_dir(), variant, "skills")
    if not os.path.isdir(skills_src):
        return []
    installed: List[str] = []
    target_root = skill_dir_for(host_id, home)
    if target_root is not None:
        for entry in sorted(os.listdir(skills_src)):
            src_file = os.path.join(skills_src, entry, "SKILL.md")
            if not os.path.isfile(src_file):
                continue
            dst_file = os.path.join(target_root, f"archx-{entry}", "SKILL.md")
            installed.append(dst_file)
            if not dry_run:
                with open(src_file, "r", encoding="utf-8") as fh:
                    write_atomically(dst_file, fh.read(), backup=False)
        return installed
    if host_id == "cursor":
        primary = "architecture" if variant == "archx-en" else "architektur"
        src_file = os.path.join(skills_src, primary, "SKILL.md")
        if os.path.isfile(src_file):
            dst_file = os.path.join(home, ".cursor", "rules", "archx.mdc")
            installed.append(dst_file)
            if not dry_run:
                with open(src_file, "r", encoding="utf-8") as fh:
                    raw = fh.read()
                m = re.search(r"^description:\s*(.+)$", raw, re.MULTILINE)
                desc = m.group(1).strip() if m else "Architectural work with ArchX MCP tools"
                body = re.sub(r"^---[\s\S]*?---\s*", "", raw, count=1).strip()
                mdc = f"---\ndescription: {desc}\nalwaysApply: false\n---\n\n{body}\n"
                write_atomically(dst_file, mdc, backup=False)
    return installed


def remove_host_skills(host_id: str, home: str, dry_run: bool) -> List[str]:
    removed: List[str] = []
    target_root = skill_dir_for(host_id, home)
    if target_root and os.path.isdir(target_root):
        for entry in sorted(os.listdir(target_root)):
            full = os.path.join(target_root, entry)
            if entry.startswith("archx-") and os.path.isdir(full):
                removed.append(full)
                if not dry_run:
                    shutil.rmtree(full, ignore_errors=True)
    if host_id == "cursor":
        rule = os.path.join(home, ".cursor", "rules", "archx.mdc")
        if os.path.isfile(rule):
            removed.append(rule)
            if not dry_run:
                os.remove(rule)
    return removed


def read_text(path: str) -> Optional[str]:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        return None


def write_atomically(path: str, content: str, backup: bool = True) -> Optional[str]:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    backup_path: Optional[str] = None
    if backup and os.path.exists(path):
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H-%M-%S-%fZ")
        backup_path = f"{path}.archx-bak-{stamp}"
        shutil.copy2(path, backup_path)
    tmp_path = os.path.join(os.path.dirname(path), f".archx-connect-{uuid.uuid4().hex}.tmp")
    try:
        with open(tmp_path, "w", encoding="utf-8") as fh:
            fh.write(content)
        os.replace(tmp_path, path)
    except Exception:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        raise
    return backup_path


def read_toml_command(content: str, server_name: str = "archx") -> Optional[str]:
    header = f"[mcp_servers.{server_name}]"
    inside = False
    for raw in content.splitlines():
        trimmed = raw.strip()
        if trimmed.startswith("["):
            inside = trimmed == header
            continue
        if not inside:
            continue
        match = re.match(r'^command\s*=\s*"((?:[^"\\]|\\.)*)"', trimmed)
        if match:
            try:
                return json.loads(f'"{match.group(1)}"')
            except ValueError:
                return match.group(1)
    return None


def strip_toml_server(content: str, server_name: str = "archx") -> str:
    exact = f"[mcp_servers.{server_name}]"
    prefix = f"[mcp_servers.{server_name}."
    kept: List[str] = []
    skipping = False
    for line in content.splitlines():
        trimmed = line.strip()
        if trimmed.startswith("["):
            if trimmed == exact or trimmed.startswith(prefix):
                skipping = True
                if kept and kept[-1].strip() == "":
                    kept.pop()
                continue
            skipping = False
        if not skipping:
            kept.append(line)
    joined = re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).rstrip()
    return f"{joined}\n" if joined else ""


def build_toml_block(command: str, server_name: str = "archx") -> str:
    return "\n".join([
        f"[mcp_servers.{server_name}]",
        f"command = {json.dumps(command)}",
        "args = []",
        "startup_timeout_sec = 120",
        "tool_timeout_sec = 1020",
        'env_vars = ["ARCHX_APP", "ARCHX_DATA_DIRECTORY", "ARCHX_NO_LAUNCH"]',
    ]) + "\n"


def detect(home: str, server_name: str = "archx") -> List[Dict[str, Any]]:
    rows = []
    for spec in host_specs(home):
        content = read_text(spec["config_path"])
        current_command: Optional[str] = None
        if content is not None:
            if spec["format"] == "toml":
                current_command = read_toml_command(content, server_name)
            else:
                try:
                    parsed = json.loads(content)
                    container = parsed.get(spec["json_key"]) if isinstance(parsed, dict) else None
                    entry = container.get(server_name) if isinstance(container, dict) else None
                    if isinstance(entry, dict) and isinstance(entry.get("command"), str):
                        current_command = entry["command"]
                except ValueError:
                    current_command = None
        rows.append({
            "id": spec["id"],
            "name": spec["name"],
            "config_path": spec["config_path"],
            "installed": spec["installed"],
            "connected": current_command is not None,
            "current_command": current_command,
        })
    return rows


def connect_one(spec: Dict[str, Any], launcher: str, dry_run: bool, server_name: str = "archx") -> Tuple[bool, Optional[str]]:
    path = spec["config_path"]
    existing = read_text(path)
    if spec["format"] == "toml":
        base = strip_toml_server(existing, server_name) if existing else ""
        block = build_toml_block(launcher, server_name)
        next_content = f"{base}\n{block}" if base else block
    else:
        root: Dict[str, Any] = {}
        if existing and existing.strip():
            parsed = json.loads(existing)
            if not isinstance(parsed, dict):
                raise ValueError(f"{path}: expected top-level JSON object")
            root = parsed
        container = dict(root.get(spec["json_key"])) if isinstance(root.get(spec["json_key"]), dict) else {}
        entry: Dict[str, Any] = {"command": launcher, "args": []}
        if spec.get("include_type"):
            entry = {"type": "stdio", **entry}
        container[server_name] = entry
        root[spec["json_key"]] = container
        next_content = json.dumps(root, indent=2, ensure_ascii=False) + "\n"
    changed = existing != next_content
    if not changed or dry_run:
        return changed, None
    return True, write_atomically(path, next_content)


def disconnect_one(spec: Dict[str, Any], dry_run: bool, server_name: str = "archx") -> Tuple[bool, Optional[str]]:
    path = spec["config_path"]
    existing = read_text(path)
    if existing is None:
        return False, None
    if spec["format"] == "toml":
        next_content = strip_toml_server(existing, server_name)
    else:
        parsed = json.loads(existing)
        if not isinstance(parsed, dict):
            return False, None
        container = parsed.get(spec["json_key"])
        if not isinstance(container, dict) or server_name not in container:
            return False, None
        updated = dict(container)
        del updated[server_name]
        parsed[spec["json_key"]] = updated
        next_content = json.dumps(parsed, indent=2, ensure_ascii=False) + "\n"
    changed = existing != next_content
    if not changed or dry_run:
        return changed, None
    return True, write_atomically(path, next_content)


def selected_specs(home: str, targets: List[str], only_installed: bool) -> List[Dict[str, Any]]:
    specs = host_specs(home)
    wanted: List[str] = []
    for raw in targets:
        for item in raw.split(","):
            name = item.strip()
            if name and name not in wanted:
                wanted.append(name)
    if not wanted or wanted == ["all"]:
        return [s for s in specs if s["installed"]] if only_installed else specs
    by_id = {s["id"]: s for s in specs}
    result = []
    for item in wanted:
        if item == "all":
            return [s for s in specs if s["installed"]] if only_installed else specs
        if item not in by_id:
            raise ValueError(f"Unknown host '{item}'. Choose from: {', '.join(HOST_IDS)}, all")
        result.append(by_id[item])
    return result


def resolve_variant(lang: Optional[str], variant: Optional[str]) -> str:
    if variant in ("archx", "archx-en"):
        return variant
    return "archx-en" if lang == "en" else "archx"


def main() -> int:
    parser = argparse.ArgumentParser(description="1-Click Universal AI Host Connector for ArchX")
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Show detected AI hosts and ArchX connection status")
    p_status.add_argument("--json", action="store_true")

    p_connect = sub.add_parser("connect", help="Connect ArchX MCP + skills into one or all installed AI hosts")
    p_connect.add_argument("--host", action="append", default=[], help="Host id (repeatable or comma-separated) or 'all' (default: all installed)")
    p_connect.add_argument("--lang", choices=("de", "en"), default=None)
    p_connect.add_argument("--variant", choices=("archx", "archx-en"), default=None)
    p_connect.add_argument("--launcher", default=None, help="Explicit path to archx-mcp launcher")
    p_connect.add_argument("--in-place", action="store_true", help="Point directly to this folder's launcher instead of installing a permanent copy in ArchX's data dir")
    p_connect.add_argument("--no-skills", action="store_true", help="Skip installing ArchX skills/rules into supported hosts")
    p_connect.add_argument("--dry-run", action="store_true")
    p_connect.add_argument("--verify", action="store_true", help="Run live ArchX doctor check after writing configs")
    p_connect.add_argument("--no-doctor", action="store_true", help=argparse.SUPPRESS)

    p_disconnect = sub.add_parser("disconnect", help="Remove ArchX MCP entry and managed skills from one or all AI hosts")
    p_disconnect.add_argument("--host", action="append", default=[])
    p_disconnect.add_argument("--dry-run", action="store_true")

    p_doctor = sub.add_parser("doctor", help="Verify live ArchX connection via the relay")
    p_doctor.add_argument("--lang", choices=("de", "en"), default=None)
    p_doctor.add_argument("--variant", choices=("archx", "archx-en"), default=None)
    p_doctor.add_argument("--json", action="store_true")

    args = parser.parse_args()
    home = home_dir()

    if args.command == "status":
        rows = detect(home)
        if args.json:
            print(json.dumps(rows, indent=2, ensure_ascii=False))
        else:
            for row in rows:
                state = "CONNECTED" if row["connected"] else ("installed" if row["installed"] else "not found")
                print(f"  {row['id']:<15} {state:<10} {row['name']}  ({row['config_path']})")
        return 0

    if args.command == "doctor":
        variant = resolve_variant(args.lang, args.variant)
        launcher = default_launcher(variant)
        cmd = [launcher, "--doctor"] + (["--json"] if args.json else [])
        return subprocess.run(cmd, check=False).returncode

    if args.command == "connect":
        variant = resolve_variant(args.lang, args.variant)
        if args.launcher:
            launcher = os.path.abspath(args.launcher)
        elif args.in_place:
            launcher = os.path.abspath(default_launcher(variant))
        else:
            launcher = install_stable_launcher(home, variant, args.dry_run)
        host_args = args.host or ["all"]
        only_installed = host_args == ["all"]
        targets = selected_specs(home, host_args, only_installed=only_installed)
        if not targets:
            print("No installed AI hosts detected. Pass --host <id> (e.g. --host codex) to create a config explicitly.")
            return 0
        for spec in targets:
            changed, backup = connect_one(spec, launcher, args.dry_run)
            skills = [] if args.no_skills else install_host_skills(spec["id"], home, variant, args.dry_run)
            tag = "[dry-run]" if args.dry_run else ("updated" if changed else "unchanged")
            extras = []
            if skills:
                extras.append(f"+{len(skills)} skills")
            if backup:
                extras.append(f"backup: {backup}")
            suffix = f" ({', '.join(extras)})" if extras else ""
            print(f"  {spec['id']:<15} {tag:<10} {spec['config_path']}{suffix}")
        if args.verify and not args.dry_run and not args.no_doctor and os.path.exists(launcher):
            print("\nRunning live ArchX doctor check...")
            return subprocess.run([launcher, "--doctor"], check=False).returncode
        return 0

    if args.command == "disconnect":
        host_args = args.host or ["all"]
        targets = selected_specs(home, host_args, only_installed=False)
        for spec in targets:
            changed, backup = disconnect_one(spec, args.dry_run)
            removed_skills = remove_host_skills(spec["id"], home, args.dry_run)
            if changed or removed_skills:
                tag = "[dry-run]" if args.dry_run else "removed"
                extras = []
                if removed_skills:
                    extras.append(f"-{len(removed_skills)} skills")
                if backup:
                    extras.append(f"backup: {backup}")
                suffix = f" ({', '.join(extras)})" if extras else ""
                print(f"  {spec['id']:<15} {tag:<10} {spec['config_path']}{suffix}")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
