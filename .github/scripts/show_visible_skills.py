#!/usr/bin/env python3
"""Ask each installed AI coding tool which of this repository's skills it finds.

Exit codes: 0 every tool that was asked sees every skill, 1 a tool misses some
or could not answer, 2 no supported tool is installed.

Not part of the full check: the tools are not installed on CI machines, so it
would always skip there and look like a pass.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILLS_DIR = REPO_ROOT / ".agents" / "skills"

# Each command prints a JSON list; the key holds a path to the skill.
TOOLS = {
    "Copilot": (["copilot", "skill", "list", "--json"], "path"),
    "OpenCode": (["opencode", "debug", "skill"], "location"),
}


def visible_skills(command, key):
    """Return the folder names of this repository's skills that a tool reports."""
    result = subprocess.run(
        command,
        cwd=REPO_ROOT,
        # OpenCode trusts PWD over the real working directory.
        env={**os.environ, "PWD": str(REPO_ROOT)},
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    if result.returncode != 0:
        raise ValueError(f"exit code {result.returncode}: {result.stderr.strip()[:200]}")
    names = set()
    for skill in json.loads(result.stdout):
        path = Path(skill[key])
        folder = path.parent if path.name == "SKILL.md" else path
        if folder.parent == SKILLS_DIR:
            names.add(folder.name)
    return names


def main():
    expected = {path.parent.name for path in SKILLS_DIR.glob("*/SKILL.md")}
    if not expected:
        print(f"[ERROR] No skills found in {SKILLS_DIR}", file=sys.stderr)
        return 1

    asked = 0
    failed = False
    for tool, (command, key) in TOOLS.items():
        executable = shutil.which(command[0])
        if executable is None:
            print(f"{tool}: not installed, skipped")
            continue
        asked += 1
        try:
            found = visible_skills([executable, *command[1:]], key)
        except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
            print(f"{tool}: could not read its skill list ({error})")
            failed = True
            continue
        missing = sorted(expected - found)
        print(f"{tool}: sees {len(expected) - len(missing)} of {len(expected)} skills")
        if missing:
            print(f"  missing: {', '.join(missing)}")
            failed = True

    if shutil.which("hermes"):
        print("Hermes: not asked. Run `hermes skills trust` here once, then `hermes skills list`.")

    if failed:
        return 1
    return 0 if asked else 2


if __name__ == "__main__":
    sys.exit(main())
