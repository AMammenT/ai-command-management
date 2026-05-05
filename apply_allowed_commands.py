#!/usr/bin/env python3

from __future__ import annotations

from sync_agent_policies import COMMANDS_MD, parse_backtick_list, print_summary, sync_commands


def main() -> int:
    commands = parse_backtick_list(COMMANDS_MD, "## Approved Command Prefixes")
    results = sync_commands(record_history_entry=True)
    print_summary("approved commands", COMMANDS_MD, commands, results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
