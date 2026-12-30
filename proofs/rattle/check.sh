#!/bin/bash
# Checks the proofs in this folder from a clean state: a fresh container, a fresh download with a fixed SHA-256, no cache.
# Needs Docker, about 4 GB of disk while it runs, and the network. Nothing is written to this folder.
set -euo pipefail
cd "$(dirname "$0")"

IMAGE=python:3.13-slim-trixie@sha256:493c6c74ffc9a9c235ac232846b1fef2820e08dcdf3ac3218b31a9ca074ff66d
URL=https://github.com/rattle-foundation/rattle/releases/download/v0.1.0-preview.4/rattle-x86_64-linux.tar.xz
SHA=28c8ecdd1abdf68c17d87b962b176458b3c00cf6e19b6eb7bab692b1baa77ef8

docker run --rm -i --platform linux/amd64 --cpus 4 -v "$PWD:/proofs:ro" -e URL="$URL" -e SHA="$SHA" "$IMAGE" bash -s <<'IN'
set -euo pipefail
mkdir /download /rattle /check
python3 -I -c 'import os, urllib.request; urllib.request.urlretrieve(os.environ["URL"], "/download/rattle.tar.xz")'
echo "$SHA  /download/rattle.tar.xz" | sha256sum --check
python3 -I -m tarfile --filter data -e /download/rattle.tar.xz /rattle
export PATH="/rattle/rattle-x86_64-linux:$PATH"
cp -r /proofs/Rattle.json /proofs/src /proofs/specs /proofs/proofs /check
cd /check
cargo-rattle --version
time cargo-rattle prove --no-cache
cargo-rattle status | tee /tmp/status
grep -q '^13 proved, 0 proved up to assumptions, 0 unproved, 1 with no contract, 0 foreign$' /tmp/status
echo "--- the proved program, run once:"
target/prove/bin/pagetable
IN
echo "check.sh: the contracts of all 13 functions are proved"
