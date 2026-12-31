# Starter Composition Runbook

This runbook explains how to adapt the starter to a target repository without dragging along stack-specific assumptions that do not apply.

If the target repository already has a populated `.github` folder, follow `docs/runbooks/adopting-existing-github.md` first and treat this runbook as the composition reference after baseline merge decisions are made.
Do not assume sample file names or paths exist in every target repository; map assets by purpose and available source-of-truth docs.

## How Instruction Files Load

The starter uses three instruction layers, and they do not all load on every request.

| Layer | Files | When it loads |
| --- | --- | --- |
| Cross-agent entry point | `AGENTS.md` at the repository root | When the harness supports `AGENTS.md` |
| Repository baseline | `.github/copilot-instructions.md` | Always, on every request |
| Always-on instructions | `core`, `security`, and `memory` (`applyTo: "**/*"`) | Always, alongside the baseline |
| Scoped instructions | Every other `*.instructions.md` | Only when a file matching its `applyTo` glob is in context |

Consequences worth knowing:

- `AGENTS.md` and `.github/agent-catalog.md` are different files with different jobs. The root `AGENTS.md` is the cross-agent entry point that harnesses load. `.github/agent-catalog.md` is the agent catalog: repo truth that the README points at and the validators check, not an injected instruction file. The catalog is deliberately not named `AGENTS.md` so the two roles cannot be confused.
- The root `AGENTS.md` must stay at the repository root. A file named `AGENTS.md` in a subfolder is discovered only as a nested instruction file, which several harnesses leave disabled by default.
- `AGENTS.md` is a cross-agent format, not a single-vendor one. Copilot, Codex, and the VS Code Local harness read it; Claude Code reads `CLAUDE.md` instead. OpenCode and Hermes read it too, and it is the only rule file they load by themselves, so it carries the essential rules in short form. Keep it brief and consistent with `core` and `security`, because Copilot loads all three.
- Always-on content costs tokens on every request. Keep `copilot-instructions.md` a thin router; put detail in `core` or `security` rather than restating the same rule in both.
- A scoped instruction whose glob never matches a real path is dead weight. Check the glob against the repo's actual layout.
- Overlapping globs stack. `frontend`, `react`, and `nextjs` all match `**/*.{ts,tsx,js,jsx}`, so enabling all three loads all three for every TypeScript file. That is intentional framework layering, but it is a token cost.
- `phaser.instructions.md` and `js.phaser4.instructions.md` share a glob. Enable exactly one.
- An instruction file without `applyTo` does not load predictably. The manifest check fails when a manifest-listed instruction file omits it.

"Always applied" means always injected as context. It is not enforcement: nothing prevents a model from ignoring an instruction.
## 1. Start With Core Modules

Keep these modules in almost every repo:

- `CHANGELOG.md`
- `DOC-CHANGELOG.md`
- `.github/copilot-instructions.md`
- `.github/instructions/core.instructions.md`
- `.github/instructions/security.instructions.md`
- `.github/starter-modules.json`
- `.github/roles/tool-access.json`
- `.github/hooks/agent-policy.json`
- `.github/hooks/policy-rules.tsv`
- `docs/adr/0000-template.md`
- `docs/runbooks/adopting-existing-github.md` for existing repos with pre-existing `.github` assets

These files define the baseline delivery rules, safety posture, hook contract, module registry, and the default traceability logs for implementation and documentation changes.

For adoption mode selection, use `docs/runbooks/starter-adoption.md` before enabling optional modules.

Keep the logs split on purpose:

- `CHANGELOG.md` for source code, scripts, executable config, tests, and behavior-affecting changes
- `DOC-CHANGELOG.md` for Markdown, text, ADRs, runbooks, and other documentation updates

Cross-reference related entries when code and docs evolve together so discrepancies stay visible.

## 2. Add Overlays Only When The Repo Needs Them

### JavaScript or TypeScript UI repos

Add or keep:

- `.github/instructions/frontend.instructions.md`
- `.agents/skills/ui-scaffold/SKILL.md`
- `.agents/skills/web-quality/SKILL.md` for accessibility, performance, responsiveness, forms, and browser-compatibility audits
- `.github/agents/tdd-vitest.agent.md` when Vitest is the real test runner

If the repo uses React, also add:

- `.github/instructions/react.instructions.md`

If the repo uses Next.js, also add:

- `.github/instructions/nextjs.instructions.md`

If the repo uses Vitest + React Testing Library for frontend tests, also add:

- `.github/instructions/frontend-vitest-rtl.instructions.md`

If the repo uses Playwright or Cypress for browser e2e tests, also add:

- `.github/instructions/frontend-e2e.instructions.md`

Keep framework-specific rules in the React or Next.js overlays and keep `.github/instructions/frontend.instructions.md` framework-agnostic.
Keep frontend test-stack rules in test overlays so unit/component and e2e conventions can be enabled independently.
Prefer narrow `applyTo` patterns for test overlays so they match test files and test directories instead of all source files.

