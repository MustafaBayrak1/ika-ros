"""Hafta 3 şekilleri.

Gerçek iz grafikleri, Gazebo'nun dünya pozundan kaydedilen verilerden (arac/analiz/izler/*.csv)
çizilir; veriler arac/iz_kaydet.py ile simülasyonda alınmıştır.
"""

import math
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cizim import Canvas, DARK, GRAY, GREEN, ORANGE, RED, TEAL, terminal  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'sekiller', 'h3')
IZ = os.path.join(ROOT, 'arac', 'analiz', 'izler')
BLUE_R = (68, 114, 196)
WHEEL = (60, 60, 60)
BODY = (225, 232, 240)


def robot_tri(c, x, y, ang, size=20, color=BLUE_R):
    a = math.radians(ang)
    pts = []
    for da, r in ((0, size * 1.3), (140, size), (-140, size)):
        pts.append((x + r * math.cos(a + math.radians(da)), y - r * math.sin(a + math.radians(da))))
    c.polygon(pts, fill=color, outline=DARK, width=2)


def turler():
    c = Canvas(1400, 520)
    panels = [('Diferansiyel sürüş', 'iki tekerlek ayrı hızlarda;\nyerinde dönebilir', 'diff'),
              ('Araba tipi (Ackermann)', 'ön tekerlekler döner;\nyerinde dönemez', 'ack'),
              ('Paletli', 'iki palet; kayarak döner', 'pal'),
              ('Çok yönlü (mecanum)', 'yana da gidebilir', 'omni')]
    for k, (title, sub, kind) in enumerate(panels):
        cx = 175 + k * 350
        cy = 230
        c.text(cx, 34, title, 'b', 22, TEAL)
        for j, line in enumerate(sub.split('\n')):
            c.text(cx, 440 + j * 28, line, 'i', 19, GRAY)
        c.rect(cx - 70, cy - 110, 140, 220, fill=BODY, outline=(140, 150, 160), width=3, radius=14)
        if kind == 'diff':
            for s in (-1, 1):
                c.rect(cx + s * 84 - 14, cy - 40, 28, 80, fill=WHEEL, outline=DARK, width=2, radius=6)
            c.circle(cx, cy + 85, 12, fill=(120, 120, 120), outline=DARK, width=2)
            c.text(cx, cy + 124, 'sarhoş teker', 'i', 16, GRAY)
        elif kind == 'ack':
            for s in (-1, 1):
                c.rect(cx + s * 84 - 14, cy + 30, 28, 70, fill=WHEEL, outline=DARK, width=2, radius=6)
                x0, y0 = cx + s * 84, cy - 70
                pts = [(x0 + dx * math.cos(0.4) - dy * math.sin(0.4), y0 + dx * math.sin(0.4) + dy * math.cos(0.4))
                       for dx, dy in ((-14, -35), (14, -35), (14, 35), (-14, 35))]
                c.polygon(pts, fill=WHEEL, outline=DARK, width=2)
        elif kind == 'pal':
            for s in (-1, 1):
                c.rect(cx + s * 84 - 16, cy - 105, 32, 210, fill=WHEEL, outline=DARK, width=2, radius=10)
                for t in range(9):
                    c.line(cx + s * 84 - 14, cy - 95 + t * 24, cx + s * 84 + 14, cy - 95 + t * 24, (110, 110, 110), 2)
        else:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    x0, y0 = cx + sx * 84, cy + sy * 70
                    c.rect(x0 - 14, y0 - 35, 28, 70, fill=WHEEL, outline=DARK, width=2, radius=6)
                    for t in range(4):
                        c.line(x0 - 12, y0 - 26 + t * 17 + sx * sy * 6, x0 + 12, y0 - 26 + t * 17 - sx * sy * 6,
                               (150, 150, 150), 2)
        c.arrow(cx, cy, cx, cy - 150, RED, 4, head=14)
        c.text(cx + 30, cy - 140, 'ön', 'b', 17, RED, anchor='lm')
    c.save(os.path.join(OUT, 'robot_turleri.png'))


