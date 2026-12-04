"""Hafta 1 metnine (kaynak/hafta1.txt) revizyon düzeltmelerini uygular.

Her düzeltme (eski, yeni) çiftidir; eski metin dosyada tam olarak bir kez bulunmalıdır.
Betik, kaynak/hafta1_orijinal.txt'den (Copy of'un birebir çevirisi) yeniden üretir:
    python3 arac/revize_h1.py
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'kaynak', 'hafta1_orijinal.txt')
DST = os.path.join(ROOT, 'kaynak', 'hafta1.txt')

EDITS = []


def edit(old, new):
    EDITS.append((old, new))


# --- Tablo 1.2: Hafta 2'de de düğüm yazılıyor
edit("| Paket ve Python düğümü | 3, 4, 5 ve 10. haftalar: Kendi düğümlerinizi yazmak |",
     "| Paket ve Python düğümü | 2, 3, 4, 5 ve 10. haftalar: Kendi düğümlerinizi yazmak |")

# --- Tablo 1.5 önündeki fazladan "Derece" satırı
edit("**Derece**\n\n@table Tablo #t5", "@table Tablo #t5")

# --- Şekil 1.6 ile Tablo 1.7 açıklamaları birbirine karışmıştı; UGV örnekleri açıklandı
edit("""@fig sekiller/h1/orijinal/sekil_1_6.png | Şekil #s6 — Servisin istek–yanıt ve aksiyonun hedef–geri bildirim–sonuç iletişimiTablo #t7 — Topic, servis ve aksiyonun karşılaştırılması | 6.0

@table  | 2100,2500,2500,2600
| Özellik | Topic | Servis | Aksiyon |
| İletişim biçimi | Sürekli yayın | Tek istek, tek yanıt | Hedef, geri bildirimler, sonuç |
| Ne zaman kullanılır? | Sürekli değişen veri | Hemen biten işler | Uzun süren, iptal edilebilir görevler |
| UGV örneği | `/scan`, `/cmd_vel/teleop` | `/ugv/set_mode`, `/ugv/estop` | `navigate_to_pose` (Nav2) |
@endtable

**Not**
""", """@fig sekiller/h1/orijinal/sekil_1_6.png | Şekil #s6 — Servisin istek–yanıt ve aksiyonun hedef–geri bildirim–sonuç iletişimi | 6.0

Üç iletişim biçimini UGV robotundaki örnekleriyle karşılaştırmak, hangisinin ne zaman kullanıldığını akılda tutmayı kolaylaştırır. `/cmd_vel/teleop` topic'ine hız komutu, robot sürüldüğü sürece saniyede birkaç kez gönderilir; komutun bir yanıtı yoktur. `/ugv/set_mode` servisi ise bir kez çağrılır ve "mod değişti" ya da "değişmedi" yanıtıyla biter. `navigate_to_pose` aksiyonu robot hedefe gidene kadar sürer; bu sırada kalan mesafe bildirilir ve görev yarıda iptal edilebilir.

@table Tablo #t7 — Topic, servis ve aksiyonun karşılaştırılması | 2100,2500,2500,2600
| Özellik | Topic | Servis | Aksiyon |
| İletişim biçimi | Sürekli yayın | Tek istek, tek yanıt | Hedef, geri bildirimler, sonuç |
| Ne zaman kullanılır? | Sürekli değişen veri | Hemen biten işler | Uzun süren, iptal edilebilir görevler |
| UGV örneği | `/cmd_vel/teleop`: elle sürüşte hız komutları, `/scan`: lidar ölçümleri | `/ugv/set_mode`: sürüş modunu değiştirir, `/ugv/estop`: acil durdurma | `navigate_to_pose`: Nav2 ile haritadaki hedefe gitme (9. hafta) |
@endtable
""")

# --- Parametreler: tablo yerine robotun ayar dosyasından kısa bir kesit
edit("""Parametreler genellikle düğüm başlarken bir YAML ayar dosyasından okunur; düğüm çalışırken de komut satırından okunup değiştirilebilir. UGV robotunun ayarları `control.yaml` gibi dosyalarda tutulur. Tablo #t8 bu ayarlardan bazılarını göstermektedir.

