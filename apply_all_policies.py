#!/usr/bin/env python3

from __future__ import annotations

from sync_agent_policies import (
    APPROVALS_MD,
    COMMANDS_MD,
    SYSTEM_MD,
    parse_backtick_list,
    print_summary,
    print_system_summary,
    sync_approvals,
    sync_commands,
    sync_system,
)


def main() -> int:
    command_prefixes = parse_backtick_list(COMMANDS_MD, "## Approved Command Prefixes")
    approval_prefixes = parse_backtick_list(APPROVALS_MD, "## Command Prefixes That Always Need Approval")
    command_results = sync_commands(record_history_entry=True)
    approval_results = sync_approvals(record_history_entry=True)
    system_results, system_metrics, system_prompt = sync_system(record_history_entry=True)

    print_summary("approved commands", COMMANDS_MD, command_prefixes, command_results)
    print_summary("approval-required commands", APPROVALS_MD, approval_prefixes, approval_results)
    print_system_summary(SYSTEM_MD, system_prompt, system_results, system_metrics)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