def kinematik_baglantilar():
    """Eski kitabın Şekil 2'sinden ilk üç panel (pozdaki dördüncü panel 4. haftanın konusu)."""
    im = Image.open(os.path.join(OUT, 'eski', 'sekil_2.png')).convert('RGB')
    w, h = im.size
    # panel sınırları (orantılı): sol üst, sağ üst, sol alt
    sol_ust = im.crop((int(w * 0.0), int(h * 0.135), int(w * 0.41), int(h * 0.56)))
    sag_ust = im.crop((int(w * 0.59), int(h * 0.135), int(w * 1.0), int(h * 0.56)))
    sol_alt = im.crop((int(w * 0.0), int(h * 0.575), int(w * 0.41), int(h * 1.0)))
    pw, ph = sol_ust.size
    out = Image.new('RGB', (pw * 3, ph), 'white')
    for k, p in enumerate((sol_ust, sag_ust, sol_alt)):
        out.paste(p.resize((pw, ph)), (k * pw, 0))
    out.save(os.path.join(OUT, 'kinematik_baglantilar.png'))


def yaricaplar():
    c = Canvas(1300, 560)
    s = 520  # 1 m
    ox, oy = 300, 480
    c.line(40, oy, 620, oy, (200, 200, 200), 2)
    c.circle(ox, oy - 0.2 * s, 0.2 * s, fill=None, outline=BLUE_R, width=5)
    c.circle(ox, oy - 0.4 * s, 0.4 * s, fill=None, outline=ORANGE, width=9)
    c.circle(ox, oy - 0.4 * s, 0.4 * s, fill=None, outline=GREEN, width=3)
    robot_tri(c, ox, oy, 0, 20)
    c.text(ox, oy + 40, 'başlangıç: robot sağa bakıyor', 'i', 18, GRAY)
    rows = [('v = 0,1 m/s ve ω = 0,5 rad/s  →  R = 0,2 m', BLUE_R),
            ('v = 0,2 m/s ve ω = 0,5 rad/s  →  R = 0,4 m', ORANGE),
            ('v = 0,1 m/s ve ω = 0,25 rad/s  →  R = 0,4 m', GREEN)]
    for k, (label, col) in enumerate(rows):
        c.text(660, 110 + k * 56, label, 'b', 21, col, anchor='lm')
    c.text(660, 300, 'v iki katına çıkınca R iki katına çıkar.', 'r', 20, DARK, anchor='lm')
    c.text(660, 334, 'ω yarıya inince de R iki katına çıkar;', 'r', 20, DARK, anchor='lm')
    c.text(660, 368, 'turuncu ve yeşil çember aynı çemberdir.', 'r', 20, DARK, anchor='lm')
    c.save(os.path.join(OUT, 'yaricaplar.png'))


def plan_sekilleri():
    c = Canvas(1400, 460)
    titles = ['düz', 'kare', 'daire', 'sekiz']
    for k, t in enumerate(titles):
        cx = 175 + k * 350
        c.text(cx, 34, t, 'b', 24, TEAL)
        oy = 340
        if t == 'düz':
            c.arrow(cx - 100, oy, cx + 100, oy, BLUE_R, 5, head=18)
            robot_tri(c, cx - 100, oy, 0)
            c.text(cx, oy + 50, '1 bölüm: v, ω = 0', 'i', 18, GRAY)
        elif t == 'kare':
            a = 200
            x0, y0 = cx - a / 2, oy
            pts = [(x0, y0), (x0 + a, y0), (x0 + a, y0 - a), (x0, y0 - a), (x0, y0)]
            for p, q in zip(pts, pts[1:]):
                c.arrow(p[0], p[1], q[0], q[1], BLUE_R, 5, head=16)
            robot_tri(c, x0, y0, 0)
            c.text(cx, oy + 50, '4 × (düz git + yerinde 90° dön)', 'i', 18, GRAY)
        elif t == 'daire':
            R = 100
            c.circle(cx, oy - R, R, fill=None, outline=BLUE_R, width=5)
            robot_tri(c, cx, oy, 0)
            c.text(cx, oy + 50, '1 bölüm: v ve ω sabit', 'i', 18, GRAY)
        else:
            R = 58
            oy2 = oy - 105
            c.circle(cx, oy2 - R, R, fill=None, outline=BLUE_R, width=5)
            c.circle(cx, oy2 + R, R, fill=None, outline=ORANGE, width=5)
            robot_tri(c, cx, oy2, 0)
            c.text(cx + 95, oy2 - R, 'ω > 0', 'b', 18, BLUE_R, anchor='lm')
            c.text(cx + 95, oy2 + R, 'ω < 0', 'b', 18, ORANGE, anchor='lm')
            c.text(cx, oy + 50, 'sola daire + sağa daire', 'i', 18, GRAY)
    c.save(os.path.join(OUT, 'plan_sekilleri.png'))


