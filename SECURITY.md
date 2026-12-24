# Security policy

## Supported versions

Only the current `main` branch is supported. This is a research prototype with no releases.

## Reporting a vulnerability

Please report privately through GitHub: https://github.com/asdat-games/rattle-economy/security/advisories/new

Do not open a public issue for a suspected vulnerability. The most valuable reports are a state and a command sequence that breaks a stated invariant (coin or material conservation, replay protection, atomic rejection) while every check in `./check.sh` still passes.

## What to expect

We aim to acknowledge a report within 7 days and to publish a fix or a written explanation within 30 days. We will credit you unless you ask us not to.

## Scope

See [.oss-scanner/threat_model.md](.oss-scanner/threat_model.md). Bugs in the upstream Rattle toolchain or AnTT should go to https://github.com/anthropics/rattle.