@table Tablo #t8 — UGV robotunun bazı parametreleri ve değerleri | 2350,2750,1300,3300
| Düğüm | Parametre | Değer | Anlamı |
| `line_follower_node` | `speed` | 0,10 | Çizgi izlerken kullanılacak hız (m/s) |
| `line_follower_node` | `kp`, `kd` | 30,0 ve 0,6 | Çizgi izleme katsayıları (5. haftada öğrenilecek) |
| `mode_manager_node` | `safety.stop_distance` | 0,15 | Lidar freninin durma mesafesi (m) |
| `mode_manager_node` | `cmd_timeout` | 0,5 | Komut gelmezse robotun duracağı süre (s) |
@endtable
""", """Parametreler genellikle düğüm başlarken bir YAML ayar dosyasından okunur; düğüm çalışırken de komut satırından okunup değiştirilebilir. UGV robotunun sürüş ayarları `ugv_bringup` paketindeki `control.yaml` dosyasında tutulur. Aşağıda bu dosyadan kısaltılmış bir bölüm görülmektedir: Önce düğümün adı, onun altında `ros__parameters` satırı ve sonra parametreler `ad: değer` biçiminde yazılır. Noktalı adlar (`safety.stop_distance` gibi) dosyada iç içe satırlar olarak görünür.

::: kod
mode_manager_node:
  ros__parameters:
    cmd_timeout: 0.5   # komut gelmezse robotun duracağı süre (s)
    safety:
      stop_distance: 0.15   # lidar freninin durma mesafesi (m)
line_follower_node:
  ros__parameters:
    speed: 0.10   # çizgi izlerken kullanılan hız (m/s)
:::
""")

# --- colcon ve --symlink-install açıklaması
edit("""::: bilgi
Python dosyaları derlenmeden de çalışabilir; peki colcon neden gerekir? colcon, paketi ROS 2'nin bulabileceği yere kurar ve setup.py'de tanımlanan düğümleri `ros2 run` ile çalıştırılabilir hale getirir. `--symlink-install` seçeneğiyle derlenen bir pakette Python dosyalarında yaptığınız değişiklikler yeniden derlemeden geçerli olur; ancak setup.py'ye yeni bir düğüm eklediğinizde paket yeniden derlenmelidir.
:::""", """Bu derste paketler her zaman çalışma alanının ana klasöründe şu komutla derlenir:

::: kod
cd /home/workdir
colcon build --symlink-install --packages-select deneyap_ugv
source install/setup.bash
:::

@term colcon build | Çalışma alanındaki paketleri derler ve `install` klasörüne kurar.

@term --symlink-install | Python dosyalarınızı `install` klasörüne kopyalamak yerine oraya bir kısayol (symlink) koyar. Kısayol `src` içindeki asıl dosyanızı gösterdiği için, dosyada yaptığınız değişiklik bir sonraki `ros2 run` komutunda yeniden derlemeden geçerli olur.

@term --packages-select deneyap_ugv | Yalnızca adı verilen paketi derler; robotun paketleri zaten derlenmiş olduğu için beklemezsiniz.

@term source install/setup.bash | Açık olan terminale yeni kurulan paketlerin yerini bildirir.

