#!/usr/bin/env bash
# Build the PS5 title folder (dist/PPSA98710) from locally generated private/lift sources.
set -euo pipefail
. "$(dirname "$0")/env.sh"
cd "$ROOT"
JOBS="${JOBS:-$(nproc)}"

if [ ! -d "$ROOT/third_party/ps3recomp/runtime" ]; then
    echo "third_party/ps3recomp missing; run scripts/setup_ps3recomp.sh" >&2
    exit 2
fi
if [ ! -f "$PACBREW_DIR/lib/cmake/SDL2/SDL2Config.cmake" ] ||
   [ ! -f "$PS5_VULKAN_DIR/.deps/native/radv-release/lib/libvulkan_radeon.ps5.a" ] ||
   [ ! -x "$PS5_VULKAN_DIR/build/host/ps5-native-tool" ]; then
    echo "toolchain dependencies missing; run scripts/setup_deps.sh first" >&2
    exit 2
fi
if [ ! -f "$ROOT/private/lift/spu/spu_workloads.c" ]; then
    python3 "$ROOT/tools/fp_ps5/prepare_lift.py" \
        --game-elf "${FP_GAME_ELF:-$ROOT/private/lift/source/GAME.elf}"
fi
if [ ! -f "$ROOT/ps5/sce_sys/icon0.png" ]; then
    python3 "$ROOT/tools/fp_ps5/make_placeholder_icon.py" "$ROOT/ps5/sce_sys/icon0.png"
fi

cmake -G Ninja -S "$ROOT" -B "$ROOT/build/ps5c" \
    -DCMAKE_TOOLCHAIN_FILE="$PS5_PAYLOAD_SDK/toolchain/prospero.cmake" \
    -DCMAKE_BUILD_TYPE=Release \
    -DPS5=ON \
    -DPS5_PAYLOAD_SDK="$PS5_PAYLOAD_SDK" \
    -DFP_BUILD_GAME=ON \
    -DFP_DEBUG_MENU=OFF \
    -DFP_X86_V3=OFF \
    -DPS3RECOMP_RSX_VULKAN=ON \
    -DPS3RECOMP_DIR="$ROOT/third_party/ps3recomp" \
    -DPS3RECOMP_VULKAN_INCLUDE_DIR="$PS5_VULKAN_DIR/.deps/work/radv-src/include" \
    -DFP_SPU_LIFT_DIR="$ROOT/private/lift/spu" \
    -DFP_PS5_VULKAN_DIR="$PS5_VULKAN_DIR" \
    -DFP_PS5_TITLE_DIR="$ROOT/build/ps5c/title" \
    -DCMAKE_PREFIX_PATH="$PACBREW_DIR" \
    -DZLIB_LIBRARY="$PACBREW_DIR/lib/libz.a" \
    -DZLIB_INCLUDE_DIR="$PACBREW_DIR/include" \
    -DSDL2_DIR="$PACBREW_DIR/lib/cmake/SDL2" \
    -Dglslang_DIR="$GLSLANG_DIR/lib/cmake/glslang"

cmake --build "$ROOT/build/ps5c" --target MyGameRecomp -j "$JOBS"
rm -rf "$ROOT/dist/PPSA98710"
mkdir -p "$ROOT/dist"
cp -a "$ROOT/build/ps5c/title" "$ROOT/dist/PPSA98710"
echo "built title folder: $ROOT/dist/PPSA98710"
(cd "$ROOT" && sha256sum dist/PPSA98710/eboot.bin dist/PPSA98710/sce_module/libc.prx dist/PPSA98710/sce_sys/param.json)
