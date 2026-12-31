# Repository Analysis

- Date: 2026-12-30
- Baseline: GitHub `main` at `29daf10` (manifest 2.21.4)
- Status notes in bold were added on 2026-12-31 (manifest 3.2.0). The findings themselves are unchanged.

Each finding is marked **Measured** (I ran it), **Read** (seen in a file or official docs), or **Inferred**.

## Verdict

The governance layer is strong: a deterministic engine, a write-set gate, and tested hooks. The problem is reach. The kit only fully works in Copilot, covers mostly web stacks, loads stacks you did not choose, and has never been measured on whether it makes an agent build better software.

Adding more skills now would make that worse. Fix how assets are selected and delivered first.

## Problems, Most Important First

### 1. OpenCode cannot see the skills

**Fixed in manifest 3.0.0** by moving the skills to `.agents/skills`. The finding describes the state before that.

**Measured.** OpenCode 1.19.3 finds **0 of 34** skills in this repo, because it does not search `.github/skills`.

| Setup | Repo skills found |
| --- | --- |
| As it is today | 0 |
| Same files in `.agents/skills` | 34 |
| `opencode.jsonc` with `"skills": {"paths": [".github/skills"]}` | 34 |

**Read.** OpenCode and Hermes load `AGENTS.md`, not `applyTo` instruction files, so the 33 instruction files do not load there automatically either. `.agents/skills` is the most widely shared folder: Copilot, OpenCode, Codex, and Hermes document it. Claude Code reads `.claude/skills`.

### 2. "Disabled by default" does nothing

**Fixed for new web projects in manifest 3.1.0:** `install.py` copies only the rules a project needs. A plain clone still loads everything.

**Measured.** 31 overlays are marked `defaultEnabled: false`. The only scripts that read the flag are validators, and they check its value; nothing uses it to include or exclude a file. The files sit in folders the harness loads, so they are active in every clone. The Copilot session that produced this report was offered all 33 instruction files, all 34 skills, and all 12 agents, including the "disabled" ones.

What that costs per matching file, on top of 12 KB that is always loaded:

| File being edited | Extra instructions loaded |
| --- | --- |
| `*.tsx` | 9.8 KB |
| `*.sql` | 10.2 KB (PostgreSQL **and** MariaDB rules) |
| `app/game/**/*.ts` | 32.8 KB (Phaser 3 **and** Phaser 4 rules, plus React and Next.js) |

The docs say to enable exactly one Phaser overlay, but a clone has both. This matters most for a small local model with limited context.

### 3. It does not cover "all types of applications"

**Partly fixed in manifest 3.2.0:** the `web` profile has a sample app with one command that proves it works. Every other type is still open.

**Measured.** There is nothing for Rust, assembly, C/C++, mobile (Swift, Kotlin, Flutter, React Native), .NET, Java, Unity, Unreal, or Godot. Unity, Unreal, and Godot appear only in example ignore files. Coverage is web, PHP/Laravel, Python, SQL, Phaser and Go games, plus embedded, networking, and reverse engineering.

Writing one instruction file per technology will not scale. What differs between app types is mostly **how you build, run, and prove the thing works**, and the kit has no standard place for that. `app/README.md` holds a placeholder command.

### 4. Nothing proves the kit helps

**Read.** `evals/README.md` says the harness "does not run real LLMs yet". All 13 checks test the shape of the kit's own files. None shows that an agent does better work with it than without it.

### 5. No single way in

**Measured.** 23 prompts, 34 skills, and 12 agents (69 files, 191 KB), and the user has to choose. `route-project-inputs` only routes documents. This is the main thing pstack does better: one command picks the playbook.

### 6. Too much upkeep

**Measured on `main`:**

- Checks are written twice, in Bash and PowerShell: about 320 KB of shell. Six of the 14 Bash checks already use Python.
- The full PowerShell check takes about 95 s. The supervisor overlay, which is meant to be off, takes 56 s of that.
- The two changelogs total 515 KB.
- CI runs the hook, skill, and markdown checks more than once per pull request.

### 7. Smaller defects