::: bilgi
Python dosyaları derlenmeden de çalışabilir; peki colcon neden gerekir? colcon, paketi ROS 2'nin bulabileceği yere kurar ve setup.py'de tanımlanan düğümleri `ros2 run` ile çalıştırılabilir hale getirir. `--symlink-install` olsa bile setup.py'ye yeni bir düğüm eklediğinizde paket yeniden derlenmelidir; çünkü yeni düğümün çalıştırma kaydı derleme sırasında oluşturulur.
:::""")

# --- Launch: run/launch eşleme şekli, örnek launch dosyası, bringup
edit("""Tek bir düğüm `ros2 run <paket> <düğüm>` komutuyla çalıştırılır. Ancak UGV robotu çalışırken on üç düğüm aynı anda çalışır;""",
     """Tek bir düğüm `ros2 run <paket> <düğüm>` komutuyla çalıştırılır. Ancak gerçek UGV robotu çalışırken on üç düğüm aynı anda çalışır;""")

edit("""Bu derste launch dosyası yazılmayacak; robotun hazır launch dosyaları argümanlarla kullanılacaktır. Geliştirme ortamındaki `task sim` komutu aslında `ros2 launch ugv_simulation sim.launch.py` komutunu çalıştırır. Bu komuta argüman vermek için argümanlar `--` işaretinden sonra yazılır: `task sim -- nav:=true`.""",
     """Komut satırına yazılan adlar, paketin içindeki dosyalarla eşleşir. Şekil #runlaunch bu eşleşmeyi gösterir: `ros2 run` komutundaki düğüm adı setup.py'deki `entry_points` satırında aranır ve o satırın gösterdiği Python dosyasının `main` fonksiyonu çalıştırılır. `ros2 launch` komutundaki dosya adı ise paketin `launch` klasöründe aranır ve dosyanın içindeki her `Node(...)` satırı bir düğümü başlatır.

@fig sekiller/h1/run_launch_esleme.png | Şekil #runlaunch — ros2 run ve ros2 launch komutlarının paketteki dosyalarla eşleşmesi | 6.3

Bir launch dosyasının içi göründüğü kadar karmaşık değildir. Aşağıdaki kısa örnek, 2. bölümde yazacağınız iki düğümü tek komutla başlatır; `parameters` satırı da düğüme bir parametre değeri verir. Launch dosyası Python ile yazılır ve `generate_launch_description` fonksiyonu başlatılacak düğümlerin listesini döndürür.

::: kod
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='deneyap_ugv', executable='durum_yayinci',
             parameters=[{'grup_adi': 'Kartallar'}]),
        Node(package='deneyap_ugv', executable='cizgi_izleyici'),
    ])
:::

Bu derste launch dosyası yazmanız beklenmez; robotun hazır launch dosyaları argümanlarla kullanılır. Örneği kendi paketinize eklemek isteyen gruplar için 4. İLAVE ETKİNLİK bölümünde bir etkinlik vardır.

Gerçek robotta bütün düğümleri başlatan launch dosyası `ugv_bringup` paketindedir. Robot yazılımını ayağa kaldırdığı için bu işe **bringup** denir. Robot açılırken aşağıdaki komut kendiliğinden çalışır; eğitmen bunu robota bir kez sistem servisi olarak kurar. Bu yüzden derste robotu açmak yazılımı başlatmak için yeterlidir.

::: kod
ros2 launch ugv_bringup robot.launch.py
:::

Simülasyonu başlatan `sim.launch.py` dosyası da önce Gazebo'yu açar, sonra içinden aynı `robot.launch.py` dosyasını çağırır. Simülasyonda motor, IMU ve lidar düğümlerinin yerine Gazebo geçer; geri kalan düğümler gerçek robottakilerle aynıdır.

Geliştirme ortamındaki `task sim` komutu, robot yazılımını derledikten sonra `ros2 launch ugv_simulation sim.launch.py` komutunu çalıştıran bir kısayoldur. Kısayola argüman vermek için argümanlar `--` işaretinden sonra yazılır; `--` işaretinden sonraki her şey launch komutuna aynen aktarılır. Aşağıdaki iki komut simülasyonu aynı biçimde, navigasyon sistemiyle birlikte başlatır:

