# Fat Princess — PS5 native port (recompilation)

Native PS5 homebrew build of **Fat Princess** (PS3, North America `NPUA80139`,
application version **02.00**), built from the open-source
[Fat Princess Recomp](https://github.com/bad1dea/fat-princess-recomp) project and
the MIT-licensed [ps3recomp](https://github.com/sp00nznet/ps3recomp) runtime.

This repository contains **only source code, build scripts, patches and metadata**.
It contains **no game files, no lifted game code, no PS3 firmware and no Sony
libraries or executables**. The lifted PPU/SPU C sources are translations of the
copyrighted game executable and are generated locally from your own copy of the
game; they stay in the ignored `private/` directory and must not be redistributed.

Tested on: PS5 Fat (original), firmware 13.60, KStuff NG 1.0.5,
ShadowMountPlus 1.7beta13a.  The title launches from the normal PS5 home screen as
a directory title (`PPSA98710`).  Local co-op works; online multiplayer is not
part of this port.

---

## What you must supply yourself

Nothing copyrighted is shipped here.  You need your own legally obtained copies of:

1. **Fat Princess for PS3 — North America PSN release `NPUA80139`, APP_VER 02.00**
   (the final update, not the 1.00 base release), plus its matching `.rap` licence
   file that you own.
   - Decrypted `GAME.elf` (from `USRDIR/GAME.self`): 13,689,056 bytes,
     SHA-256 `872e7c6d3428a12c82a20e92bc94698a6231e540ebe12d50018cda9e60450be7`.
   - `PARAM.SFO` shows `TITLE_ID=NPUA80139`, `APP_VER=02.00` and `TITLE=Fat Princess`
     (SHA-256 `85b14d44a96d1516053f6c50e765c6fc1a4fc9944daee54bbd8eaad8dbafd8da`).
   - The rest of the extracted `dev_hdd0/game/NPUA80139/` folder (listed below).
   - Extraction route: install the `.pkg` + `.rap` in RPCS3 (or use your own
     extraction/decryption tools) and copy the resulting game folder and decrypted
     ELF.  No decryption keys or package tools are included in this repository.

   Files under `dev_hdd0/game/NPUA80139/` used by the verified build (SHA-256):

   | File | SHA-256 |
   |---|---|
   | `PARAM.SFO` | `85b14d44a96d1516053f6c50e765c6fc1a4fc9944daee54bbd8eaad8dbafd8da` |
   | `USRDIR/GAME.self` | `cdae99e797520a8d5571dd4bfce83d88ec284c4bedcb975eaa79f90359f9bbf7` |
   | `USRDIR/game.elf` (decrypted GAME.self) | `872e7c6d3428a12c82a20e92bc94698a6231e540ebe12d50018cda9e60450be7` |
   | `USRDIR/siege.qrk` | `988a53b3302289e008c090a78638934c1f4303d062410dfd37483ff402f4ce67` |
   | `USRDIR/sounds/cakeForEveryone_ps3.bnk` | `76a834034948f75a11a735cb1123d630e3f211dc357a65f528b50b8e9a5dec2f` |
   | `USRDIR/sounds/prin_binary_ps3.bnk` | `fae182f670396aa3c5c0e341cd5326cb1fbc8c19010e49e1b70a3185d9ed4c42` |
   | `USRDIR/defaultSettings.cxml` | `e6116eb35ac33e96d13a7cebd9b7e6fd45ff6fae2fe7a36ad303b577471d405a` |
   | `USRDIR/EBOOT.BIN` | `fa3191e4234d630e634885769d746360f49ad8e68cd2102c67db8af630c6dd86` |
   | `USRDIR/FatPrincessKey.edat` | `a5f621861d09a976c45c3f3198e276cb1341710f2791eaa636ddd8947c9c838f` |
   | `USRDIR/demo.psarc` | `2a125acd638fe57ad0b6c9aad8bda27407af1d0883af654554a278b39257ad51` |
   | `ICON0.PNG` | `4172a6ea25c7269a4b09dc71fe05c6f22b286fc18f5bb2731cbc68158dadbfa2` |
   | `ICON1.PAM` | `5925fc8902237826e523b56e1d66c926b2622be5db7f15ee228295003edfa28d` |
   | `PIC1.PNG` | `9875ef28c231f79e1dad1d75af1efb85c41e154ee7553c9b1f6d4ce34c6bad43` |
   | `PS3LOGO.DAT` | `e08430957ac3f4ee719dc2ed04d3443c395dd3b997d8f34f68a1b5c37d92f425` |
   | `SND0.AT3` | `85d146dc55df34b2199a93fffb5e4e5731e8650888a6df5c7b958b6c7205fa21` |
   | `TROPDIR/NPWR00737_00/TROPHY.TRP` | `b17c0fa83ee10c51480d290ba2dde31c2871acd45364aaaf782fd3dfbcf4205d` |

   `helpdb.txt` and `titledat.qrk` are **not** needed (the game logs them missing and
   continues normally).

2. **A PS3 firmware `dev_flash` directory** from your own PS3 or your RPCS3
   installation (the game loads audio codec/firmware files from it).  It is not
   distributed here.

3. The public analysis JSON files from
   [JihadJackass/Fat-Princess-Recompiled](https://github.com/JihadJackass/Fat-Princess-Recompiled)
   (`analysis/GAME.functions.json`, `GAME.imports.json`, `GAME.loader.json`,
   `GAME.image.json`).  `scripts/setup_deps.sh` clones that repository at its pinned
   commit automatically; these files are generated metadata, not game data.

Everything else (runtime, RADV/Vulkan backend, payload SDK toolchain, glslang,
the clean-room `libc.prx`) is open source and fetched/built by the scripts below.

---

## Host requirements

Linux x86-64 (tested on Debian 13 trixie).  Approximate package set:

```bash
sudo apt install build-essential git python3 python3-pip pkg-config \
    clang-18 lld-18 llvm-18 llvm-18-dev cmake ninja-build meson rsync \
    wget unzip tar zstd bison flex \
    python3-mako python3-yaml python3-packaging \
    libzstd-dev zlib1g-dev libexpat1-dev
```

The PS5 target compiler is the payload SDK's clang wrapper; the scripts set
`PS5_CLANG` to `clang-18` (or `clang`).  About 10 GB of free disk space and 8 GB+
RAM are recommended for the lifted-code compile (`JOBS=2` or `JOBS=3` on an 8 GB
machine; each large lifted C++ chunk can take ~1-2 GB).

---

## Pinned dependencies and versions

`scripts/setup_deps.sh` fetches these exact revisions:

| Dependency | Revision | Purpose |
|---|---|---|
| [mihawk-99/PS5_Vulkan](https://github.com/mihawk-99/PS5_Vulkan) | `7f492b4c6f67a4e8c8c67a4272cfeef22abea9cc` | PS5 Vulkan/RADV link recipe, `ps5-native-tool`, clean-room `libc.prx` |
| [mihawk-99/PS5_Mesa](https://github.com/mihawk-99/PS5_Mesa) | `1ba9874f478657ccf6da72ce55f0260164cc0bd0` | RADV/Mesa PS5 winsys (built as `radv-release`) |
| [mihawk-99/PS5_PayloadSDK](https://github.com/mihawk-99/PS5_PayloadSDK) | `b83202be73e930050e00de0f1b4d9ec46c0391bf` | PS5 payload SDK fork + platform layer |
| [KhronosGroup/glslang](https://github.com/KhronosGroup/glslang) | `727184af0825df5a512d2f59800d6161656605d5` | PS5 cross-built shader compiler libraries (`glslang 15.2.0`) |
| PacBrew prebuilt ports | `v0.40.2` | SDL2 and PS5 homebrew libraries |
| [JihadJackass/Fat-Princess-Recompiled](https://github.com/JihadJackass/Fat-Princess-Recompiled) | `cbc443fc3ae86977a16c7af4db72ac89727395a3` | Function/import analysis JSONs for the v2.00 ELF |
| [sp00nznet/ps3recomp](https://github.com/sp00nznet/ps3recomp) | `39a36296511c445707adabcd312f0b740cfbd694` | Recompilation runtime/tools (MIT), plus `patches/series.txt` |

`patches/series.txt` lists the 33 upstream ps3recomp patches from the recomp
repository plus `ps3recomp-fat-princess-ps5.diff` (this port's SPURS/SPU/audio-overlay
fixes and diagnostics).  The title's own PS5 changes relative to
`bad1dea/fat-princess-recomp` @ `dbe652e` are in `src/src/ps5_launch.cpp` and
`tools/ps5_link.sh`.

---

## Repository layout

| Path | Contents |
|---|---|
| `src/` | Fat Princess Recomp host/launcher code (MIT) with PS5 launch/link changes |
| `ps5/sce_sys/param.json` | PS5 title metadata (`PPSA98710`, `Fat Princess`, base `01.000.000`) |
| `ps5/sce_sys/icon0.png` | Generated neutral placeholder icon (replace with your own 512x512 PNG if desired) |
| `ps5/overlay/spu_ovl_ms_regs.c` | Registration of the 5 lifted MultiStream audio plugin overlays |
| `patches/` | ps3recomp patch series and this port's extra patch |
| `tools/` | Upstream tools + `tools/fp_ps5/` lift/scaffold scripts |
| `scripts/` | `env.sh`, `setup_deps.sh`, `setup_ps3recomp.sh`, `build_ps5.sh` |
| `private/` | **Git-ignored, local only**: your GAME.elf, lifted PPU/SPU code and overlays |

---

## Build from scratch

### 0. Put your decrypted game ELF somewhere local

```bash
mkdir -p private/lift/source
cp /path/to/your/decrypted/GAME.elf private/lift/source/GAME.elf
```

`private/` is git-ignored.  Never commit anything under it.

### 1. Fetch and build the pinned toolchain (once)

```bash
scripts/setup_deps.sh
```

This clones the five pinned repositories into `tools/src/`, then:

- installs PacBrew v0.40.2 ports (SDL2, iconv, samplerate, …);
- installs the pinned payload SDK fork (`PS5_PayloadSDK`) and builds zlib 1.3.2;
- builds RADV release (`tools/src/PS5_Vulkan/.deps/native/radv-release/lib/libvulkan_radeon.ps5.a`)
  from PS5_Mesa `1ba9874f…`;
- builds the host tool `tools/src/PS5_Vulkan/build/host/ps5-native-tool` and the
  deterministic clean-room `runtime/libc.prx`
  (SHA-256 `e6ff45d16adf687855cc3b33b0c8a4132b6504360b221e0a34c7e99fb3ba0036`);
- cross-builds glslang 15.2.0 for the PS5 target into `tools/ps5/glslang`.

### 2. Fetch ps3recomp and apply the patch series

```bash
scripts/setup_ps3recomp.sh
```

Clones `sp00nznet/ps3recomp` at `39a3629…` into `third_party/ps3recomp`, applies all
patches in `patches/series.txt` in order, and stops on any failure.

### 3. Generate the private lifted sources

```bash
python3 tools/fp_ps5/prepare_lift.py \
    --game-elf private/lift/source/GAME.elf \
    --analysis-dir tools/src/Fat-Princess-Recompiled/analysis
```

The script checks the ELF SHA-256 (use `--skip-hash-check` only if you are
experimenting with another dump) and produces:

- `private/lift/game/` — **31,368 PPU functions** in 49 C++ source files plus
  `ppu_hle_nids.cpp` (1,225 HLE NIDs), using
  `ppu_lifter.py --functions game.functions.json --hle-stubs game.imports.json --code-end 0xa83f4c --chunks 48`,
  then `gen_hle_nids.py --all` and `tools/lift_c_linkage.py`;
- `private/lift/images/` — the **26 embedded SPU ELFs** extracted from `GAME.elf`;
- `private/lift/spu/` — lifted SPU images with workload registry
  (`spu_register_all`, constructor; extra entry points
  `spu_0000_at_00AC0400=0x8378` and `spu_0017_at_00B8C200=0x17AC8`,
  `--return-entries`), plus the **5 MultiStream audio plugin overlays**
  (`ovl_a0`, `ovl_a1`, `ovl_bpre`, `ovl_b0`, `ovl_b1`) lifted at their packed local-store
  addresses (`0x36600`-based) and `spu_ovl_ms_regs.c` copied from `ps5/overlay/`.

The lift steps are deterministic and were verified byte-identical to the build inputs
of the tested binary.  To regenerate the overlay ELFs/registrations separately:

```bash
python3 tools/fp_ps5/make_overlay_elfs.py --images private/lift/images --out private/lift/overlays
python3 tools/fp_ps5/lift_spu_overlays.py .
```

### 4. Build the PS5 title folder

```bash
JOBS=4 scripts/build_ps5.sh
```

This configures CMake with the payload SDK toolchain (`-DPS5=ON`,
`-DFP_BUILD_GAME=ON`, `-DFP_DEBUG_MENU=OFF`, `-DFP_X86_V3=OFF`,
`-DPS3RECOMP_RSX_VULKAN=ON`, RADV headers, cross glslang, PacBrew SDL2/ZLIB),
compiles `MyGameRecomp`, links the title through `tools/ps5_link.sh` (RADV release
archive whole, PS5_Vulkan link recipe, `ps5-native-tool link`, fake-sign `eboot.bin`,
clean-room `libc.prx`) and copies the result to:

```text
dist/PPSA98710/
    eboot.bin
    sce_module/libc.prx
    sce_sys/param.json
    sce_sys/icon0.png
```

If `ps5/sce_sys/icon0.png` is missing, `tools/fp_ps5/make_placeholder_icon.py`
generates a neutral placeholder; replacing it with your own 512×512 PNG is fine.
The intermediate unsealed ELF is `build/ps5c/fp_native`; the title eboot is
`build/ps5c/title/eboot.bin`.

**Verified build reference (2026-12-24):**

- `eboot.bin`: 167,128,129 bytes,
  SHA-256 `dc69437f2a61545990e20bf46cb8b41b5aac820946daca2568117e4b503e4a3d`
- `sce_module/libc.prx`: 1,284,674 bytes,
  SHA-256 `e6ff45d16adf687855cc3b33b0c8a4132b6504360b221e0a34c7e99fb3ba0036`
- `sce_sys/param.json`: SHA-256
  `37c370e9d555d40dbfa05511ea8712d5b13ed6f3c287647a14679cac93b6f956`

A rebuild on another date can differ in the embedded diagnostic build id
(`l-YYMMDD-dbe652` in configure output) while the code is unchanged; the `libc.prx`
is deterministic.

---

## Install and run on the PS5

The title is a **directory title** for ShadowMountPlus (no `.pkg`).  Over FTP
(e.g. ftpsrv on the console) or your usual file transfer:

1. Copy `dist/PPSA98710/` to `/data/homebrew/PPSA98710/` on the PS5 so the folder
   contains `eboot.bin`, `sce_module/libc.prx`, `sce_sys/param.json` and
   `sce_sys/icon0.png`.
2. Copy the game data to `/data/fatprincess/` (this is the read/write location the
   title uses; `/app0` is read-only):

   ```text
   /data/fatprincess/data/dev_hdd0/game/NPUA80139/   <- your extracted dev_hdd0/game/NPUA80139 (PARAM.SFO, USRDIR/GAME.self, siege.qrk, ...)
   /data/fatprincess/elf/retail-game-verified.elf    <- your decrypted GAME.elf (same SHA-256 above)
   /data/fatprincess/firmware/                       <- your PS3 dev_flash tree
   ```

   The launcher creates `/data/fatprincess/data`, `/elf`, `/firmware`,
   `/shader-cache` directories if missing and checks for `PARAM.SFO`,
   `USRDIR/GAME.self` and `elf/retail-game-verified.elf` at start-up.
3. Launch **Fat Princess** from the normal PS5 home screen (ShadowMountPlus
   registers the directory title `PPSA98710`).  No homebrew launcher is needed.

### Optional diagnostics (`env.txt`)

`/data/fatprincess/env.txt` is read at start-up, one `KEY=VALUE` per line.  Useful
values from development: `FP_PAD_TRACE=1`, `FP_THREAD_DUMP=1`, `FP_STATS=1`,
`FP_SPUJOB_PROF=1`, `SPU_TASK_STATS=1`, `FP_QUEUE_WAIT_PROF=1`; also
`PS3_COND_WAITBT=1`, `PS3_SYNCLOG=1`, `PS3_COND_SIGNAL_TRACE=1`.  Diagnostics are
off by default; no `env.txt` is needed for normal play.

Expected behaviour: the first load takes noticeably longer while assets/shader
pipelines are prepared; afterwards the game runs at the original 30 FPS pacing
with working audio and local co-op.  Known harmless log messages include the
missing optional `helpdb.txt`/`titledat.qrk`, and image 1 falling back to the
interpreter for the few runtime-loaded MultiStream plugin bodies.

---

## Files intentionally NOT in this repository

- Fat Princess game files: `GAME.self`, `GAME.elf`, `siege.qrk`, `sounds/*.bnk`,
  `PARAM.SFO`, `ICON*.PNG`, `PIC1.PNG`, `SND0.AT3`, `TROPHY.TRP`, `.edat`, `.pkg`,
  `.rap` and any other data extracted from the package.
- Generated/lifted game code: everything under `private/lift/` (`game/`, `spu/`,
  `images/`, `overlays/`, `analysis/` JSONs) and the non-open-source assets of the
  game.
- Sony libraries/firmware: PS3 `dev_flash` firmware, any Sony `libSce*` binaries,
  `libc.prx` binaries and `eboot.bin`.  `libc.prx` is rebuilt from PS5_Vulkan's
  clean-room runtime source; the game `eboot.bin` is produced locally by this build.
- Third-party toolchain checkouts and build outputs: `tools/src/`, `tools/ps5/`,
  `tools/prefix/`, `third_party/`, `build/`, `dist/` (all git-ignored).

## Credits and licences

- **Fat Princess** (2009) by Titan Studios / Sony Computer Entertainment; this
  repository contains no assets or code from the game.  You must own the game to
  build and play it.
- [bad1dea/fat-princess-recomp](https://github.com/bad1dea/fat-princess-recomp) —
  MIT-licensed host, launcher and PS5 port scaffolding (base commit `dbe652e`,
  `LICENSE` retained).
- [sp00nznet/ps3recomp](https://github.com/sp00nznet/ps3recomp) — MIT-licensed
  static recompiler and PS3 runtime (`LICENSE`/upstream notices as fetched).
- [mihawk-99/PS5_Vulkan](https://github.com/mihawk-99/PS5_Vulkan) (GPL-3.0) and
  [PS5_Mesa](https://github.com/mihawk-99/PS5_Mesa) (Mesa/MIT), PS5_PayloadSDK,
  Khronos glslang, PacBrew ports, and
  [JihadJackass/Fat-Princess-Recompiled](https://github.com/JihadJackass/Fat-Princess-Recompiled)
  — external dependencies fetched at pinned commits; their licences apply to their
  own code.
- Liberation Sans (UI font) is under the SIL Open Font License; see `assets/ui/OFL-Liberation.txt`.
