# Ders kitabı revizyonu — durum notu

Bu klasör, Deneyap Uzman Otonom Mobil Robotlar dersinin Hafta 1 revizyonu ile yeni Hafta 2 ve
Hafta 3 bölümlerinin üretim alanıdır. Oturum kapanırsa buradan devam edilir.

## Kurallar (kullanıcı)
- Drive'daki dosyalara dokunulmaz. Verilen dosyalar değiştirilmez; yalnızca bu klasöre yeni dosya yazılır.
- ugv-ros deposunda (`/home/ida/ugv-ros`) dosya değiştirilmez: `src/` düzenlenmez, `task sim` / `colcon build`
  orada çalıştırılmaz. Simülasyon mevcut kurulumla doğrudan başlatılır, test paketi `test_ws/` içinde derlenir.
- Bütün kodlar Python. Öğrenciler lise 1–2. Kitap kodla doldurulmaz (kod küçük parçalar halinde, açıklamalı).
- Biçim: Copy of Hafta 1 (= İleri YZ Hafta 4 şablonu). Yapı: Gözle–Uygula–Tasarla–Üret–Değerlendir.
- Her kod Gazebo'da test edilir; gerçek robot gerektiren adımlar "gerçek robotta da test edilmeli" diye işaretlenir.
- Konu/servis adları yalnızca resmî ugv-ros adları (`/ugv/...`); kitapta ika geçmez.
- Süre: 150 dk Gözle-Uygula + 70 dk Tasarla-Üret + 20 dk Değerlendir + 1 saat proje (müfredat: 4 saat + 1 saat proje).

