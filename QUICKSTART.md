# Quick Start Guide

Get from a clean checkout to your first application feature in about 10 minutes.

This starter is a workflow layer, not an application template. Use it one of three ways:

- **New web app:** run the installer. This is the shortest path.
- **New app on another stack:** clone the starter as your project root and add code under `app/`.
- **Existing app:** copy the workflow assets into the existing repository.

## Prerequisites

- Git
- VS Code with GitHub Copilot agent mode, or [OpenCode](#using-opencode)
- Bash (Linux/macOS/WSL) or PowerShell 7, `pwsh` (Windows)
- Python 3.9 or newer for the installer, the checks, and the agentic engine; the web stack needs 3.11

## New Web App

1. Get the starter. Keep this copy; you can create any number of projects from it.

   ```bash
   git clone https://github.com/psyk01337/Agentic-Development-Starter.git
   cd Agentic-Development-Starter
   ```

2. See which tools you have and which are missing. This installs nothing.

   ```bash
   python install.py doctor --profile web
   ```

3. Create the project. `--database` is `sqlite`, `postgres`, or `mariadb`.

   ```bash
   python install.py new --profile web --database sqlite --into ../my-app
   ```

   Add `--sample` to start with a small notes app that already works. It uses SQLite. Test it from inside the project with `python app/check.py`.

4. Open `my-app` in your editor and follow its `README.md`. Its first feature starts at [step 6 below](#6-build-the-first-vertical-slice).

What to expect:

- The project gets rules for its own stack only, so you can skip steps 1 to 5 of Path A.
- Nothing is ever overwritten. Running `new` again adds missing files and keeps your edits.
- It refuses a folder that already holds other work. Use [Path B](#path-b--existing-app) for that.
- Without `--sample`, it sets up rules, skills, and checks, and leaves `app/` for your code.
- The sample can only be added when the project is created.
- A project does not update itself. To take over later fixes, see [Update a project](TROUBLESHOOTING.md#a-project-has-older-rules-than-the-starter).

`python install.py list` shows the app types available. Each one is a small file in `profiles/`. There are two today: `web` (Next.js and FastAPI) and `rust` (cargo, checked with `cargo fmt`, clippy, and `cargo test`; `python install.py new --profile rust --into <folder> --sample` starts from a small working Rust app). A Rust project ships without `.github/factory.json`, because the factory has no Rust environment yet.

## Path A — New App, Any Stack

### 1. Clone the starter as your project

PowerShell:

```powershell
git clone https://github.com/psyk01337/Agentic-Development-Starter.git my-app
Set-Location my-app
Remove-Item -Recurse -Force .git
git init -b main
```

Bash:

```bash
git clone https://github.com/psyk01337/Agentic-Development-Starter.git my-app
cd my-app
rm -rf .git
git init -b main
```

Use `-b main`, not a bare `git init`. The shipped workflows trigger on `main` only, so a project sitting on `master` never runs its own CI — and nothing in the repository will tell you, because the workflows simply never fire.

If you have local starter changes, clone your local path or commit and push them first.

### 2. Drop your planning documents (optional but recommended)

Create the directory and place any PRD, design brief, architecture note, API contract, or feature spec there. Markdown and plain text are preferred; convert PDF or DOCX first. If you have no documents, skip to step 3.

PowerShell:

```powershell
New-Item -ItemType Directory -Path docs/inputs -Force
```

Bash:

```bash
mkdir -p docs/inputs
```

### 3. Run the intake router

Open the repository in VS Code and say:

```text
Use route-project-inputs. I dropped these Markdown files in docs/inputs/.
Classify each, write the routing table, and run the right workflows in order.
```

The router runs `initialize-new-project` once if the project context is still generic, then `ingest-project-docs` for repo-truth documents, `build-feature` for one bounded feature spec, and `improve-repo` only for workflow documents. It defers incomplete or unreadable files.

If you have no planning documents, run the initialization prompt directly:

```text
Use initialize-new-project. My project is <name> — <description>.
Tech stack: <frontend>, <backend>, <database>.
Goals: <goal 1>, <goal 2>, <goal 3>.
```

If you want a rollback point, commit the untouched starter before running either prompt.

**For a multi-stage project:** use `run-engineering-team.prompt.md`. The supervisor builds a task board and assigns approved discovery, architecture, implementation, review, QA, security, and documentation specialists while keeping one delegation level. This requires the supervisor overlay; if it is disabled, the prompt produces a guided plan instead.

### 4. Remove the stacks you do not use

A fresh clone loads the rules for **every** stack. `defaultEnabled: false` in the manifest does not stop that; only deleting the files does. Until then, each `.sql` file gets both PostgreSQL and MariaDB rules, and game files get both Phaser 3 and Phaser 4 rules.

`initialize-new-project` is asked to do this for you. Check that it did, or ask directly:

```text
Remove the overlay modules this project does not use. We use <your stack>.
For each one, delete its files, its skill folders, and its entry in .github/starter-modules.json.
Set maintainerAssetScan to false, remove dead links from docs/runbooks/INDEX.md, then run the full check.
```

By hand, for each unused `overlay-*` module in `.github/starter-modules.json`:

1. Delete the files it lists, unless another module you are keeping lists them too. For a skill, delete the whole folder; an empty one fails the skill check.
2. Delete the module's entry, and set `"maintainerAssetScan": false`.
3. Remove links to deleted runbooks from `docs/runbooks/INDEX.md`.
4. Run the full check from step 7.

Keep `overlay-approval-gated-orchestration`, `overlay-supervisor-orchestration`, and `overlay-autonomous-execution`. The full check expects their files.

### 5. Create the application directory
PowerShell:

```powershell
New-Item -ItemType Directory -Path app -Force
```

Bash:

```bash
mkdir -p app
```

Add frontend and backend code under `app/`. The starter does not enforce a specific layout.

### 6. Build the first vertical slice

```text
Use build-feature. Build <one small end-to-end feature>.
Acceptance criteria: <...>.
Out of scope: <...>.
```

The prompt routes the work through plan, implementation, tests, `code-reviewer`, `qa`, and changelog updates. Start with one endpoint or one screen, not a subsystem.

`build-feature` opens an engine run before it writes code. The run's `--write` set is what the `preToolUse` hook enforces, so a write outside it is refused until you extend it with `allow-write`; the run closes with `archive`, which writes `docs/runs/<slice-id>.md`. Commit that file with the change, or the history disappears when the state is discarded.

### 7. Validate

```bash
bash .github/scripts/check-starter-workflow.sh
```

```powershell
pwsh -NoProfile -File .github/scripts/check-starter-workflow.ps1
```

Also run the application's own test, lint, and build commands.

The umbrella proves the workflow layer is intact and says nothing about your application; `app/README.md` spells that split out. The application's commands are yours to declare: the first slice that runs a test replaces the placeholder block in `app/README.md` with the command it actually ran. Until that block names a real command there is nothing to execute, so a `verify` stage must record `NOT_VERIFIED` rather than a pass nobody observed.

### 8. Commit

```bash
git add -A
git commit -m "Initialize project from Agentic Development Starter"
```

## Recommended Web Stack

Use this when you have no reason to pick something else. The starter does not install these tools; `install.py doctor` shows which ones you have. Versions were checked on 2026-12-30; check again before you start, then pin them.

| Part | Choice | Why |
| --- | --- | --- |
| Pages | Next.js 16, React 19 | Next.js 16 is a supported LTS line |
| Language | TypeScript 6.0 | TypeScript 7 is out, but `eslint-config-next` and `typescript-eslint` do not accept it yet |
| Components | shadcn/ui, Tailwind CSS 4 | You own the component code, so agents can read and edit it |
| Server data and forms | TanStack Query 5, Zod 4 | Caching, and checking input at the edges |
| API | FastAPI, Pydantic 2, Python 3.14 | Produces an OpenAPI description of the API |
| Database access | SQLAlchemy 2.1, Alembic | One codebase can target PostgreSQL or MariaDB |
| Database | SQLite to start; PostgreSQL 18 **or** MariaDB 12.3 LTS for production | SQLite needs no server. Rerun the tests on the production database before launch, because passing on SQLite does not prove the others work |
| Browser tests | Playwright, `@axe-core/playwright` | Proves the user journey and finds accessibility problems |
| Unit tests | Vitest 5, pytest 9 | |
| Tooling | Node.js 24 or 26 LTS, pnpm, uv, Ruff | uv and Ruff replace several older Python tools |

Three rules keep it simple:

- **FastAPI owns the database.** Next.js calls the API and never connects to the database itself.
- **Generate the TypeScript client** from FastAPI's OpenAPI description, so the two sides cannot drift apart. [FastAPI documents how](https://fastapi.tiangolo.com/advanced/generate-clients/).
- **Lay it out** as `app/frontend/`, with its browser tests in `app/frontend/e2e/`, and `app/backend/`.

The installer's `web` profile sets up the rules for this stack, and `--sample` adds a working example of it. The example leaves out TanStack Query and Vitest because it is too small to need them.

## Using OpenCode

Projects made with `install.py` already have this file. Otherwise: OpenCode finds `AGENTS.md` and the skills in `.agents/skills` by itself. It does not read `.github/instructions`, so list the rules you want in `opencode.jsonc` in the project root:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "instructions": [
    ".github/instructions/core.instructions.md",
    ".github/instructions/security.instructions.md"
  ]
}
```

Run `python .github/scripts/show_visible_skills.py` to confirm that the skills are found. Checked with OpenCode 1.19.3.

- Add the rules for your own stack to `instructions`. OpenCode loads them on every request, not by file type, so keep the list short.
- This repo's command hooks do not run in OpenCode. Set its own [permissions](https://opencode.ai/docs/permissions/) before letting it run commands.

## Using Hermes

Hermes reads `AGENTS.md`. It also reads `.agents/skills`, but only after you approve the project once. Read the skills first, then run this in the project root:

```bash
hermes skills trust
```

Then `hermes skills list` shows them with the source `project`. Checked with Hermes 1.1.2.

## Path B — Existing App
1. Read `docs/runbooks/adopting-existing-github.md`.
2. Copy the baseline first: `AGENTS.md`, `.github/copilot-instructions.md`, `.github/instructions/core.instructions.md`, `.github/instructions/security.instructions.md`, `.github/instructions/memory.instructions.md`, `.github/starter-modules.json`, `CHANGELOG.md`, `DOC-CHANGELOG.md`, and `docs/inputs.md`. That list is the always-on rule set, not a copyable module: the manifest also requires the validation scripts and role definitions. To get a repo where the checks pass, copy everything the modules in `.github/starter-modules.json` list, or clone this repo and delete what you do not need.
3. Set `"maintainerAssetScan": false` in your copied `.github/starter-modules.json`. That flag turns off the starter's own asset-registration check, which would otherwise report your existing ADRs, runbooks, agents, and editor settings as unregistered starter files. The flag is required, so leaving it out fails the check with a message naming the expected value.
4. Do not copy the `editor-templates` module unless you want the starter's `.vscode` files; it ships disabled because it would overwrite your existing editor settings.
5. Add agents, skills, prompts, and hooks in a follow-up commit.
6. Run the umbrella checks.
7. Drop existing PRD, design, architecture, or API documents in `docs/inputs/` and run `route-project-inputs.prompt.md` before implementation.
8. Use `build-feature.prompt.md` for the first feature.

## Choose Team Mode

Use Team Mode for application development: core instructions, agents, skills, prompts, hooks, and CI. Skip Advanced and Enterprise until you need evals or organization-wide governance. Keep MCP servers, durable memory, and the supervisor and approval overlays disabled by default.

## The Daily Loop

1. Use `run-engineering-team.prompt.md` for multi-stage work, or `build-feature.prompt.md` for one feature.
2. The run is the loop, not a retry helper. `build-feature` opens one with `start` before it writes code; while it is active the write set is enforced, only one run may be live per checkout, and `verify` needs a check that actually executed — `python -c pass` does not count.
3. Implement → verify → repair repeats until verified, stops on a repeated identical failure, and escalates when the attempt budget is exhausted. A blocked run is a stop, not a crash: read the blocker packet with `report` rather than retrying by hand or raising the limit to force a pass; see `TROUBLESHOOTING.md`.
4. Review the diff with `code-reviewer`. A review must add evidence the implementer did not produce; restating their summary is refused.
5. Verify with `qa`.
6. Update `CHANGELOG.md` and `DOC-CHANGELOG.md`.
7. `archive` the run so `docs/runs/<run-id>.md` exists, then commit it with the change as one small, reviewable commit.

## Delegate One Bounded Task

Every project cloned from the starter carries `.github/factory.json`: the contract the separate factory repository reads to install the project's packages in a container and run its checks. When a change fits one file and one test:

1. `python factory.py doctor <project path>` says whether the project can take a task, and what would block one.
2. `python factory.py task <project path> <name> --file <path>` writes `tasks/<project>-<name>/task.json` and an acceptance test stub that fails until you write the real test. The task may change the API: the contract's `generate` command writes `openapi.json` and the front-end types, because the worker cannot run commands itself.
3. Write the goal and the test, `python factory.py prove tasks/<folder>`, then `python factory.py run tasks/<folder>`.
4. Read `runs/<run-id>/report.md` and the diff. Approving is a person's step and needs a terminal: `python factory.py approve <run-id>` asks you to type `yes`, and `python factory.py status <run-id>` says whether that approval still holds. Then merge the branch the run names with `git -C <project> merge <branch>`. An agent cannot approve: `approve` refuses anything without a terminal.

The factory keeps its own rules, approval step, and limits. [factory-delegation.md](docs/runbooks/factory-delegation.md) covers the contract and each step.

## Keep the Framework Frozen

Do not keep improving the starter while you are building the application. Use `improve-repo.prompt.md` only when a real friction point appears; it runs one bounded iteration and stops at the approval boundary.

## Common Tasks

### Plan a feature

Use `build-feature.prompt.md` or `plan-small-feature.prompt.md`.

### Implement a small change

Use `build-feature.prompt.md` or `implement-small-diff.prompt.md`.

### Review code

Use `review-current-diff.prompt.md` or `code-reviewer`.

### Create an ADR

Use `create-adr.prompt.md` or `architecture-reviewer`.

## Need Help?

- `docs/runbooks/starter-adoption.md` — adoption modes and the clone-as-template details.
- `docs/runbooks/agentic-dev.md` — daily workflow and guided handoff chains.
- `docs/runbooks/self-improvement.md` — bounded repository improvement loop.
- `docs/runbooks/agentic-engine.md` — engine stages, evidence rules, and blocker reasons.
- `TROUBLESHOOTING.md` — common issues and fixes, including blocked engine runs and Git push authentication.