### Python or SQL backend repos

Add or keep:

- `.github/instructions/backend.instructions.md`
- `.agents/skills/api-scaffold/SKILL.md`

If the repo uses FastAPI, also add:

- `.github/instructions/fastapi.instructions.md`

Keep FastAPI-specific rules in the FastAPI overlay and keep `.github/instructions/backend.instructions.md` framework-agnostic.

### PHP / Laravel repos

Add or keep:

- `.github/instructions/php.instructions.md`
- `.github/instructions/laravel.instructions.md`

If the repo uses Filament admin panels, also add:

- `.github/instructions/filament.instructions.md`

If the repo uses Livewire, also add:

- `.github/instructions/livewire.instructions.md`

If the repo uses Inertia.js for server-driven SPA pages, also add:

- `.github/instructions/inertia.instructions.md`

If the repo uses Alpine.js for lightweight client interactivity, also add:

- `.github/instructions/alpine.instructions.md`

If the repo uses Valkey for cache, queues, sessions, or data storage, also add:

- `.github/instructions/valkey.instructions.md`

Keep framework-specific rules in the Laravel overlay and keep `.github/instructions/php.instructions.md` framework-agnostic.
Keep Filament, Livewire, Inertia, Alpine, and Valkey rules in their own overlays so each stack can be enabled independently.

### Relational database repos

If the repo uses SQLite, also add:

- `.github/instructions/sqlite.instructions.md`

If the repo uses PostgreSQL, also add:

- `.github/instructions/postgresql.instructions.md`

If the repo uses MariaDB, also add:

- `.github/instructions/mariadb.instructions.md`

Keep database-specific rules in their own overlays so each database can be enabled independently, and keep them additive to the general backend overlay.

### Embedded systems repos

Add:

- `.github/instructions/embedded.instructions.md`
- `.agents/skills/embedded-bringup/SKILL.md`

Use these for firmware, board bring-up, RTOS work, drivers, and hardware-in-the-loop testing. Confirm the target, memory and timing budgets, and a recovery path before flashing.

### Reverse engineering repos

Add:

- `.github/instructions/reverse-engineering.instructions.md`
- `.agents/skills/binary-analysis/SKILL.md`

Use these only for authorized analysis. Keep samples and captures out of the repository and sanitize every artifact before sharing.

### Networking repos

Add:

- `.github/instructions/networking.instructions.md`
- `.agents/skills/network-troubleshooting/SKILL.md`

Use these for network configuration, packet analysis, and connectivity troubleshooting. Prefer read-only diagnostics and sanitized captures.

### Other stacks

Use the core modules first, then add new overlays only after the repo has stable conventions worth encoding.

### Game development repos

Add or keep the engine-agnostic game overlays:

- `.github/instructions/gameplay-systems.instructions.md`
- `.github/instructions/game-performance.instructions.md`
- `.github/instructions/game-assets-pipeline.instructions.md`
- `.agents/skills/game-design/SKILL.md` for mechanics, core loops, progression, economy, levels, onboarding, and playtesting

For a browser game, add exactly one Phaser overlay matching the installed major version:

- `.github/instructions/phaser.instructions.md` for Phaser 3
- `.github/instructions/js.phaser4.instructions.md` for Phaser 4

Do not enable both; they declare the same `applyTo` scope.

For a Go game, also add:

- `.github/instructions/go.gamedev.instructions.md`

Keep engine-agnostic gameplay, determinism, performance, and asset rules in the engine-agnostic overlays, and keep engine-specific rules (scene lifecycle, loader, scale manager, physics options) in the engine overlay.
Scope game overlays by path such as `app/game/**` rather than by file extension, so they never attach to non-game TypeScript or JavaScript. Inside `app/game/`, the engine overlay takes precedence over the frontend or React overlay.
See `docs/runbooks/game-dev.md` for the `app/game/` layout, the asset storage decision, and the client-trust boundary.

### Static prototypes (presentation-only)

Add or keep:

- `.github/instructions/static-prototype.instructions.md`

Use this overlay for throwaway HTML + Bootstrap + HTMX prototypes deployed to static hosts such as Netlify. Keep it enabled only for prototype work where fast mock interactivity matters more than production rigor; see `docs/runbooks/static-prototypes.md`.

### CI/CD workflow repos

Add or keep:

- `.github/instructions/ci.instructions.md`

Use this overlay for repositories that edit GitHub Actions workflows. It covers action pinning, least-privilege permissions, and secret hygiene in CI, and stays additive to the security baseline.

## 3. Prefer Generic Roles Before Specialized Agents

The default specialist set is:

- `analyst`
- `tech-planner`
- `architecture-reviewer`
- `senior-software-engineer`
- `code-reviewer`
- `security-reviewer`
- `qa`
- `documentation-maintainer`
- `process-improvement`

Use `tdd-vitest` only when strict Vitest TDD is actually part of the repo workflow.

