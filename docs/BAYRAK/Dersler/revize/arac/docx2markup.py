#!/usr/bin/env python3
"""Copy of biçimindeki bir .docx'i docxgen işaretleme diline çevirir (verilen dosyaya yazmaz).

Kullanım:
    python3 arac/docx2markup.py <girdi.docx> <çıktı.txt> <şekil_klasörü> <hafta_no>
"""

import os
import re
import sys
import zipfile
from xml.sax.saxutils import unescape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from split import clean, split_body  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def un(text):
    return unescape(text, {'&quot;': '"', '&apos;': "'"})


def paragraphs(xml):
    return re.findall(r'<w:p[ >].*?</w:p>', xml, flags=re.S)


def runs_markup(p):
    """Bir paragrafın satırlarını **kalın**, `kod`, *italik* işaretleriyle döndürür."""
    segs = []
    for r in re.findall(r'<w:r>.*?</w:r>|<w:r [^>]*>.*?</w:r>', p, flags=re.S):
        props = re.search(r'<w:rPr>(.*?)</w:rPr>', r, flags=re.S)
        props = props.group(1) if props else ''
        text = ''
        for m in re.finditer(r'<w:t[^>]*>([^<]*)</w:t>|<w:tab/>', r):
            text += un(m.group(1)) if m.group(1) is not None else '\t'
        if not text:
            continue
        code = 'Consolas' in props
        bold = '<w:b w:val="1"/>' in props
        ital = '<w:i w:val="1"/>' in props
        if segs and segs[-1][1:] == (code, bold, ital):
            segs[-1][0] += text
        else:
            segs.append([text, code, bold, ital])
    out = ''
    for text, code, bold, ital in segs:
        lead = text[:len(text) - len(text.lstrip())]
        trail = text[len(text.rstrip()):]
        core = text.strip()
        if not core:
            out += text
            continue
        if code:
            core = f'`{core}`'
        if ital:
            core = f'*{core}*'
        if bold:
            core = f'**{core}**'
        out += lead + core + trail
    return out


def plain(p):
    return ''.join(un(t) for t in re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))


