import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class DurumYayinci(Node):
    """Belirli araliklarla /deneyap/durum topic'ine bir metin mesaji yayinlar."""

    def __init__(self):
        super().__init__('durum_yayinci')
        # Parametreler ve varsayilan degerleri
        self.declare_parameter('grup_adi', 'Deneyap')
        self.declare_parameter('periyot', 1.0)
        # periyot yalnizca burada, dugum baslarken bir kez okunur
        periyot = self.get_parameter('periyot').value

        self.yayinci = self.create_publisher(String, '/deneyap/durum', 10)
        self.zamanlayici = self.create_timer(periyot, self.zamanlayici_calisti)
        self.sayac = 0
        self.get_logger().info(f'Durum yayinci basladi. Periyot: {periyot} s')

    def zamanlayici_calisti(self):
        self.sayac += 1
        # grup_adi her mesajda yeniden okunur, bu yuzden degisiklik hemen gorunur
        grup_adi = self.get_parameter('grup_adi').value
        mesaj = String()
        mesaj.data = f'Grup {grup_adi} cevrimici. Mesaj no: {self.sayac}'
        self.yayinci.publish(mesaj)
        self.get_logger().info(f'Yayinlandi: {mesaj.data}')


def main(args=None):
    rclpy.init(args=args)
    dugum = DurumYayinci()
    try:
        rclpy.spin(dugum)
    except KeyboardInterrupt:
        pass
    finally:
        dugum.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
