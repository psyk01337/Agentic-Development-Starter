# Factory Delegation

The factory is a separate, private repository. It gives one bounded task to an AI worker and decides from evidence whether the result may be approved; the worker's own words count for nothing. This runbook covers the contract every project made from this starter carries, and how to hand the factory a task.

## The Contract

`.github/factory.json` sits in each project cloned from the starter. It answers, once for the whole project, what every task would otherwise have to repeat:

| Field | Meaning |
| --- | --- |
| `environment` | The folder in the factory's `environments/` that installs the project's packages in a container. `web` installs `app/backend` with `uv` and `app/frontend` with `pnpm` from the lockfiles of the starting commit |
| `check` | The command that proves the whole project, run after the acceptance tests pass. It is `python app/check.py`, the same command the rest of the starter tells you to run |
| `acceptance` | The command that runs one acceptance test file, with `{spec}` where the file name goes. It writes a JUnit result to `/tmp/out/results.xml` |
| `acceptanceRoot` | The project folder a task's `spec` belongs in, here the browser tests |

A project's tasks never repeat these values. A stack that changes the layout changes the contract once, in its overlay, and every project of that stack inherits it.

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

- Only the `web` environment exists. Another stack needs `environments/<stack>/Dockerfile` and `environment.json` in the factory, plus a contract that names it, before a task can run.
- The worker cannot run commands, so it cannot regenerate files. In a project built from this starter that means a task may not change the API contract: `openapi.json` and `src/lib/api/types.gen.ts` come from `app/check.py`, so API-changing slices stay manual until the factory runs those generators itself.
- The worker's code runs beside the acceptance tests, so read the changes before approving.

## Related

- [Starter Composition](starter-composition.md)
- [Starter Adoption](starter-adoption.md)
- [Module Manifest Versioning](module-manifest-versioning.md)
- [Agentic Engine](agentic-engine.md)

Back to the [runbooks index](INDEX.md).
