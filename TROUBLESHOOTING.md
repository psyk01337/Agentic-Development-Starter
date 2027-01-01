# Troubleshooting Guide

Common issues and solutions when using the Agentic Development Starter.

## Validation Errors

### "Missing check script" error

**Problem**: Validation fails with "Missing check script: .github/scripts/..."

**Solution**: Ensure all files from `.github/scripts/` are present in your repository. The starter requires all validation scripts to function.

```bash
# Check which scripts are missing
ls -la .github/scripts/

# Re-copy from starter if needed
cp -r Agentic-Development-Starter/.github/scripts/ .github/
```

### "Unable to resolve action" warning in a workflow

**Problem**: VS Code reports `Unable to resolve action ...`, for example `Unable to resolve action actions/checkout@v4, repository or version not found`.

**Cause**: The GitHub Actions extension resolves every `uses:` entry by fetching that action's `action.yml` through the GitHub API (`repos.getContent` with the ref). Its language server reports one message for *every* failed fetch: no network access, a blocked or TLS-inspected proxy, an expired GitHub sign-in, an exhausted API rate limit, or a genuinely missing ref. The ref form is not a factor, because `@v4`, `@v3`, a full version tag, and a commit SHA all request the same file, so rewriting the ref does not change this warning.

**Diagnose it from the extension log**: open the Output panel and select `GitHub Actions Language Server`. The log records the real HTTP status behind the generic message: `401` with `Bad credentials` means the stored VS Code GitHub token is expired, revoked, or belongs to a different signed-in account; `403` means the API rate limit is exhausted; and `404` means the ref genuinely does not exist. When more than one GitHub account is signed in, confirm that the extension is using the account that owns the repository.

**Confirm the workflow is correct**: verify the ref resolves from the command line.

```bash
git ls-remote https://github.com/actions/checkout refs/tags/v4
curl -s -o /dev/null -w '%{http_code}\n' https://api.github.com/repos/actions/checkout/contents/action.yml?ref=v4
```

A `200` from the second command means the action resolves and the warning is local to the editor. Hosted GitHub Actions runners resolve actions independently, so CI results stay authoritative either way.

**Clear it in the editor**:

1. Run `GitHub Actions: Sign in to GitHub` from the Command Palette. Unauthenticated GitHub API access allows 60 requests per hour, which the resolver exhausts quickly; signing in raises the limit to 5,000.
2. Check that the window has internet access. The Actions views stay hidden when the extension cannot reach GitHub; behind a proxy, confirm VS Code's `http.proxy` setting and any TLS-inspection certificate.
3. Run `Developer: Reload Window` to discard cached resolution failures.
4. If the warning remains, open the Output panel and read the extension's log, which records the underlying fetch failure rather than the generic message.

### Line ending warnings (CRLF/LF)

**Problem**: Git shows "LF will be replaced by CRLF" warnings

**Solution**: The starter includes a `.gitattributes` file that enforces LF line endings. If you still see warnings:

```bash
# Renormalize all files
git add --renormalize .
git commit -m "Normalize line endings"
```

### "running scripts is disabled on this system"

**Problem**: A `.ps1` check will not start on Windows

**Cause**: You are probably in Windows PowerShell 5.1 (`powershell`), which has its own script policy.

**Solution**: Install PowerShell 7 and run the check with `pwsh`:

```powershell
pwsh -NoProfile -File .github/scripts/check-starter-workflow.ps1
```

### README count or badge errors

**Problem**: The manifest check says a README number does not match the repository

**Solution**: In the starter itself, correct the number. In your own project, replace the README and set `"maintainerAssetScan": false` in `.github/starter-modules.json`.

## Installer Issues

### A tool is MISSING although you installed it

Close the terminal and open a new one, then run `doctor` again. In VS Code, close every window first: its terminals keep the settings from when it started.

### pnpm is found but prints no version

npm blocks install scripts by default, which leaves pnpm half installed. Allow the script for this one package:

```bash
npm install -g --allow-scripts=pnpm pnpm
```

### "this folder is inside another Git repository"

A parent folder holds a `.git` folder, often from running `git init` in the wrong place. The project would share that repository. Give it its own with `git init -b main` in the project folder. If the parent repository was a mistake and `git log` there shows no commits, its `.git` folder can be deleted.

