# Patch guidelines: rattle-economy

- Keep fixes narrow. Change the kernel, the specification or the checker only where the finding needs it; keep the three in agreement.
- A kernel fix must keep every property UNSAT and keep both mutation cases caught.
- Add a regression: a command line in `tests/economy.txt` with the expected output in `tests/economy.expected`, or a new case in `tests/mutations.py`.
- If the set of checks changes, regenerate `VERIFICATION.txt` from `./check.sh` and explain the change.
- Run: `RUSTUP_TOOLCHAIN=1.92.0 ./check.sh > /tmp/r.txt && diff -u VERIFICATION.txt /tmp/r.txt` (needs Python 3.12+ with `z3-solver==4.15.4.0`), or the Docker check in `.oss-scanner/Dockerfile`. No formatter; match the surrounding style.