::: kod
task sim -- nav:=true
ros2 launch ugv_simulation sim.launch.py nav:=true
:::""")

# --- Web arayüzü görüntüsü
edit("""simülasyonda bu adres `http://localhost:8000` olur. Web arayüzü de arka planda aynı topic'leri ve servisleri kullanır.""",
     """simülasyonda bu adres `http://localhost:8000` olur. Web arayüzü de arka planda aynı topic'leri ve servisleri kullanır: Sağdaki **MODE** düğmeleri `/ugv/set_mode` servisini çağırır, **DRIVE** okları `/cmd_vel/teleop` topic'ine hız komutu yayınlar, **EMERGENCY STOP** düğmesi de `/ugv/estop` servisini çağırır.

@fig sekiller/h1/web_arayuzu.png | Şekil #webui — Simülasyonda çalışan robotun web arayüzü (http://localhost:8000) | 6.3""")

# --- 1.10: Gazebo ve RViz2 görüntüleri
edit("""UGV simülasyonunda robot, içinde masalar, duvarlar ve yerde siyah bir çizgi pisti bulunan bir ofis dünyasında, çizgi pistinin üzerinde başlar.""",
     """UGV simülasyonunda robot, içinde masalar, duvarlar ve yerde siyah bir çizgi pisti bulunan bir ofis dünyasında, çizgi pistinin üzerinde başlar.

@fig sekiller/h1/gazebo_dunya.png | Şekil #gazebo — Gazebo'da UGV robotunun çalıştığı ofis dünyası | 6.3""")

edit("""Gerçek robotla çalışırken Gazebo yoktur ama RViz2 her zaman kullanılır.

@fig sekiller/h1/orijinal/sekil_1_9.png""",
     """Gerçek robotla çalışırken Gazebo yoktur ama RViz2 her zaman kullanılır. Şekil #rviz, robotun lidarla gördüğü noktaları ve geçtiği yolu RViz2'de göstermektedir; bu görüntüyü 1.16'da kendiniz oluşturacaksınız.

@fig sekiller/h1/orijinal/sekil_1_9.png""")

# --- 1.11: numara seçimi ve sık sorulan soru
edit("""Bu ayar yalnızca komutun yazıldığı terminalde geçerlidir ve yeni açılan her terminalde yeniden yapılmalıdır. Aynı kural simülasyon için de geçerlidir: Sınıftaki bilgisayarlar aynı numarayla simülasyon çalıştırırsa simülasyonlar birbirine karışır. Bu yüzden eğitmen her bilgisayara da ayrı bir numara verir.""",
     """Bu ayar yalnızca komutun yazıldığı terminalde geçerlidir ve yeni açılan her terminalde yeniden yapılmalıdır. Aynı kural simülasyon için de geçerlidir: Sınıftaki bilgisayarlar aynı numarayla simülasyon çalıştırırsa simülasyonlar birbirine karışır. Bu yüzden eğitmen her bilgisayara da ayrı bir numara verir. Robotlar genellikle 1, 2, 3 gibi küçük numaralar alır; simülasyon yapan bilgisayarlara bu numaralar verilmez, örneğin 11, 12, 13 gibi numaralar seçilir. Numara 0 ile 101 arasında olmalıdır. Simülasyonda robotunuzun numarasını kullanırsanız, sanal robot ile gerçek robotun düğümleri aynı kanalda karışır.

::: bilgi Sık sorulan soru: Bütün düğümleri kendi bilgisayarımda çalıştırsam robot hareket eder mi?
Evet, kendi yazdığınız düğümler bilgisayarınızda çalışabilir. Bilgisayarınız robotla aynı ağda ve aynı ROS_DOMAIN_ID numarasındaysa, bilgisayarınızdaki bir düğümün `/cmd_vel/teleop` topic'ine yayınladığı hız komutu kablosuz ağ üzerinden robottaki `mode_manager_node` düğümüne ulaşır ve robot hareket eder. 2.6'da bilgisayarınızdaki düğümle robotun çizgi sensörünü bu yolla okuyacaksınız.

Ancak motorları, enkoderleri, IMU'yu, lidarı ve çizgi sensörünü okuyan düğümler robotun kendi bilgisayarında çalışmak zorundadır; çünkü bu düğümler robot kartının pinlerine ve bağlantı noktalarına doğrudan erişir. Bu düğümler robot açılırken bringup ile başlar. Ayrıca kablosuz ağ yavaşlarsa ya da koparsa komutlar gecikir; `mode_manager_node` 0,5 saniye komut alamazsa robotu durdurur. Bu yüzden hızlı tepki gerektiren işler, örneğin çizgi izleme, robotun üzerinde çalıştırılır.
:::""")

