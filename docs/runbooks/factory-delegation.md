# Factory Delegation

The factory is a separate, private repository. It gives one bounded task to an AI worker and decides from evidence whether the result may be approved; the worker's own words count for nothing. This runbook covers the contract every project made from this starter carries, and how to hand the factory a task.

## The Contract

`.github/factory.json` sits in each project cloned from the starter. It answers, once for the whole project, what every task would otherwise have to repeat:

| Field | Meaning |
| --- | --- |
| `environment` | The folder in the factory's `environments/` that installs the project's packages in a container. `web` installs `app/backend` with `uv` and `app/frontend` with `pnpm` from the lockfiles of the starting commit, and puts `python`, `uv`, `node`, and `pnpm` on the path, so a command such as `python app/check.py` runs there unchanged |
| `check` | The command that proves the whole project, run after the acceptance tests pass. It is `python app/check.py`, the same command the rest of the starter tells you to run |
| `acceptance` | The command that runs one acceptance test file, with `{spec}` where the file name goes. It writes a JUnit result to `/tmp/out/results.xml` |
| `acceptanceRoot` | The project folder a task's `spec` belongs in, here the browser tests |
| `generate` | Optional. One command that writes the files which come from the source, here `python app/check.py --generate`. It runs in the container on the worker's code, before the checks |
| `generated` | Optional. The files `generate` writes. A task may not list them in `allowedFiles`, because the runner writes them instead |

A project's tasks never repeat these values. A stack that changes the layout changes the contract once, in its overlay, and every project of that stack inherits it.

`generate` and `generated` go together: leave both out for a project with no generated files. With them in place, a task whose code changes the API can be delegated. The worker cannot run commands, so it cannot write `openapi.json` or the front-end types; the runner runs the generators on the candidate, adds the files they changed to the same commit, and only then runs the acceptance tests and the checks. A generator the worker's code broke blocks the attempt at the checks gate with the generator's own last line, so the repair attempt sees what to fix.

**Name every file the generator rewrites.** The list decides what the runner carries back, and `app/check.py` compares only the same list, so a file missing from it is regenerated on the owner's machine and nowhere else. In this starter the generator writes three: `openapi.json`, `src/lib/api/types.gen.ts`, and `src/lib/api/index.ts`. After changing an API, run `python app/check.py` once on the merged tree and look at `git status`: anything it rewrote was missing from the list.

## Delegate One Task

From the factory checkout, with Docker Desktop running:

```powershell
python factory.py doctor D:\dev\your-project
python factory.py task D:\dev\your-project hint --file app/frontend/src/app/example.tsx
```

`doctor` changes nothing. It reports what would block a run: a missing or incomplete contract, an environment the factory does not have, a folder the contract names that the project does not hold, a working tree with uncommitted changes, or Docker not answering.

`task` writes `tasks/<project>-<name>/task.json` and an acceptance test stub that fails until you write the real test. Then:

1. Write the goal in `task.json` and the acceptance test, then set `acceptanceTests` to the number of tests it holds.
2. `python factory.py prove tasks/<folder>` — a planted mistake must be caught, then repaired.
3. `python factory.py run tasks/<folder>` — a real run, ending `READY FOR APPROVAL` or `BLOCKED`.
4. Read `runs/<id>/report.md` and the diff, `python factory.py approve <run-id>`, then merge the branch the run names.

The rules of a run, of repairs, and of the limits live in the factory's own README.

## What A Project Must Have

- Its own Git repository with no uncommitted changes.
- The layout its `environment` installs: for `web`, `app/backend/pyproject.toml` with `uv.lock`, and `app/frontend/package.json` with `pnpm-lock.yaml`.
- An acceptance test written before the task, failing on the starting commit. A test that already passes proves nothing.
- A change small enough to fit inside `allowedFiles`.

## What It Cannot Do Yet

- Only the `web` environment exists. Another stack needs `environments/<stack>/Dockerfile` and `environment.json` in the factory, plus a contract that names it, before a task can run. What each one would take:
  - **Rust or another compiled stack:** an image with the toolchain, `python` on the path, and a test runner that writes JUnit — cargo does not, so `cargo nextest` or a reporter does. Deferred until a Rust project needs it.
  - **A Godot game:** the pinned headless Godot binary in the image and a test framework that writes JUnit (GUT does), with `--headless` and a virtual display for anything that renders.
  - **Mobile:** JavaScript and Flutter component tests run in an image like `web`; real device or emulator tests need an emulator image (Linux, hardware acceleration) and iOS needs macOS, which a docker-only runner cannot give.
- The acceptance command has to write JUnit, because that is the only evidence of a test pass the factory reads.
- The worker cannot run commands. Files that come from the source are written by the runner's `generate` command instead, so the worker cannot fix a generator failure in the generator itself, only in the code it feeds.
- The worker's code runs beside the acceptance tests, so read the changes before approving.

## Related

- [Starter Composition](starter-composition.md)
- [Starter Adoption](starter-adoption.md)
- [Module Manifest Versioning](module-manifest-versioning.md)
- [Agentic Engine](agentic-engine.md)

Back to the [runbooks index](INDEX.md).
