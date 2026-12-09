"""Original 4-by-2 block pixel panorama for the station gallery."""

import struct
import zlib


def last_train():
    palette = [bytes.fromhex(c) for c in (
        "172641", "514565", "af6c64", "edb37e", "283648", "334d5c",
        "182f3d", "527579", "ecc685", "82a19a", "875751", "f9dea1",
    )]
    pixels = [[0 if y < 8 else 1 if y < 13 else 2 if y < 17 else 3
               for _ in range(64)] for y in range(32)]

    def rect(x, y, w, h, color):
        for row in pixels[y:y+h]:
            row[x:x+w] = [color] * w

    for x, y in ((2, 4), (10, 2), (25, 3), (33, 6), (50, 1), (60, 6)):
        rect(x, y, 1, 1, 11)
    for y, width in enumerate((3, 5, 7, 7, 7, 5, 3), 5):
        rect(48 - width // 2, y, width, 1, 8)
    for x in range(64):
        ridge = 12 + abs(x % 24 - 12) // 2
        rect(x, ridge, 1, 22-ridge, 5)
        if x < 20 or x > 53:
            rect(x, 15 + abs(x % 12-6)//2, 1, 5, 4)
    rect(0, 21, 64, 11, 5)
    for x in range(1, 64, 10):
        rect(x, 21, 2, 6, 6)
        rect(x+2, 24, 1, 2, 4) if x < 61 else None
    rect(0, 19, 64, 2, 6)
    for x in (11, 21, 31):
        rect(x, 15, 9, 4, 10)
        rect(x, 14, 9, 1, 6)
        for dx in (1, 4, 7):
            rect(x+dx, 16, 1, 1, 11)
    rect(40, 16, 9, 3, 6)
    rect(40, 14, 3, 3, 6)
    rect(46, 14, 2, 2, 6)
    for x, y in ((45, 12), (43, 11), (40, 10), (36, 9)):
        rect(x, y, 2, 1, 9)
    for x, y, w in ((3, 28, 5), (15, 23, 3), (25, 27, 4), (42, 24, 6),
                    (45, 26, 4), (47, 29, 2), (56, 23, 3), (32, 30, 5)):
        rect(x, y, w, 1, 8 if x >= 42 and x < 50 else 7)
    rect(7, 26, 8, 2, 6)
    rect(10, 24, 3, 2, 10)
    rect(11, 24, 1, 1, 11)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data)))

    raw = b"".join(b"\0" + b"".join(palette[c] for c in row) for row in pixels)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 64, 32, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
