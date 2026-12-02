"""Writes icon-192.png and icon-512.png for the receiver web app (standard library only)."""
import random
import struct
import zlib

BG, FG, ACC = (22, 24, 28), (230, 232, 235), (61, 130, 246)


def png(size, rows):
    raw = b''.join(b'\x00' + bytes(r) for r in rows)
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')


def icon(size):
    n = 25                                           # modules; the code fills the middle 62% so a round or squircle mask never cuts it
    rng = random.Random(7)
    cells = [[rng.random() < 0.5 for _ in range(n)] for _ in range(n)]
    finder = {}
    for ox, oy in ((0, 0), (n - 7, 0), (0, n - 7)):
        for y in range(-1, 8):
            for x in range(-1, 8):
                gx, gy = ox + x, oy + y
                if 0 <= gx < n and 0 <= gy < n:
                    ring = max(abs(x - 3), abs(y - 3))
                    finder[(gx, gy)] = ring in (0, 1, 3) and 0 <= x <= 6 and 0 <= y <= 6 and ring != 2 or (ring == 3 and 0 <= x <= 6 and 0 <= y <= 6)
    side = int(size * 0.62)
    m = side // n
    off = (size - m * n) // 2
    rows = []
    for py in range(size):
        row = []
        gy = (py - off) // m if py >= off else -1
        for px in range(size):
            gx = (px - off) // m if px >= off else -1
            c = BG
            if 0 <= gx < n and 0 <= gy < n:
                if (gx, gy) in finder:
                    c = ACC if finder[(gx, gy)] else BG
                elif cells[gy][gx]:
                    c = FG
            row.extend(c)
        rows.append(row)
    return png(size, rows)


if __name__ == '__main__':
    for s in (192, 512):
        open('icon-%d.png' % s, 'wb').write(icon(s))
    print('icons written')
