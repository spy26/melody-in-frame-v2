"""Melody in Frame V2 — SYMPHONY Prelude Pass card (1024x1024 PNG).

Renders the entrant's "Your Melody" section as a framed Prelude Pass card:
a treble staff with the eight notes at their correct pitches and values,
the Melody No. 351 badge, tempo marking, per-note names and rhythm values.

Facts rendered (verified, do not change):
  Melody No. 351; notes D4(1) C4(1) E5(1) A5(1/2) C4(1/2) C5(1/2) D5(1) E5(1);
  tempo 1 beat = 0.45 s; C-major pentatonic.
  Treble staff, lines bottom-to-top E4 G4 B4 D5 F5; spaces F4 A4 C5 E5.
  D4 below the staff, C4 one ledger line below, E5 top space,
  A5 ledger line above, C5 third space, D5 fourth line.
  The three eighth notes (A5, C4, C5) are beamed together.

Stdlib only. Text comes from fonts/font_data.json (bitmap glyphs rasterized
from DejaVu Sans / DejaVu Sans Bold at build time); the PNG is encoded here
with zlib + struct. No network, no randomness, no timestamps: two runs
produce byte-identical output.
"""

import base64
import json
import os
import struct
import zlib

W = 1024
H = 1024

# --- palette ---------------------------------------------------------------
NAVY_BG = (14, 19, 48)      # page background outside the card
CREAM = (255, 253, 243)      # pass card
INK = (22, 33, 62)           # staff, note heads, main text
GOLD = (201, 162, 39)        # borders, rules
GOLD_DARK = (138, 109, 27)   # small header text
GOLD_BRIGHT = (232, 193, 90)  # "351" on the navy badge
BADGE_BG = (27, 35, 80)      # navy pill
MUTED = (110, 100, 85)       # secondary labels

# --- staff geometry --------------------------------------------------------
STAFF_X0 = 150
STAFF_X1 = 904
STAFF_TOP = 510              # F5 line
STAFF_GAP = 30               # line spacing
# staff lines top->bottom: F5 D5 B4 G4 E4  (y 510, 540, 570, 600, 630)
# pitch -> y: one diatonic step = STAFF_GAP // 2 = 15 px
PITCH_Y = {
    "D4": 645, "C4": 660, "E5": 525, "A5": 480, "C5": 555, "D5": 540,
}
NOTES = ["D4", "C4", "E5", "A5", "C4", "C5", "D5", "E5"]
RHYTHMS = ["1", "1", "1", "\u00bd", "\u00bd", "\u00bd", "1", "1"]
NOTE_X = [205, 300, 395, 490, 585, 680, 775, 870]
EIGHTHS = (3, 4, 5)          # indices of A5, C4, C5 — beamed together


