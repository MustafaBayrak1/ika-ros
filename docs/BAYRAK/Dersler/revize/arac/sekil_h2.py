"""Hafta 2 şekilleri: sensör çerçeveleri, TF ağacı, Gazebo–map karşılaştırması, terminal çıktıları.

Ölçüler ugv-ros'un src/ugv_description/config/robot.yaml dosyasından alınmıştır.
Terminal çıktıları simülasyonda (ROS_DOMAIN_ID 42) alınmış gerçek çıktılardır.
"""

import math
import os
import shutil
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cizim import Canvas, DARK, GRAY, GREEN, ORANGE, RED, TEAL, terminal  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'sekiller', 'h2')
BLUE_R = (68, 114, 196)
ZBLUE = (40, 90, 220)


def axis(c, x, y, ang, length, color, label=None, width=6, size=20):
    """ang derece, matematik yönü (0 = sağ, 90 = yukarı)."""
    x2 = x + length * math.cos(math.radians(ang))
    y2 = y - length * math.sin(math.radians(ang))
    c.arrow(x, y, x2, y2, color, width, head=18)
    if label:
        c.text(x2 + 16 * math.cos(math.radians(ang)), y2 - 16 * math.sin(math.radians(ang)) - 2, label, 'b', size,
               color)


def robot_tri(c, x, y, ang, size=34):
    """Eski kitaptaki gibi mavi üçgen robot ve kırmızı yön oku."""
    a = math.radians(ang)
    pts = []
    for da, r in ((0, size * 1.3), (140, size), (-140, size)):
        pts.append((x + r * math.cos(a + math.radians(da)), y - r * math.sin(a + math.radians(da))))
    c.polygon(pts, fill=BLUE_R, outline=DARK, width=2)
    c.arrow(x, y, x + size * 1.6 * math.cos(a), y - size * 1.6 * math.sin(a), RED, 4, head=14)
    c.circle(x, y, 4, fill=DARK, outline=None, width=0)