edit("""Robot ve bilgisayardaki ugv-ros yazılımının sürümü aynı olmalıdır; aksi halde robotun kendi mesaj tipleri iki tarafta farklı tanımlanmış olabilir ve iletişim sorun çıkarabilir. Bazı okul ve kurum ağları cihazların birbirini görmesini engellediği için robotlar için ayrı bir kablosuz erişim noktası kullanılması önerilir.""",
     """Robot ve bilgisayardaki ugv-ros yazılımının sürümü aynı olmalıdır; aksi halde robotun kendi mesaj tipleri iki tarafta farklı tanımlanmış olabilir ve iletişim sorun çıkarabilir. Bazı okul ve kurum ağları cihazların birbirini görmesini engellediği ya da robota IP adresi vermediği için robotlar için ayrı bir kablosuz erişim noktası kullanılması önerilir. Ağ robota adres vermiyorsa eğitmen robota sabit bir IP adresi atar.""")

# --- 1.12: acil durdurmanın tam komutları
edit("""Robotu durdurmanın üç yolu vardır: web arayüzündeki **EMERGENCY STOP** düğmesi (ya da Boşluk tuşu), komut satırından `ros2 service call /ugv/estop std_srvs/srv/SetBool "{data: true}"` komutuyla acil durdurma servisi ve son çare olarak robotun güç anahtarı. Acil durdurma `{data: false}` ile kaldırılır.""",
     """Robotu durdurmanın üç yolu vardır: web arayüzündeki **EMERGENCY STOP** düğmesi (ya da Boşluk tuşu), komut satırından acil durdurma servisi ve son çare olarak robotun güç anahtarı. Komut satırından acil durdurma birinci komutla etkinleştirilir, ikinci komutla kaldırılır:

::: kod
ros2 service call /ugv/estop std_srvs/srv/SetBool "{data: true}"
ros2 service call /ugv/estop std_srvs/srv/SetBool "{data: false}"
:::""")

# --- 1.13: Yönerge 1 ve Şekil 1.11
edit("""3. Eğitmenin bilgisayarınıza verdiği numarayı ayarlayın: `export ROS_DOMAIN_ID=<numara>`.
4. `task sim` komutuyla simülasyonu başlatın. İlk çalıştırmada paketler derleneceği için birkaç dakika bekleyin.""",
     """3. Eğitmenin bilgisayarınıza verdiği numarayı ayarlayın: `export ROS_DOMAIN_ID=<numara>`. Robotların numaralarını kullanmayın.
4. `task sim` komutuyla simülasyonu başlatın. İlk çalıştırmada paketler derleneceği için birkaç dakika bekleyin.""")

edit("""% YER TUTUCU: [Ekran görüntüsü: Gazebo'da ofis dünyası ve çizgi pistindeki UGV robotu]

% YER TUTUCU ŞEKİL: Şekil #s11 — UGV robotunun Gazebo'daki ofis dünyasında çizgi pistinin üzerinde başlaması""",
     """@fig sekiller/h1/gazebo_robot_pist.png | Şekil #s11 — UGV robotunun Gazebo'daki ofis dünyasında çizgi pistinin üzerinde başlaması | 5.6""")

