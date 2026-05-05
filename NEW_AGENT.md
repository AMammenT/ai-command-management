# Adding Support For A New Agent

Use this guide when asked to add support for an AI agent that is not already covered by this project.

## Objective

Extend this project so the new agent can participate in the same workflow used here:

- allowed command prefixes from `COMMANDS.md`
- approval-required command prefixes from `APPROVALS.md`
- global cross-repository guidance from `SYSTEM.md`
- drift recovery through the relevant `apply ...` command or `apply all`

## Intake Checklist

Before making changes, establish:

- the agent name and product scope
- whether it is actually installed on this machine
- whether it has documented persistent config for:
  - command allowlists
  - always-ask or approval-required command rules
  - hard deny rules, if any
  - global cross-repository instruction or prompt files
- whether the config is user-local, project-local, or managed/admin-only
- whether the config can be patched safely and deterministically on disk

Do not assume feature parity with the already-supported agents.

## Research Standard

Use current official documentation, not memory alone, for any new agent support decision.

Capture:

- the authoritative doc URLs
- the exact file paths, settings keys, or rule syntax
- any documented precedence rules
- any documented limits, such as size caps or token/prompt constraints
- any limitations, such as:
  - no hard deny support
  - no per-command always-ask support
  - no deterministic local config file
  - UI-only configuration with no documented machine-editable backing store

If the mechanism is uncertain, record it as partial support rather than guessing.

## Decision Criteria

Mark the new agent as:

- `Yes` for patch mechanism known only if the documented behavior and the local patch target are both clear.
- `Partial` if some behavior is supported but important gaps remain.
- `No` or not applicable if the agent is not installed or no reliable patch mechanism exists.

Automatic sync should only be implemented when:

- the configuration target is stable enough to patch
- the patch behavior is deterministic
- the resulting change is reversible and understandable

## Implementation Steps

When support is justified, update all relevant project assets.

### Documentation

Update:

- `SUPPORTED.md`
- `AGENTS.md`
- this file if the onboarding guidance itself should improve

Document:

- installation status
- patchability
- allow/approval/system support
- limitations
- sources

### Sync Logic

Update:

- `sync_agent_policies.py`
- `apply_allowed_commands.py` if behavior changes indirectly
- `apply_required_approvals.py` if behavior changes indirectly
- `apply_system_prompt.py` if behavior changes indirectly
- `apply_all_policies.py` if aggregate behavior changes

Add only the narrow logic needed for the new agent:

- allowlist sync from `COMMANDS.md`
- approval-required sync from `APPROVALS.md`
- system-guidance sync from `SYSTEM.md`

Prefer managed-block writes for markdown-style instruction files so this project does not overwrite unrelated user content.

### Workflow Consistency

Keep these aligned:

- canonical markdown files
- state-file notes and history expectations
- sync scripts
- support matrix documentation

If adding support changes what `apply all` means, update every place that describes `apply all`.

## Local Validation

After changes:

- run `PYTHONPYCACHEPREFIX=/tmp python3 -m py_compile` for touched Python scripts
- read back the updated markdown docs
- if live agent config files are in scope, run the relevant apply script
- prefer `apply all` when multiple policy surfaces were changed

If writing to home-directory or application-support config files is required, use escalation appropriately.

## Permission Model

Before patching live agent config outside this workspace:

- confirm the agent is installed
- confirm the patch mechanism is known
- request or use the required execution approval for out-of-workspace writes

If the user only asked for research or planning, stop after documentation and implementation planning.

## Minimum Deliverable For Partial Support

If full automation is not possible, still provide:

- an updated `SUPPORTED.md` entry
- the documented limitation
- the exact reason automation is blocked
- the manual configuration path if it is known

That is preferable to inventing unsupported automation.
