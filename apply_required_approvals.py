#!/usr/bin/env python3

from __future__ import annotations

from sync_agent_policies import APPROVALS_MD, parse_backtick_list, print_summary, sync_approvals


def main() -> int:
    commands = parse_backtick_list(APPROVALS_MD, "## Command Prefixes That Always Need Approval")
    results = sync_approvals(record_history_entry=True)
    print_summary("approval-required commands", APPROVALS_MD, commands, results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