def sensor_cerceveleri():
    c = Canvas(1400, 640)
    # --- yandan görünüş: x ileri (sağ), z yukarı
    s = 2000
    ox, oy = 260, 440
    P = lambda x, z: (ox + x * s, oy - z * s)  # noqa: E731
    c.text(330, 30, 'Yandan görünüş', 'b', 26, TEAL)
    gx = P(0, -0.0425)[1]
    c.line(40, gx, 640, gx, GRAY, 3)
    c.text(60, gx + 22, 'zemin', 'i', 18, GRAY, anchor='lm')
    x1, z1 = P(-0.07, 0.055)
    x2, z2 = P(0.12, -0.015)
    c.rect(x1, z1, x2 - x1, z2 - z1, fill=(225, 228, 232), outline=(150, 155, 160), width=3, radius=6)
    m1, m2 = P(0.0, 0.10), P(0.02, 0.055)
    c.rect(m1[0], m1[1], m2[0] - m1[0], m2[1] - m1[1], fill=(150, 155, 160), outline=(120, 125, 130), width=2,
           radius=2)
    c.circle(*P(0, 0), 0.0425 * s, fill=(60, 60, 60), outline=DARK, width=3)
    c.circle(*P(0.11, -0.0275), 0.015 * s, fill=(90, 90, 90), outline=DARK, width=2)
    lx, lz = P(-0.025, 0.14)
    c.rect(lx, lz, 0.07 * s, 0.04 * s, fill=(70, 110, 210), outline=DARK, width=3, radius=8)
    sx, sz = P(0.10, -0.018)
    c.rect(sx, sz, 0.04 * s, 0.012 * s, fill=(30, 30, 30), outline=DARK, width=2, radius=3)
    # çerçeveler
    bx, bz = P(0, 0)
    axis(c, bx, bz, 0, 110, RED, 'x')
    axis(c, bx, bz, 90, 80, ZBLUE, None)
    c.circle(bx, bz, 7, fill=(255, 255, 255), outline=DARK, width=3)
    c.text(bx, bz + 128, 'base_link', 'm', 21, DARK)
    c.text(bx, bz + 154, 'iki tekerleğin ortası', 'i', 17, GRAY)
    lx0, lz0 = P(0.01, 0.12)
    axis(c, lx0, lz0, 180, 110, RED, 'x')
    c.circle(lx0, lz0, 7, fill=(255, 255, 255), outline=DARK, width=3)
    c.text(lx0 + 90, lz0 - 14, 'lidar_link', 'm', 21, DARK, anchor='lm')
    c.text(lx0 + 90, lz0 + 14, '12 cm yukarıda, 180° dönük', 'i', 17, GRAY, anchor='lm')
    ix, iz = P(0.0, 0.04)
    c.circle(ix + 30, iz, 5, fill=ZBLUE, outline=None, width=0)
    c.line(ix + 36, iz, ix + 250, iz, GRAY, 2)
    c.text(ix + 258, iz - 12, 'imu_link', 'm', 19, DARK, anchor='lm')
    c.text(ix + 258, iz + 13, 'ters takılı (z aşağı)', 'i', 17, GRAY, anchor='lm')
    sx0, sz0 = P(0.12, -0.025)
    c.circle(sx0, sz0, 6, fill=(255, 255, 255), outline=DARK, width=3)
    c.text(sx0 + 20, sz0 + 50, 'line_sensor_link', 'm', 19, DARK)
    c.text(sx0 + 20, sz0 + 74, '12 cm önde, zemine yakın', 'i', 17, GRAY)

    # --- üstten görünüş: x ileri (sağ), y sol (yukarı)
    s2 = 1900
    ux, uy = 1000, 320
    Q = lambda x, y: (ux + x * s2, uy - y * s2)  # noqa: E731
    c.text(1030, 30, 'Üstten görünüş', 'b', 26, TEAL)
    a1, b1 = Q(-0.07, 0.115)
    a2, b2 = Q(0.12, -0.115)
    c.rect(a1, b1, a2 - a1, b2 - b1, fill=(225, 228, 232), outline=(150, 155, 160), width=3, radius=8)
    for side in (1, -1):
        w1, w2 = Q(-0.0425, side * 0.085 + 0.019), Q(0.0425, side * 0.085 - 0.019)
        c.rect(w1[0], w1[1], w2[0] - w1[0], w2[1] - w1[1], fill=(60, 60, 60), outline=DARK, width=2, radius=6)
    c.circle(*Q(0.01, 0), 0.035 * s2, fill=(70, 110, 210), outline=DARK, width=3)
    f1, f2 = Q(0.11, 0.045), Q(0.13, -0.045)
    c.rect(f1[0], f1[1], f2[0] - f1[0], f2[1] - f1[1], fill=(30, 30, 30), outline=DARK, width=2, radius=3)
    qx, qy = Q(0, 0)
    lqx, lqy = Q(0.01, 0)
    axis(c, lqx, lqy, 180, 100, (210, 110, 110), None, width=4)
    c.text(lqx - 108, lqy - 22, 'lidarın x ekseni', 'i', 17, (200, 90, 90), anchor='rm')
    axis(c, qx, qy, 0, 150, RED, None)
    c.text(qx + 168, qy, 'x (ileri)', 'b', 19, RED, anchor='lm')
    axis(c, qx, qy, 90, 110, GREEN, None)
    c.text(qx - 12, qy - 100, 'y (sol)', 'b', 19, GREEN, anchor='rm')
    c.text(Q(0.12, 0)[0], Q(0, -0.075)[1] + 30, 'çizgi sensörü', 'i', 17, GRAY, anchor='mm')
    c.text(1030, 600, 'Ölçüler robot.yaml dosyasından; çizim ölçeklidir.', 'i', 17, GRAY)
    c.save(os.path.join(OUT, 'sensor_cerceveleri.png'))


def tf_agaci():
    c = Canvas(1340, 700)
    def box(x, y, w, h, t, sub=None):  # noqa: E306
        c.node(x, y, w, h, t, sub, size=22)
    box(80, 30, 260, 80, 'map', 'haritaya sabit')
    box(80, 210, 260, 80, 'odom', 'yerel başlangıç')
    box(80, 390, 260, 80, 'base_link', 'robotun gövdesi')
    c.arrow(210, 110, 210, 206)
    c.arrow(210, 290, 210, 386)
    c.text(250, 160, 'slam_toolbox yayınlar: haritaya göre düzeltme (6. hafta)', 'r', 20, ORANGE, anchor='lm')
    c.text(250, 340, 'ekf_filter_node yayınlar: tekerlek + IMU ile tahmin (4. hafta)', 'r', 20, ORANGE, anchor='lm')
    kids = [('lidar_link', 'lidar'), ('imu_link', 'IMU'), ('line_sensor_link', 'çizgi sensörü'),
            ('left/right_\nwheel_link', 'tekerlekler'), ('base_footprint', 'zemindeki iz')]
    x = 30
    w = 236
    for name, sub in kids:
        c.arrow(210, 470, x + w / 2, 576)
        box(x, 580, w, 92, name, sub)
        x += w + 20
    c.text(400, 410, 'robot_state_publisher yayınlar:', 'r', 20, ORANGE, anchor='lm')
    c.text(400, 438, 'sensörlerin sabit montaj yerleri (robot.yaml)', 'r', 20, ORANGE, anchor='lm')
    c.save(os.path.join(OUT, 'tf_agaci.png'))


