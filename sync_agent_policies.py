#!/usr/bin/env python3

from __future__ import annotations

import json
import math
import re
import shlex
from copy import deepcopy
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
COMMANDS_MD = BASE_DIR / "COMMANDS.md"
APPROVALS_MD = BASE_DIR / "APPROVALS.md"
SYSTEM_MD = BASE_DIR / "SYSTEM.md"
COMMANDS_STATE = BASE_DIR / "COMMANDS_STATE.json"
APPROVALS_STATE = BASE_DIR / "APPROVALS_STATE.json"
SYSTEM_STATE = BASE_DIR / "SYSTEM_STATE.json"
HOME = Path.home()

CODEX_ROOT = HOME / ".codex"
CODEX_RULES = CODEX_ROOT / "rules" / "default.rules"
CODEX_GLOBAL_AGENTS = CODEX_ROOT / "AGENTS.md"
CLAUDE_ROOT = HOME / ".claude"
CLAUDE_SETTINGS = CLAUDE_ROOT / "settings.json"
CLAUDE_GLOBAL_MD = CLAUDE_ROOT / "CLAUDE.md"
CURSOR_ROOT = HOME / ".cursor"
CURSOR_SETTINGS = CURSOR_ROOT / "cli-config.json"
CURSOR_USER_DIR = HOME / "Library" / "Application Support" / "Cursor" / "User"
CURSOR_USER_SETTINGS = CURSOR_USER_DIR / "settings.json"
WINDSURF_USER_DIR = HOME / "Library" / "Application Support" / "Windsurf" / "User"
WINDSURF_SETTINGS = WINDSURF_USER_DIR / "settings.json"
WINDSURF_MEMORIES_DIR = HOME / ".codeium" / "windsurf" / "memories"
WINDSURF_GLOBAL_RULES = WINDSURF_MEMORIES_DIR / "global_rules.md"

CLAUDE_SCHEMA = "https://json.schemastore.org/claude-code-settings.json"
SYSTEM_MANAGED_BEGIN = "<!-- BEGIN AI-ALLOWED-COMMAND-LIST SYSTEM SYNC -->"
SYSTEM_MANAGED_END = "<!-- END AI-ALLOWED-COMMAND-LIST SYSTEM SYNC -->"
SYSTEM_CONTEXT_WARNING_CHARS = 4000
SYSTEM_CONTEXT_CRITICAL_CHARS = 5500
WINDSURF_GLOBAL_RULE_LIMIT = 6000


def now_local_iso() -> str:
    return datetime.now().astimezone().strftime("%Y-%m-%dT%H:%M:%S%z")


def parse_backtick_list(path: Path, section_header: str) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    values: list[str] = []
    in_section = False

    for line in lines:
        if line.strip() == section_header:
            in_section = True
            continue
        if in_section and line.startswith("## "):
            break
        if not in_section:
            continue
        match = re.match(r"- `(.+)`$", line.strip())
        if match:
            values.append(match.group(1))

    return values


def parse_markdown_section(path: Path, section_header: str) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    captured: list[str] = []
    in_section = False

    for line in lines:
        if line.strip() == section_header:
            in_section = True
            continue
        if in_section and line.startswith("## "):
            break
        if in_section:
            captured.append(line)

    return "\n".join(captured).strip()


def parse_system_prompt(path: Path) -> str:
    body = parse_markdown_section(path, "## Canonical System Prompt")
    if body == "_No global system guidance captured yet._":
        return ""
    return body.strip()


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def load_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return deepcopy(default)
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    ensure_parent(path)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def dedupe_preserve_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        result.append(value)
    return result


def command_tokens(command: str) -> list[str]:
    return shlex.split(command)


def cursor_shell_token(command: str) -> str:
    tokens = command_tokens(command)
    return tokens[0] if tokens else command


def rule_line(command: str, decision: str) -> str:
    return f'prefix_rule(pattern={json.dumps(command_tokens(command))}, decision="{decision}")'


def add_codex_rules(commands: list[str], decision: str) -> int:
    if not CODEX_ROOT.exists():
        return -1

    ensure_parent(CODEX_RULES)
    existing_lines: list[str] = []
    if CODEX_RULES.exists():
        existing_lines = CODEX_RULES.read_text(encoding="utf-8").splitlines()

    existing = set(existing_lines)
    added = 0

    for command in commands:
        line = rule_line(command, decision)
        if line not in existing:
            existing_lines.append(line)
            existing.add(line)
            added += 1

    CODEX_RULES.write_text("\n".join(existing_lines).rstrip() + "\n", encoding="utf-8")
    return added


