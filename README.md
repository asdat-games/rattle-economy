# Rattle Economy

[All Rattle projects](https://github.com/asdat/awesome-rattle) · [![Symbolic checks](https://github.com/asdat-games/rattle-economy/actions/workflows/check.yml/badge.svg)](https://github.com/asdat-games/rattle-economy/actions/workflows/check.yml) · [Native Rattle runs](https://github.com/asdat-games/rattle-economy/actions/workflows/native.yml) · [Apache 2.0](LICENSE)

Can two players create resources by repeatedly crafting, selling and dismantling a blade? This kernel models a blade as three units of ore and checks conservation of both material and coins.

The [Rattle function](economy/src/lib.rt) takes a complete state and a command. It returns a new state and a 0/1 acceptance flag. This research prototype has no persistence. The Z3 checks and native AnTT verification run independently. Only a successful native proof job confirms acceptance of the Rattle contracts.

## Try it

Use rustc 1.92.0, Python 3.12+ and z3-solver 4.15.4. Set PYTHON to select an interpreter with Z3 bindings. The MIR text format is compiler-version dependent.

```sh
./check.sh
build/replay economy 3 0 0 0 0 10 < tests/economy.txt
z3 build/economy-replay.smt2
```

The example host accepts one whitespace-separated command per line, prints ID, status and state, and forgets state on exit. Parse errors stop the host. IDs are unsigned 64-bit numbers shared across all commands in a session. Only accepted commands advance the watermark. An ID at or below it is rejected, including a delayed command with a skipped number. A rejected fresh ID can be reused. An accepted maximum ID ends the session. A new ID for the same intent is a new transaction.

## [Economy](economy/src/lib.rt)

Start with ore, blades and coins for player 1 followed by those for player 2. The seventh field is the watermark. Commands use an ID, verb, actor and price.

| Command | Effect |
|---|---|
| `1 craft 1 0` | Player 1 spends three ore for one blade. |
| `2 sell 1 8` | Player 1 sells a blade to player 2 for eight coins. |
| `3 dismantle 2 0` | Player 2 exchanges a blade for three ore. |

Actors 1 and 2 can each perform all actions. Sale price must be positive. Consent and pricing policy belong to the host. There is one recipe and one fungible item type.

## Proof scope

[Latest check](VERIFICATION.txt) · [Business specification](proof/verify.py) · [Source semantics](proof/source.py) · [MIR semantics](proof/mir.py)

1. Interpret the restricted .rt source and contract expressions symbolically. Evaluate branches with short-circuit guards and check every executed machine arithmetic operation against 0 through 2^64−1. Specification arithmetic uses mathematical integers.
2. Remove totality and postcondition annotations from a temporary copy. Compile with overflow checks to Rust MIR. Traverse the acyclic control flow, recording reachable overflow assertions, missing returns and all output paths. Check agreement with the source model for every input.
3. Independently define admission and exact outputs for each operation. Ask Z3 for a violating state and command per property. Only UNSAT passes. The build directory contains replayable SMT-LIB queries. Two mutated copies must each produce a counterexample to a designated property.
4. Total coins and total ore + 3 × total blades are invariant. By induction the preserved quantities hold over any finite serialized sequence starting from the stated initial conditions. Monotonic watermarks and exact commit IDs exclude every replay of an accepted ID.

The trusted base includes the specification, two small custom interpreters, Python and Z3. They cover these kernels only. This check does not establish native AnTT acceptance, compiler correctness or machine-code execution. The CLI, storage, crash recovery, concurrency, authorization, network and game integration are outside the proof.

## Native target

Use [Anthropic's toolchain](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle) on x86-64 Linux with AVX2, Bazelisk as bazel and the bootstrapped compiler. Set RATTLE_HOME to the directory containing bootstrap.sh. Run `./native.sh`. This stages the library unchanged as an external Bazel module. The native contracts cover safety invariants. The exact admission and transition relations are specified separately in Python.

## Related project

See [Rattle Ledger](https://github.com/asdat/rattle-ledger) for a second application of this approach. Both projects are licensed under [Apache 2.0](LICENSE).
