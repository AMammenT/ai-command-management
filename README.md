# AI Allowed Command List

This repository manages persistent AI-agent policy configuration for a supported set of local agents. It keeps one canonical copy of:

- allowed command prefixes
- command prefixes that should always require approval
- global cross-repository system guidance

The repository then syncs those policies into each supported agent's local config files.

## Quick Start

1. Fork this repository.
2. Treat your fork as your private copy of this capability. It becomes the place where you track and manage your own rules.
3. Clone your fork to your machine.
4. Start an agent inside the clone directory.
5. Ask the agent what workflow commands are available in this repository.

Running an agent in the clone directory gives it the local `AGENTS.md` instructions, which tell it how this workflow works and what commands it should accept.

## Canonical Files

These markdown files are the source of truth:

- `COMMANDS.md`: allowed command prefixes
- `APPROVALS.md`: command prefixes that should always require approval
- `SYSTEM.md`: global persistent system guidance to sync into supported agents
- `SUPPORTED.md`: installed-agent matrix, patchability notes, and limitations

These state files track intake and apply history:

- `COMMANDS_STATE.json`
- `APPROVALS_STATE.json`
- `SYSTEM_STATE.json`

## Workflow Commands

Use these conversational commands with the agent running in this repository:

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

## What Each Workflow Does

### Commands

Use this flow to manage command prefixes that agents may run without asking every time.

The `force` keyword is an override for this workflow. Use `force <command>` only after a submitted command prefix was reviewed and rejected, but you still want it admitted into the current command-intake batch anyway. When accepted through `force`, the prefix is treated as approved for the current batch and will be published when `close commands` is run.

Typical sequence:

1. `open commands`
2. Submit one or more command prefixes for review.
3. If needed, use `force <command>` to override a rejection.
4. `close commands`

Closing the intake updates `COMMANDS.md` and applies the accepted rules to supported installed agents.

### Approvals

Use this flow to manage command prefixes that should always ask for approval.

Typical sequence:

1. `open approvals`
2. Submit one or more command prefixes for review.
3. `close approvals`

Closing the intake updates `APPROVALS.md` and applies the approval-required rules to supported installed agents.

### System

Use this flow to manage global system guidance that should follow you across repositories.

Typical sequence:

1. `open system`
2. Submit guidance in natural language.
3. Continue refining the structured guidance with the agent.
4. `close system`

Closing the intake updates `SYSTEM.md` and applies the guidance to supported installed agents where automatic sync is available.

## Reapplying Policies

If canonical markdown files were edited directly, or local agent configs drifted, reapply policies with:

- `apply commands`
- `apply approvals`
- `apply system`
- `apply all`

Prefer `apply all` for full reconciliation.

## Supported Agents

This repository currently manages policies for the installed agents documented in `SUPPORTED.md`:

- `codex`
- `claude`
- `cursor`
- `windsurf`

`gemini` is documented but not installed on this machine.

## Notes

- Keep policy edits consistent with the canonical markdown files.
- If you add support for a new agent, follow `NEW_AGENT.md` before making support claims or implementation changes.
- Sync scripts may need approval when they write into home-directory agent config files.