### "is not empty and was not created by this installer"

`install.py new` only writes to an empty folder or one it created with the same options. For existing code, follow `docs/runbooks/adopting-existing-github.md`.

### A project has older rules than the starter

A project keeps the files it was created with. Fixes made in the starter later, such as those to the command safety rules on 2026-12-31, do not reach it by themselves.

1. Update the starter with `git pull`.
2. In the starter, run the `install.py new` command again with the options you used before. It changes nothing you have, adds files that are missing, and lists the rest:

   ```text
   Kept your version of 5 changed files: .github/hooks/policy-rules.tsv, ...
   ```

3. For each listed file that you did not edit yourself, copy the starter's version over it. Merge the ones you did edit by hand.
4. Run the full check in the project, then commit.

`README.md`, `CHANGELOG.md`, and `app/` are yours; leave them as they are.

## Sample App Issues

### "is already used, make sure that nothing is running on the port"

The browser tests start the app on ports 3100 and 3101 and the API on 8100. Another program, or a test run that was interrupted, holds one of them. Close it, then run `python app/check.py` again. To find it on Windows:

```powershell
Get-NetTCPConnection -LocalPort 3100,3101,8100 -State Listen | Select-Object LocalPort, OwningProcess
```

"No matching MSFT_NetTCPConnection objects found" means that all three ports are free.

### "the API changed, so its front-end types were regenerated"

This is a stop, not a failure. The check wrote new TypeScript types to match your API. Review them with `git diff`, then run the check again.

## Workflow Issues

### GitHub Actions not running

**Problem**: Workflows don't trigger on push or pull request

**Solution**:
1. Ensure workflows are in `.github/workflows/` directory
2. Check that the workflow file has valid YAML syntax
3. Verify the `on:` triggers are configured correctly
4. Check repository settings → Actions → General → Allow all actions

### Workflow fails with permission errors

**Problem**: "Permission denied" when running validation scripts

**Solution**: Ensure scripts have execute permissions:

```bash
chmod +x .github/scripts/*.sh
chmod +x .github/hooks/scripts/*.sh
chmod +x evals/*.sh
```

## Agent/Skill/Prompt Issues

### Agent not recognized

**Problem**: Custom agent doesn't appear in VS Code

**Solution**:
1. Ensure the file is in `.github/agents/` directory
2. File must end with `.agent.md`
3. File must contain required sections: Handoff Memory, Escalation, Required Inputs, Constraints, Approach, Output Format
4. Run validation: `bash .github/scripts/check-agent-contracts.sh`

### Agent ignores the repo rules

**Problem**: The agent follows general good practice but not this repository's rules

**Solution**:
1. Confirm which file your harness actually reads. `.github/copilot-instructions.md` is the Copilot baseline, and the `core`, `security`, and `memory` instruction files load on every request. Full detail: `docs/runbooks/starter-composition.md`.
2. Remember that "always applied" means always injected as context, not enforced. Nothing prevents a model from ignoring an instruction; only hooks and validators enforce.
3. `.github/agent-catalog.md` is not an instruction file. It is the agent roster and handoff contract, read on demand. Rules that must apply every time belong in the instruction files.
4. If you use a non-Copilot harness, confirm it reads `AGENTS.md` at the repository root rather than `CLAUDE.md`.
5. An instruction file whose `applyTo` glob matches nothing never loads. Run `bash .github/scripts/check-starter-manifest.sh` to catch a missing `applyTo`.

### Skill not working

**Problem**: Skill doesn't execute or shows errors

**Solution**:
1. Ensure skill is in `.agents/skills/<skill-name>/SKILL.md`
2. Skill directory must be lowercase with hyphens
3. File must have YAML frontmatter with `name` and `description`
4. Run validation: `bash .github/scripts/check-starter-skills.sh`

### Prompt not available

**Problem**: Prompt doesn't appear in slash commands

**Solution**:
1. Ensure prompt is in `.github/prompts/` directory
2. File must end with `.prompt.md`
3. File must contain required sections: Context To Inspect First, Deliverables, Safety Boundaries, Expected Output
4. Run validation: `bash .github/scripts/check-prompt-contracts.sh`

### A tool does not find the skills

