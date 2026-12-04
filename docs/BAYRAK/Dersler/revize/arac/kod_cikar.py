"""Kitap metnindeki "@kodbaslik <dosya> dosyası" + kod kutusu çiftlerini dosyaya yazar.

Böylece test edilen kod ile kitaptaki kod birebir aynı olur.
    python3 arac/kod_cikar.py kaynak/hafta1.txt kaynak/kod/hafta1
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(src, out):
    lines = open(os.path.join(ROOT, src), encoding='utf-8').read().split('\n')
    os.makedirs(os.path.join(ROOT, out), exist_ok=True)
    i = 0
    while i < len(lines):
        m = re.match(r'@kodbaslik (\S+) dosyası', lines[i])
        if m and lines[i + 1].strip() == '::: kod':
            name = m.group(1)
            j = i + 2
            body = []
            while lines[j].strip() != ':::':
                body.append(lines[j].rstrip())
                j += 1
            text = '\n'.join(b if b.strip() else '' for b in body).rstrip() + '\n'
            path = os.path.join(ROOT, out, os.path.basename(name))
            open(path, 'w', encoding='utf-8').write(text)
            print('yazıldı:', os.path.relpath(path, ROOT))
            i = j
        i += 1


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
