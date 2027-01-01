# App

The Rust sample: a small `cargo` package in `app/` with a library, a binary, and two tests.

```text
app/
  Cargo.toml     the package; no dependencies
  Cargo.lock     the pinned build
  src/lib.rs     the helpers and their tests
  src/main.rs    the binary that uses them
  check.py       runs every check below
```

## Check That It Works

From the project folder:

```bash
python app/check.py
```

It runs `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, and `cargo test`, and stops at the first problem. It ends with `All checks passed.` when everything works.

## Run It

```bash
cd app
cargo run -- one two
```

## When You Change It

- **New behaviour:** add a test beside it in `src/`, or in `tests/` when it exercises the public API from outside.
- **A new dependency:** add it to `Cargo.toml`, then run `cargo build` so `Cargo.lock` matches, and commit both.
- **The toolchain:** `rust-toolchain.toml` pins it once; keep `rust-version` in `Cargo.toml` in step.
