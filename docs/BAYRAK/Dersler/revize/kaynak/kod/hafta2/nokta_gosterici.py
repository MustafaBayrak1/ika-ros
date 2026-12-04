import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PointStamped, PoseStamped


class NoktaGosterici(Node):
    """Robot çerçevesinde verilen bir noktayı dünya çerçevesine çevirip yayınlar."""

    def __init__(self):
        super().__init__('nokta_gosterici')
        # Noktanın robot çerçevesindeki yeri: ileri (+x_R) ve sola (+y_R), metre
        self.declare_parameter('ileri', 1.0)
        self.declare_parameter('sola', 0.0)
        self.abone = self.create_subscription(
            PoseStamped, '/ugv/robot_pose', self.poz_geldi, 10)
        self.yayinci = self.create_publisher(PointStamped, '/deneyap/nokta', 10)
        self.zamanlayici = self.create_timer(1.0, self.yazdir)
        self.son_nokta = None
        self.get_logger().info('Nokta /deneyap/nokta topic\'ine yayinlaniyor...')

    def poz_geldi(self, mesaj):
        # Robotun dünya çerçevesindeki pozu (x0, y0, teta)
        x0 = mesaj.pose.position.x
        y0 = mesaj.pose.position.y
        q = mesaj.pose.orientation
        teta = math.atan2(2 * q.w * q.z, 1 - 2 * q.z * q.z)  # radyan

        # Noktanın robot çerçevesindeki koordinatları
        xr = self.get_parameter('ileri').value
        yr = self.get_parameter('sola').value

        # Önce teta kadar döndür, sonra robotun konumunu ekle
        xw = x0 + xr * math.cos(teta) - yr * math.sin(teta)
        yw = y0 + xr * math.sin(teta) + yr * math.cos(teta)

        nokta = PointStamped()
        nokta.header = mesaj.header  # aynı çerçeve (map ya da odom) ve zaman
        nokta.point.x = xw
        nokta.point.y = yw
        self.yayinci.publish(nokta)
        self.son_nokta = nokta

    def yazdir(self):
        if self.son_nokta is None:
            return
        n = self.son_nokta
        self.get_logger().info(
            f'Nokta ({n.header.frame_id}): x = {n.point.x:.2f} m, y = {n.point.y:.2f} m')


def main(args=None):
    rclpy.init(args=args)
    dugum = NoktaGosterici()
    try:
        rclpy.spin(dugum)
    except KeyboardInterrupt:
        pass
    finally:
        dugum.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
