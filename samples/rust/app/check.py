#!/usr/bin/env python3
"""Check the whole app: formatting, lints, and tests.

    python app/check.py
"""

import shutil
import subprocess
import sys
from pathlib import Path

APP = Path(__file__).resolve().parent


def run(*command: str) -> None:
    print(f"\n> {' '.join(command)}", flush=True)
    executable = shutil.which(command[0])
    if executable is None:
        sys.exit(f"{command[0]} is not installed or not on PATH")
    result = subprocess.run([executable, *command[1:]], cwd=APP)
    if result.returncode != 0:
        sys.exit(f"FAILED: {' '.join(command)} (exit {result.returncode})")


def main() -> None:
    run("cargo", "fmt", "--check")
    run("cargo", "clippy", "--all-targets", "--", "-D", "warnings")
    run("cargo", "test")
    print("\nAll checks passed.")


if __name__ == "__main__":
    main()
