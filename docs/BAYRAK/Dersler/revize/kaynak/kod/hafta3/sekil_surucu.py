import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class SekilSurucu(Node):
    """Robota düz, kare, daire ya da sekiz çizdiren hız planını uygular."""

    def __init__(self):
        super().__init__('sekil_surucu')
        self.declare_parameter('sekil', 'kare')       # duz, kare, daire, sekiz
        self.declare_parameter('hiz', 0.15)           # doğrusal hız v (m/s)
        self.declare_parameter('kenar', 1.0)          # düz ve kare için kenar (m)
        self.declare_parameter('yaricap', 0.5)        # daire ve sekiz için yarıçap (m)
        self.declare_parameter('donus_hizi', 0.5)     # yerinde dönüş hızı (rad/s)
        self.declare_parameter('donus_katsayisi', 1.0)  # bütün açısal hızların çarpanı
        self.declare_parameter('teker_arasi', 0.17)   # L, robot.yaml'daki wheel_separation (m)

        self.plan = self.plan_hazirla()
        self.sira = 0
        self.bolum_baslangici = None
        self.yayinci = self.create_publisher(Twist, '/cmd_vel/teleop', 10)
        self.zamanlayici = self.create_timer(0.1, self.zamanlayici_calisti)

    def plan_hazirla(self):
        """Şekli (v, w, süre, açıklama) bölümlerinin listesine çevirir."""
        sekil = self.get_parameter('sekil').value
        v = self.get_parameter('hiz').value
        kenar = self.get_parameter('kenar').value
        r = self.get_parameter('yaricap').value
        w_don = self.get_parameter('donus_hizi').value
        k = self.get_parameter('donus_katsayisi').value

        duz = (v, 0.0, kenar / v, 'düz git')
        sola_don = (0.0, k * w_don, (math.pi / 2) / w_don, 'yerinde 90 derece sola dön')
        tur = 2 * math.pi * r / v  # bir tam çemberin süresi

        if sekil == 'duz':
            plan = [duz]
        elif sekil == 'kare':
            plan = [duz, sola_don] * 4
        elif sekil == 'daire':
            plan = [(v, k * v / r, tur, 'sola daire')]
        elif sekil == 'sekiz':
            plan = [(v, k * v / r, tur, 'sola daire'), (v, -k * v / r, tur, 'sağa daire')]
        else:
            self.get_logger().error(f'Bilinmeyen sekil: {sekil}')
            plan = []
        return plan + [(0.0, 0.0, 1.0, 'dur')]

    def zamanlayici_calisti(self):
        if self.sira >= len(self.plan):
            return
        simdi = self.get_clock().now()
        if self.bolum_baslangici is None:
            self.bolum_baslangici = simdi
            self.bolumu_yazdir()
        v, w, sure, _ = self.plan[self.sira]
        gecen = (simdi - self.bolum_baslangici).nanoseconds / 1e9
        if gecen >= sure:
            # Bölüm bitti: sıradaki bölüme geç
            self.sira += 1
            self.bolum_baslangici = None
            if self.sira >= len(self.plan):
                self.yayinci.publish(Twist())  # son kez sıfır hız
                self.get_logger().info('Sekil tamamlandi. Ctrl+C ile kapatabilirsiniz.')
            return
        komut = Twist()
        komut.linear.x = v
        komut.angular.z = w
        self.yayinci.publish(komut)

    def bolumu_yazdir(self):
        v, w, sure, aciklama = self.plan[self.sira]
        L = self.get_parameter('teker_arasi').value
        sol = v - w * L / 2
        sag = v + w * L / 2
        self.get_logger().info(
            f'Bolum {self.sira + 1}/{len(self.plan)}: {aciklama}, v = {v:.2f} m/s, '
            f'w = {w:.2f} rad/s, sure = {sure:.1f} s, sol teker = {sol:.3f} m/s, '
            f'sag teker = {sag:.3f} m/s')


def main(args=None):
    rclpy.init(args=args)
    dugum = SekilSurucu()
    try:
        rclpy.spin(dugum)
    except KeyboardInterrupt:
        pass
    finally:
        dugum.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