**Problem**: Copilot, OpenCode, or Hermes ignores the skills

**Solution**: Ask the tools on your machine what they can see:

```bash
python .github/scripts/show_visible_skills.py
```

- **Projects made before manifest 3.0.0** keep skills in `.github/skills`, which OpenCode and Hermes do not read. Move that folder to `.agents/skills` and copy the newer `.github/scripts/`, whose checks expect the new path. Update the paths in `.github/starter-modules.json`, and do not keep both copies.
- **Hermes** needs `hermes skills trust` once per project.
- Restart the tool after moving files.

### OpenCode works in the wrong folder

**Problem**: A script changes folder and runs `opencode run`, but OpenCode cannot find the files, or applies another folder's permissions

**Cause**: In OpenCode 1.19.3, `opencode run` trusts the `PWD` environment variable over the real working folder. A parent program can leave `PWD` pointing somewhere else.

**Solution**: Always pass the folder, then confirm it from the session record:

```bash
opencode run --dir /path/to/project "your task"
opencode export <session-id>
```

Check `info.directory` in the export. Permissions you checked in one folder do not protect a run that happened in another.

### Rules for the wrong stack are loaded

**Problem**: The agent follows rules for a framework or database this project does not use

**Cause**: Every overlay file loads in a fresh clone. `defaultEnabled: false` does not turn one off.