def iz_oku(ad):
    rows = []
    for line in open(os.path.join(IZ, f'iz_{ad}.csv')):
        t, x, y, yaw = map(float, line.split(','))
        rows.append((x, y))
    return rows


def iz_grafikleri():
    """Üç şekil için ilk test (katsayı 1,0) ve ikinci test izleri, Gazebo dünya çerçevesinde."""
    c = Canvas(1500, 700)
    panels = [('kare', 'kare1', 'kare2', '0,75'), ('daire', 'daire1', 'daire3', '0,81'),
              ('sekiz', 'sekiz1', 'sekiz3', '0,81')]
    s = 215  # 1 m
    for k, (title, ilk, iki, katsayi) in enumerate(panels):
        x0 = 30 + k * 490
        c.text(x0 + 220, 30, title, 'b', 26, TEAL)
        a, b = iz_oku(ilk), iz_oku(iki)
        xs = [p[0] for p in a + b]
        ys = [p[1] for p in a + b]
        cx = (min(xs) + max(xs)) / 2
        cy = (min(ys) + max(ys)) / 2
        P = lambda x, y: (x0 + 220 + (x - cx) * s, 330 - (y - cy) * s)  # noqa: E731
        # 0,5 m'lik ızgara
        gx = math.floor((cx - 1.6) * 2) / 2
        while gx <= cx + 1.6:
            p1, p2 = P(gx, cy - 1.6), P(gx, cy + 1.6)
            if x0 <= p1[0] <= x0 + 440:
                c.line(p1[0], max(p2[1], 70), p1[0], min(p1[1], 600), (232, 232, 232), 2)
            gx += 0.5
        gy = math.floor((cy - 1.6) * 2) / 2
        while gy <= cy + 1.6:
            p1, p2 = P(cx - 1.6, gy), P(cx + 1.6, gy)
            if 70 <= p1[1] <= 600:
                c.line(max(p1[0], x0), p1[1], min(p2[0], x0 + 440), p1[1], (232, 232, 232), 2)
            gy += 0.5
        for pts, col, w in ((a, (215, 120, 60), 3), (b, BLUE_R, 4)):
            for p, q in zip(pts, pts[1:]):
                c.line(*P(*p), *P(*q), col, w)
        sx, sy = P(*a[0])
        robot_tri(c, sx, sy, 90, 14, color=(240, 240, 240))
        ex1, ey1 = P(*a[-1])
        ex2, ey2 = P(*b[-1])
        c.circle(ex1, ey1, 7, fill=(215, 120, 60), outline=DARK, width=2)
        c.circle(ex2, ey2, 7, fill=BLUE_R, outline=DARK, width=2)
        c.text(x0 + 220, 630, f'turuncu: katsayı 1,0   mavi: katsayı {katsayi}', 'r', 19, DARK)
    c.text(750, 675, 'Izgara 0,5 m. Beyaz üçgen başlangıç, noktalar bitiş konumudur.', 'i', 18, GRAY)
    c.save(os.path.join(OUT, 'iz_karsilastirma.png'))


def terminaller():
    terminal(os.path.join(OUT, 'joint_states.png'), 'ros2 topic echo /joint_states --once', [
        'name:',
        '- left_wheel_joint',
        '- right_wheel_joint',
        'position:',
        '- 20.335705884731894',
        '- 25.353705878472606',
        'velocity:',
        ('- 1.3529411774771047', (255, 189, 46)),
        ('- 3.352941175475337', (255, 189, 46))], width=760, size=19)
    log = [line.split(']: ', 1)[1].strip() for line in open(os.path.join(IZ, 'log_kare2.txt'))
           if 'sekil_surucu]' in line]
    kisa = []
    for line in log[:3] + ['...'] + log[-2:]:
        kisa.append(line.replace(', sol teker', ',\n    sol teker'))
    rows = []
    for line in kisa:
        rows.extend(line.split('\n'))
    terminal(os.path.join(OUT, 'sekil_surucu.png'),
             'ros2 run deneyap_ugv sekil_surucu --ros-args -p sekil:=kare -p donus_katsayisi:=0.75 ...',
             rows, width=1060, size=17)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    turler()
    kinematik_baglantilar()
    yaricaplar()
    plan_sekilleri()
    iz_grafikleri()
    terminaller()
    print(sorted(os.listdir(OUT)))
