# Project Instructions

This repository is the Agentic Development Starter: a modular workflow and governance layer for AI-assisted delivery. This page is the entry point for every AI coding tool, and for some of them it is the only rule file that loads by itself.

## Load The Rules

Copilot loads `.github/instructions/` automatically. If your tool does not, read these yourself before changing anything:

- `.github/instructions/core.instructions.md` — delivery rules, definition of done, blast radius, and how to choose a check.
- `.github/instructions/security.instructions.md` — the security baseline.
- `.github/instructions/memory.instructions.md` — what may be remembered, and where.
- The other files there whose `applyTo` pattern matches the files you will edit. Skip stacks this repository does not use.

`.github/copilot-instructions.md` holds the Copilot-specific baseline and is not repeated here.

## Non-Negotiable

- Never place secrets, tokens, credentials, or customer data in code, docs, logs, fixtures, or examples.
- Validate untrusted input at boundaries; enforce authorization, not authentication alone.
- Keep diffs small, focused, and inside the agreed scope.
- Do not merge, push, deploy, or delete work without explicit approval.
- Report validation as commands and results, never as a claim. A check that did not run is not a pass.

## Work In This Order

1. State the goal and how you will prove it works.
2. Look for a matching playbook in `.agents/skills/` and follow it.
3. Make the smallest change that meets the goal, with a test for new behavior.
4. Run the narrowest check that covers the change. `app/README.md` names the application's commands.
5. Update `CHANGELOG.md` for code and `DOC-CHANGELOG.md` for documentation.
6. After changing workflow files, run `bash .github/scripts/check-starter-workflow.sh` or `pwsh -NoProfile -File .github/scripts/check-starter-workflow.ps1`.

## Where To Go Next

- `QUICKSTART.md` — fastest path to a first change.
- `.github/agent-catalog.md` — specialist roles, handoff contract, and delegation triggers.
- `docs/runbooks/INDEX.md` — guidance by task.
- `docs/runbooks/starter-composition.md` — which file each tool actually loads.
- `.github/starter-modules.json` — every asset, by module.
