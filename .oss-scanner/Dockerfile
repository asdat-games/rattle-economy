# Offline test image for rattle-economy.
# Build: docker build -f .oss-scanner/Dockerfile -t oss-rattle-economy .
# Test:  docker run --rm --network none oss-rattle-economy sh -c './check.sh > /tmp/r.txt && diff -u VERIFICATION.txt /tmp/r.txt'
#
# check.sh (rustc 1.92 MIR + Python 3.12 + Z3 4.15.4, replay fixtures and
# mutation tests) is the suite that runs offline. The image also carries the
# pinned upstream Rattle source tree as RATTLE_HOME for ./native.sh. The native
# compiler needs Linux x86-64 with AVX2 and either a multi-hour bootstrap or a
# trusted prebuilt binary; pass one with
#   --platform linux/amd64 --build-arg RATTLE_BINARY_URL=https://...
# and it is installed only if its SHA-256 equals RATTLE_SHA256. native.sh also
# needs Bazelisk and Bazel module downloads, so it does not run offline.
FROM rust:1.92.0-slim-bookworm@sha256:f1f73538ebe623fd3673a35aff3df358ae1084c64c55646516e5b17b321b6c9b AS rust
FROM python:3.12-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl gcc git libc6-dev \
 && rm -rf /var/lib/apt/lists/*
COPY --from=rust /usr/local/rustup /usr/local/rustup
COPY --from=rust /usr/local/cargo /usr/local/cargo
ENV RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH=/usr/local/cargo/bin:$PATH RUSTUP_TOOLCHAIN=1.92.0
RUN rustc --version | grep -q '^rustc 1\.92\.0 ' \
 && python -m pip install --no-cache-dir z3-solver==4.15.4.0
# Same pins as asdat/setup-rattle.
ARG RATTLE_REV=3237c1496bb7566637d2bacf51c67d8c984d4e56
ARG RATTLE_SHA256=f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0
ARG RATTLE_BINARY_URL=
RUN git init -q /opt/rattle \
 && git -C /opt/rattle fetch -q --depth=1 https://github.com/anthropics/rattle.git "$RATTLE_REV" \
 && git -C /opt/rattle checkout -q --detach FETCH_HEAD \
 && test "$(git -C /opt/rattle rev-parse HEAD)" = "$RATTLE_REV" \
 && if [ -n "$RATTLE_BINARY_URL" ]; then \
      curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' -o /tmp/rattle -- "$RATTLE_BINARY_URL" \
      && echo "$RATTLE_SHA256  /tmp/rattle" | sha256sum -c - \
      && install -D -m 755 /tmp/rattle /opt/rattle/rattle/build/rattle && rm /tmp/rattle; \
    fi
ENV RATTLE_HOME=/opt/rattle/rattle PYTHON=python
WORKDIR /src
COPY . .
RUN ./check.sh > /tmp/r.txt && diff -u VERIFICATION.txt /tmp/r.txt
CMD ["sh", "-c", "./check.sh > /tmp/r.txt && diff -u VERIFICATION.txt /tmp/r.txt"]