def load_claude_settings() -> dict:
    data = load_json(
        CLAUDE_SETTINGS,
        {
            "$schema": CLAUDE_SCHEMA,
            "permissions": {"allow": [], "ask": [], "deny": []},
        },
    )
    data.setdefault("$schema", CLAUDE_SCHEMA)
    permissions = data.setdefault("permissions", {})
    permissions.setdefault("allow", [])
    permissions.setdefault("ask", [])
    permissions.setdefault("deny", [])
    return data


def add_claude_permissions(commands: list[str], permission_key: str) -> int:
    if not CLAUDE_ROOT.exists():
        return -1

    data = load_claude_settings()
    permissions = data["permissions"]
    values = permissions.setdefault(permission_key, [])
    before = set(values)

    for command in commands:
        values.append(f"Bash({command})")
        values.append(f"Bash({command} *)")

    permissions[permission_key] = dedupe_preserve_order(values)
    write_json(CLAUDE_SETTINGS, data)
    return len(set(permissions[permission_key]) - before)


def load_cursor_settings() -> dict:
    data = load_json(
        CURSOR_SETTINGS,
        {
            "permissions": {"allow": [], "deny": []},
            "version": 1,
        },
    )
    permissions = data.setdefault("permissions", {})
    permissions.setdefault("allow", [])
    permissions.setdefault("deny", [])
    data.setdefault("version", 1)
    return data


def add_cursor_allow(commands: list[str]) -> int:
    if not CURSOR_ROOT.exists():
        return -1

    data = load_cursor_settings()
    permissions = data["permissions"]
    allow = permissions["allow"]
    before = set(allow)

    for command in commands:
        allow.append(f"Shell({cursor_shell_token(command)})")

    permissions["allow"] = dedupe_preserve_order(allow)
    write_json(CURSOR_SETTINGS, data)
    return len(set(permissions["allow"]) - before)


def apply_cursor_prompt(commands: list[str]) -> int:
    if not CURSOR_ROOT.exists():
        return -1

    data = load_cursor_settings()
    permissions = data["permissions"]
    allow = permissions["allow"]
    deny = permissions["deny"]

    removed = 0
    for command in commands:
        token = f"Shell({cursor_shell_token(command)})"
        while token in allow:
            allow.remove(token)
            removed += 1
        while token in deny:
            deny.remove(token)
            removed += 1

    permissions["allow"] = dedupe_preserve_order(allow)
    permissions["deny"] = dedupe_preserve_order(deny)
    write_json(CURSOR_SETTINGS, data)
    return removed


def load_windsurf_settings() -> dict:
    return load_json(WINDSURF_SETTINGS, {})


def add_windsurf_list(commands: list[str], key: str) -> int:
    if not WINDSURF_USER_DIR.exists():
        return -1

    data = load_windsurf_settings()
    values = data.setdefault(key, [])
    before = set(values)
    values.extend(commands)
    data[key] = dedupe_preserve_order(values)
    write_json(WINDSURF_SETTINGS, data)
    return len(set(data[key]) - before)


def join_text_sections(parts: list[str]) -> str:
    normalized = [part.strip() for part in parts if part and part.strip()]
    if not normalized:
        return ""
    return "\n\n".join(normalized) + "\n"


def sync_managed_markdown(path: Path, content: str) -> int:
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    start = existing.find(SYSTEM_MANAGED_BEGIN)
    end = existing.find(SYSTEM_MANAGED_END)
    managed_present = start != -1 and end != -1 and end >= start

    if content.strip():
        managed_block = f"{SYSTEM_MANAGED_BEGIN}\n{content.strip()}\n{SYSTEM_MANAGED_END}"
    else:
        managed_block = ""

    if managed_present:
        before = existing[:start]
        after = existing[end + len(SYSTEM_MANAGED_END) :]
        rebuilt = join_text_sections([before, managed_block, after])
    elif managed_block:
        rebuilt = join_text_sections([existing, managed_block])
    else:
        rebuilt = existing

    if rebuilt == existing:
        return 0

    if rebuilt or path.exists():
        ensure_parent(path)
        path.write_text(rebuilt, encoding="utf-8")

    return 1


def sync_codex_system_prompt(content: str) -> int:
    if not CODEX_ROOT.exists():
        return -1
    return sync_managed_markdown(CODEX_GLOBAL_AGENTS, content)


def sync_claude_system_prompt(content: str) -> int:
    if not CLAUDE_ROOT.exists():
        return -1
    return sync_managed_markdown(CLAUDE_GLOBAL_MD, content)


def sync_cursor_system_prompt(content: str) -> int:
    if not CURSOR_ROOT.exists() and not CURSOR_USER_DIR.exists():
        return -1
    # Cursor documents global User Rules, but the stable on-disk settings key is
    # not captured in the current workflow, so sync remains reference-only.
    _ = content
    return -2