Do not add aliases that duplicate existing responsibility. For example, product analysis should normally use `analyst`, solution architecture should use `tech-planner` plus `architecture-reviewer`, and general senior implementation should use `senior-software-engineer`.

## 3a. Add Prompt Files For Repeatable One-Off Tasks

Prompt files under `.github/prompts/` are reusable task entry points, not always-on instructions. Use them for common workflows such as onboarding a repo, planning a small feature, reviewing a diff, creating an ADR, generating a test plan, preparing release notes, security review, migration planning, and CI debugging.

Each prompt should state what context to inspect first, deliverables, safety boundaries, a destructive-change stop rule, and expected output.

Shared tool boundaries are documented in `.github/roles/tool-access.json`. Update that file before duplicating tool intent across multiple agents.

The file includes a `toolDefinitions` section explaining what each capability (`read`, `search`, `edit`, `execute`, `todo`) covers, and an `agentCapabilityMatrix` section with per-agent tool access details. When adding a new agent, add it to both the `agentRoleHints` map and the `agentCapabilityMatrix` with explicit tool-access entries and scope notes.

The core starter uses guided handoffs, not automatic handoffs. If a target repo later needs agent-to-agent orchestration, add it as an optional overlay with explicit approval and audit behavior.

The optional approval-gated orchestration overlay is documented in `docs/runbooks/approval-gated-handoffs.md` and should remain default-disabled unless a team has an explicit reason to adopt it.

### Supervisor orchestration overlay

Add only when a repo wants supervised machine delegation to approved specialist agents:

- `.github/agents/delegation-supervisor.agent.md`
- `.agents/skills/supervisor-orchestration/SKILL.md`
- `.github/roles/orchestration-policy.json`
- `docs/runbooks/supervisor-orchestration.md`

Keep it default-disabled and independent of `overlay-approval-gated-orchestration`; the supervisor retains its own minimum approval semantics and does not require the other overlay. `delegation-supervisor` complements `orchestration-coordinator` rather than replacing it. See `docs/runbooks/supervisor-orchestration.md` for the routing criteria, delegation depth, write-set rule, and fallback behavior.

## 4. Keep Hook Policy Data-Driven

Hook lifecycle configuration lives in `.github/hooks/agent-policy.json`. Block rules live in `.github/hooks/policy-rules.tsv`.

To extend policy safely:

1. Add or adjust a rule in `.github/hooks/policy-rules.tsv`.
2. Keep the reason and safer alternative concrete.
3. Test both PowerShell and shell behavior if your team uses both.

Avoid hardcoding new policy directly into the scripts unless the hook mechanism itself is changing.

Hook policy remains global at runtime, but role applicability should stay explicit in `.github/hooks/agent-policy.json` and aligned to `.github/roles/tool-access.json`.

## 5. Keep MCP Templates As Templates

`.vscode/mcp.json` should describe safe shapes and placeholders, not assume a language runtime or local tool path that every repo will have.

Rules:

1. Disable all entries by default.
2. Use placeholders until the repo has chosen real servers.
3. Keep secrets out of committed config.
4. Document env vars and local setup in the runbook.

Browser automation, GitHub, database, and file-system MCP examples must include purpose, required permissions, and risks before being enabled.

## 5a. Keep Memory Layered

Use `docs/runbooks/memory-strategy.md` and `.github/instructions/memory.instructions.md` for the default memory model:

- Session memory for current task state and handoffs.
- Repo truth for durable decisions and standards.
- Optional durable memory only for non-sensitive stable preferences or repeated patterns.

Honcho and Hermes memory examples are overlays and must stay disabled until reviewed.

## 5b. Use Runtime Overlays Only When Needed

Hermes-style runtimes and Honcho-style durable memory are optional overlays. This starter remains a repo-native workflow and governance starter, not a full agent runtime.

Runtime overlays should read repo truth before acting, honor hook policy, keep memory scoped, and avoid self-modifying core workflow files without approval.

## 6. Replace Starter Examples Early

Before treating the starter as complete for a new repo:

1. Replace example doc references with the repo's real source-of-truth docs.
2. Start recording implementation updates in `CHANGELOG.md` and documentation updates in `DOC-CHANGELOG.md`.
3. Trim modules that do not apply.
4. Rename or remove skills that imply patterns the repo does not use.
5. Capture workflow decisions in ADRs when they affect multiple teams or repos.

## 7. Run Workflow Quality Gates After Changes

After changing agents, runbooks, hook policy, or workflow scripts, run the starter checks and resolve failures before handing off.

- PowerShell: `.github/scripts/check-starter-workflow.ps1`
- Shell: `.github/scripts/check-starter-workflow.sh`

These checks include skill-manifest validation, overlay consistency checks, and agent contract checks.

CI workflows in `.github/workflows/` run the same validation on push and pull request. The eval harness in `evals/` can be used for manual or future automated agent behavior checks.
