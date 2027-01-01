#!/usr/bin/env python3
"""Create a new project from this starter, with only the files its app type needs.

    python install.py list
    python install.py doctor --profile web
    python install.py new --profile web --database sqlite --into ../my-app
    python install.py new --profile web --into ../my-app --sample

`doctor` reports which tools are ready; it never installs anything.
`new` never overwrites a file, so running it again only adds what is missing.
`--sample` adds a small working app, so there is something to run on the first day.
"""

from __future__ import annotations

import argparse
import datetime
import fnmatch
import json
import os
import posixpath
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

if sys.version_info < (3, 9):
    raise SystemExit("install.py requires Python 3.9 or newer")

ROOT = Path(__file__).resolve().parent
PROFILES = ROOT / "profiles"
MANIFEST = ".github/starter-modules.json"
POLICY = ".github/roles/orchestration-policy.json"
LINK = re.compile(r"\]\(([^)\s]+)\)")


class InstallError(Exception):
    """A problem the user can act on."""


def read_text(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def to_json(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


# --- profiles ---------------------------------------------------------------


def profile_names() -> list[str]:
    return sorted(path.stem for path in PROFILES.glob("*.json") if path.stem != "base")


def load_plan(name: str, database: str | None, sample: bool = False) -> dict:
    """Merge base, profile, and database into one plan."""
    if name not in profile_names():
        raise InstallError(f"unknown profile '{name}'; choose from: {', '.join(profile_names())}")
    base = json.loads((PROFILES / "base.json").read_text(encoding="utf-8"))
    profile = json.loads((PROFILES / f"{name}.json").read_text(encoding="utf-8"))
    databases = profile.get("databases", {})
    database = database or profile.get("defaultDatabase")
    if database is not None and database not in databases:
        choices = ", ".join(databases) or "none; this profile has no database"
        raise InstallError(f"unknown database '{database}' for '{name}'; choose from: {choices}")
    samples = profile.get("samples", {})
    if sample and database not in samples:
        raise InstallError(f"'{name}' has no sample app for '{database}'; it has one for: {', '.join(samples) or 'none'}")
    layers = [profile] + ([databases[database]] if database else [])

    tools = {tool["name"]: tool for tool in base["tools"]}
    for layer in layers:
        tools.update({tool["name"]: tool for tool in layer.get("tools", [])})
    return {
        "profile": name,
        "database": database,
        "sample": samples[database] if sample else None,
        "stack": profile["stack"] + ([databases[database]["label"]] if database else []),
        "baseModules": base["modules"],
        "stackModules": [module for layer in layers for module in layer.get("modules", [])],
        "extraFiles": base["extraFiles"],
        "excludeFiles": base["excludeFiles"] + [line for layer in layers for line in layer.get("excludeFiles", [])],
        "gitignore": base["gitignore"] + [line for layer in layers for line in layer.get("gitignore", [])],
        "verificationCommands": base["verificationCommands"] + profile["verificationCommands"],
        "tools": list(tools.values()),
    }


# --- doctor -----------------------------------------------------------------


def parse_version(text: str) -> tuple[int, ...] | None:
    match = re.search(r"\d+(?:\.\d+)+", text)
    return tuple(int(part) for part in match.group().split(".")) if match else None


def chromium_builds() -> list[str]:
    """Browser builds that Playwright has downloaded on this machine."""
    if os.environ.get("PLAYWRIGHT_BROWSERS_PATH"):
        cache = Path(os.environ["PLAYWRIGHT_BROWSERS_PATH"])
    elif sys.platform == "win32":
        cache = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local")) / "ms-playwright"
    elif sys.platform == "darwin":
        cache = Path.home() / "Library/Caches/ms-playwright"
    else:
        cache = Path.home() / ".cache/ms-playwright"
    return sorted(path.name for path in cache.glob("chromium-*"))


def check_tool(tool: dict) -> tuple[bool, str]:
    """Return whether a tool is usable, and what was found."""
    if tool.get("check") == "playwright-chromium":
        builds = chromium_builds()
        return bool(builds), builds[-1] if builds else "not downloaded"
    executable = shutil.which(tool["command"][0])
    if executable is None:
        return False, "not found; if you just installed it, open a new terminal"
    try:
        result = subprocess.run(
            [executable, *tool["command"][1:]],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return False, f"found, but did not run ({type(error).__name__})"
    # Exit 0 is not enough: a half-installed pnpm prints nothing and exits 0.
    version = parse_version(result.stdout)
    if result.returncode != 0 or version is None:
        return False, tool.get("brokenHint", "found, but it did not report a version; reinstall it")
    shown = ".".join(map(str, version))
    minimum = tool.get("minimum")
    if minimum and version < parse_version(minimum):
        return False, f"{shown} is too old; needs {minimum} or newer"
    return True, shown


def run_doctor(plan: dict) -> bool:
    label = plan["profile"] + (f" with {plan['database']}" if plan["database"] else "")
    print(f"Tools for {label}:")
    ready = True
    for tool in plan["tools"]:
        if sys.platform not in tool.get("platforms", [sys.platform]):
            continue
        ok, detail = check_tool(tool)
        required = tool.get("required", True)
        status = "ok" if ok else ("MISSING" if required else "optional")
        print(f"  {status:<8} {tool['name']:<20} {detail}")
        if not ok:
            print(f"  {'':<8} {'':<20} get it: {tool['install']}")
            ready = ready and not required
    print("Ready." if ready else "Not ready: install the tools marked MISSING, then run doctor again.")
    return ready


# --- new --------------------------------------------------------------------


def link_is_dead(line: str, folder: str, files: set[str]) -> bool:
    for target in LINK.findall(line):
        if re.match(r"[a-z][a-z0-9+.-]*:|#", target, re.IGNORECASE):
            continue
        path = posixpath.normpath(posixpath.join(folder, target.split("#")[0]))
        if path not in files and not any(name.startswith(path + "/") for name in files):
            return True
    return False


def drop_dead_links(relative: str, text: str, files: set[str]) -> str:
    """Remove list items and table rows that point at files this project does not have."""
    kept: list[str] = []
    removed = False
    for line in text.split("\n"):
        if link_is_dead(line, posixpath.dirname(relative), files):
            if not re.match(r"\s*([-*|]|\d+\.)", line):
                raise InstallError(f"{relative} links to a file this profile leaves out: {line.strip()}")
            removed = True
        else:
            kept.append(line)
    if not removed:
        return text
    # A section whose every entry was removed would leave a bare heading behind.
    return re.sub(r"(?m)^(#{2,}) [^\n]*\n\s*(?=^#{1,2} )", "", "\n".join(kept))


def initial_log(relative: str, entry: str) -> str:
    header, marker, _ = read_text(relative).partition("\n## Entries\n")
    if not marker:
        raise InstallError(f"{relative} has no '## Entries' heading")
    return f"{header}{marker}\n{entry}"


def sample_files(plan: dict) -> dict[str, str]:
    """Return the sample app, without the build output that running it here leaves behind."""
    source = ROOT / plan["sample"]
    ignored = [line.strip("/") for line in plan["gitignore"] if line and line[0] not in "#!"]
    files = {}
    for folder, folders, names in os.walk(source):
        folders[:] = [name for name in folders if not any(fnmatch.fnmatch(name, rule) for rule in ignored)]
        for name in names:
            if not any(fnmatch.fnmatch(name, rule) for rule in ignored):
                path = Path(folder, name)
                files["app/" + path.relative_to(source).as_posix()] = path.read_text(encoding="utf-8")
    return files


def build_files(plan: dict, name: str) -> dict[str, str]:
    """Return every file of the new project as path -> text."""
    manifest = json.loads(read_text(MANIFEST))
    available = {module["id"]: module for module in manifest["modules"]}
    chosen = plan["baseModules"] + plan["stackModules"]
    unknown = [module for module in chosen if module not in available]
    if unknown:
        raise InstallError(f"profile names modules that do not exist: {', '.join(unknown)}")

    excluded = set(plan["excludeFiles"])
    modules = []
    for module in manifest["modules"]:
        if module["id"] in chosen:
            files = [path for path in module["files"] if path not in excluded]
            enabled = module["defaultEnabled"] or module["id"] in plan["stackModules"]
            modules.append({**module, "defaultEnabled": enabled, "files": files})

    paths = {path for module in modules for path in module["files"]} | set(plan["extraFiles"])
    output = {path: read_text(path) for path in sorted(paths)}
    if plan["sample"]:
        output.update(sample_files(plan))

    created = {
        "starterVersion": manifest["version"],
        "profile": plan["profile"],
        "database": plan["database"],
        "sample": bool(plan["sample"]),
    }
    output[MANIFEST] = to_json({
        "version": "1.0.0",
        "maintainerAssetScan": False,
        "createdWith": created,
        "description": f"Workflow modules used by {name}.",
        "modules": modules,
    })
    policy = json.loads(output[POLICY])
    policy["verificationCommands"] = plan["verificationCommands"]
    output[POLICY] = to_json(policy)

    today = datetime.date.today().isoformat()
    stack = ", ".join(plan["stack"])
    if plan["sample"]:
        code_state = "`app/` holds the sample app; replace it with the product"
        code_step = "`app/` holds a small app that already works. Run `python app/check.py` to test it, then change it into yours. [app/README.md](app/README.md) explains it."
    else:
        code_state = "no application code yet"
        code_step = "Application code goes in `app/`. [app/README.md](app/README.md) names the command that tests it."
    title = f"{today} - Initialize project from Agentic Development Starter"
    output["CHANGELOG.md"] = initial_log("CHANGELOG.md", f"""### {title}

- Area: repository
- Change type: chore
- Summary: creates the project with workflow manifest 1.0.0, from starter {manifest['version']}, profile `{plan['profile']}`.
- Reason: new project
- Affected files: all
- Related docs: DOC-CHANGELOG.md entry "{title}"
- Validation: Not run
- Discrepancies or follow-up: {code_state}
""")
    output["DOC-CHANGELOG.md"] = initial_log("DOC-CHANGELOG.md", f"""### {title}

- Area: repository
- Change type: docs
- Summary: adds the project README and the workflow documentation.
- Reason: new project
- Affected files: README.md, docs/**
- Related code: CHANGELOG.md entry "{title}"
- Review status: pending-review
- Discrepancies or follow-up: describe the product in README.md and docs/prd.md
""")
    output["README.md"] = f"""# {name}

Describe what this project does and who it is for.

**Stack:** {stack}

## Start here

1. Describe the product in [docs/prd.md](docs/prd.md), or drop your documents in `docs/inputs/` and ask your AI tool to use `route-project-inputs`.
2. Ask it to use `build-feature` for one small end-to-end feature.
3. {code_step}

## Working with AI tools

[AGENTS.md](AGENTS.md) holds the rules every AI tool follows here. Copilot and OpenCode find the skills in `.agents/skills` by themselves. Hermes needs `hermes skills trust` once.

Check the workflow files after changing them:

```bash
bash .github/scripts/check-starter-workflow.sh
```

```powershell
pwsh -NoProfile -File .github/scripts/check-starter-workflow.ps1
```

If something fails, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## License

Choose a license for this project. The workflow files come from the Agentic Development Starter; keep [its MIT notice](.github/STARTER-LICENSE) with them.
"""
    output[".github/STARTER-LICENSE"] = read_text("LICENSE")
    output[".gitignore"] = "\n".join(plan["gitignore"]) + "\n"
    # OpenCode does not read .github/instructions by itself.
    output["opencode.jsonc"] = to_json({
        "$schema": "https://opencode.ai/config.json",
        "instructions": [
            ".github/instructions/core.instructions.md",
            ".github/instructions/security.instructions.md",
        ],
    })
    names = set(output)
    return {
        path: drop_dead_links(path, text, names) if path.endswith(".md") else text
        for path, text in output.items()
    }


def check_target(target: Path, plan: dict) -> None:
    """Refuse a folder that is not empty and was not created by this installer."""
    if target == ROOT or ROOT in target.parents:
        raise InstallError("choose a folder outside the starter")
    if not target.exists():
        return
    if not target.is_dir():
        raise InstallError(f"{target} is a file")
    if not any(target.iterdir()):
        return
    try:
        created = json.loads((target / MANIFEST).read_text(encoding="utf-8"))["createdWith"]
        previous = (created["profile"], created["database"], created.get("sample", False))
    except (OSError, ValueError, KeyError, TypeError):
        raise InstallError(
            f"{target} is not empty and was not created by this installer. "
            "For an existing project, follow docs/runbooks/adopting-existing-github.md"
        ) from None
    if previous != (plan["profile"], plan["database"], bool(plan["sample"])):
        sample = "with" if previous[2] else "without"
        raise InstallError(
            f"{target} was created with {previous[0]}/{previous[1]}, {sample} the sample app; "
            "switching is not supported. Repeat those options, or choose a new folder"
        )


def write_files(target: Path, files: dict[str, str]) -> tuple[int, list[str]]:
    """Create missing files. Return how many, and which existing files differ."""
    root = target.resolve()
    created, kept = 0, []
    # The manifest goes first, so an interrupted run can be repeated.
    for relative in sorted(files, key=lambda path: (path != MANIFEST, path)):
        path = root / relative
        if root not in path.resolve().parents:
            raise InstallError(f"{relative} would be written outside {root}")
        data = files[relative].encode("utf-8")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as handle:
                handle.write(data)
        except FileExistsError:
            if not path.is_file() or path.read_bytes().replace(b"\r\n", b"\n") != data:
                kept.append(relative)
            continue
        if relative.endswith(".sh"):
            path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        created += 1
    return created, kept


def start_git(target: Path) -> None:
    """Start a repository on `main`, unless the folder is already in one."""
    git = shutil.which("git")
    if git is None:
        return
    found = subprocess.run(
        [git, "rev-parse", "--show-toplevel"], cwd=target, capture_output=True, text=True, encoding="utf-8"
    )
    if found.returncode != 0:
        subprocess.run([git, "init", "--quiet", "-b", "main"], cwd=target, check=True)
        print("Started a Git repository on branch main. Nothing is committed yet.")
    elif Path(found.stdout.strip()).resolve() != target:
        print(f"NOTE: this folder is inside another Git repository, {found.stdout.strip()}, so none was started.")
        print(f'      To give the project its own, run: git init -b main "{target}"')


def run_new(plan: dict, into: str, name: str | None) -> None:
    target = Path(into).expanduser().resolve()
    check_target(target, plan)
    files = build_files(plan, name or target.name)
    created, kept = write_files(target, files)
    print(f"{target}: created {created} files, {len(files) - created - len(kept)} already there.")
    if kept:
        print(f"Kept your version of {len(kept)} changed files: {', '.join(kept)}")
    start_git(target)
    print()
    run_doctor(plan)
    print(f"\nNext: open {target} in your editor and follow README.md.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create a project from the Agentic Development Starter.")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="show the available profiles")
    for action, text in (("doctor", "check the tools a profile needs"), ("new", "create a project")):
        command = commands.add_parser(action, help=text)
        command.add_argument("--profile", required=True)
        command.add_argument("--database")
        if action == "new":
            command.add_argument("--into", required=True, help="folder for the new project")
            command.add_argument("--name", help="project name; defaults to the folder name")
            command.add_argument("--sample", action="store_true", help="start with a small working app")
    args = parser.parse_args(argv)
    try:
        if args.action == "list":
            for name in profile_names():
                profile = json.loads((PROFILES / f"{name}.json").read_text(encoding="utf-8"))
                databases = ", ".join(profile.get("databases", {})) or "none"
                print(f"{name}: {profile['description']} Databases: {databases}.")
            return 0
        plan = load_plan(args.profile, args.database, getattr(args, "sample", False))
        if args.action == "doctor":
            return 0 if run_doctor(plan) else 1
        run_new(plan, args.into, args.name)
        return 0
    except (InstallError, OSError, subprocess.CalledProcessError) as error:
        print(f"[ERROR] {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
