import rclpy
from rclpy.node import Node
from ugv_interfaces.msg import LineState


class CizgiIzleyici(Node):
    """Robotun /line/state topic'ini dinler, sensor dizisini ekrana yazar."""

    def __init__(self):
        super().__init__('cizgi_izleyici')
        self.abone = self.create_subscription(
            LineState, '/line/state', self.mesaj_geldi, 10)
        self.onceki_gorunum = ''
        self.get_logger().info('/line/state dinleniyor...')

    def mesaj_geldi(self, mesaj):
        # Her sensoru bir karaktere cevir: cizgiyi goren '#', gormeyen '.'
        gorunum = ''
        for sensor in mesaj.sensors:
            if sensor:
                gorunum += '#'
            else:
                gorunum += '.'
        # Ayni goruntuyu tekrar tekrar yazmamak icin yalnizca degisince yaz
        if gorunum != self.onceki_gorunum:
            self.get_logger().info(
                f'Sensorler: [{gorunum}]  cizgi var mi: {mesaj.detected}')
            self.onceki_gorunum = gorunum


def main(args=None):
    rclpy.init(args=args)
    dugum = CizgiIzleyici()
    try:
        rclpy.spin(dugum)
    except KeyboardInterrupt:
        pass
    finally:
        dugum.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