**Solution**: Follow [Remove the stacks you do not use](QUICKSTART.md#4-remove-the-stacks-you-do-not-use).

### Checks fail after removing a stack

| Message | Fix |
| --- | --- |
| `Manifest-listed file does not exist` | Remove that module's entry from `.github/starter-modules.json` |
| `Missing skill file` | Delete the empty skill folder as well |
| `Broken local Markdown link in docs/runbooks/INDEX.md` | Remove the link to the deleted runbook |
| `Asset is not listed in starter-modules.json` | Set `"maintainerAssetScan": false`, or register the file |

## Hook Policy Issues

### A command is blocked with "Denied by preToolUse hook"

**Problem**: The agent's command is refused

**Cause**: It matched a rule in `.github/hooks/policy-rules.tsv`, such as a forced recursive delete, or it writes outside the active run's allowed files.

**Solution**: Use the safer alternative named in the message, or run the command yourself after reading it. Do not have the agent reword a command to get past the rule. If the rule is wrong, change it in `policy-rules.tsv` and run the hook check.

### Hook policy tests fail

**Problem**: Hook policy tests fail with unexpected results

**Solution**:
1. Check `.github/hooks/policy-rules.tsv` for syntax errors
2. Ensure TSV file uses tabs (not spaces) as delimiters
3. Verify regex patterns are valid PCRE syntax
4. Run tests: `bash .github/scripts/check-hook-policy.sh`, or on Windows `pwsh -NoProfile -File .github/scripts/check-hook-policy.ps1`. The Bash version fails in Git Bash on Windows because of its `/c/...` paths.

### Pre-tool policy not blocking

**Problem**: Dangerous commands are not being blocked

**Solution**:
1. Ensure hook scripts are in `.github/hooks/scripts/`
2. Check that policy rules are loaded correctly
3. Verify the hook is configured in your agent runtime
4. Test manually: `echo "rm -rf /" | bash .github/hooks/scripts/pre-tool-policy.sh`
5. Check the age of the project. Rules from before 2026-12-31 miss some spellings, and on Linux and macOS they check only the first line of a command. See [Update a project](#a-project-has-older-rules-than-the-starter).
6. Know the limits. A command inside quotes, a variable, or a script file is not checked, and OpenCode and Hermes do not run these hooks at all.

## MCP Issues

### MCP server not connecting

**Problem**: MCP server fails to start or connect

**Solution**:
1. Ensure MCP server is enabled in `.vscode/mcp.json`
2. Check server configuration and permissions
3. Review `docs/runbooks/mcp-servers.md` for approval checklist
4. Check MCP server logs for errors

### MCP security warnings

**Problem**: Validation reports MCP security issues

**Solution**:
1. Review `.vscode/mcp.json` for enabled servers
2. Ensure all high-risk servers have been reviewed
3. Update server configurations to follow security best practices
4. Run validation: `bash .github/scripts/check-mcp-posture.sh`

## Memory Issues

### Memory not persisting

**Problem**: Agent memory doesn't persist across sessions

**Solution**:
1. Ensure memory instructions are in `.github/instructions/memory.instructions.md`
2. Check that memory provider is configured (if using Honcho)
3. Verify memory scope is set correctly (session vs durable)
4. Review `docs/runbooks/memory-strategy.md`

### Memory contains sensitive data

**Problem**: Memory validation reports sensitive data

**Solution**:
1. Review memory contents for secrets, tokens, or credentials
2. Remove any customer private data or production logs
3. Ensure memory follows the three-layer model
4. Run validation: `bash .github/scripts/check-starter-workflow.sh`

## Performance Issues

### Validation is slow

**Problem**: Validation takes too long to complete

**Solution**:
The checks run one after another. The full PowerShell run takes about 75 to 95 seconds, and `check-supervisor-orchestration` is more than half of that.

1. While working, run only the check that covers your change, such as `check-markdown-quality` for docs
2. Run the full check once before you commit
3. The Bash version prints the time each check took

### CI workflows are slow

**Problem**: GitHub Actions take too long

**Solution**:
1. Use the consolidated `validation.yml` workflow (reduces overhead)
2. Enable workflow concurrency to cancel redundant runs
3. Use caching for dependencies
4. Consider splitting large validation into separate jobs

## Agentic Engine Issues

### Engine reports "requires Python 3.9 or newer"

The engine uses Python 3.9 features. Check the interpreter and run the self-tests:

```bash
python3 --version
python3 .github/scripts/agentic_engine.py selftest
```

On Windows, `python` usually works where `python3` does not. Use whichever interpreter resolves to 3.9 or newer.

### A run is BLOCKED

A blocked run is a deliberate stop, not a crash. Read the blocker packet:

```bash
python .github/scripts/agentic_engine.py report --run-id <run-id>
```

| Reason | Meaning | Action |
| --- | --- | --- |
| `identical-failure` | The same failure signature repeated | Fix the root cause or change the approach, then start a new run |
| `attempt-budget-exhausted` | `maxRepairAttempts` was reached | Escalate the blocker; do not raise the limit just to pass |
| `inconclusive` | Verification could not produce evidence | Add a real check or fix the environment |
| `write-set-violation` | A changed file was outside the declared write set | Re-scope the task or revert the out-of-scope change |
| `wall-clock-budget-exceeded` | `maxWallClockMinutes` was reached | Split the task or escalate |

Start a new run with a new `--run-id`. `--force` will not replace a blocked run.

### "run <id> is already active in this checkout"

The engine allows one live run per checkout. Two runs share one working tree, one git index, and one branch, so each can commit the other's half-finished work and neither history records that the other existed.

Finish or block the live run, then start the next one. `--force-parallel` admits a second run and is correct only when the checkout has genuinely been isolated — a separate clone. It records that the caller accepted the shared-tree risk; it does not create isolation. See `docs/adr/0010-one-active-run-per-checkout.md`.

A run in a terminal stage does not block a new one, and a state file that cannot be read is skipped on its own, so it neither stops all work nor hides the live run stored beside it.

### "VERIFIED needs a check that actually ran"

`verify` refuses `VERIFIED` unless at least one `--check` executed a command, and that command's executable must appear in `verificationCommands` in `.github/roles/orchestration-policy.json`. Inline code is refused: `-c`, `-e`, `--eval`, `-Command`, and `-EncodedCommand` are rejected wherever they appear, so `python -c pass` cannot satisfy the rule.

The list ships cross-stack, so a Go, Rust, .NET, JVM, Ruby, or PHP runner is already accepted. If yours is not, add it to that list — the refusal message names the file and says so. The comparison ignores case and a trailing `.exe`, `.cmd`, or `.bat`, so a Windows launcher resolves to the same name as its plain form. A project that has chosen its stack should narrow the list to the runners it actually uses, since every name left there is an executable a check may launch.

Report `NOT_VERIFIED` with `--check "<name>=fail:<message>"` when nothing can be executed yet — an application with no test command is the ordinary case. `grep -e` is refused along with the rest, which is the known cost of a rule that does not try to judge intent.

### Evidence is rejected

Evidence must be one of:

- a file inside the repository, absolute or relative
- `cmd:`, `test:`, `commit:`, `diff:`, `trace:`, `screenshot:`, `benchmark:`, or `artifact:` with content after the colon
- an `http://` or `https://` URL with a host, a valid port, no credentials, and no query string

Use `artifact:` for signed or tokenized links. A directory is not evidence.

### "state is locked by another process"

Another process holds the run lock. Wait for it to finish. If you are certain no process is running that run, remove the stale lock:

```bash
ls .agentic/state/
rm .agentic/state/.<run-id>.lock
```

Do not delete `.agentic/state/<run-id>.json` unless the run is abandoned.

### State file is corrupt or missing fields

The engine validates state on load. If `report` returns `state is missing required field` or `state has an unknown stage`, the file was edited or partially written. Restore it from your editor history or start a new run. `.agentic/state/` is gitignored, so Git cannot recover it.

### `--force` refuses to replace the run

Only a run still at the `implement` stage can be replaced. Use a new `--run-id`; the later stages are preserved on purpose so the audit trail and blocker packet survive.

### Engine self-tests fail

```bash
python .github/scripts/agentic_engine.py selftest
bash .github/scripts/check-agentic-engine.sh
pwsh -NoProfile -File .github/scripts/check-agentic-engine.ps1
```

The check scripts print the failing test name and traceback.

## Factory Delegation Issues

`python factory.py doctor <project path>` reports every problem below before a task runs, and changes nothing.

### "is missing; a project needs its factory contract"

The project has no `.github/factory.json`. A project made from the starter has one; copy it from the starter or write it with `environment`, `check`, `acceptance`, and `acceptanceRoot`, as [factory-delegation.md](docs/runbooks/factory-delegation.md) describes.

### "asks for environment '<name>', but environments/<name> does not exist"

The factory only installs the packages of the stacks it has an environment for, and today that is `web`. Either point the contract at an existing environment or add `environments/<name>/Dockerfile` and `environment.json` to the factory, once per stack.

### "has uncommitted changes; commit them first"

A run starts from a committed starting point, so nothing is lost or mixed with your own edits. Commit or stash, then run the command again.

### "the acceptance test must be at ..."

The contract's `acceptanceRoot` and the task's `spec` decide where the test file belongs inside the task folder, for example `acceptance/app/frontend/e2e/acceptance-hint.spec.ts`. Create the file there, or re-run `python factory.py task` to write the stub again.

### A run stops with "python: command not found"

The `web` environment installs its own Python through uv, which keeps it under `/opt/python` and does not put `python` on the path, so a task whose commands say `python app/check.py` cannot start. The factory's `environments/web/Dockerfile` now links that interpreter to `/usr/local/bin/python`; a factory checkout older than that fix needs the file updated. As a workaround the contract's commands can say `uv run --no-project python app/check.py` instead.

## Document Ingestion Issues

### A source file cannot be read

Unsupported formats include binary Office or PDF files, scanned images without OCR, encrypted files, and proprietary formats. Convert the source to Markdown or plain text, place it in `docs/inputs/`, and re-run `route-project-inputs.prompt.md` or `ingest-project-docs.prompt.md`.

### A document was routed to the wrong workflow

Review the routing table in `docs/inputs.md`. A PRD or design document is ingested before feature work, a bounded feature specification goes to `build-feature`, and a workflow document goes to `improve-repo`. Correct the row and re-run the router.

## Git Push Issues

### "Permission denied (publickey)" or "could not read Username"

The environment has no authorized GitHub credential. From an interactive terminal:

```powershell
ssh-add $HOME\.ssh\id_ed25519
git push origin main
```

If GitHub rejects the key, add `$HOME\.ssh\id_ed25519.pub` under GitHub, Settings, SSH and GPG keys. For HTTPS, run `git remote set-url origin https://github.com/<owner>/<repo>.git` and let Git Credential Manager prompt. A non-interactive agent session cannot answer that prompt.

## Getting Help

If you're still experiencing issues:

1. Check the [runbooks](docs/runbooks/) for detailed guidance
2. Review the [README](README.md) for setup instructions
3. Search existing GitHub issues
4. Open a new issue with:
   - Error messages
   - Steps to reproduce
   - Your environment (OS, Git version, etc.)
   - Relevant configuration files
