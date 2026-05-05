# Supported Agents

Last updated: 2026-04-29

## Installed Set

Confirmed by user on 2026-04-29:

- `codex`
- `claude`
- `cursor`
- `windsurf`

## Requested Agents

| Agent | Requested | Installed | Patch mechanism known | Patch permission | Notes |
| --- | --- | --- | --- | --- | --- |
| Codex | Yes | Yes | Yes | Granted and applied | `~/.codex/rules/default.rules` now allows `ps`, `ls`, `lsof`, `cat`, `./ts-build/script.sh`, `mvn`, and `nix-shell` via `prefix_rule(..., decision = "allow")`. |
| Claude | Yes | Yes | Yes | Granted and applied | `~/.claude/settings.json` now allows `ps`, `ls`, `lsof`, `cat`, `./ts-build/script.sh`, `mvn`, and `nix-shell`, with both exact and argument-bearing forms where applicable. |
| Cursor | Yes | Yes | Partial | Granted and applied | `~/.cursor/cli-config.json` now allows `Shell(ps)`, `Shell(ls)`, `Shell(lsof)`, `Shell(cat)`, `Shell(./ts-build/script.sh)`, `Shell(mvn)`, and `Shell(nix-shell)`. Editor-side dynamic approvals remain separate. |
| Windsurf | Yes | Yes | Yes | Granted and applied | `~/Library/Application Support/Windsurf/User/settings.json` now includes `windsurf.cascadeCommandsAllowList` entries for `ps`, `ls`, `lsof`, `cat`, `./ts-build/script.sh`, `mvn`, and `nix-shell`. |
| Gemini | Yes | No | Yes | Not applicable | Not installed per user. No change should be made. |

## Approval Reference

| Agent | Always require approval support | Hard deny support | Sync behavior notes |
| --- | --- | --- | --- |
| Codex | Yes | Yes | `decision = "prompt"` is the native always-ask equivalent. `decision = "forbidden"` is the hard deny. Approval sync writes prompt rules to `~/.codex/rules/default.rules`. |
| Claude | Yes | Yes | `permissions.ask` is the native always-ask equivalent. `permissions.deny` is the hard deny. Managed settings can enforce this org-wide. |
| Cursor | Partial | Yes | Cursor CLI documents `allow` and `deny`, but not a dedicated per-command `ask` token. Approval sync uses the practical CLI approximation: remove matching `Shell(<first-token>)` entries from the user allowlist so Shell Mode uses its normal approval flow. Because Cursor permissions key off the first token only, approval granularity is broader than the full submitted prefix. |
| Windsurf | Yes | Partial | `windsurf.cascadeCommandsDenyList` is the documented always-ask equivalent for terminal auto-execution: the command never auto-runs and always requires approval. This is not a full hard block for terminal use. |
| Gemini | Yes | Yes | Gemini CLI policy rules support `ask_user` and `deny`, with admin-tier policies overriding lower tiers. Gemini is not installed on this machine. |

## Global System Guidance Reference

| Agent | Global persistent guidance layer | Auto-sync support | Sync behavior notes |
| --- | --- | --- | --- |
| Codex | `~/.codex/AGENTS.md` | Yes | `apply system` writes a managed block into the global Codex `AGENTS.md` file. |
| Claude | `~/.claude/CLAUDE.md` | Yes | `apply system` writes a managed block into the global Claude memory file. |
| Cursor | User Rules in Cursor Settings > Rules | Partial | Cursor documents global User Rules that are always applied, but this workflow does not yet have a deterministic documented on-disk patch target for them, so `apply system` currently skips Cursor automatic sync. |
| Windsurf | `~/.codeium/windsurf/memories/global_rules.md` | Yes | `apply system` writes a managed block into the documented global rules file. Windsurf documents a 6,000-character limit for this file, which is the effective smallest system-guidance budget across the installed agents. |
| Gemini | `~/.gemini/GEMINI.md` | Not applicable | Gemini supports a global context file, but Gemini is not installed on this machine. |

## Sources

- Codex config reference: <https://developers.openai.com/codex/config-reference>
- Codex AGENTS.md: <https://developers.openai.com/codex/guides/agents-md>
- Claude Code memory: <https://code.claude.com/docs/en/memory>
- Claude Code settings: <https://docs.anthropic.com/en/docs/claude-code/settings>
- Cursor CLI permissions: <https://docs.cursor.com/cli/reference/permissions>
- Cursor rules: <https://docs.cursor.com/en/context/rules>
- Cursor terminal behavior: <https://docs.cursor.com/en/agent/terminal>
- Windsurf memories and rules: <https://docs.windsurf.com/windsurf/cascade/memories>
- Windsurf AGENTS.md: <https://docs.windsurf.com/windsurf/cascade/agents-md>
- Windsurf terminal settings: <https://docs.windsurf.com/windsurf/terminal>
- Gemini context files: <https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/gemini-md.md>
- Gemini CLI settings: <https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/settings.md>
- Gemini shell tool restrictions: <https://github.com/google-gemini/gemini-cli/blob/main/docs/tools/shell.md>

## Sync Operation

`apply commands` should run [apply_allowed_commands.py](/Users/aruntho/Work/sandbox/research/ai-allowed-command-list/apply_allowed_commands.py) to replay the canonical approved prefixes from [COMMANDS.md](/Users/aruntho/Work/sandbox/research/ai-allowed-command-list/COMMANDS.md) into the supported installed agent configs.

`apply approvals` should run [apply_required_approvals.py](/Users/aruntho/Work/sandbox/research/ai-allowed-command-list/apply_required_approvals.py) to replay the canonical approval-required prefixes from [APPROVALS.md](/Users/aruntho/Work/sandbox/research/ai-allowed-command-list/APPROVALS.md) into the supported installed agent configs.

`apply system` should run [apply_system_prompt.py](/Users/aruntho/Work/sandbox/research/ai-allowed-command-list/apply_system_prompt.py) to replay the canonical global system guidance from [SYSTEM.md](/Users/aruntho/Work/sandbox/research/ai-allowed-command-list/SYSTEM.md) into the supported installed agent configs.

`apply all` should run [apply_all_policies.py](/Users/aruntho/Work/sandbox/research/ai-allowed-command-list/apply_all_policies.py) to sync command allows, approval-required prefixes, and global system guidance together. This should be the preferred full reconciliation path when any of the canonical policy files may have drifted.
