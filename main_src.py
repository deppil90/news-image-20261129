# One Day in the World - Sunday, 29 November 2026
# A newspaper front page drawn in code: the day's verified world news,
# rendered as a 1024x1024 PNG. Python 3.13, standard library only,
# no network, deterministic (same bytes every run).
#
# Stories (all verified against live reporting on 29 Nov 2026):
#   SPAIN VOTES - snap general election, 38.7m voters, far right eyes power
#   TAIWAN SAYS YES TO NUCLEAR - referendum passes 7.43m to 4.56m
#   MYANMAR STRIKES KILL 49 - wedding and town hit, children among the dead
#   TANKER HIT BY MINE IN HORMUZ - Iran says tanker struck a mine, drone downed
#   DAVIS CUP FINAL TODAY - Italy v Spain in Bologna
#   NETANYAHU OFFERS RIVAL TOP JOB - rotation bid to break deadlock

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (250, 247, 238)
INK = (18, 18, 18)
RED = (178, 34, 34)
NAVY = (28, 48, 88)
GREY = (120, 118, 110)
LIGHT = (228, 224, 212)

# ---------------------------------------------------------------- font (5x7)
# Each glyph is 7 rows of 5 cells, '#' = ink. Written from scratch.

FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '&': (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '/': ("....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
}

# ---------------------------------------------------------------- canvas


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        r = thick // 2
        while True:
            self.fill_rect(x0 - r, y0 - r, thick, thick, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch.upper(), FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '#':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def text_centred(self, y, s, scale, color):
        w = self.text_width(s, scale)
        self.text((self.w - w) // 2, y, s, scale, color)

    def wrap(self, s, max_chars):
        words = s.split(' ')
        lines = []
        cur = ''
        for word in words:
            trial = word if not cur else cur + ' ' + word
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, color, max_chars, leading):
        lines = self.wrap(s, max_chars)
        for i, line in enumerate(lines):
            self.text(x, y + i * leading, line, scale, color)
        return y + len(lines) * leading


# ---------------------------------------------------------------- png writer


def chunk(typ, data):
    out = struct.pack('>I', len(data)) + typ + data
    out += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def png_bytes(canvas):
    ihdr = struct.pack('>IIBBBBB', canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.buf[y * stride:(y + 1) * stride]
    idat = zlib.compress(bytes(raw), 9)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', idat) + chunk(b'IEND', b''))


# ---------------------------------------------------------------- the page


def draw_page():
    c = Canvas(W, H, PAPER)
    mx = 36                      # side margin
    cw = W - 2 * mx              # content width

    # top bar
    c.fill_rect(0, 0, W, 8, INK)

    # masthead
    c.text_centred(28, "ONE DAY IN THE WORLD", 5, INK)
    c.text_centred(98, "SUNDAY, 29 NOVEMBER 2026", 2, RED)
    c.fill_rect(mx, 128, cw, 4, RED)
    c.fill_rect(mx, 136, cw, 2, INK)

    # ---- lead: Spain votes ----
    y = 156
    c.text(mx, y, "SPAIN VOTES", 3, RED)
    y += 30
    c.text(mx, y, "SPAIN VOTES IN SNAP ELECTION", 4, INK)
    y += 46
    # sub text, left; ballot box, right
    sub = ("38.7m Spaniards go to the polls as the far right eyes its first "
           "role in government since democracy returned. Polls close 8pm; "
           "results tonight.")
    c.para(mx, y, sub, 2, INK, 55, 20)
    # ballot box illustration
    bx, by = 770, 200
    c.fill_rect(bx + 18, by - 34, 130, 44, PAPER)          # ballot slip
    c.fill_rect(bx + 18, by - 34, 130, 3, INK)
    c.fill_rect(bx + 18, by - 34, 3, 44, INK)
    c.fill_rect(bx + 145, by - 34, 3, 44, INK)
    c.line(bx + 48, by - 14, bx + 72, by + 8, RED, 6)      # check mark
    c.line(bx + 72, by + 8, bx + 122, by - 28, RED, 6)
    c.fill_rect(bx, by + 8, 166, 130, NAVY)                # box
    c.fill_rect(bx + 58, by + 8, 50, 8, INK)               # slot
    c.text(bx + 48, by + 58, "VOTE", 3, PAPER)

    # divider
    c.fill_rect(mx, 380, cw, 2, INK)

    # ---- row 1: Taiwan | Myanmar ----
    y = 398
    colw = (cw - 24) // 2
    # Taiwan (left)
    c.text(mx, y, "TAIWAN", 2, RED)
    c.text(mx, y + 24, "TAIWAN SAYS YES", 3, INK)
    c.text(mx, y + 54, "TO NUCLEAR", 3, INK)
    c.para(mx, y + 92,
           "Referendum passes 7.43m to 4.56m, ending the nuclear-free "
           "homeland policy.", 2, INK, 38, 20)
    # Myanmar (right)
    rx = mx + colw + 24
    c.text(rx, y, "MYANMAR", 2, RED)
    c.text(rx, y + 24, "MYANMAR STRIKES", 3, INK)
    c.text(rx, y + 54, "KILL 49", 3, INK)
    c.para(rx, y + 92,
           "Jet hits a wedding and a town; children among the dead, "
           "90 wounded.", 2, INK, 38, 20)

    # divider
    c.fill_rect(mx, 590, cw, 2, INK)

    # ---- row 2: Hormuz | Davis Cup ----
    y = 608
    c.text(mx, y, "HORMUZ", 2, RED)
    c.text(mx, y + 24, "TANKER HIT BY MINE", 3, INK)
    c.text(mx, y + 54, "IN HORMUZ", 3, INK)
    c.para(mx, y + 92,
           "Iran says a tanker struck a mine and caught fire; a drone "
           "was downed.", 2, INK, 38, 20)
    c.text(rx, y, "DAVIS CUP", 2, RED)
    c.text(rx, y + 24, "DAVIS CUP FINAL", 3, INK)
    c.text(rx, y + 54, "TODAY", 3, INK)
    c.para(rx, y + 92,
           "Italy v Spain in Bologna; Alcaraz back as holders chase a "
           "fourth straight title.", 2, INK, 38, 20)

    # divider
    c.fill_rect(mx, 800, cw, 2, INK)

    # ---- bottom strip: Netanyahu ----
    y = 818
    c.text(mx, y, "ISRAEL", 2, RED)
    c.text(mx, y + 24, "NETANYAHU OFFERS RIVAL TOP JOB", 3, INK)
    c.para(mx, y + 62,
           "Rotation bid to break Israel's election deadlock.",
           2, INK, 79, 20)

    # also today
    c.text(mx, 908, "ALSO TODAY", 2, RED)
    c.para(mx, 930,
           "SWITZERLAND VOTES ON EASING ARMS EXPORTS - 5.0 QUAKE SHAKES "
           "SOUTHERN CALIFORNIA - UKRAINE SAYS 9 KILLED IN RUSSIAN STRIKES.",
           2, INK, 76, 20)

    # footer
    c.fill_rect(mx, 982, cw, 2, INK)
    c.text_centred(992, "ONE DAY IN THE WORLD  -  29 NOVEMBER 2026  -  MAKE.FUN",
                   1, GREY)
    c.fill_rect(0, H - 8, W, 8, INK)
    return c


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(draw_page())
    with open(os.path.join(out_dir, 'entry.png'), 'wb') as f:
        f.write(data)


if __name__ == '__main__':
    main()