def gazebo_map():
    c = Canvas(1300, 640)
    def panel(x0, title, origin, start, end, ang, labels, axes_names):  # noqa: E306
        size = 560
        c.text(x0 + size / 2, 30, title, 'b', 26, TEAL)
        cell = 140  # 1 m
        top = 70
        for k in range(5):
            c.line(x0 + k * cell, top, x0 + k * cell, top + 4 * cell, (215, 215, 215), 2)
            c.line(x0, top + k * cell, x0 + 4 * cell, top + k * cell, (215, 215, 215), 2)
        ox, oy = x0 + origin[0] * cell, top + (4 - origin[1]) * cell
        axis(c, ox, oy, 0, 120, RED, axes_names[0], size=19)
        axis(c, ox, oy, 90, 120, GREEN, axes_names[1], size=19)
        c.circle(ox, oy, 6, fill=DARK, outline=None, width=0)
        sx, sy = x0 + start[0] * cell, top + (4 - start[1]) * cell
        ex, ey = x0 + end[0] * cell, top + (4 - end[1]) * cell
        for k in range(12):
            a, b = k / 12, (k + 0.5) / 12
            c.line(sx + (ex - sx) * a, sy + (ey - sy) * a, sx + (ex - sx) * b, sy + (ey - sy) * b, BLUE_R, 3)
        robot_tri(c, sx, sy, ang, size=30)
        robot_tri(c, ex, ey, ang, size=30)
        c.text(sx + labels[0][1], sy + labels[0][2], labels[0][0], 'b', 19, DARK)
        c.text(ex + labels[1][1], ey + labels[1][2], labels[1][0], 'b', 19, DARK)
    panel(40, 'Gazebo dünya çerçevesi', (3, 3), (2, 2), (2, 3), 90,
          [('başlangıç (−1; −1; 90°)', 0, 58), ('bitiş (−1; 0; 90°)', -20, -62)], ('x', 'y'))
    panel(700, 'map çerçevesi', (0.5, 2), (0.5, 2), (1.5, 2), 0,
          [('başlangıç (0; 0; 0°)', 30, 52), ('bitiş (1; 0; 0°)', 30, -52)], ('x', 'y'))
    c.text(650, 620, 'Robot aynı hareketi yaptı: Gazebo\'da +y yönünde, map\'te +x yönünde 1 m ilerledi.', 'i', 19,
           GRAY)
    c.save(os.path.join(OUT, 'gazebo_map.png'))


def gorev_haritasi():
    c = Canvas(1100, 750)
    cell = 200  # 1 m
    x0, y0 = 170, 600  # (0, 0) noktası; x -0.5..4, y -0.5..2.5
    X = lambda x: x0 + x * cell  # noqa: E731
    Y = lambda y: y0 - y * cell  # noqa: E731
    for k in range(-1, 9):
        xx = X(k / 2)
        c.line(xx, Y(-0.5), xx, Y(2.5), (225, 225, 225) if k % 2 else (190, 190, 190), 2)
    for k in range(-1, 6):
        yy = Y(k / 2)
        c.line(X(-0.5), yy, X(4), yy, (225, 225, 225) if k % 2 else (190, 190, 190), 2)
    for k in range(0, 5):
        c.text(X(k), Y(-0.5) + 26, str(k), 'r', 20, GRAY)
    for k in range(0, 3):
        c.text(X(-0.5) - 24, Y(k), str(k), 'r', 20, GRAY)
    c.text(X(4) + 14, Y(-0.5) + 26, 'x (m)', 'b', 20, RED, anchor='lm')
    c.text(X(-0.5) + 4, Y(2.5) - 22, 'y (m)', 'b', 20, GREEN, anchor='lm')
    c.rect(X(1.5), Y(0.5), cell, cell, fill=(190, 190, 190), outline=(120, 120, 120), width=3, radius=4)
    c.text(X(2), Y(0), 'engel', 'b', 20, (80, 80, 80))
    path = [(0, 0), (1, 0), (1, 1), (2, 1)]
    for (a, b), (e, f) in zip(path, path[1:]):
        for k in range(10):
            u, v = k / 10, (k + 0.5) / 10
            c.line(X(a + (e - a) * u), Y(b + (f - b) * u), X(a + (e - a) * v), Y(b + (f - b) * v), BLUE_R, 4)
    robot_tri(c, X(0), Y(0), 0, 30)
    robot_tri(c, X(1), Y(0), 90, 30)
    robot_tri(c, X(1), Y(1), 0, 30)
    robot_tri(c, X(2), Y(1), 0, 30)
    c.text(X(0), Y(0) + 50, 'P0 (0; 0; 0°)', 'b', 19, DARK)
    c.text(X(1) + 10, Y(0) + 50, 'P1 (1; 0; 0°) → P2 (1; 0; 90°)', 'b', 19, DARK, anchor='lm')
    c.text(X(1) - 30, Y(1) - 52, 'P3 (1; 1; 90°) → P4 (1; 1; 0°)', 'b', 19, DARK, anchor='rm')
    c.text(X(2) + 20, Y(1) + 48, 'Hedef P5 (2; 1; 0°)', 'b', 19, DARK, anchor='lm')
    c.polygon([(X(1) + 14 * math.cos(math.radians(90 + 72 * k)) * (1 if k % 2 == 0 else 1),
                Y(2) - 14 * math.sin(math.radians(90 + 72 * k))) for k in (0, 2, 4, 1, 3)],
              fill=(240, 180, 0), outline=DARK, width=2)
    c.text(X(1) + 26, Y(2), 'Q: P3 pozunda robotun 1 m önündeki nokta', 'i', 18, GRAY, anchor='lm')
    c.save(os.path.join(OUT, 'gorev_haritasi.png'))