# --- 1.14: gerçek node listesi ve açıklaması, rqt_graph
edit("""@fig sekiller/h1/orijinal/sekil_1_12.png | Şekil #s12 — Simülasyon çalışırken ros2 node list komutunun çıktısı | 3.3

Listede Tablo #t3'teki düğümlerin bir kısmını tanıyacaksınız. Simülasyonda motor, IMU ve lidar düğümleri yoktur, çünkü bu işleri Gazebo yapar; Gazebo ile ROS 2 arasındaki köprüyü `gz_bridge` kurar. `launch_ros_` ve `transform_listener_impl_` ile başlayan düğümler ROS 2'nin kendi yardımcı düğümleridir. Web arayüzü açıksa listede `rosbridge_websocket` ve `robot_pose_node` düğümleri de görünür.""",
     """@fig sekiller/h1/node_list.png | Şekil #s12 — Simülasyon çalışırken ros2 node list komutunun çıktısı | 4.2

Listede Tablo #t3'teki düğümlerin bir kısmını tanıyacaksınız. Simülasyonda motor, IMU ve lidar düğümleri yoktur, çünkü bu işleri Gazebo yapar; Gazebo ile ROS 2 arasındaki köprüyü `gz_bridge` kurar. `rosbridge_websocket` ve `robot_pose_node` web arayüzü için çalışır. `ekf_filter_node` tekerlek ve IMU verisini birleştirerek robotun konumunu tahmin eder; `slam_toolbox` ve `map_manager_node` ise harita çıkarır ve kaydeder. Bu düğümleri ilerleyen haftalarda tanıyacaksınız. `launch_ros_` ve `transform_listener_impl_` ile başlayan düğümler ROS 2'nin kendi yardımcı düğümleridir.""")

edit("""- [ ] Tablo #t14'teki sıklıklar ölçülüp kaydedilmiş.
:::""", """- [ ] Tablo #t14'teki sıklıklar ölçülüp kaydedilmiş.
:::

@fig sekiller/h1/rqt_graph.png | Şekil #rqt — rqt_graph ile çizilen düğüm grafiği: oklar topic'leri gösterir | 6.3""")

edit("""::: ipucu
Komutları yazarken Tab tuşundan yararlanın: `ros2 topic echo /li` yazıp Tab tuşuna bastığınızda topic adı tamamlanır. Yeni başlattığınız bir düğüm listede hemen görünmezse birkaç saniye bekleyip komutu tekrarlayın; düğümlerin birbirini bulması kısa bir süre alabilir.
:::""", """::: ipucu
Komutları yazarken Tab tuşundan yararlanın: `ros2 topic echo /li` yazıp Tab tuşuna bastığınızda topic adı tamamlanır. Yeni başlattığınız bir düğüm listede hemen görünmezse birkaç saniye bekleyip komutu tekrarlayın; düğümlerin birbirini bulması kısa bir süre alabilir.
:::

::: not
`rqt_graph` açılırken terminale `Failed to load module "canberra-gtk-module"`, `Cannot connect to non-local host` ya da `Qt: Session management error` gibi satırlar yazabilir. Bunlar geliştirme ortamının masaüstüyle ilgili uyarılarıdır; pencere açıldıysa program doğru çalışıyordur ve uyarılar görmezden gelinebilir.
:::""")

