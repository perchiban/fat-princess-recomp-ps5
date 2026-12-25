#!/usr/bin/env bash
# Fetch and build pinned toolchain dependencies (PS5_Vulkan/RADV, payload SDK, glslang).
# Run once from a fresh clone.  Needs host tools listed in README.md.
set -euo pipefail
. "$(dirname "$0")/env.sh"
cd "$ROOT"
mkdir -p tools/src tools/ps5

clone_pin() {
    local name=$1 url=$2 rev=$3 dir="$ROOT/tools/src/$1"
    if [ ! -d "$dir/.git" ]; then
        git clone "$url" "$dir"
    fi
    git -C "$dir" fetch --quiet origin "$rev" >/dev/null 2>&1 || true
    if ! git -C "$dir" cat-file -e "$rev^{commit}" 2>/dev/null; then
        echo "commit $rev not found in $name; fetching all" >&2
        git -C "$dir" fetch --quiet --all || true
    fi
    git -C "$dir" checkout -q "$rev"
}

clone_pin PS5_Vulkan https://github.com/mihawk-99/PS5_Vulkan.git 7f492b4c6f67a4e8c8c67a4272cfeef22abea9cc
clone_pin PS5_Mesa https://github.com/mihawk-99/PS5_Mesa.git 1ba9874f478657ccf6da72ce55f0260164cc0bd0
clone_pin PS5_PayloadSDK https://github.com/mihawk-99/PS5_PayloadSDK.git b83202be73e930050e00de0f1b4d9ec46c0391bf
clone_pin glslang https://github.com/KhronosGroup/glslang.git 727184af0825df5a512d2f59800d6161656605d5
clone_pin Fat-Princess-Recompiled https://github.com/JihadJackass/Fat-Princess-Recompiled.git cbc443fc3ae86977a16c7af4db72ac89727395a3

# PS5_Vulkan: pacbrew ports, payload SDK fork + zlib, RADV release archive,
# host ps5-native-tool and the deterministic clean-room libc.prx.
cd "$ROOT/tools/src/PS5_Vulkan"
bash tools/setup-pacbrew-dependencies.sh --all
bash tools/setup-native-dependencies.sh
bash tools/build-radv.sh release
bash tools/build.sh Folder

# Cross-build glslang for the PS5 target and install it under tools/ps5/glslang.
# Using the cross build avoids linking the host's libglslang into the title.
. "$ROOT/scripts/env.sh"
cmake -G Ninja -S "$ROOT/tools/src/glslang" -B "$ROOT/tools/src/glslang/build-ps5" \
    -DCMAKE_TOOLCHAIN_FILE="$PS5_PAYLOAD_SDK/toolchain/prospero.cmake" \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$GLSLANG_DIR" \
    -DBUILD_EXTERNAL=ON -DENABLE_OPT=OFF -DENABLE_HLSL=ON -DENABLE_SPIRV=ON \
    -DENABLE_GLSLANG_BINARIES=OFF -DENABLE_GLSLANG_JS=OFF \
    -DENABLE_EXCEPTIONS=OFF -DENABLE_RTTI=OFF -DENABLE_PCH=ON -DGLSLANG_TESTS=OFF
cmake --build "$ROOT/tools/src/glslang/build-ps5" --target install -j "${JOBS:-$(nproc)}"
echo "dependencies ready; next: scripts/setup_ps3recomp.sh && scripts/build_ps5.sh"
