"""Hafta 1 revizyonunun yeni şekilleri: ekran görüntüsü kırpmaları ve ros2 run / launch eşleme çizimi."""

import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cizim import Canvas, DARK, GRAY, ORANGE, TEAL, terminal  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEL = os.path.join(ROOT, 'arac', 'analiz', 'gelistirmeler_gorselleri')
OUT = os.path.join(ROOT, 'sekiller', 'h1')


def crop(src, dst, box=None):
    im = Image.open(os.path.join(GEL, src)).convert('RGB')
    if box:
        im = im.crop(box)
    im.save(os.path.join(OUT, dst))


def run_launch():
    c = Canvas(1340, 560)
    rows = [
        (60, 'ros2 run  →  tek bir düğüm',
         ['ros2 run', 'deneyap_ugv', 'durum_yayinci'],
         ('setup.py', "entry_points satırı:\ndurum_yayinci =\ndeneyap_ugv.durum_yayinci:main"),
         ('deneyap_ugv/\ndurum_yayinci.py', 'main() fonksiyonu çalışır'),
         ('/durum_yayinci', 'çalışan tek düğüm')),
        (330, 'ros2 launch  →  bir dosyadaki bütün düğümler',
         ['ros2 launch', 'ugv_simulation', 'sim.launch.py'],
         ('ugv_simulation paketi', 'launch/ klasöründeki\nsim.launch.py dosyası'),
         ('Node(...) satırları', 'her satır bir düğümü\nayarlarıyla tanımlar'),
         ('gz_bridge,\nmode_manager_node ...', 'birlikte çalışan\ndüğümler')),
    ]
    for y, label, cmd, b1, b2, b3 in rows:
        c.text(10, y - 40, label, 'b', 26, TEAL, anchor='lm')
        # komut kutusu: koyu zemin, üç parça
        c.rect(10, y, 290, 160, fill=(37, 37, 38), outline=(37, 37, 38), radius=10)
        c.text(155, y + 38, cmd[0], 'm', 24, (230, 230, 230))
        c.text(155, y + 80, cmd[1], 'm', 24, (110, 210, 240))
        c.text(155, y + 122, cmd[2], 'm', 24, (255, 189, 46))
        x = 340
        for k, (title, sub) in enumerate([b1, b2, b3]):
            c.arrow(x - 36, y + 80, x - 4, y + 80)
            c.node(x, y, 300, 160, title, sub, size=22)
            x += 333
    c.save(os.path.join(OUT, 'run_launch_esleme.png'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    crop('image3.png', 'gazebo_dunya.png', (0, 50, 1515, 1052))
    crop('image8.png', 'gazebo_robot_pist.png')
    terminal(os.path.join(OUT, 'node_list.png'), 'ros2 node list', [
        '/ekf_filter_node', '/gz_bridge', '/launch_ros_26453', '/line_follower_node', '/line_sensor_sim',
        '/map_manager_node', '/mode_manager_node', '/robot_pose_node', '/robot_state_publisher',
        '/rosbridge_websocket', '/slam_toolbox', '/transform_listener_impl_5ba938f477c0',
        '/transform_listener_impl_63743c77d590'], width=760, size=21)
    # rqt_graph.png: arac/rqt_graf.py ile simülasyondan çizildi (rqt_graph'ın kendi DOT üreticisi)
    crop('image6.png', 'rviz_lidar_odom.png')
    crop('image7.png', 'web_arayuzu.png', (0, 0, 1838, 959))
    run_launch()
    print(sorted(os.listdir(OUT)))