## Onaylanan içindekiler (2026-11-27)
### Hafta 2 — Koordinat Sistemleri ve Robotun Pozu
1.1 Koordinat sistemi ne işe yarar? · 1.2 x, y eksenleri ve noktaların gösterimi · 1.3 Konum, yönelim, poz ·
1.4 Derece, radyan, saat yönü ve tersi · 1.5 Dünya ve robot çerçevesi; robotun önü/arkası/sağı/solu ·
1.6 Robotun gördüğü noktayı haritada göstermek (öteleme, döndürme) · 1.7 Sensör çerçeveleri (lidar 180° dönük, IMU ters) ·
1.8 map, odom, base_link ve TF ağacı · 1.9 Uygula: kâğıtta noktalar/pozlar/dönüşümler · 1.10 Uygula: RViz2'de çerçeveler ve poz ·
1.11 Uygula: tf2_echo, view_frames, /ugv/robot_pose · 1.12 Uygula: `x:= y:= yaw:=` ile robotu istenen poza koyma ·
2.1 Tasarla: kareli zeminde poz görevi · 2.2 Üret: poz_izleyici · 2.3 Üret: hedef pozlara götür, hatayı ölç ·
2.4 Üret: nokta_gosterici (önündeki noktayı dünya çerçevesinde RViz'de göster) · 2.5 Üret: gerçek robotla kareli zemin
### Hafta 3 — Diferansiyel Sürüşlü Robotun Hareketi
1.1 Mobil robot nedir? · 1.2 Tekerlekli robot türleri · 1.3 Diferansiyel sürüşün yapısı · 1.4 Aynı/farklı hız, zıt yön ·
1.5 u = rω · 1.6 v ve ω; ileri, geri, yerinde dönme · 1.7 Yay ve dönüş yarıçapı · 1.8 İstenen hızdan tekerlek hızlarına (robot kodundaki twist_to_wheels) ·
1.9 r ve L'nin etkisi · 1.10 Güvenli hız sınırları · 1.11 Uygula: tahmin et, simülasyonda gözle, /joint_states ile doğrula ·
1.12 Uygula: `timeout 5 ros2 topic pub` ile süreli hareket · 1.13 Uygula: dönüş yarıçapını ölç ·
2.1 Tasarla: düz/kare/daire/sekiz hız planı · 2.2 Üret: sekil_surucu · 2.3 Üret: kare ve daire · 2.4 Üret: sekiz ve parametre · 2.5 Üret: gerçek robotta deneme

## Klasörler
- `arac/` — Word üretici ve yardımcı betikler
- `kaynak/` — bölüm metinleri (işaretleme dili) ve `kod/` altındaki Python düğümleri
- `sekiller/h1|h2|h3` — şekiller
- `test_ws/` — Gazebo testleri için ayrı ROS 2 çalışma alanı
- `cikti/` — üretilen .docx dosyaları

## Durum (son güncelleme: 2026-11-27 akşam, bilgisayar kapatılmadan önce)
- [x] Kaynaklar okundu, biçim analizi yapıldı (Copy of blok türleri çıkarıldı)
- [x] Temel Word parçaları `arac/base/` altına kopyalandı (styles, numbering, settings, fontTable, theme, footer1, Content_Types, .rels)
- [x] Analiz dosyaları `arac/analiz/` altında: `metin/` (bütün verilen dosyaların düz metni), `snip/NNN.xml`
      (Copy of'un her bloğunun temizlenmiş XML'i; numaralar `h1y_struct.txt` ile eşleşir), `gelistirmeler_gorselleri/`
- [x] Word üretici `arac/docxgen.py` (+ `docx2markup.py` Copy of → işaretleme, `cizim.py` şekil yardımcıları,
      `kod_cikar.py` kitaptaki kodu dosyaya çıkarır, `ros.sh` konteynerde komut, `rqt_graf.py`). Şekil/Tablo
      numaraları etiketle: `Şekil #ad` / `Tablo #ad` (açıklama sırasına göre numaralanır).
- [x] Hafta 1 revizyonu → `cikti/Hafta_1_ROS2_Jazzy_Giris_revize.docx` (40 sayfa, şema doğrulaması geçti).
      Kaynak: `kaynak/hafta1_orijinal.txt` + `arac/revize_h1.py` (25 düzeltme) → `kaynak/hafta1.txt`.
      Gazebo'da test edildi (ROS_DOMAIN_ID 42): ros2 pkg create, durum_yayinci (parametreler, periyot:=2 hatası),
      cizgi_izleyici, Yönerge 3 komutlarının tamamı (manual, --rate/--once, angular, estop, line), örnek launch dosyası.
- [x] Hafta 2 → `cikti/Hafta_2_Koordinat_Sistemleri_ve_Robotun_Pozu.docx` (31 sayfa, doğrulama geçti).
      Kaynak `kaynak/hafta2.txt`, kod `kaynak/kod/hafta2/`, şekiller `arac/sekil_h2.py`, RViz `arac/rviz_cek.py`.
      Gazebo'da test edildi: poz_izleyici, nokta_gosterici (TF ile çapraz kontrol 0,644/1,019), tf2_echo,
      view_frames, robot_pose, x/y/yaw ile başlatma ve gz model -m ugv -p karşılaştırması.
      Gerçek robot adımı (2.5) "gercek" kutusuyla işaretli. Not: sim'de slam_toolbox bazen "Configuring"de
      takılıyor (map çerçevesi gelmiyor); simülasyonu yeniden başlatmak çözüyor.
- [x] Hafta 3 → `cikti/Hafta_3_Diferansiyel_Surus.docx` (26 sayfa, doğrulama geçti).
      Kaynak `kaynak/hafta3.txt`, kod `kaynak/kod/hafta3/sekil_surucu.py`, şekiller `arac/sekil_h3.py`.
      Gazebo'da test edildi: /joint_states ile u = rω ve ters kinematik (4,706 / 1,353–3,353 / ±1,0 / 0–2,0 rad/s),
      `--times 45` → 0,98 m, `--times 27` → model 89°, Gazebo 124°; sekil_surucu duz/kare/daire/sekiz.
      ÖNEMLİ BULGU: sim'de robot dönüşlerde modelden fazla döner (yerinde ~1,33×, yayda ~1,23×; olası neden
      geniş silindir tekerleklerin zemine iç kenardan değmesi → etkin L ≈ 0,13 m). Kitapta bu, "ilk test → ölç →
      donus_katsayisi → ikinci test" etkinliği olarak kullanıldı (kare 0,75: 4 cm; daire/sekiz 0,81).
      Ayrıca robotun kendi tahmini (EKF, tekerleğe güvenir) bu fazlalığı göstermez; ölçüm `gz model -m ugv -p` ile.
      Gerçek iz verileri `arac/analiz/izler/` (arac/iz_kaydet.py + geçici ros_gz köprüsü, test aracı).
      Gerçek robot adımı (2.5) "gercek" kutusuyla işaretli.
