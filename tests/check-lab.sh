#!/bin/bash
# Scans the practice machine for real and checks that every planted flaw is found.
# Use: bash tests/check-lab.sh [scan options], with the lab on and Umbral installed.
set -euo pipefail

umbral 172.30.99.10 "$@"
result="$(umbral show 172.30.99.10 --all --color never)"
echo
for expected in \
    "^21 +HIGH +FTP .*note\.txt.*START HERE" \
    "^445 +HIGH +SMB .*public" \
    "^80 +HIGH +Web .*/backup \(shows the list of its files\).*/\.git/HEAD" \
    "^22 +INFO +SSH +OpenSSH"; do
    if grep -Eq "$expected" <<< "$result"; then
        echo "[OK] $expected"
    else
        echo "[X]  $expected"
        exit 1
    fi
done