# --- 1.15: tek satır komutlar ve komutun parçaları
edit("""::: kod
ros2 service call /ugv/set_mode ugv_interfaces/srv/SetMode "{mode: manual}"
ros2 topic pub --rate 10 /cmd_vel/teleop geometry_msgs/msg/Twist 
    "{linear: {x: 0.1}, angular: {z: 0.0}}"
:::

İlk komut `/ugv/set_mode` servisine `mode` alanı `manual` olan bir istek gönderir. İkinci komut `/cmd_vel/teleop` topic'ine saniyede 10 kez (`--rate 10`) bir Twist mesajı yayınlar. İç içe süslü parantezler mesajın yapısını izler: `linear` içindeki `x` alanı 0,1 m/s, `angular` içindeki `z` alanı 0 rad/s yapılmıştır. Yazılmayan alanlar sıfır kabul edilir.""",
     """::: kod
ros2 service call /ugv/set_mode ugv_interfaces/srv/SetMode "{mode: manual}"
ros2 topic pub --rate 10 /cmd_vel/teleop geometry_msgs/msg/Twist "{linear: {x: 0.1}, angular: {z: 0.0}}"
:::

Her iki komut da aynı kalıpla yazılır: önce ne yapılacağı, sonra nereye gönderileceği, sonra mesajın tipi ve en sonda mesajın içeriği. İlk komutun parçaları şunlardır:

@term ros2 service call | Bir servisi çağır.

@term /ugv/set_mode | Çağrılacak servisin adı.

@term ugv_interfaces/srv/SetMode | Servisin tipi; isteğin hangi alanlardan oluştuğunu belirler (Şekil #s5).

@term "{mode: manual}" | İsteğin içeriği: `mode` alanının değeri `manual` olsun.

İkinci komut aynı kalıbı bir topic için kullanır: `ros2 topic pub` bir topic'e yayın yapar, `--rate 10` mesajın saniyede 10 kez gönderileceğini söyler, `/cmd_vel/teleop` topic'in adı, `geometry_msgs/msg/Twist` mesajın tipidir. İç içe süslü parantezler mesajın yapısını izler: `linear` içindeki `x` alanı 0,1 m/s, `angular` içindeki `z` alanı 0 rad/s yapılmıştır. Yazılmayan alanlar sıfır kabul edilir.

::: ipucu
Uzun bir komutu kitaptan kopyalarken tek satır olarak yapıştırın. Komut iki satıra bölünecekse birinci satırın sonuna `\\` yazılır ve bu işaretten sonra hiç boşluk bırakılmaz; `\\` işaretinden sonra kalan tek bir boşluk bile komutun yarıda kesilmesine yol açar.
:::""")

edit("""**Uygula — Yönerge 3: Sürüş modunu değiştir ve robotu sür**   · 20 dk

""", "")

edit("""2. `/ugv/set_mode` servisini çağırarak modu `manual` yapın ve yanıtı inceleyin.
3. `ros2 topic pub --rate 10` komutuyla robotu 0,1 m/s hızla ileri sürün. Gazebo'da robotun hareket ettiğini gözleyin, sonra Ctrl+C ile yayını durdurun.
4. Aynı komutu `--rate 10` yerine `--once` seçeneğiyle bir kez gönderin. Robotun ne kadar ilerlediğini gözleyin ve nedenini 1.9'daki zaman aşımı kuralıyla açıklayın.
5. `linear.x` değerini 0, `angular.z` değerini 0.5 yapıp robotun hangi yöne döndüğünü gözleyin; sonucu Tablo #t6 ile karşılaştırın.
6. Robot hareket ederken `/ugv/estop` servisini `{data: true}` ile çağırın; robotun durduğunu ve modun `idle` olduğunu doğrulayın. Ardından `{data: false}` ile acil durdurmayı kaldırın.
7. Modu `line` yaparak robotun çizgi pistini kendi kendine izlemesini gözleyin, sonra modu `idle` yapın.""",
     """2. `ros2 service call /ugv/set_mode ugv_interfaces/srv/SetMode "{mode: manual}"` komutuyla modu `manual` yapın ve yanıtı inceleyin.
3. `ros2 topic pub --rate 10 /cmd_vel/teleop geometry_msgs/msg/Twist "{linear: {x: 0.1}}"` komutuyla robotu 0,1 m/s hızla ileri sürün. Gazebo'da robotun hareket ettiğini gözleyin, sonra Ctrl+C ile yayını durdurun.
4. Aynı komutu `--rate 10` yerine `--once` seçeneğiyle bir kez gönderin: `ros2 topic pub --once /cmd_vel/teleop geometry_msgs/msg/Twist "{linear: {x: 0.1}}"`. Robotun ne kadar ilerlediğini gözleyin ve nedenini 1.9'daki zaman aşımı kuralıyla açıklayın.
5. `ros2 topic pub --rate 10 /cmd_vel/teleop geometry_msgs/msg/Twist "{angular: {z: 0.5}}"` komutuyla robotu yerinde döndürün; hangi yöne döndüğünü gözleyin ve sonucu Tablo #t6 ile karşılaştırın.
6. Robot hareket ederken başka bir terminalde `ros2 service call /ugv/estop std_srvs/srv/SetBool "{data: true}"` komutunu çalıştırın; robotun durduğunu ve `ros2 topic echo /ugv/mode --once` ile modun `idle` olduğunu doğrulayın. Ardından `ros2 service call /ugv/estop std_srvs/srv/SetBool "{data: false}"` ile acil durdurmayı kaldırın.
7. `ros2 service call /ugv/set_mode ugv_interfaces/srv/SetMode "{mode: line}"` ile modu `line` yapın ve robotun çizgi pistini kendi kendine izlemesini gözleyin. Sonra aynı komutla modu `idle` yapın.""")

