#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build
for app in economy; do
    sed '/^#!\[dialect(Rust)\]$/d; /^#\[total\]$/d; /^    ensures .*}$/d' "$app/src/lib.rt" > "build/$app.rs"
    rustc --edition 2024 --crate-type lib -C overflow-checks=yes --emit mir "build/$app.rs" -o "build/$app.mir"
done
"${PYTHON:-python3}" proof/verify.py
rustc --edition 2024 -C overflow-checks=yes replay.rs -o build/replay
build/replay economy 3 0 0 0 0 10 < tests/economy.txt > build/economy.out
for app in economy; do
    diff -u "tests/$app.expected" "build/$app.out"
done
echo "Replay fixtures passed"
"${PYTHON:-python3}" tests/mutations.py
