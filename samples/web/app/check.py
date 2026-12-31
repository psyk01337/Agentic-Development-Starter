#!/usr/bin/env python3
"""Check the whole app: style, types, tests, and the real thing in a browser.

    python app/check.py
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

APP = Path(__file__).resolve().parent
BACKEND = APP / "backend"
FRONTEND = APP / "frontend"
GENERATED = [FRONTEND / "openapi.json", FRONTEND / "src/lib/api/types.gen.ts"]


def run(folder: Path, *command: str) -> None:
    print(f"\n> {folder.name}: {' '.join(command)}", flush=True)
    executable = shutil.which(command[0])
    if executable is None:
        sys.exit(f"{command[0]} is not installed or not on PATH")
    result = subprocess.run([executable, *command[1:]], cwd=folder, env={**os.environ, "NEXT_TELEMETRY_DISABLED": "1"})
    if result.returncode != 0:
        sys.exit(f"FAILED: {' '.join(command)} (exit {result.returncode})")


def read_generated() -> list:
    # Git on Windows may check files out with CRLF, which is not a change to the API.
    return [path.read_bytes().replace(b"\r\n", b"\n") if path.exists() else None for path in GENERATED]


def main() -> None:
    run(BACKEND, "uv", "sync", "--locked")
    run(BACKEND, "uv", "run", "ruff", "check", ".")
    run(BACKEND, "uv", "run", "ruff", "format", "--check", ".")
    run(BACKEND, "uv", "run", "pytest", "-q")

    run(FRONTEND, "pnpm", "install", "--frozen-lockfile")
    before = read_generated()
    run(BACKEND, "uv", "run", "python", "-m", "notes_api.export_openapi", str(GENERATED[0]))
    run(FRONTEND, "pnpm", "api:types")
    if read_generated() != before:
        sys.exit("FAILED: the API changed, so its front-end types were regenerated. Review them and run this again.")
    run(FRONTEND, "pnpm", "lint")
    run(FRONTEND, "pnpm", "build")
    run(FRONTEND, "pnpm", "exec", "playwright", "install", "chromium")
    run(FRONTEND, "pnpm", "test:e2e")
    print("\nAll checks passed.")


if __name__ == "__main__":
    main()
