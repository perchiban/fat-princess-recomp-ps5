#!/usr/bin/env bash
# Environment for building the Fat Princess PS5 port. Source this file: . scripts/env.sh
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export FP_ROOT="$ROOT"
export PS5_VULKAN_DIR="$ROOT/tools/src/PS5_Vulkan"
export FP_PS5_VULKAN_DIR="$PS5_VULKAN_DIR"
export PS5_PAYLOAD_SDK="$PS5_VULKAN_DIR/.deps/native/ps5-payload-sdk"
export PACBREW_DIR="$PS5_VULKAN_DIR/.deps/pacbrew/v0.40.2/sysroot/user/homebrew"
export GLSLANG_DIR="$ROOT/tools/ps5/glslang"
export PS3RECOMP_DIR="$ROOT/third_party/ps3recomp"
if [ -z "${PS5_CLANG:-}" ]; then
    PS5_CLANG="$(command -v clang-18 || command -v clang || true)"
    export PS5_CLANG
fi
