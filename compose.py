"""The Dawn Gazette - compositor for make.fun news-image-20261125.

Draws a one-page broadsheet ("The Dawn Gazette", Wednesday 25 November
2026) at 1024x1024 from three generated photo panels and a hand-built 5x7
bitmap font. Pure Python standard library: PNG decode/encode, canvas
drawing, text layout. Deterministic: same inputs always give same bytes.

Layout (all coordinates in pixels, origin top-left):
  masthead + dateline, lead story (headline left, photo right),
  2x2 grid of further stories, IN BRIEF band, footer.
"""

import math
import os
import struct
import sys
import zlib

# ---------------------------------------------------------------- palette
PAPER = (246, 239, 221)     # warm newsprint cream
INK = (25, 21, 18)          # near-black ink
AMBER = (192, 94, 20)       # dawn-amber accent
AMBER_LT = (243, 217, 176)  # pale amber band
GREY = (96, 88, 76)         # muted grey for source lines
RED = (140, 43, 27)         # deep red, lead kicker only

W = 1024
H = 1024

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits, "#" = ink, "." = empty.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00010", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01101", "10011", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    ",": ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    ":": ("00000", "01100", "00000", "00000", "00000", "01100", "00000"),
    ";": ("00000", "01100", "00000", "00000", "00000", "01100", "01000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "{": ("00010", "00100", "00100", "01100", "00100", "00100", "00010"),
    "}": ("01000", "00100", "00100", "00110", "00100", "00100", "01000"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    "\\": ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    "\u2022": ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
}

# Characters that arrive in copy as typographic variants: fold them to the
# plain ASCII glyphs the font carries.
FOLD = {
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u2026": ".", "\u00b7": "\u2022",
}

UNKNOWN = FONT["?"]


def glyph(ch):
    return FONT.get(FOLD.get(ch, ch), UNKNOWN)


def text_width(text, scale):
    """Pixel width of text at scale (no trailing advance on last glyph)."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur or not lines:
            lines.append(cur)
    return lines


# ---------------------------------------------------------------- PNG codec
def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def decode_png(data):
    """Decode a non-interlaced 8-bit PNG to (width, height, RGB bytearray).

    Handles colour types 0 (grey), 2 (RGB), 3 (palette), 4 (grey+alpha)
    and 6 (RGBA). Raises ValueError on anything else.
    """
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos = 8
    width = height = None
    bit_depth = color_type = interlace = None
    palette = None
    trns = None
    idat = bytearray()
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, _, _, interlace = struct.unpack(
                ">IIBBBBB", chunk)
        elif ctype == b"PLTE":
            palette = chunk
        elif ctype == b"tRNS":
            trns = chunk
        elif ctype == b"IDAT":
            idat += chunk
        elif ctype == b"IEND":
            break
        pos += 12 + length
    if width is None:
        raise ValueError("missing IHDR")
    if bit_depth != 8 or interlace != 0:
        raise ValueError("only 8-bit non-interlaced PNGs are supported")
    if color_type not in (0, 2, 3, 4, 6):
        raise ValueError("unsupported colour type %d" % color_type)
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    raw = zlib.decompress(bytes(idat))
    stride = width * channels
    out = bytearray(width * height * 3)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        ftype = raw[p]
        p += 1
        row = bytearray(raw[p:p + stride])
        p += stride
        if ftype == 0:
            pass
        elif ftype == 1:
            for i in range(channels, stride):
                row[i] = (row[i] + row[i - channels]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = row[i - channels] if i >= channels else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = row[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                row[i] = (row[i] + _paeth(a, b, c)) & 0xFF
        else:
            raise ValueError("bad filter type %d" % ftype)
        prev = row
        dst = y * width * 3
        if color_type == 2:
            out[dst:dst + width * 3] = row
        elif color_type == 6:
            for x in range(width):
                s = x * 4
                d = dst + x * 3
                out[d:d + 3] = row[s:s + 3]
        elif color_type == 0:
            for x in range(width):
                g = row[x]
                d = dst + x * 3
                out[d] = out[d + 1] = out[d + 2] = g
        elif color_type == 4:
            for x in range(width):
                g = row[x * 2]
                d = dst + x * 3
                out[d] = out[d + 1] = out[d + 2] = g
        elif color_type == 3:
            for x in range(width):
                idx = row[x] * 3
                d = dst + x * 3
                out[d:d + 3] = palette[idx:idx + 3]
    return width, height, out


def _chunk(ctype, payload):
    return (struct.pack(">I", len(payload)) + ctype + payload +
            struct.pack(">I", zlib.crc32(ctype + payload) & 0xFFFFFFFF))


def encode_png(width, height, rgb):
    """Encode RGB bytes as a PNG (filter 0 rows, zlib level 9)."""
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    stride = width * 3
    raw = bytearray((stride + 1) * height)
    for y in range(height):
        raw[y * (stride + 1)] = 0
        raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)] = rgb[y * stride:(y + 1) * stride]
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + _chunk(b"IEND", b""))


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, width, height, bg):
        self.w = width
        self.h = height
        self.pix = bytearray(width * height * 3)
        r, g, b = bg
        for i in range(0, len(self.pix), 3):
            self.pix[i] = r
            self.pix[i + 1] = g
            self.pix[i + 2] = b

    def _set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i], self.pix[i + 1], self.pix[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x1 - x0):
                i = base + xx * 3
                self.pix[i] = r
                self.pix[i + 1] = g
                self.pix[i + 2] = b

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def border(self, x, y, w, h, color, thick=1):
        self.fill_rect(x, y, w, thick, color)
        self.fill_rect(x, y + h - thick, w, thick, color)
        self.fill_rect(x, y, thick, h, color)
        self.fill_rect(x + w - thick, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.fill_rect(x, y, thick, thick, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def blit(self, src, sw, sh, dx, dy):
        """Copy an RGB image (bytes/bytearray) onto the canvas, 1:1."""
        for y in range(sh):
            ty = dy + y
            if ty < 0 or ty >= self.h:
                continue
            sbase = y * sw * 3
            dbase = (ty * self.w + dx) * 3
            self.pix[dbase:dbase + sw * 3] = src[sbase:sbase + sw * 3]

    def text(self, x, y, s, scale, color, align="left"):
        if align == "center":
            x -= text_width(s, scale) // 2
        elif align == "right":
            x -= text_width(s, scale)
        cx = x
        for ch in s:
            rows = glyph(ch)
            for ry, bits in enumerate(rows):
                for rx, bit in enumerate(bits):
                    if bit == "1":
                        self.fill_rect(cx + rx * scale, y + ry * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def para(self, x, y, s, scale, color, max_width, leading=None):
        """Wrapped paragraph; returns the y just below the last line."""
        lh = leading if leading is not None else 7 * scale + 2
        for line in wrap_text(s, max_width, scale):
            self.text(x, y, line, scale, color)
            y += lh
        return y


# ---------------------------------------------------------------- the page
def load_panel(path):
    with open(path, "rb") as fh:
        return decode_png(fh.read())


def build_page(base_dir):
    cv = Canvas(W, H, PAPER)
    # double outer border
    cv.border(10, 10, W - 20, H - 20, INK, 2)
    cv.border(16, 16, W - 32, H - 32, INK, 1)

    # ---- masthead: dawn sun + name + dateline
    cv.disc(512, 42, 10, AMBER)
    for ang in (200, 235, 270, 305, 340):
        rad = math.radians(ang)
        x0 = 512 + int(14 * math.cos(rad))
        y0 = 42 + int(14 * math.sin(rad))
        x1 = 512 + int(21 * math.cos(rad))
        y1 = 42 + int(21 * math.sin(rad))
        cv.line(x0, y0, x1, y1, AMBER, 2)
    cv.text(512, 56, "THE DAWN GAZETTE", 8, INK, align="center")
    cv.text(512, 122, "WEDNESDAY, 25 NOVEMBER 2026  \u2022  THE WORLD IN ONE PAGE",
            2, INK, align="center")
    cv.hline(28, 152, 968, INK, 3)
    cv.hline(28, 157, 968, AMBER, 1)

    # ---- lead story: headline left, photo right
    cv.text(28, 170, "LEAD STORY - THE STRAIT OF HORMUZ", 2, RED)
    cv.text(28, 192, "TWO TANKERS HIT MINES,", 4, INK)
    cv.text(28, 226, "BURN IN THE STRAIT", 4, INK)
    cv.text(28, 260, "OF HORMUZ", 4, INK)
    y = cv.para(28, 306,
                "Iran's Revolutionary Guards say the two vessels struck "
                "naval mines on an unauthorised route early on Wednesday "
                "and caught fire. A third tanker was reported hit later "
                "in the day.",
                2, INK, 568, leading=17)
    y = cv.para(28, y + 8,
                "Washington told US citizens to leave Iran at once as the "
                "confrontation over the strait deepened.",
                2, INK, 568, leading=17)
    cv.text(28, y + 12, "AS REPORTED BY REUTERS, IRNA AND OILPRICE",
            2, GREY)

    pw, ph, prgb = load_panel(os.path.join(base_dir, "assets", "panel-hormuz.png"))
    cv.blit(prgb, pw, ph, 612, 170)
    cv.border(610, 168, 388, 304, AMBER, 2)
    cv.para(612, 480,
            "Smoke over the Strait of Hormuz. Illustration of tankers "
            "burning after striking mines.",
            2, GREY, 384, leading=17)

    cv.hline(28, 540, 968, INK, 1)

    # ---- 2x2 grid of further stories
    cv.vline(512, 552, 296, INK, 1)
    cv.hline(28, 700, 968, INK, 1)

    # Ukraine (top left, with thumb)
    cv.text(28, 556, "UKRAINE HITS AIR BASE,", 3, INK)
    cv.text(28, 582, "FIVE JETS DAMAGED", 3, INK)
    uw, uh, urgb = load_panel(os.path.join(base_dir, "assets", "panel-ukraine.png"))
    cv.blit(urgb, uw, uh, 28, 614)
    cv.border(28, 614, 160, 84, INK, 1)
    cv.para(200, 614,
            "Kyiv says its forces struck the Savasleyka base in Russia, "
            "knocking out three MiG-31s and two Su-34 fighter-bombers.",
            2, INK, 300, leading=16)

    # Gaza (top right)
    cv.text(524, 556, "ISRAEL KILLS HAMAS", 3, INK)
    cv.text(524, 582, "SECURITY CHIEF IN GAZA", 3, INK)
    cv.para(524, 612,
            "Mohammad Abu al-Ouf, his wife and two daughters die in a "
            "Gaza City strike - the second such killing in two days. The "
            "UN warns of 'further atrocity crimes'.",
            2, INK, 472, leading=16)

    # Markets (bottom left)
    cv.text(28, 710, "ASIAN MARKETS PLUNGE", 3, INK)
    cv.text(28, 736, "AS CHIP FEARS SPREAD", 3, INK)
    cv.para(28, 768,
            "Seoul's KOSPI falls 6.16% - Samsung down 9.9%, SK hynix "
            "11.1% - as Tokyo's Nikkei drops 2.8% and Taipei slides 4.8%.",
            2, INK, 472, leading=17)

    # Space (bottom right, with thumb)
    cv.text(524, 710, "PAKISTAN'S FIRST", 3, INK)
    cv.text(524, 736, "ASTRONAUT IN ORBIT", 3, INK)
    sw, sh, srgb = load_panel(os.path.join(base_dir, "assets", "panel-space.png"))
    cv.blit(srgb, sw, sh, 524, 768)
    cv.border(524, 768, 160, 84, INK, 1)
    cv.para(696, 768,
            "Shenzhou-24 docks with Tiangong, carrying Muhammad Zeeshan "
            "Ali - the first foreign visitor to China's space station.",
            2, INK, 300, leading=16)

    # ---- IN BRIEF band
    cv.fill_rect(28, 860, 968, 112, AMBER_LT)
    cv.text(44, 868, "IN BRIEF", 3, AMBER)
    briefs = [
        "Australia and Solomon Islands sign a treaty barring foreign military bases.",
        "Israeli judges recommend dropping one bribery case against Netanyahu.",
        "Yemen's Houthis claim an attack on Saudi Arabia's Ras Tanura refinery.",
        "UN peacekeepers evacuate Ebola workers trapped by fighting in eastern Congo.",
    ]
    by = 896
    for b in briefs:
        cv.text(44, by, "\u2022  " + b, 2, INK)
        by += 18

    # ---- footer
    cv.text(512, 984,
            "THE DAWN GAZETTE \u2022 25 NOV 2026 \u2022 REUTERS / IRNA / "
            "XINHUA / YONHAP / UN NEWS",
            2, INK, align="center")

    return encode_png(W, H, bytes(cv.pix))


def main(argv):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if len(argv) > 1:
        out_dir = argv[1]
    if not out_dir:
        out_dir = os.path.join(base_dir, "out")
    os.makedirs(out_dir, exist_ok=True)
    data = build_page(base_dir)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