# --- canvas ----------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, color):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, color)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x0, x1, y, color, thick=1):
        self.fill_rect(x0, y - thick // 2, x1, y - thick // 2 + thick, color)

    def vline(self, x, y0, y1, color, thick=1):
        self.fill_rect(x - thick // 2, y0, x - thick // 2 + thick, y1, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, color)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, color)

    def thick_polyline(self, pts, r, color):
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                t = s / steps
                self.disc(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
                          r, color)
        for p in pts:
            self.disc(p[0], p[1], r, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            dy = (y - cy) / ry
            dx = int(rx * (max(0.0, 1.0 - dy * dy)) ** 0.5)
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, color)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, color)

    def round_rect(self, x0, y0, x1, y1, r, color):
        self.fill_rect(x0 + r, y0, x1 - r, y1, color)
        self.fill_rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.disc(cx, cy, r, color)

    def round_rect_outline(self, x0, y0, x1, y1, r, color, thick=3):
        self.thick_polyline([(x0 + r, y0), (x1 - r, y0)], thick // 2 + 1, color)
        self.thick_polyline([(x0 + r, y1), (x1 - r, y1)], thick // 2 + 1, color)
        self.thick_polyline([(x0, y0 + r), (x0, y1 - r)], thick // 2 + 1, color)
        self.thick_polyline([(x1, y0 + r), (x1, y1 - r)], thick // 2 + 1, color)
        import math
        for cx, cy, a0 in ((x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270),
                           (x0 + r, y1 - r, 90), (x1 - r, y1 - r, 0)):
            pts = []
            for d in range(0, 91, 6):
                a = math.radians(a0 + d)
                pts.append((int(cx + r * math.cos(a)),
                            int(cy + r * math.sin(a))))
            self.thick_polyline(pts, thick // 2 + 1, color)


# --- bitmap text -----------------------------------------------------------
class FontSet:
    def __init__(self, path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.fonts = {}
        for name, spec in data["fonts"].items():
            glyphs = {}
            for ch, g in spec["glyphs"].items():
                raw = base64.b64decode(g["data"]) if g["data"] else b""
                glyphs[ch] = (g["adv"], g["w"], g["h"], g["xoff"], g["yoff"], raw)
            self.fonts[name] = (spec["ascent"], glyphs)

    def width(self, name, text, tracking=0):
        _, glyphs = self.fonts[name]
        total = 0
        for ch in text:
            total += glyphs[ch][0] + tracking
        return total - tracking if text else 0

    def draw(self, cv, name, x, baseline_y, text, color, tracking=0):
        ascent, glyphs = self.fonts[name]
        for ch in text:
            adv, w, h, xoff, yoff, raw = glyphs[ch]
            if w and h:
                stride = (w + 7) // 8
                top = baseline_y - ascent + yoff
                left = x + xoff
                for gy in range(h):
                    row = raw[gy * stride:(gy + 1) * stride]
                    yy = top + gy
                    if yy < 0 or yy >= cv.h:
                        continue
                    for gx in range(w):
                        if row[gx // 8] >> (7 - gx % 8) & 1:
                            cv.set(left + gx, yy, color)
            x += adv + tracking
        return x


def draw_centered(cv, fonts, name, cx, baseline_y, text, color, tracking=0):
    w = fonts.width(name, text, tracking)
    fonts.draw(cv, name, cx - w // 2, baseline_y, text, color, tracking)


# --- note drawing -----------------------------------------------------------
def note_head(cv, x, y):
    cv.ellipse(x, y, 17, 12, INK)


def stem_up(cv, x, y_head, y_top):
    cv.fill_rect(x + 13, y_top, x + 18, y_head + 1, INK)


def stem_down(cv, x, y_head, y_bottom):
    cv.fill_rect(x - 18, y_head, x - 13, y_bottom + 1, INK)


def ledger(cv, x, y):
    cv.fill_rect(x - 28, y - 2, x + 28, y + 3, INK)


def draw_clef(cv):
    """Stylized treble clef: spine, spiral on the G line (y=600), top hook,
    tail. Drawn from vector primitives (no font glyph exists for it)."""
    cx = 102
    # spine: gentle S-curve from above the staff to below it
    spine = [(112, 448), (107, 472), (101, 500), (97, 540), (98, 580),
             (102, 620), (108, 655), (110, 678)]
    cv.thick_polyline(spine, 5, INK)
    # top hook curling left
    cv.thick_polyline([(112, 448), (122, 456), (125, 470), (117, 480),
                       (106, 477)], 5, INK)
    # main spiral around the G line (y = 600), nearly a full turn
    import math
    pts = []
    for d in range(-100, 291, 6):
        a = math.radians(d)
        pts.append((int(cx + 36 * math.cos(a)), int(600 + 33 * math.sin(a))))
    cv.thick_polyline(pts, 5, INK)
    # inner curl of the spiral
    pts = []
    for d in range(0, 271, 8):
        a = math.radians(d)
        pts.append((int(cx + 14 * math.cos(a)), int(600 + 12 * math.sin(a))))
    cv.thick_polyline(pts, 4, INK)
    # tail hook below the staff
    cv.thick_polyline([(110, 678), (100, 692), (86, 690), (80, 676),
                       (86, 664)], 5, INK)


def draw_staff(cv):
    for i in range(5):
        y = STAFF_TOP + i * STAFF_GAP
        cv.hline(STAFF_X0, STAFF_X1, y, INK, 3)
    # start bar line and final double bar
    cv.vline(STAFF_X0, STAFF_TOP, STAFF_TOP + 4 * STAFF_GAP, INK, 3)
    cv.vline(STAFF_X1 - 8, STAFF_TOP, STAFF_TOP + 4 * STAFF_GAP, INK, 3)
    cv.fill_rect(STAFF_X1 - 4, STAFF_TOP, STAFF_X1 + 1,
                 STAFF_TOP + 4 * STAFF_GAP + 1, INK)


def draw_notes(cv):
    # ledger lines first (under the heads)
    for i, name in enumerate(NOTES):
        if name == "C4":
            ledger(cv, NOTE_X[i], PITCH_Y["C4"])
        elif name == "A5":
            ledger(cv, NOTE_X[i], PITCH_Y["A5"])
    # heads
    for i, name in enumerate(NOTES):
        note_head(cv, NOTE_X[i], PITCH_Y[name])
    # quarter-note stems: up below the middle line, down above it
    mid = STAFF_TOP + 2 * STAFF_GAP  # B4 line, y = 570
    for i in (0, 1, 2, 6, 7):
        x = NOTE_X[i]
        y = PITCH_Y[NOTES[i]]
        if y > mid:
            stem_up(cv, x, y, y - 98)
        else:
            stem_down(cv, x, y, y + 98)
    # beamed eighth notes (A5, C4, C5): stems up to a slanted beam
    bx0 = NOTE_X[3] + 14
    bx1 = NOTE_X[5] + 14
    by0, by1 = 408, 470
    beam_t = 16
    for j, i in enumerate(EIGHTHS):
        x = NOTE_X[i]
        y = PITCH_Y[NOTES[i]]
        if j == 0:
            top = by0
        elif j == 2:
            top = by1
        else:
            top = by0 + (by1 - by0) * (x + 14 - bx0) // (bx1 - bx0)
        stem_up(cv, x, y, top)
    cv.polygon([(bx0, by0), (bx1, by1), (bx1, by1 + beam_t),
                (bx0, by0 + beam_t)], INK)


# --- PNG encoding ------------------------------------------------------------
def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: None
        i = y * cv.w * 3
        raw += cv.px[i:i + cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# --- composition -------------------------------------------------------------
def build():
    here = os.path.dirname(os.path.abspath(__file__))
    fonts = FontSet(os.path.join(here, "fonts", "font_data.json"))
    cv = Canvas(W, H, NAVY_BG)

    # pass card + double gold frame
    cv.fill_rect(36, 36, 988, 988, CREAM)
    cv.fill_rect(36, 36, 988, 40, GOLD)
    cv.fill_rect(36, 984, 988, 988, GOLD)
    cv.fill_rect(36, 36, 40, 988, GOLD)
    cv.fill_rect(984, 36, 988, 988, GOLD)
    cv.fill_rect(48, 48, 976, 51, GOLD)
    cv.fill_rect(48, 973, 976, 976, GOLD)
    cv.fill_rect(48, 48, 51, 976, GOLD)
    cv.fill_rect(973, 48, 976, 976, GOLD)

    # header: SYMPHONY — PRELUDE PASS
    draw_centered(cv, fonts, "bold34", 512, 118, "SYMPHONY \u2014 PRELUDE PASS",
                  GOLD_DARK, tracking=5)

    # badge pill: Melody No. 351 (text block is 509 px wide, so the pill
    # is 564 px wide and 128 px tall to hold it with margins)
    cv.round_rect(230, 132, 794, 260, 64, BADGE_BG)
    cv.round_rect_outline(230, 132, 794, 260, 64, GOLD, thick=3)
    label = "Melody No. "
    num = "351"
    total = (fonts.width("bold44", label)
             + fonts.width("bold96", num) + 14)
    x = 512 - total // 2
    x = fonts.draw(cv, "bold44", x, 216, label, CREAM)
    fonts.draw(cv, "bold96", x + 14, 216, num, GOLD_BRIGHT)

    # divider + tempo line with a small quarter-note icon
    cv.hline(120, 904, 280, GOLD, 2)
    tempo = "Tempo: 1 beat = 0.45 s"
    tw = fonts.width("reg30", tempo)
    icon_x = 512 - tw // 2 - 44
    cv.ellipse(icon_x, 314, 9, 7, INK)
    cv.fill_rect(icon_x + 7, 276, icon_x + 11, 315, INK)
    draw_centered(cv, fonts, "reg30", 512, 326, tempo, INK)

    # section label above the staff
    draw_centered(cv, fonts, "bold34", 282, 452, "YOUR MELODY", GOLD_DARK,
                  tracking=4)

    draw_staff(cv)
    draw_clef(cv)
    draw_notes(cv)

    # per-note names + rhythm values
    for i, name in enumerate(NOTES):
        draw_centered(cv, fonts, "bold34", NOTE_X[i], 730, name, INK)
        draw_centered(cv, fonts, "reg30", NOTE_X[i], 776, RHYTHMS[i], MUTED)

    # footer
    cv.hline(120, 904, 820, GOLD, 2)
    draw_centered(cv, fonts, "reg26", 512, 868,
                  "8 notes \u00b7 C-major pentatonic \u00b7 SYMPHONY Prelude",
                  MUTED)
    draw_centered(cv, fonts, "reg26", 512, 912,
                  "Framed from the SYMPHONY Prelude Pass \u2014 Your Melody section",
                  MUTED)
    return png_bytes(cv)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = build()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
