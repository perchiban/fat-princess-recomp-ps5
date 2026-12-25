#!/usr/bin/env python3
"""Generate all private lifted code from the user's own copy of Fat Princess v2.00.

The lifted PPU/SPU C sources are translations of the copyrighted game executable and
must never be committed or redistributed.  This script reproduces them locally from:

  * private/lift/source/GAME.elf (or --game-elf / FP_GAME_ELF), decrypted by the user;
  * analysis/GAME.*.json from the public Fat-Princess-Recompiled repository
    (tools/src/Fat-Princess-Recompiled/analysis, fetched by scripts/setup_deps.sh).

Outputs:
  private/lift/game/          PPU C++ translation (49 chunks, 31,368 functions)
  private/lift/images/        26 embedded SPU ELFs extracted from GAME.elf
  private/lift/overlays/      5 MultiStream plugin ELFs re-based to LS 0x36600
  private/lift/spu/           lifted SPU images, overlays, workload registry and
                              ps5/overlay/spu_ovl_ms_regs.c

Usage:
  python3 tools/fp_ps5/prepare_lift.py --game-elf private/lift/source/GAME.elf
"""
import argparse, hashlib, os, shutil, subprocess, sys

EXPECTED_GAME_ELF_SHA256 = "872e7c6d3428a12c82a20e92bc94698a6231e540ebe12d50018cda9e60450be7"
ANALYSIS_FILES = ["functions", "imports", "loader", "image"]

def find_analysis(root, explicit):
    candidates = []
    if explicit:
        candidates.append(explicit)
    if os.environ.get("FP_ANALYSIS_DIR"):
        candidates.append(os.environ["FP_ANALYSIS_DIR"])
    candidates += [
        os.path.join(root, "tools/src/Fat-Princess-Recompiled/analysis"),
        os.path.join(root, "private/lift/analysis"),
    ]
    for d in candidates:
        for stem in ("GAME", "game"):
            if os.path.isfile(os.path.join(d, stem + ".functions.json")) and \
               os.path.isfile(os.path.join(d, stem + ".imports.json")):
                return d, stem
    sys.exit("Could not find analysis/GAME.functions.json and analysis/GAME.imports.json. "
             "Run scripts/setup_deps.sh (clones Fat-Princess-Recompiled) or pass --analysis-dir.")

def run(cmd, **kw):
    print("+", " ".join(str(x) for x in cmd), flush=True)
    subprocess.run(cmd, check=True, **kw)

def main():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    ap = argparse.ArgumentParser(description=__doc__)
    default_elf = os.environ.get("FP_GAME_ELF", os.path.join(root, "private/lift/source/GAME.elf"))
    ap.add_argument("--game-elf", default=default_elf, help="decrypted GAME.elf from NPUA80139 v2.00")
    ap.add_argument("--analysis-dir", default=None)
    ap.add_argument("--skip-hash-check", action="store_true")
    args = ap.parse_args()

    game_elf = os.path.abspath(args.game_elf)
    if not os.path.isfile(game_elf):
        sys.exit(f"missing decrypted game ELF: {game_elf}\n"
                 "Place your own decrypted GAME.elf there (or set FP_GAME_ELF).")
    h = hashlib.sha256()
    with open(game_elf, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    digest = h.hexdigest()
    print("GAME.elf SHA-256:", digest)
    if digest != EXPECTED_GAME_ELF_SHA256:
        msg = ("This build was verified against the North American Fat Princess package "
               "NPUA80139 APP_VER 02.00 (GAME.elf SHA-256 " + EXPECTED_GAME_ELF_SHA256 + ").")
        if not args.skip_hash_check:
            sys.exit("GAME.elf does not match the expected version.\n" + msg +
                     "\nUse the right package, or pass --skip-hash-check to try another dump.")
        print("WARNING:", msg, "Continuing because --skip-hash-check was given.")

    analysis_dir, stem = find_analysis(root, args.analysis_dir)
    print("analysis:", analysis_dir, "(", stem, ")")
    tools = os.path.join(root, "third_party/ps3recomp/tools")
    for t in ("ppu_lifter.py", "gen_hle_nids.py", "extract_spu_images.py", "build_spu_workloads.py", "spu_lifter.py"):
        if not os.path.isfile(os.path.join(tools, t)):
            sys.exit(f"missing third_party/ps3recomp/tools/{t}; run scripts/setup_ps3recomp.sh first")

    lift = os.path.join(root, "private/lift")
    lift_analysis = os.path.join(lift, "analysis")
    lift_game = os.path.join(lift, "game")
    lift_images = os.path.join(lift, "images")
    lift_overlays = os.path.join(lift, "overlays")
    lift_spu = os.path.join(lift, "spu")
    os.makedirs(lift_analysis, exist_ok=True)
    for name in ANALYSIS_FILES:
        src = os.path.join(analysis_dir, f"{stem}.{name}.json")
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(lift_analysis, f"game.{name}.json"))
    for d in (lift_game, lift_images, lift_overlays, lift_spu):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d, exist_ok=True)

    funcs = os.path.join(lift_analysis, "game.functions.json")
    imports = os.path.join(lift_analysis, "game.imports.json")

    # ---- PPU translation ----
    run([sys.executable, os.path.join(tools, "ppu_lifter.py"), game_elf,
         "--functions", funcs, "--hle-stubs", imports,
         "--code-end", "0xa83f4c", "--chunks", "48", "--output", lift_game])
    run([sys.executable, os.path.join(tools, "gen_hle_nids.py"),
         "--out", os.path.join(lift_game, "ppu_hle_nids.cpp"), "--all"])
    run([sys.executable, os.path.join(root, "tools/lift_c_linkage.py"), lift_game])

    # ---- SPU images ----
    run([sys.executable, os.path.join(tools, "extract_spu_images.py"), game_elf,
         "--output", lift_images])
    run([sys.executable, os.path.join(tools, "build_spu_workloads.py"),
         "--images", lift_images, "--lifted", lift_spu,
         "--out", os.path.join(lift_spu, "spu_workloads.c"),
         "--register-fn", "spu_register_all", "--title", "spu", "--constructor",
         "--relift",
         "--extra-funcs", "spu_0000_at_00AC0400=0x8378",
         "--extra-funcs", "spu_0017_at_00B8C200=0x17AC8"])

    # ---- MultiStream audio plugin overlays ----
    run([sys.executable, os.path.join(root, "tools/fp_ps5/make_overlay_elfs.py"),
         "--images", lift_images, "--out", lift_overlays])
    run([sys.executable, os.path.join(root, "tools/fp_ps5/lift_spu_overlays.py"), root])
    regs_src = os.path.join(root, "ps5/overlay/spu_ovl_ms_regs.c")
    shutil.copyfile(regs_src, os.path.join(lift_spu, "spu_ovl_ms_regs.c"))

    # Report counts so a user can compare with the verified build.
    ppu_chunks = len([x for x in os.listdir(lift_game) if x.startswith("ppu_recomp_") and x.endswith(".cpp")])
    spu_dirs = len([x for x in os.listdir(lift_spu) if os.path.isdir(os.path.join(lift_spu, x))])
    print(f"OK: {ppu_chunks} PPU source files, {spu_dirs} lifted SPU dirs (26 images + 5 overlays), "
          f"overlay registry installed.")

if __name__ == "__main__":
    main()