- **Read.** CI uses `actions/checkout@v3` and `@v4`. The kit's own CI rule requires a full commit SHA.
- **Read.** CI runs only on Ubuntu, although the kit also targets Windows. **Partly fixed:** the installer and the sample app are now tested on both.
- **Measured.** Every audit log entry from this session has `"result": "unknown"`, so the log cannot tell success from failure.
- **Fixed 2026-12-30.** The starter had no `LICENSE`. It is now MIT.

## What To Take From Each Project

All six are MIT licensed. Prefer rewriting an idea in our own words; if text is copied, keep the copyright notice. No file in this repository mentioned pstack before this analysis, yet five skills resemble it closely. If any text came from there, add the notice.

| Project | Take | Already have | Leave out |
| --- | --- | --- | --- |
| **pstack** | One entry command that picks a playbook; `create-verification-skill`; `blast-radius` ("prove the one fact it is safe because of"); a short set of named principles | `arena`, `swarm`, `interrogate`, `unslop`, and `show-me-your-work` match our `arena-bakeoff`, `swarm`, `adversarial-review`, `prose-cleanup`, and `decision-trail` | Auto-merge playbooks and "never block on the human", which conflict with your approval rule; fixed model names |
| **superpowers** | Agree the spec before coding; detect an existing worktree before making one; claims need a fresh command run | TDD, review, planning | Installing it alongside this kit, since the two would compete for the same triggers |
| **noodle** | State as plain files; models judge, code does the mechanics; `supervised` mode that parks work for review | Engine state files | Depending on it: last push was 2026-03-19 |
| **gstack** | `test-audit` (break the code to see whether a test notices); generating skill files from templates | `freeze` is our write-set gate | Its large skills, many of them 24 to 48 KB, which suit a small local model poorly |
| **Hermes** | Its Kanban board: durable tasks, retries, review, worktrees | Nothing | Building our own task board before trying this one |
| **OpenCode** | Permission rules generated from a task's write set | Nothing | Unpinned upgrades: V2 renames `permission`, `bash`, and `task` to `permissions`, `shell`, and `subagent` |

## Recommended Design

Three changes solve problems 1, 2, 3, and 5 together.

**1. Source and output are separate.** **Built differently:** the installer copies chosen files from this repository, so no separate source folder was needed. The original idea: assets live in one source folder that no harness reads. A small Python installer copies only what a project needs to where its harness looks. "Disabled" then means "not there". pstack and gstack both generate their harness files too.

**2. Profiles instead of loose overlays.** A profile is one small file per type of app:

| Field | Rust CLI | Browser game | Assembly |
| --- | --- | --- | --- |
| Build | `cargo build` | bundler build | assembler and linker |
| Test | `cargo test`, `cargo clippy` | unit tests | test harness calling the routine |
| Run it for real | run the binary | open it in a browser | run it natively or in an emulator |
| Evidence | output and exit code | screenshot and frame time | register or memory result |
| Assets | Rust rules | gameplay rules, **one** Phaser version | target architecture rules |

Every profile answers the same questions, so the engine and reviewers treat a Rust tool and a mobile app the same way.

**3. One entry point.** A `start` skill reads the request and the profile, picks one playbook, and states how it will prove the result.

## Keep As It Is

- The engine's evidence rules, write-set gate, and identical-failure stop.
- Hook rules stored as data and tested through the real input path.
- ADRs that record failed assumptions, such as ADR 0008.
- MCP and durable memory off until reviewed.

## Limits Of This Analysis

- The Bash checks were not run; timings are for the PowerShell versions on one Windows machine.
- Context sizes are bytes on disk, not measured tokens.
- I read the upstream projects' main files, not every skill.

## Sources

- [pstack](https://github.com/cursor/plugins/tree/main/pstack), [superpowers](https://github.com/obra/superpowers), [noodle](https://github.com/poteto/noodle), [gstack](https://github.com/garrytan/gstack)
- [Hermes context files](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/user-guide/features/context-files.md) and [Hermes Kanban](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/user-guide/features/kanban.md)
- OpenCode [skills](https://opencode.ai/docs/skills/), [instructions](https://opencode.ai/docs/instructions/), [permissions](https://opencode.ai/docs/permissions/), and [`run.ts` at v1.19.3](https://github.com/anomalyco/opencode/blob/v1.19.3/packages/opencode/src/cli/cmd/run.ts)
- [VS Code skill locations](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference)
