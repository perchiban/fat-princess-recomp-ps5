#!/usr/bin/env python3
"""Lift the five MultiStream overlay ELFs and rewrite their relative includes.

Run after make_overlay_elfs.py.  Produces private/lift/spu/ovl_ms_* (compiled by the
main CMake target because FP_SPU_LIFT_DIR globs every .c file beneath it).

Usage: lift_spu_overlays.py [ROOT]
"""
import os, subprocess, sys

SPECS = [
    ("ovl_ms_a0", "ovl_a0_", "0x36670"),
    ("ovl_ms_a1", "ovl_a1_", "0x36B90,0x37A40"),
    ("ovl_ms_b0", "ovl_b0_", "0x36B70"),
    ("ovl_ms_b1", "ovl_b1_", "0x37850"),
    ("ovl_ms_bpre", "ovl_bpre_", None),
]

def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    lifter = os.path.join(root, "third_party/ps3recomp/tools/spu_lifter.py")
    if not os.path.isfile(lifter):
        sys.exit(f"missing {lifter}; run scripts/setup_ps3recomp.sh first")
    for name, prefix, extra in SPECS:
        elf = os.path.join(root, "private/lift/overlays", name + ".elf")
        if not os.path.isfile(elf):
            sys.exit(f"missing {elf}; run make_overlay_elfs.py first")
        out = os.path.join(root, "private/lift/spu", name)
        os.makedirs(out, exist_ok=True)
        cmd = [sys.executable, lifter, elf, "--auto-functions", elf,
               "--symbol-prefix", prefix, "--return-entries", "-o", out]
        if extra:
            cmd += ["--extra-funcs", extra]
        print("lifting", name, "prefix", prefix)
        subprocess.run(cmd, check=True)
        for fn in ("spu_recomp.c", "spu_recomp.h"):
            p = os.path.join(out, fn)
            text = open(p).read()
            text = text.replace('#include "../../runtime/spu/spu_helpers.h"', '#include "spu_helpers.h"')
            text = text.replace('#include "../../runtime/spu/spu_context.h"', '#include "spu_context.h"')
            open(p, "w").write(text)
    print("done: 5 MultiStream overlay lifts in private/lift/spu")

if __name__ == "__main__":
    main()