# --- 1.16: RViz2 görüntüsü
edit("""% YER TUTUCU: [Ekran görüntüsü: RViz2'de robot modeli, lidar taraması ve odometri okları]

% YER TUTUCU ŞEKİL: Şekil #s14 — RViz2'de robot modeli, lidar taraması ve odometri izi""",
     """@fig sekiller/h1/rviz_lidar_odom.png | Şekil #rviz — RViz2'de robot modeli, lidar taraması (kırmızı noktalar) ve odometri izi (mavi oklar) | 6.3""")

# --- 2.2: derleme komutunun açıklaması 1.7'ye taşındı
edit("""`--packages-select` seçeneği yalnızca sizin paketinizi derler; robotun paketleri simülasyon başlatılırken zaten derlenmiştir. `--symlink-install` seçeneği sayesinde Python dosyalarında yapacağınız değişiklikler yeniden derlemeden geçerli olur.""",
     """Derleme komutundaki seçeneklerin anlamları 1.7'de açıklanmıştır. Komutların hepsi `/home/workdir` klasöründe çalıştırılır.""")

# --- İlave etkinlik: launch dosyası
edit("""::: kopru Ana Projeye Köprü""", """::: ilave İlave Etkinlik 4 | ●●○
1.8'deki örnek launch dosyasını paketinize `launch/deneyap.launch.py` adıyla ekleyin ve iki düğümünüzü `ros2 launch deneyap_ugv deneyap.launch.py` komutuyla birlikte başlatın.
İpucu: Paketin içinde `launch` klasörünü oluşturun. setup.py'nin başına `import os` ve `from glob import glob` satırlarını, `data_files` listesine de `(os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py'))` satırını ekleyip paketi yeniden derleyin.
:::

::: kopru Ana Projeye Köprü""")

# --- Kaynakça: launch belgesi
edit("""- T3 Vakfı. *ugv-ros yazılım deposu*.""", """- Open Robotics. *Launch: Creating a launch file*. https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Launch/Creating-Launch-Files.html (Erişim: 28.11.2026)
- T3 Vakfı. *ugv-ros yazılım deposu*.""")


def main():
    text = open(SRC, encoding='utf-8').read()
    text = re.sub(r'Şekil 1\.(\d+)', r'Şekil #s\1', text)
    text = re.sub(r'Tablo 1\.(\d+)', r'Tablo #t\1', text)
    bad = 0
    for old, new in EDITS:
        n = text.count(old)
        if n != 1:
            print(f'BULUNAMADI ({n}):', old[:90].replace('\n', ' | '))
            bad += 1
            continue
        text = text.replace(old, new)
    open(DST, 'w', encoding='utf-8').write(text)
    print(f'{len(EDITS) - bad}/{len(EDITS)} düzeltme uygulandı')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
