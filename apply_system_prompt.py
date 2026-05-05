#!/usr/bin/env python3

from __future__ import annotations

from sync_agent_policies import SYSTEM_MD, print_system_summary, sync_system


def main() -> int:
    results, metrics, prompt = sync_system(record_history_entry=True)
    print_system_summary(SYSTEM_MD, prompt, results, metrics)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
