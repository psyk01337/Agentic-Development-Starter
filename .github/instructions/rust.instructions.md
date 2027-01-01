---
applyTo: "{**/*.rs,**/Cargo.toml,**/Cargo.lock}"
---
# Rust Overlay Instructions

These rules are an optional overlay for Rust projects. They are additive to `.github/instructions/core.instructions.md` and `.github/instructions/security.instructions.md`.

## Toolchain And Versions
- Record the toolchain in `rust-toolchain.toml` rather than relying on whatever is installed, and keep `rust-version` in `Cargo.toml` in step with it.
- Commit `Cargo.lock` for binaries and applications, and leave it out of libraries.
- Add a dependency only with a stated reason, then check its maintenance, advisory history, and feature flags before using it. Prefer the standard library first.

## Correctness Over Cleverness
- `unsafe` needs a written safety comment naming the invariant it relies on, and a test or Miri run that exercises it. Prefer safe code when it costs nothing measurable.
- `unwrap` and `expect` are for tests and for cases where the panic is the documented behaviour; return `Result` or `Option` at library and service boundaries.
- Use the type system before runtime checks: newtypes for units and identifiers, enums for states, `NonZero*` where zero is meaningless.
- Handle errors where they can be acted on. Do not add a dependency just to shorten an error type.

## Concurrency And Resources
- Prefer message passing or scoped threads over shared mutable state. When a lock is needed, state what it protects and keep the guard short.
- Measure before micro-optimising: `cargo bench` or a benchmark test for the loop that matters, not a guess.

## Checks That Must Pass
- `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, and `cargo test`. `python app/check.py` runs all three.
- Add tests for new behaviour and for each bug fixed. Unit tests sit beside the code; integration tests go in `tests/`.
- Keep warnings at zero. Do not silence a lint without a comment saying why the default is wrong here.