def terminaller():
    terminal(os.path.join(OUT, 'tf2_echo.png'), 'ros2 run tf2_ros tf2_echo map base_link', [
        'At time 142.700000000',
        '- Translation: [0.998, -0.001, 0.043]',
        '- Rotation: in Quaternion (xyzw) [0.000, 0.000, 0.786, 0.618]',
        '- Rotation: in RPY (radian) [0.000, -0.000, 1.810]',
        ('- Rotation: in RPY (degree) [0.000, -0.000, 103.707]', (255, 189, 46)),
        '- Matrix:',
        ' -0.237 -0.972  0.000  0.998',
        '  0.972 -0.237  0.000 -0.001',
        '  0.000  0.000  1.000  0.043',
        '  0.000  0.000  0.000  1.000'], width=900, size=19)
    terminal(os.path.join(OUT, 'tf2_echo_lidar.png'), 'ros2 run tf2_ros tf2_echo base_link lidar_link', [
        'At time 0.0',
        '- Translation: [0.010, 0.000, 0.120]',
        '- Rotation: in Quaternion (xyzw) [0.000, 0.000, 1.000, 0.009]',
        '- Rotation: in RPY (radian) [0.000, -0.000, 3.124]',
        ('- Rotation: in RPY (degree) [0.000, -0.000, 178.992]', (255, 189, 46))], width=900, size=19)
    terminal(os.path.join(OUT, 'poz_izleyici.png'), 'ros2 run deneyap_ugv poz_izleyici', [
        '[INFO] [poz_izleyici]: /ugv/robot_pose dinleniyor...',
        '[INFO] [poz_izleyici]: Poz (map): x = 0.00 m, y = 0.00 m, teta = 0 derece',
        '[INFO] [poz_izleyici]: Poz (map): x = 1.00 m, y = -0.00 m, teta = 0 derece',
        '[INFO] [poz_izleyici]: Poz (map): x = 1.00 m, y = -0.00 m, teta = 104 derece'], width=900, size=19)
    terminal(os.path.join(OUT, 'nokta_gosterici.png'),
             'ros2 run deneyap_ugv nokta_gosterici --ros-args -p ileri:=1.0 -p sola:=0.5', [
                 "[INFO] [nokta_gosterici]: Nokta /deneyap/nokta topic'ine yayinlaniyor...",
                 '[INFO] [nokta_gosterici]: Nokta (map): x = 0.64 m, y = 1.02 m',
                 '[INFO] [nokta_gosterici]: Nokta (map): x = 0.64 m, y = 1.02 m'], width=900, size=19)


def view_frames():
    # view_frames'in .gv çıktısında bağlantı etiketleri yayın sıklığına kısaltıldı
    # (arac/analiz/view_frames_h2.gv), konteynerde dot ile çizildi.
    src = '/tmp/claude-1000/vf/frames2.png'
    if os.path.exists(src):
        shutil.copy(src, os.path.join(OUT, 'view_frames.png'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    sensor_cerceveleri()
    tf_agaci()
    gazebo_map()
    gorev_haritasi()
    terminaller()
    view_frames()
    print(sorted(os.listdir(OUT)))
