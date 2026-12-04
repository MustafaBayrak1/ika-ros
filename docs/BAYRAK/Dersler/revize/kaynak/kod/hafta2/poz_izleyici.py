import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped


def yonelim_derece(q):
    """Yönelimi (quaternion) 0 ile 359 arasında, tam sayı derece cinsinden açıya çevirir."""
    teta = math.atan2(2 * q.w * q.z, 1 - 2 * q.z * q.z)  # radyan, -pi ile pi arası
    return round(math.degrees(teta)) % 360


class PozIzleyici(Node):
    """Robotun pozunu /ugv/robot_pose topic'inden okur, saniyede bir ekrana yazar."""

    def __init__(self):
        super().__init__('poz_izleyici')
        self.abone = self.create_subscription(
            PoseStamped, '/ugv/robot_pose', self.poz_geldi, 10)
        self.zamanlayici = self.create_timer(1.0, self.yazdir)
        self.son_poz = None
        self.get_logger().info('/ugv/robot_pose dinleniyor...')

    def poz_geldi(self, mesaj):
        # Mesajlar saniyede 10 kez gelir; yalnızca son mesaj saklanır
        self.son_poz = mesaj

    def yazdir(self):
        if self.son_poz is None:
            return
        p = self.son_poz.pose.position
        teta = yonelim_derece(self.son_poz.pose.orientation)
        cerceve = self.son_poz.header.frame_id
        self.get_logger().info(
            f'Poz ({cerceve}): x = {p.x:.2f} m, y = {p.y:.2f} m, teta = {teta} derece')


def main(args=None):
    rclpy.init(args=args)
    dugum = PozIzleyici()
    try:
        rclpy.spin(dugum)
    except KeyboardInterrupt:
        pass
    finally:
        dugum.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
