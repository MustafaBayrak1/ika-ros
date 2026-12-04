"""Copy of'taki şekillerle aynı görünüşte çizim yardımcıları (PIL).

Çizimler 2 kat büyük çizilip küçültülür; böylece kenarlar yumuşak olur.
Koordinatlar küçültülmüş (son) görüntünün pikselleridir.
"""

import math

from PIL import Image, ImageDraw, ImageFont

TEAL = (0, 124, 153)
TEAL_FILL = (238, 246, 248)
ORANGE = (194, 87, 26)
GRAY = (120, 120, 120)
DARK = (34, 34, 34)
RED = (200, 40, 40)
GREEN = (30, 140, 60)
BLUE = (40, 90, 200)
S = 2  # süper örnekleme katsayısı

_F = '/usr/share/fonts/truetype/dejavu/'
FONTS = {
    'b': _F + 'DejaVuSans-Bold.ttf',
    'r': _F + 'DejaVuSans.ttf',
    'i': '/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf',
    'm': _F + 'DejaVuSansMono-Bold.ttf',
    'mr': _F + 'DejaVuSansMono.ttf',
}


def font(kind, size):
    return ImageFont.truetype(FONTS[kind], int(size * S))


class Canvas:

    def __init__(self, w, h, bg=(255, 255, 255)):
        self.w, self.h = w, h
        self.im = Image.new('RGB', (w * S, h * S), bg)
        self.d = ImageDraw.Draw(self.im)

    def save(self, path):
        self.im.resize((self.w, self.h), Image.LANCZOS).save(path)

    # --- temel
    def text(self, x, y, s, kind='r', size=20, color=DARK, anchor='mm'):
        self.d.text((x * S, y * S), s, font=font(kind, size), fill=color, anchor=anchor)

    def lines(self, x, y, rows, gap=None, anchor='mm'):
        """rows: [(metin, tür, boyut, renk), ...]; y ilk satırın merkezi."""
        for k, (s, kind, size, color) in enumerate(rows):
            self.text(x, y + k * (gap or size * 1.25), s, kind, size, color, anchor)

    def rect(self, x, y, w, h, fill=TEAL_FILL, outline=TEAL, width=5, radius=14, dash=False):
        box = [x * S, y * S, (x + w) * S, (y + h) * S]
        if dash:
            self.d.rounded_rectangle(box, radius * S, fill=fill)
            self._dashed_rect(x, y, w, h, outline, width)
        else:
            self.d.rounded_rectangle(box, radius * S, fill=fill, outline=outline, width=width * S)

    def _dashed_rect(self, x, y, w, h, color, width, dash=10):
        pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            n = int(math.hypot(x2 - x1, y2 - y1) / dash)
            for k in range(0, n, 2):
                a, b = k / n, min((k + 1) / n, 1)
                self.line(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a, x1 + (x2 - x1) * b, y1 + (y2 - y1) * b,
                          color, width)

    def line(self, x1, y1, x2, y2, color=TEAL, width=4):
        self.d.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=color, width=int(width * S))

    def arrow(self, x1, y1, x2, y2, color=TEAL, width=4, head=14, both=False):
        self.line(x1, y1, x2, y2, color, width)
        self._head(x1, y1, x2, y2, color, head)
        if both:
            self._head(x2, y2, x1, y1, color, head)

    def _head(self, x1, y1, x2, y2, color, head):
        ang = math.atan2(y2 - y1, x2 - x1)
        p = [(x2, y2),
             (x2 - head * math.cos(ang - 0.42), y2 - head * math.sin(ang - 0.42)),
             (x2 - head * math.cos(ang + 0.42), y2 - head * math.sin(ang + 0.42))]
        self.d.polygon([(a * S, b * S) for a, b in p], fill=color)

    def circle(self, x, y, r, fill=None, outline=DARK, width=3):
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fill, outline=outline,
                       width=int(width * S))

    def polygon(self, pts, fill=None, outline=DARK, width=3):
        self.d.polygon([(a * S, b * S) for a, b in pts], fill=fill)
        if outline:
            self.d.line([(a * S, b * S) for a, b in pts + [pts[0]]], fill=outline, width=int(width * S))

    def arc(self, x, y, r, start, end, color=TEAL, width=4):
        """Açılar derece; PIL saat yönünde ölçer, burada matematik yönü (saat yönünün tersi) kullanılır."""
        self.d.arc([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], -end, -start, fill=color,
                   width=int(width * S))

    # --- hazır kutular
    def node(self, x, y, w, h, title, sub=None, size=20):
        """Açık teal zeminli düğüm kutusu; başlık kalın, alt satırlar gri italik."""
        self.rect(x, y, w, h)
        rows = [(t, 'b', size, DARK) for t in title.split('\n')]
        rows += [(t, 'i', size * 0.85, GRAY) for t in (sub.split('\n') if sub else [])]
        total = sum(r[2] * 1.25 for r in rows)
        cy = y + h / 2 - total / 2 + rows[0][2] * 0.62
        yy = cy
        for s, kind, sz, col in rows:
            self.text(x + w / 2, yy, s, kind, sz, col)
            yy += sz * 1.25

    def pill(self, x, y, w, h, label, color=TEAL, size=20):
        """Topic/servis için hap biçimli kutu, yazı eş aralıklı."""
        self.rect(x, y, w, h, fill=(255, 255, 255), outline=color, radius=h / 2)
        self.text(x + w / 2, y + h / 2, label, 'm', size, color)


def terminal(path, title, rows, width=820, size=17, pad=22):
    """Copy of'taki koyu terminal görüntüsü: üstte üç nokta ve komut başlığı."""
    lh = size * 1.45
    h = int(46 + pad + len(rows) * lh + pad)
    c = Canvas(width, h, bg=(37, 37, 38))
    c.d.rectangle([0, 0, width * S, 40 * S], fill=(51, 51, 54))
    for k, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        c.circle(22 + k * 22, 20, 7, fill=col, outline=None, width=0)
    c.text(100, 20, title, 'mr', 14, (200, 200, 200), anchor='lm')
    y = 46 + pad + lh / 2
    for row in rows:
        color = (230, 230, 230)
        if isinstance(row, tuple):
            row, color = row
        c.text(pad, y, row, 'mr', size, color, anchor='lm')
        y += lh
    c.save(path)
