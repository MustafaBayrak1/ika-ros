"""RViz2'yi verilen ayarlarla açıp 3B görünüm alanının ekran görüntüsünü alır.

    python3 arac/rviz_cek.py <ayar_adı> <çıktı.png>

Ayarlar aşağıdaki AYARLAR sözlüğündedir; temel yapılandırma arac/rviz/h2_tf.rviz.
Simülasyon ve gerekli düğümler önceden çalışıyor olmalıdır (ROS_DOMAIN_ID 42).
"""

import os
import re
import subprocess
import sys
import time

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMEL = os.path.join(ROOT, 'arac', 'rviz', 'h2_tf.rviz')
GECICI = '/tmp/claude-1000/rviz_gecici.rviz'

TOPDOWN = '''    Current:
      Class: rviz_default_plugins/TopDownOrtho
      Name: Current View
      Near Clip Distance: 0.01
      Scale: {scale}
      Target Frame: <Fixed Frame>
      Value: TopDownOrtho (rviz_default_plugins)
      X: {x}
      Y: {y}
      Angle: 0
'''
ORBIT = '''    Current:
      Class: rviz_default_plugins/Orbit
      Distance: {dist}
      Focal Point:
        X: {x}
        Y: {y}
        Z: {z}
      Name: Current View
      Near Clip Distance: 0.01
      Pitch: {pitch}
      Target Frame: <Fixed Frame>
      Value: Orbit (rviz)
      Yaw: {yaw}
'''

AYARLAR = {
    # Hafta 2: odom ve base_link eksenleri, robotun önündeki nokta (üstten)
    'cerceveler': dict(fixed='odom', whitelist='^(odom|base_link)$', marker=2.5, laser=True,
                       view=TOPDOWN.format(scale=170, x=0.7, y=0.45)),
    # Hafta 2: map, odom, base_link (map sabitken)
    'map_odom': dict(fixed='map', whitelist='^(map|odom|base_link)$', marker=2.5, laser=True,
                     view=TOPDOWN.format(scale=150, x=0.7, y=0.4)),
    # Hafta 2: base_link ve lidar_link, yakından ve yandan
    'lidar': dict(fixed='base_link', whitelist='^(base_link|lidar_link)$', marker=1.2, laser=False,
                  view=ORBIT.format(dist=1.1, x=0.0, y=0.0, z=0.08, pitch=0.45, yaw=2.4)),
}


def config(ayar):
    s = open(TEMEL, encoding='utf-8').read()
    s = re.sub(r'Fixed Frame: \w+', f"Fixed Frame: {ayar['fixed']}", s)
    s = re.sub(r'Filter \(whitelist\): ".*"', f"Filter (whitelist): \"{ayar['whitelist']}\"", s)
    s = re.sub(r'Marker Scale: [\d.]+', f"Marker Scale: {ayar['marker']}", s)
    if not ayar['laser']:
        s = s.replace("    Name: LaserScan\n    Enabled: true", "    Name: LaserScan\n    Enabled: false")
    s = re.sub(r'    Current:\n(?:      .*\n|        .*\n)+', ayar['view'], s)
    open(GECICI, 'w', encoding='utf-8').write(s)


def pencere():
    out = subprocess.run(['xwininfo', '-root', '-tree'], capture_output=True, text=True).stdout
    for line in out.split('\n'):
        if 'rviz_gecici.rviz - RViz' in line and '"rviz2"' in line:
            return line.split()[0]
    return None


def main(ad, cikti):
    config(AYARLAR[ad])
    ros = os.path.join(ROOT, 'arac', 'ros.sh')
    p = subprocess.Popen([ros, f'rviz2 -d {GECICI} --ros-args -p use_sim_time:=true'],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            wid = pencere()
            if wid:
                break
            time.sleep(1)
        time.sleep(12)  # sahnenin dolması için
        subprocess.run(['xwd', '-id', wid, '-out', '/tmp/claude-1000/rv.xwd'], check=True)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', '/tmp/claude-1000/rv.xwd',
                        '/tmp/claude-1000/rv.png'], check=True)
        im = Image.open('/tmp/claude-1000/rv.png').convert('RGB')
        im.crop((365, 64, 1106, 850)).save(cikti)  # yalnızca 3B görünüm alanı
        print(cikti, 'kaydedildi')
    finally:
        subprocess.run(['pkill', '-INT', '-f', '[r]viz2 -d /tmp/claude-1000/rviz_gecici'])
        p.wait(timeout=20)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