def sync_windsurf_system_prompt(content: str) -> int:
    if not WINDSURF_MEMORIES_DIR.exists():
        return -1
    if len(content) > WINDSURF_GLOBAL_RULE_LIMIT:
        return -3
    return sync_managed_markdown(WINDSURF_GLOBAL_RULES, content)


def system_prompt_metrics(content: str) -> dict[str, object]:
    chars = len(content)
    lines = 0 if not content else len(content.splitlines())
    approx_tokens = 0 if not content else max(math.ceil(chars / 4), len(content.split()))
    warning_level = "none"
    warning = ""

    if chars >= SYSTEM_CONTEXT_CRITICAL_CHARS:
        warning_level = "high"
        warning = (
            "The global system prompt is large and is approaching the documented "
            "6,000-character Windsurf global-rule limit."
        )
    elif chars >= SYSTEM_CONTEXT_WARNING_CHARS:
        warning_level = "warn"
        warning = (
            "The global system prompt is getting large and will consume a "
            "meaningful chunk of model context on every turn."
        )

    return {
        "chars": chars,
        "lines": lines,
        "approxTokens": approx_tokens,
        "warningLevel": warning_level,
        "warning": warning,
    }


def record_history(state_path: Path, event: dict) -> None:
    data = load_json(state_path, {"history": []})
    history = data.setdefault("history", [])
    history.append(event)
    write_json(state_path, data)


def sync_commands(record_history_entry: bool = True) -> dict[str, int]:
    commands = parse_backtick_list(COMMANDS_MD, "## Approved Command Prefixes")
    results = {
        "codex": add_codex_rules(commands, "allow"),
        "claude": add_claude_permissions(commands, "allow"),
        "cursor": add_cursor_allow(commands),
        "windsurf": add_windsurf_list(commands, "windsurf.cascadeCommandsAllowList"),
    }

    if record_history_entry:
        record_history(
            COMMANDS_STATE,
            {
                "eventAt": now_local_iso(),
                "type": "apply",
                "scope": "commands",
                "commands": commands,
                "targets": list(results.keys()),
                "result": "applied",
            },
        )

    return results


def sync_approvals(record_history_entry: bool = True) -> dict[str, int]:
    commands = parse_backtick_list(APPROVALS_MD, "## Command Prefixes That Always Need Approval")
    results = {
        "codex": add_codex_rules(commands, "prompt"),
        "claude": add_claude_permissions(commands, "ask"),
        "cursor": apply_cursor_prompt(commands),
        "windsurf": add_windsurf_list(commands, "windsurf.cascadeCommandsDenyList"),
    }

    if record_history_entry:
        record_history(
            APPROVALS_STATE,
            {
                "eventAt": now_local_iso(),
                "type": "apply",
                "scope": "approvals",
                "commands": commands,
                "targets": list(results.keys()),
                "result": "applied",
            },
        )

    return results


def sync_system(record_history_entry: bool = True) -> tuple[dict[str, int], dict[str, object], str]:
    prompt = parse_system_prompt(SYSTEM_MD)
    metrics = system_prompt_metrics(prompt)
    results = {
        "codex": sync_codex_system_prompt(prompt),
        "claude": sync_claude_system_prompt(prompt),
        "cursor": sync_cursor_system_prompt(prompt),
        "windsurf": sync_windsurf_system_prompt(prompt),
    }

    if record_history_entry:
        record_history(
            SYSTEM_STATE,
            {
                "eventAt": now_local_iso(),
                "type": "apply",
                "scope": "system",
                "targets": list(results.keys()),
                "result": "applied",
                "metrics": metrics,
            },
        )

    return results, metrics, prompt


def result_message(count: int) -> str:
    if count == -1:
        return "skipped (not installed)"
    if count == -2:
        return "skipped (global patch mechanism not automated)"
    if count == -3:
        return "skipped (content exceeds supported size limit)"
    return f"{count} changes"


def print_summary(label: str, source: Path, commands: list[str], results: dict[str, int]) -> None:
    print(f"Applied {len(commands)} {label} from {source}")
    for target, count in results.items():
        print(f"{target}: {result_message(count)}")


def print_system_summary(source: Path, prompt: str, results: dict[str, int], metrics: dict[str, object]) -> None:
    print(f"Applied system guidance from {source}")
    print(f"chars: {metrics['chars']}")
    print(f"approx_tokens: {metrics['approxTokens']}")
    print(f"lines: {metrics['lines']}")
    print(f"content_present: {'yes' if prompt else 'no'}")
    if metrics["warning"]:
        print(f"warning: {metrics['warning']}")
    for target, count in results.items():
        print(f"{target}: {result_message(count)}")
