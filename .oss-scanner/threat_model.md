# Threat model: rattle-economy

## What the project is

A pure state-transition kernel, `step` in `economy/src/lib.rt`, for two players who craft (3 ore -> 1 blade), dismantle (1 blade -> 3 ore) and sell blades for coins. All values are `u64`. A command carries an ID, verb, actor and price; IDs must exceed a watermark. The kernel returns the new state and an acceptance flag. Correctness is argued by `proof/` (symbolic source interpreter, MIR interpreter, Z3 business specification) and, separately, by native AnTT contracts (`native.sh`). `replay.rs` is a demonstration CLI host.

## In scope

- `economy/src/lib.rt`: admission guards, arithmetic, returned tuple.
- `proof/source.py`, `proof/mir.py`, `proof/verify.py`: whether the checks really establish what README "Proof scope" claims (a check that passes vacuously or misses a path is a finding).
- `tests/mutations.py`, `check.sh`: whether the mutation tests and the MIR pipeline can be fooled.
- `replay.rs`: parsing of argv and stdin.

## Adversarial inputs

- Any starting state (seven `u64` values) and any command sequence, including values at 0 and `u64::MAX`, prices of 0 or larger than balances, unknown verbs or actors, IDs at or below the watermark.
- Lines on `replay` stdin: extra or missing fields, non-numeric fields, very long lines.

## Trusted

- rustc 1.92.0 and its MIR output, Python, Z3 4.15.4, the upstream Rattle toolchain at the pinned revision.
- The Python specification in `proof/verify.py` is the business definition; disagreement between it and README is a finding.

## Out of scope

- Persistence, crash recovery, concurrency, authorization, networking and game integration (README says these are outside the proof).
- Consent and pricing policy (belongs to the host).
- Compiler or AnTT soundness bugs (report upstream).
- Denial of service of `replay` by huge stdin.

## Severity rubric

- Critical: a command sequence that creates coins or material (total coins, or total ore + 3 x total blades, changes) and is accepted by the kernel while `./check.sh` reports all UNSAT.
- High: an accepted replay of an ID at or below the watermark; a rejected command that still changes state; an arithmetic overflow or panic reachable in `step`; a proof check that passes for a mutated kernel that violates its property.
- Medium: the source model and MIR model disagree on some input but the checks miss it; `replay` prints a state different from what `step` returned.
- Low: misleading documentation of admission rules, usage text errors, diagnostics that hide which property failed.

## Useful proof-of-concept types

- A start state plus a `tests/*.txt`-style command file for `build/replay` that shows a broken invariant.
- A one-line mutation of `lib.rt` (like those in `tests/mutations.py`) that violates a property while `proof/verify.py` still prints UNSAT for it.
- An SMT-LIB query from `build/*.smt2` that shows a check is vacuous.
