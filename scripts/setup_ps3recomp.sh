#!/usr/bin/env bash
# Clone ps3recomp at its pinned revision and apply the patch series (upstream + PS5 port).
set -euo pipefail
. "$(dirname "$0")/env.sh"
cd "$ROOT"

if [ ! -d third_party/ps3recomp/.git ]; then
    mkdir -p third_party
    git clone https://github.com/sp00nznet/ps3recomp.git third_party/ps3recomp
fi
cd third_party/ps3recomp
git fetch --all --tags --quiet || true
git checkout -q 39a36296511c445707adabcd312f0b740cfbd694
git reset -q --hard 39a36296511c445707adabcd312f0b740cfbd694
git clean -qfdx

while IFS= read -r patch; do
    [ -z "$patch" ] && continue
    p="$ROOT/patches/$patch"
    [ -f "$p" ] || { echo "missing patch: $p" >&2; exit 1; }
    echo "applying $patch"
    git apply --whitespace=nowarn "$p"
done < "$ROOT/patches/series.txt"
echo "ps3recomp ready at $(git rev-parse --short HEAD) + $(wc -l < "$ROOT/patches/series.txt") patches"