- [ ] Ekibin incelemesi ve gerçek robot testleri (işaretli adımlar: Hafta 2 → 2.5, Hafta 3 → 2.5)
- [ ] Hafta 2 (metin + `poz_izleyici`, `nokta_gosterici` + Gazebo testi + şekiller)
- [ ] Hafta 3 (metin + `sekil_surucu` + Gazebo testi + şekiller)

## Üretici tasarımı (Python, yalnızca standart kütüphane; node/python-docx yok, PIL var)
- Girdi: `kaynak/haftaN.txt` satır tabanlı işaretleme. `@kicker`, `@title`, `@subtitle`, `@toc`, `## H2`, `### H3`,
  boş satırla ayrılan paragraf, `- ` madde, `@sure`, `@term Terim | metin`, `@check metin`, `@kodbaslik`, `@label Uygulama: metin`,
  `@fig yol | Şekil N.x — açıklama | genişlik_inç`, `@table Tablo N.x — açıklama | 4300,850,4550` + `| a | b |` satırları + `@endtable`,
  kutular `::: bilgi|not|ipucu|hata|guvenlik|egitmen|kod|yonerge|degerlendir|ilave ... :::`.
  Satır içi: `**kalın**`, `` `kod` ``, `*italik*`.
- Yönerge kutusu içi: ilk satır `::: yonerge Uygula — Yönerge 1: Başlık | 25 dk`, sonra `Düzenek: ...`, `1. adım`, `Çıktı: ...`, `Kabul:` ve `- [ ] ölçüt`.
- Her numaralı liste için ayrı numId (Copy of'taki gibi, decimal abstractNum kopyası); madde işareti için tek bullet abstractNum.
- İçindekiler: TOC alanı (`TOC \h \u \z \t "Heading 1,1,Heading 2,2,Heading 3,3,"`) + önbellek satırları; sayfa numaraları
  iki geçişle (LibreOffice ile PDF → pdftotext → başlıkların sayfası) doldurulur.
- Çıktı paketi: base parçaları + yeni document.xml + document.xml.rels (theme, settings, fontTable, footer, numbering, styles, resimler).
- Kontrol: `soffice --headless --convert-to pdf`, `pdftoppm` ile sayfa görüntüleri.

## Biçim notları (Copy of'tan ölçüldü; twips/yarım punto)
- Sayfa A4, kenar boşlukları üst 1080, alt 900, sol/sağ 1100; varsayılan Calibri sz21 renk 222222, dil tr. Alt bilgi footer1.xml (teal şerit + PAGE).
- Üst satır: ortalı, 6e6e6e sz17. Başlık: Heading1 ortalı, alt kenarlık 007f9a sz10, before 40 after 120. Alt başlık: ortalı italik 6e6e6e, after 260.
- "İçindekiler": ortalı kalın 007f9a sz26, üst/alt kenarlık dde3e9 sz6. Satırlar: sağ sekme 9700, after 40 line 264;
  seviye1 kalın 222222 sz21 girinti 0; seviye2 007f9a sz20 girinti 300; seviye3 007f9a sz20 girinti 620.
- H2: Heading2 (teal sz26), keepNext, alt kenarlık dde3e9 sz6, before 260 after 120; yalnızca "Ön Bilgi" pageBreakBefore.
- H3: Heading3 (teal sz22), keepNext, before 200 after 80.
- Paragraf: jc both, after 150, line 264. Madde: bullet (• teal), girinti sol 420 asılı 240, after 60 line 260.
- Önerilen süre: italik 6e6e6e sz18 after 140. Tablo açıklaması: italik 6e6e6e sz18, before 40 after 180 (sola).
- Şekil: ortalı keepNext before 100 after 40, genişlik 6 inç (5486400 EMU); açıklama ortalı italik 6e6e6e sz18 after 170.
- Terim satırı: girinti 200, after 90; terim kalın 007f9a + "   " + metin. Onay satırı: "☐  " sz20 girinti 200 after 45 line 262.
- Kod dosyası başlığı: Times New Roman kalın sz24, keepNext, before 180 after 60. Kutulardan sonra boş paragraf (after 60).
- Satır içi kod: Consolas, 007f9a, sz20.
- Kutular (tek hücreli tablo, genişlik 9700, fixed, tblLook 0400, hücre boşluğu 110/150/110/150); etiket kalın sz19, gövde 333333 sz20 line 262 jc both:
  BİLGİ f2f4f7/kenar d7dee6/etiket 007f9a · Not ve Eğitmen için hazırlık f5f6f8/dde3e9/5b6b7a · İpucu eff6f8/cfe3e8/007f9a ·
  Sık yapılan hata fcf5ee/ead2bc/c2571a · Güvenlik Kuralı faf0f0/e4bebe/a32424.
- Değerlendir kutusu: f2f4f7/d7dee6; başlık kalın 007f9a sz20; giriş 6e6e6e sz20 after 80; sorular "➤  " (007f9a sz19) + 333333 sz20, girinti 300 asılı 220, after 50.
- Yönerge kutusu: f2f6fa/d3e0ea; başlık kalın 007f9a sz20 + "   · NN dk" 6e6e6e sz18 (after 60); "Düzenek: " kalın 444444 sz19 + metin 444444 sz19 (after 90);
  adımlar numaralı (her Yönerge ayrı numId), girinti 380 asılı 280, after 55 line 262, jc left, metin Calibri 222222 sz21;
  "Çıktı: " kalın (before 90 after 40); "Kabul ölçütleri" kalın (before 60 after 40); "☐  " sz20 girinti 200 after 30 line 260.
  Ekran görüntüsü yer tutucu satırı: kesikli b9c6ce, f5f8fa, yükseklik 4400, italik 8a99a6 sz19 ortalı (revizyonda gerçek görüntüyle değiştirilecek).
- Kod kutusu: 95dcf7 zemin, kenarlıksız, hücre boşluğu 120/180/120/140, Times New Roman sz24, line 264, her satır ayrı paragraf.
- İlave Etkinlik: tek tablo, satırlar f6f7f9 (son satır "Ana Projeye Köprü" eff6f8), kenar dde3e9; satır başlığı kalın 007f9a sz20 "İlave Etkinlik 1   ●○○" (after 70),
  metin 333333 sz20 (after 60), "İpucu: " kalın 6e6e6e sz19 + metin (before 40).
- Veri tablosu: kenar dde3e9 (insideH/V dahil); başlık satırı tblHeader, 007f9a, boşluk 60/110, ortalı dikey, kalın beyaz sz19;
  veri satırları ffffff, boşluk 55/110, sz20 line 258; sütun genişlikleri toplamı 9700.

## Hafta 1 revizyonu — kontrol listesi
Copy of yorumları (28) ve Geliştirmeler belgesinden:
- Şekil 1.11 yerine Gazebo görüntüsü (`gelistirmeler_gorselleri/image8.png` veya image3), Şekil 1.12 yerine gerçek `ros2 node list` (image5),
  Şekil 1.14 yerine RViz (image6); web arayüzü (image7) ve rqt_graph (image4) için yeni şekiller.
- Gerçek node listesinde ekf_filter_node, slam_toolbox, map_manager_node, robot_pose_node, rosbridge_websocket var (gcs ve slam varsayılan açık) → 1.14 metnini düzelt.
- rqt_graph'ın terminal uyarıları (canberra-gtk-module, IceTransSocket, Qt session) zararsız → İpucu.
- Simülasyonda robotun ROS_DOMAIN_ID numarası (1) kullanılmaz; gerçek robota bağlanırken simülasyon kapalı olmalı.
- Komutlar tam yazılsın (estop kaldırma `{data: false}` tam komut, Yönerge 3 adımlarında tam set_mode komutu); `Twist` sonrası `\` sorunu → tek satır komut + İpucu.
- `ros2 service call <servis> <tip> "<istek>"` kalıbının parça parça açıklaması; topic/servis/aksiyon tablosuna UGV örnekleri (`/cmd_vel/teleop`, `/ugv/set_mode`, `navigate_to_pose`); Tablo 1.7'nin bozuk başlığı düzelt.
- Bringup komutu (`ros2 launch ugv_bringup robot.launch.py`) ve ne işe yaradığı; kısa örnek launch dosyası (test_ws'de test edilecek).
- `colcon build --symlink-install` daha net açıklama; `ros2 run` → setup.py entry_points → .py dosyası eşlemesi için şekil; paket dosya ağacı.
- "Bütün düğümleri kendi bilgisayarımda çalıştırsam robot hareket eder mi?" sorusu ve cevabı (sürücü düğümleri robotta kalmalı, diğerleri ağ üzerinden çalışır).
- Parametre tablosunu (Tablo 1.8) sadeleştir; `task sim -- x:=...` ile argüman verilebildiğini yaz (Taskfile CLI_ARGS doğrulandı).
- Tablo 1.5 önündeki fazladan "Derece" paragrafını ve tekrar eden "Uygula — Yönerge 3" satırını kaldır.
- Tablo 1.2: Hafta 2'de de düğüm yazıldığı için "Paket ve Python düğümü: 2, 3, 4, 5 ve 10" yap.

## ugv-ros'tan doğrulanan bilgiler (Hafta 2/3 için)
- base_link = iki tekerlek arasındaki aks orta noktası (robot.yaml). Çerçeveler: base_link, base_footprint, chassis_link, left/right_wheel_link,
  caster_link, imu_link (roll 180°, ters takılı), lidar_link (x 0.01, z 0.12, yaw 3.124 ≈ 179°), line_sensor_link (x 0.12).
- robot.yaml: wheel_radius 0.0425, wheel_separation 0.17 (yer tutucu, ölçülmeli). hardware.yaml: max_wheel_speed 0.88, max_accel 0.6.
- `ugv_base/kinematics.py`: twist_to_wheels, wheels_to_twist, limit_wheels (eğriliği koruyarak ölçekler), WheelOdometry (Hafta 4 konusu).
- Sim: başlangıç dünya (-1.6, 0, 0); argümanlar world, gui, x, y, yaw, line, fusion, slam (varsayılan true), slam_mode, map, nav, gcs (true).
  /joint_states (50 Hz, tekerlek açı ve hızları), /wheel/odom 50 Hz, lidar 8 Hz. EKF odom→base_link yayınlar; slam_toolbox map→odom.
- /ugv/robot_pose (PoseStamped; SLAM varsa map, yoksa odom çerçevesinde). tf2_echo, view_frames, rviz2, rqt_graph konteynerde kurulu.
- mode_manager: teleop_takeover idle'dan da manual'a geçirir (estop yoksa); cmd_timeout 0.5; rate 20; lidar freni 0.35/0.15 m.
- Ofis dünyası nesneleri: crate_1 (0.9, -0.6), crate_2 (0.35, -1.55), crate_3 (-0.9, 2.9), duvarlar ±6 m.
- Gazebo gerçek zaman oranı %100'ün altındaysa süreli komutlar kısa kalır; düğümlerde simülasyonda `use_sim_time:=true` gerekir.

## Simülasyonu başlatma (derlemeden)
```
PATH=/home/ida/ugv-ros/.devbox/nix/profile/default/bin:$PATH distrobox-enter --name gemstone-ugv-ros --no-workdir -- \
  bash -c 'source /opt/ros/jazzy/setup.bash && source /home/workdir/install/setup.bash && ros2 launch ugv_simulation sim.launch.py'
```
