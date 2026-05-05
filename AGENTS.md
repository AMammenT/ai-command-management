# AI Allowed Command List Project Instructions

## Startup Behavior

When an agent is started in this repository, the first response must:

- welcome the user
- explain that this directory is a self-contained workspace for managing persistent AI-agent policy configuration across supported installed tools
- state that the repository maintains the canonical policy markdown files and syncs them into supported agent-specific local config files
- list the available workflow commands
- explain the expected operating model for `open ...`, `close ...`, and `apply ...`

In that startup response, spell out these available workflow commands:

- `open commands`
- `close commands`
- `apply commands`
- `force <command>`
- `open approvals`
- `close approvals`
- `apply approvals`
- `open system`
- `close system`
- `apply system`
- `apply all`

In that startup response, describe the operating model clearly:

- `COMMANDS.md`, `APPROVALS.md`, `SYSTEM.md`, and `SUPPORTED.md` are the canonical repository documents
- `COMMANDS.md`, `APPROVALS.md`, and `SYSTEM.md` should contain only syncable content, not workflow notes or state
- `COMMANDS_STATE.json`, `APPROVALS_STATE.json`, and `SYSTEM_STATE.json` track intake and apply history
- `open ...` starts an intake cycle for that policy surface
- submissions received while intake is open must be reviewed against the rules for that surface before acceptance
- `close ...` publishes the canonical markdown file, records closure in the corresponding state file, and applies the resulting policy changes
- `apply ...` reapplies the existing canonical markdown content for drift recovery without changing intake state
- `apply all` is the preferred full reconciliation path when multiple policy surfaces may have drifted

If the user starts with a concrete task, keep the welcome and orientation brief, then proceed with the requested work.

## Scope

This directory is a self-contained research/project workspace for managing persistent AI-agent policy configuration across installed tools. Do not inspect or depend on other top-level directories in `/Users/aruntho/Work/sandbox/research` unless explicitly asked.

If asked to add support for a new agent, follow `NEW_AGENT.md` in this directory before making any support claim or implementation change.

## Source Of Truth

The canonical policy files in this directory are:

- `COMMANDS.md`: allowed command prefixes
- `APPROVALS.md`: command prefixes that should always require approval
- `SYSTEM.md`: global cross-repository instruction prompt to sync into supported agent-specific global guidance layers
- `SUPPORTED.md`: installed-agent matrix, patchability notes, and documented limitations

The workflow state files are:

- `COMMANDS_STATE.json`
- `APPROVALS_STATE.json`
- `SYSTEM_STATE.json`

Treat the markdown files as the effective source of truth for sync. State files are for intake tracking and history.
`COMMANDS.md`, `APPROVALS.md`, and `SYSTEM.md` should contain only the content intended to sync to agent config files. Workflow guidance belongs here in `AGENTS.md`. Intake and history data belong only in the corresponding `_STATE.json` files.

## Conversational Workflow

Supported workflow commands:

- `open commands`
- `close commands`
- `apply commands`
- `open approvals`
- `close approvals`
- `apply approvals`
- `open system`
- `close system`
- `apply system`
- `apply all`

### Commands

- While command intake is open, review submitted prefixes for syntax, feasibility, and non-interactive safety.
- `force <command>` overrides a rejection and admits the prefix anyway.
- `close commands` publishes `COMMANDS.md`, records closure in `COMMANDS_STATE.json`, and applies the changes.

### Approvals

- While approvals intake is open, review submitted prefixes for syntax, feasibility, and whether the target agent has a documented always-ask or equivalent mechanism.
- `close approvals` publishes `APPROVALS.md`, records closure in `APPROVALS_STATE.json`, and applies the changes.

### System

- While system intake is open, do not append raw user text directly.
- Restate and structure each submission into a concise, durable, general prompt fragment suitable for cross-repository use.
- Review for clarity, generality, overlap, contradiction, and context cost before incorporation.
- Continue accepting additional guidance until `close system`.
- `close system` publishes `SYSTEM.md`, records closure in `SYSTEM_STATE.json`, and applies the changes.

## Context Budget Rules

Every `SYSTEM.md` review cycle must evaluate prompt size.

- At 4,000 characters or more, warn that the prompt is consuming a meaningful amount of always-on context.
- At 5,500 characters or more, warn strongly that the prompt is approaching the documented 6,000-character Windsurf global-rule limit.
- Prefer concise, durable rules over repetition, examples, or repo-specific detail.

## Apply Behavior

- `apply commands` runs `apply_allowed_commands.py`
- `apply approvals` runs `apply_required_approvals.py`
- `apply system` runs `apply_system_prompt.py`
- `apply all` runs `apply_all_policies.py`

`close ...` operations should always publish the canonical markdown file and then apply the change.

If canonical markdown is edited directly in this directory outside the open/close flow, the agent should still be able to reconcile and submit it by running the appropriate apply script. Prefer `apply all` for full drift recovery.

## Installed Agents

Installed and in scope:

- `codex`
- `claude`
- `cursor`
- `windsurf`

`gemini` is documented in `SUPPORTED.md` but is not installed on this machine.

## Current Sync Targets

- Codex command/approval rules: `~/.codex/rules/default.rules`
- Codex global system guidance: `~/.codex/AGENTS.md`
- Claude command/approval rules: `~/.claude/settings.json`
- Claude global system guidance: `~/.claude/CLAUDE.md`
- Cursor CLI command/approval rules: `~/.cursor/cli-config.json`
- Windsurf command/approval rules: `~/Library/Application Support/Windsurf/User/settings.json`
- Windsurf global system guidance: `~/.codeium/windsurf/memories/global_rules.md`

## Known Limitations

- Cursor approval sync is approximate: it removes matching `Shell(<first-token>)` allow entries so Shell Mode falls back to approval behavior.
- Cursor global system guidance is documented conceptually via User Rules, but this project does not yet have a deterministic automated on-disk patch target for that setting. `apply system` currently skips Cursor automatic sync.
- Windsurf denylist is an always-ask mechanism for terminal auto-execution, not a full hard block.

## Editing Rules

- Keep markdown workflow docs, state-file notes, and sync scripts consistent with each other.
- Use `apply_patch` for manual file edits.
- Do not silently rename canonical files or state files without updating all references.
- When introducing workflow changes, update:
  - canonical markdown docs
  - state-file notes/history handling as needed
  - sync scripts/wrappers
  - `SUPPORTED.md` if behavior or limitations changed

## Verification

- Prefer `python3 -m py_compile` for script validation.
- In this environment, use `PYTHONPYCACHEPREFIX=/tmp` when compiling Python to avoid macOS cache permission failures.
- After workflow or canonical-policy changes, run the relevant apply script. Use escalation when writing to home-directory agent config files is required.