def main(src, out, figdir, week):
    z = zipfile.ZipFile(src)
    d = z.read('word/document.xml').decode('utf-8')
    rels = dict(re.findall(r'Id="([^"]+)"[^>]*Target="(media/[^"]+)"', z.read('word/_rels/document.xml.rels').decode()))
    os.makedirs(os.path.join(ROOT, figdir), exist_ok=True)
    elems = [(n, clean(x)) for n, x in split_body(d)]
    lines = []
    pending_fig = None
    pending_table = None
    in_toc = False
    fig_no = 0

    def emit(*xs):
        lines.extend(xs)

    for idx, (name, x) in enumerate(elems):
        if name == 'w:sectPr':
            continue
        if name == 'w:p':
            text = plain(x)
            style = re.search(r'<w:pStyle w:val="([^"]+)"', x)
            style = style.group(1) if style else ''
            if 'TOC \\h' in x or text == 'İçindekiler':
                if text == 'İçindekiler':
                    emit('@toc', '')
                in_toc = True
                continue
            if in_toc and style != 'Heading2':
                continue
            in_toc = False
            if 'r:embed' in x:
                rid = re.search(r'r:embed="([^"]+)"', x).group(1)
                cx = int(re.search(r'<wp:extent cx="(\d+)"', x).group(1))
                pending_fig = (rels[rid], round(cx / 914400, 2))
                continue
            cap_style = '<w:i w:val="1"/>' in x and '6e6e6e' in x and 'w:val="18"' in x
            if cap_style and text.startswith('Şekil') and pending_fig:
                fig_no += 1
                m = re.match(r'Şekil (\d+)\.(\d+)', text)
                fname = f'sekil_{m.group(1)}_{m.group(2)}.png' if m else f'sekil_{fig_no}.png'
                with open(os.path.join(ROOT, figdir, fname), 'wb') as f:
                    f.write(z.read('word/' + pending_fig[0]))
                emit(f'@fig {figdir}/{fname} | {text} | {pending_fig[1]}', '')
                pending_fig = None
                continue
            if cap_style and text.startswith('Şekil'):
                emit(f'% YER TUTUCU ŞEKİL: {text}', '')
                continue
            if cap_style and text.startswith('Tablo') and pending_table:
                cap, widths, rows = pending_table
                emit(f'@table {text} | {widths}')
                for row in rows:
                    emit('| ' + ' | '.join(row) + ' |')
                emit('@endtable', '')
                pending_table = None
                continue
            if pending_table:
                _, widths, rows = pending_table
                emit(f'@table  | {widths}')
                for row in rows:
                    emit('| ' + ' | '.join(row) + ' |')
                emit('@endtable', '')
                pending_table = None
            if not text.strip():
                continue
            if idx == 0:
                emit('@kicker ' + text)
            elif style == 'Heading1':
                emit('@title ' + text, '')
            elif idx <= 3 and '<w:i w:val="1"/>' in x:
                emit('@subtitle ' + text, '')
            elif style == 'Heading2':
                emit(('##! ' if 'pageBreakBefore w:val="1"' in x else '## ') + text, '')
            elif style == 'Heading3':
                emit('### ' + text, '')
            elif '<w:numId' in x:
                emit('- ' + runs_markup(x).strip())
            elif cap_style and text.startswith('Önerilen'):
                emit('@sure ' + text, '')
            elif text.startswith('☐'):
                emit('@check ' + text.lstrip('☐').strip())
            elif 'Times New Roman' in x and '<w:b w:val="1"/>' in x:
                emit('@kodbaslik ' + text)
            elif '<w:ind w:left="200"' in x and re.search(r'<w:b w:val="1"/>.*?<w:color w:val="007f9a"/>', x):
                m = runs_markup(x)
                term = re.match(r'\*\*(.+?)\*\*\s*(.*)', m)
                emit(f'@term {term.group(1)} | {term.group(2).strip()}' if term else m, '')
            elif text.startswith('Uygulama:'):
                emit('@label ' + runs_markup(x).replace('**Uygulama:**', 'Uygulama:'), '')
            else:
                emit(runs_markup(x).strip(), '')
            continue
        # tablolar
        fills = set(re.findall(r'w:fill="([0-9a-f]{6})"', x))
        ps = paragraphs(x)
        texts = [plain(p) for p in ps]
        if pending_table:
            _, widths, rows = pending_table
            emit(f'@table  | {widths}')
            for row in rows:
                emit('| ' + ' | '.join(row) + ' |')
            emit('@endtable', '')
            pending_table = None
        if '007f9a' in fills:
            grid = re.search(r'<w:tblGrid>(.*?)</w:tblGrid>', x, flags=re.S).group(1)
            grid = re.sub(r'<w:tblGridChange.*', '', grid, flags=re.S)
            widths = ','.join(re.findall(r'<w:gridCol w:w="(\d+)"', grid))
            rows = []
            for tr in re.findall(r'<w:tr>.*?</w:tr>|<w:tr [^>]*>.*?</w:tr>', x, flags=re.S):
                cells = re.findall(r'<w:tc>.*?</w:tc>', tr, flags=re.S)
                row = []
                for c in cells:
                    cps = [runs_markup(p).strip() for p in paragraphs(c)]
                    cps = [t.replace('**', '') if i == 0 and len(rows) == 0 else t for i, t in enumerate(cps)]
                    row.append('<br>'.join(t for t in cps if t))
                rows.append(row)
            pending_table = (None, widths, rows)
        elif '95dcf7' in fills:
            emit('::: kod')
            for p in ps:
                emit(plain(p).replace(' ', ' '))
            emit(':::', '')
        elif 'f2f6fa' in fills:
            title_runs = re.findall(r'<w:t[^>]*>([^<]*)</w:t>', ps[0])
            title = un(title_runs[0]).strip()
            minutes = un(''.join(title_runs[1:])).replace('·', '').strip()
            emit(f'::: yonerge {title} | {minutes}')
            step = 0
            rows = re.findall(r'<w:tr>.*?</w:tr>|<w:tr [^>]*>.*?</w:tr>', x, flags=re.S)
            for p in paragraphs(rows[0])[1:]:
                t = plain(p)
                if t.startswith('Düzenek:'):
                    emit('Düzenek: ' + runs_markup(p).replace('**Düzenek:**', '').strip())
                elif '<w:numId' in p:
                    step += 1
                    emit(f'{step}. ' + runs_markup(p).strip())
                elif t.startswith('Çıktı:'):
                    emit('Çıktı: ' + runs_markup(p).replace('**Çıktı:**', '').strip())
                elif t.startswith('Kabul'):
                    emit('Kabul:')
                elif t.startswith('☐'):
                    emit('- [ ] ' + runs_markup(p).replace('☐', '').strip())
                elif t.strip():
                    emit(runs_markup(p).strip())
            emit(':::', '')
            if len(rows) > 1:
                emit('% YER TUTUCU: ' + plain(rows[1]), '')
        elif any(t.startswith('Değerlendir') for t in texts[:1]):
            emit('::: degerlendir ' + texts[0])
            for p in ps[1:]:
                t = plain(p)
                if t.startswith('➤'):
                    emit('> ' + runs_markup(p).replace('➤', '').strip())
                elif t.startswith('Notlar'):
                    emit(t)
                elif t.strip():
                    emit(runs_markup(p).strip())
            emit(':::', '')
        elif 'f6f7f9' in fills:
            for tr in re.findall(r'<w:tr>.*?</w:tr>|<w:tr [^>]*>.*?</w:tr>', x, flags=re.S):
                tps = paragraphs(tr)
                title = plain(tps[0])
                kind = 'kopru' if 'eff6f8' in tr else 'ilave'
                m = re.match(r'(.*?)\s{2,}([●○]+)$', title)
                emit(f'::: {kind} ' + (f'{m.group(1)} | {m.group(2)}' if m else title))
                for p in tps[1:]:
                    t = plain(p)
                    if t.startswith('İpucu:'):
                        emit('İpucu: ' + runs_markup(p).replace('**İpucu:**', '').strip())
                    elif t.lstrip().startswith('•'):
                        emit('- ' + runs_markup(p).replace('•', '', 1).strip())
                    elif t.strip():
                        emit(runs_markup(p).strip())
                emit(':::', '')
        else:
            label = texts[0].strip()
            kind = {'f2f4f7': 'bilgi', 'fcf5ee': 'hata', 'eff6f8': 'ipucu', 'faf0f0': 'guvenlik'}.get(
                next(iter(fills - {'auto'}), ''), 'not')
            if kind == 'not' and label.startswith('Eğitmen'):
                kind = 'egitmen'
            default = {'bilgi': 'BİLGİ', 'hata': 'Sık yapılan hata', 'ipucu': 'İpucu',
                       'guvenlik': 'Güvenlik Kuralı', 'not': 'Not', 'egitmen': 'Eğitmen için hazırlık'}[kind]
            emit(f'::: {kind}' + ('' if label == default else ' ' + label))
            for k, p in enumerate(ps[1:]):
                t = runs_markup(p).strip()
                if t:
                    if k:
                        emit('')
                    emit(t)
            emit(':::', '')
    out_text = '\n'.join(lines).replace('\n\n\n', '\n\n')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(out_text)
    print(out, len(lines), 'satır')


if __name__ == '__main__':
    main(*sys.argv[1:5])
