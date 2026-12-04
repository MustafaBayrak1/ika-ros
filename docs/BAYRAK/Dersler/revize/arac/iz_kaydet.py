"""Test aracı (kitapta yok): Gazebo'daki gerçek robot pozunu kaydeder.

Konteynerde çalışır. Önce şu köprü başlatılmalıdır:
  ros2 run ros_gz_bridge parameter_bridge \
      /world/office/dynamic_pose/info@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V \
      --ros-args -r /world/office/dynamic_pose/info:=/gercek_poz
Kullanım: python3 iz_kaydet.py <çıktı.csv> <süre_s>
İlk dönüşüm 'ugv' modelinin dünya pozudur.
"""
import math
import signal
import sys
import time

import rclpy
from rclpy.node import Node
from tf2_msgs.msg import TFMessage

rclpy.init()
signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
n = Node('iz_kaydet')
satirlar = []


def geldi(m):
    if not m.transforms:
        return
    t = m.transforms[0].transform
    q = t.rotation
    yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
    satirlar.append((time.time(), t.translation.x, t.translation.y, yaw))


n.create_subscription(TFMessage, '/gercek_poz', geldi, 50)
son = time.time() + float(sys.argv[2])
try:
    while time.time() < son:
        rclpy.spin_once(n, timeout_sec=0.05)
except KeyboardInterrupt:
    pass
with open(sys.argv[1], 'w') as f:
    for s in satirlar[::5]:
        f.write('%.3f,%.4f,%.4f,%.4f\n' % s)
print(len(satirlar), 'örnek')
