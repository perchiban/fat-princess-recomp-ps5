#!/usr/bin/env python3
"""Generate a neutral 512x512 placeholder icon (no third-party artwork).

Usage: make_placeholder_icon.py [out.png]
"""
import struct, sys, zlib

W = H = 512

def png_chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "ps5/sce_sys/icon0.png"
    buf = bytearray(W * H * 4)

    def px(x, y, r, g, b, a=255):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 4
            if a >= 255:
                buf[i:i+4] = bytes((r, g, b, 255))
            else:
                inv = 255 - a
                buf[i] = (buf[i] * inv + r * a) // 255
                buf[i+1] = (buf[i+1] * inv + g * a) // 255
                buf[i+2] = (buf[i+2] * inv + b * a) // 255

    # Dark blue vertical gradient.
    for y in range(H):
        t = y / (H - 1)
        r = int(14 + 28 * t); g = int(24 + 34 * t); b = int(52 + 62 * t)
        for x in range(W):
            px(x, y, r, g, b)

    def rect(x0, y0, x1, y1, col):
        for y in range(y0, y1):
            for x in range(x0, x1):
                px(x, y, *col)

    def circle(cx, cy, rad, col):
        rr = rad * rad
        for y in range(cy - rad, cy + rad + 1):
            for x in range(cx - rad, cx + rad + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rr:
                    px(x, y, *col)

    def tri(p0, p1, p2, col):
        xs = [p0[0], p1[0], p2[0]]
        ys = [p0[1], p1[1], p2[1]]
        def edge(a, b, x, y):
            return (x - a[0]) * (b[1] - a[1]) - (y - a[1]) * (b[0] - a[0])
        for y in range(min(ys), max(ys) + 1):
            for x in range(min(xs), max(xs) + 1):
                e0 = edge(p0, p1, x, y); e1 = edge(p1, p2, x, y); e2 = edge(p2, p0, x, y)
                if (e0 >= 0 and e1 >= 0 and e2 >= 0) or (e0 <= 0 and e1 <= 0 and e2 <= 0):
                    px(x, y, *col)

    gold = (224, 176, 54)
    gold_hi = (247, 211, 102)
    gold_dk = (150, 108, 26)
    # Simple geometric crown (original placeholder design).
    rect(122, 310, 390, 372, gold_dk)
    rect(126, 304, 386, 362, gold)
    rect(132, 310, 380, 322, gold_hi)
    tri((126, 304), (196, 304), (161, 204), gold)
    tri((224, 304), (288, 304), (256, 168), gold)
    tri((316, 304), (386, 304), (351, 204), gold)
    for cx, cy, rr in [(161, 196, 15), (256, 160, 17), (351, 196, 15)]:
        circle(cx, cy, rr, gold_hi)
        circle(cx - 4, cy - 5, 5, (255, 245, 200))
    for cx in (176, 256, 336):
        circle(cx, 336, 13, (190, 36, 50))
        circle(cx - 4, 331, 4, (255, 160, 160))
    rect(118, 372, 394, 388, gold_dk)

    raw = bytearray()
    stride = W * 4
    for y in range(H):
        raw.append(0)
        raw += buf[y*stride:(y+1)*stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += png_chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
    png += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += png_chunk(b"IEND", b"")
    with open(out, "wb") as f:
        f.write(png)
    print("wrote placeholder icon:", out)

if __name__ == "__main__":
    main()
