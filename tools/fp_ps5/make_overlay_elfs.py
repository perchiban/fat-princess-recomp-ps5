#!/usr/bin/env python3
"""Create the five MultiStream audio plugin overlay ELFs from the extracted SPU images.

The runtime DMA-loads a 12 KB code bank at local-store address 0x36600 and branches
to plugin bodies packed inside it.  Each overlay is the same SPU ELF re-based so its
program headers and entry point sit at that packed local-store address; the physical
addresses are left unchanged.

Usage: make_overlay_elfs.py [--images DIR] [--out DIR]
"""
import argparse, os, struct, sys

# (overlay file, source extracted image file, packed local-store base)
SPECS = [
    ("ovl_ms_a0.elf", "spu_0006_at_00ADBF00.elf", 0x36600),
    ("ovl_ms_a1.elf", "spu_0005_at_00AD9D00.elf", 0x36B80),
    ("ovl_ms_bpre.elf", "spu_0004_at_00AD9580.elf", 0x36600),
    ("ovl_ms_b0.elf", "spu_0001_at_00AD7880.elf", 0x36B00),
    ("ovl_ms_b1.elf", "spu_0003_at_00AD8E00.elf", 0x37500),
]

def rebase(data, target_vaddr):
    b = bytearray(data)
    if b[:4] != b"\x7fELF" or b[4] != 1 or b[5] != 2:
        raise ValueError("expected big-endian ELF32 SPU image")
    entry = struct.unpack_from(">I", b, 0x18)[0]
    phoff = struct.unpack_from(">I", b, 0x1C)[0]
    phentsize = struct.unpack_from(">H", b, 0x2A)[0]
    phnum = struct.unpack_from(">H", b, 0x2C)[0]
    loads = []
    for i in range(phnum):
        off = phoff + i * phentsize
        p_type = struct.unpack_from(">I", b, off)[0]
        if p_type == 1:
            vaddr = struct.unpack_from(">I", b, off + 8)[0]
            loads.append((off, vaddr))
    if not loads:
        raise ValueError("no PT_LOAD segment")
    base = loads[0][1]
    delta = target_vaddr - base
    struct.pack_into(">I", b, 0x18, entry + delta)
    for off, vaddr in loads:
        struct.pack_into(">I", b, off + 8, vaddr + delta)
    return bytes(b)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--images", default="private/lift/images", help="extracted SPU ELF directory")
    ap.add_argument("--out", default="private/lift/overlays", help="output directory")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    for name, src, target in SPECS:
        path = os.path.join(args.images, src)
        if not os.path.isfile(path):
            sys.exit(f"missing extracted image: {path}")
        with open(path, "rb") as f:
            data = f.read()
        out_data = rebase(data, target)
        dst = os.path.join(args.out, name)
        with open(dst, "wb") as f:
            f.write(out_data)
        print(f"wrote {dst} ({src} -> 0x{target:X})")

if __name__ == "__main__":
    main()
