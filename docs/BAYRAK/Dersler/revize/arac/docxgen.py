#!/usr/bin/env python3
"""Copy of Hafta 1 biçiminde .docx üretir (yalnızca standart kütüphane + PIL).

Kullanım:
    python3 arac/docxgen.py kaynak/hafta2.txt cikti/Hafta_2.docx

Girdi dosyası satır tabanlı bir işaretleme dilidir; ayrıntılar DURUM.md'deki
"Üretici tasarımı" bölümündedir. Yollar revize/ klasörüne göredir.
İçindekiler sayfa numaraları iki geçişle (LibreOffice → PDF → pdftotext) bulunur.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = os.path.join(HERE, 'base')

TEAL = '007f9a'
FONT = {
    'cons': '<w:rFonts w:ascii="Consolas" w:cs="Consolas" w:eastAsia="Consolas" w:hAnsi="Consolas"/>',
    'tnr': '<w:rFonts w:ascii="Times New Roman" w:cs="Times New Roman" '
           'w:eastAsia="Times New Roman" w:hAnsi="Times New Roman"/>',
    'cal': '<w:rFonts w:ascii="Calibri" w:cs="Calibri" w:eastAsia="Calibri" w:hAnsi="Calibri"/>',
}

# Kutu türü: (zemin, kenarlık, etiket rengi, varsayılan etiket)
BOXES = {
    'bilgi': ('f2f4f7', 'd7dee6', TEAL, 'BİLGİ'),
    'not': ('f5f6f8', 'dde3e9', '5b6b7a', 'Not'),
    'egitmen': ('f5f6f8', 'dde3e9', '5b6b7a', 'Eğitmen için hazırlık'),
    'ipucu': ('eff6f8', 'cfe3e8', TEAL, 'İpucu'),
    'hata': ('fcf5ee', 'ead2bc', 'c2571a', 'Sık yapılan hata'),
    'guvenlik': ('faf0f0', 'e4bebe', 'a32424', 'Güvenlik Kuralı'),
    'gercek': ('fcf5ee', 'ead2bc', 'c2571a', 'Gerçek robotta da test edilmeli'),
}

DOC_HEAD = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
    'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
    'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"><w:body>')
SECT = ('<w:sectPr><w:footerReference r:id="rId6" w:type="default"/>'
        '<w:pgSz w:h="16838" w:w="11906" w:orient="portrait"/>'
        '<w:pgMar w:bottom="900" w:top="1080" w:left="1100" w:right="1100" '
        'w:header="708" w:footer="708" w:gutter="0"/><w:pgNumType w:start="1"/></w:sectPr>')


def esc(text):
    return escape(text, {'"': '&quot;'})


# ---------------------------------------------------------------- satırlar


def rpr(font='', b=False, i=False, color=None, sz=None):
    s = FONT.get(font, '')
    if b:
        s += '<w:b w:val="1"/><w:bCs w:val="1"/>'
    if i:
        s += '<w:i w:val="1"/><w:iCs w:val="1"/>'
    if color:
        s += f'<w:color w:val="{color}"/>'
    if sz:
        s += f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
    return s


def run(text, props=''):
    return f'<w:r><w:rPr>{props}</w:rPr><w:t xml:space="preserve">{esc(text)}</w:t></w:r>'


INLINE = re.compile(r'(\*\*.+?\*\*|`[^`]+`|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*]))')


def inline(text, color=None, sz=None, b=False):
    """**kalın**, `kod` ve *italik* işaretlerini satırlara çevirir."""
    out = []
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith('**') and part.endswith('**') and len(part) > 4:
            out.extend(inline(part[2:-2], color, sz, True))
        elif part.startswith('`') and part.endswith('`') and len(part) > 2:
            out.append(run(part[1:-1], rpr('cons', b=b, color=TEAL, sz=20)))
        elif part.startswith('*') and part.endswith('*') and len(part) > 2:
            out.append(run(part[1:-1], rpr(b=b, i=True, color=color, sz=sz)))
        else:
            out.append(run(part, rpr(b=b, color=color, sz=sz)))
    return ''.join(out)


def ppr(style=None, keep=False, pagebreak=False, num=None, bdr='', tabs='', before=None,
        after=None, line=None, ind='', jc=None):
    s = ''
    if style:
        s += f'<w:pStyle w:val="{style}"/>'
    if keep:
        s += '<w:keepNext w:val="1"/>'
    if pagebreak:
        s += '<w:pageBreakBefore w:val="1"/>'
    if num is not None:
        s += f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num}"/></w:numPr>'
    s += bdr + tabs
    sp = ''
    if before is not None:
        sp += f' w:before="{before}"'
    if after is not None:
        sp += f' w:after="{after}"'
    if line is not None:
        sp += f' w:line="{line}"'
    if sp:
        s += f'<w:spacing{sp} w:lineRule="auto"/>'
    s += ind
    if jc:
        s += f'<w:jc w:val="{jc}"/>'
    return s


def para(props, runs):
    return f'<w:p><w:pPr>{props}</w:pPr>{runs}</w:p>'


def border(sides, color, sz, val='single'):
    return '<w:pBdr>' + ''.join(
        f'<w:{s} w:color="{color}" w:space="0" w:sz="{sz}" w:val="{val}"/>' for s in sides) + '</w:pBdr>'


def ind(left, hanging=None, first=None):
    s = f'<w:ind w:left="{left}"'
    if hanging is not None:
        s += f' w:hanging="{hanging}"'
    if first is not None:
        s += f' w:firstLine="{first}"'
    return s + '/>'


# ---------------------------------------------------------------- tablolar


def table(cells_rows, widths, borders='', grid_inside=False, mar=(110, 150, 110, 150)):
    """cells_rows: [(trPr, [(tcPr_ek, içerik_xml), ...]), ...]"""
    bx = ''
    if borders:
        sides = ['top', 'left', 'bottom', 'right'] + (['insideH', 'insideV'] if grid_inside else [])
        bx = '<w:tblBorders>' + ''.join(
            f'<w:{s} w:color="{borders}" w:space="0" w:sz="4" w:val="single"/>' for s in sides) + '</w:tblBorders>'
    grid = ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    out = [f'<w:tbl><w:tblPr><w:tblStyle w:val="Table1"/><w:tblW w:w="{sum(widths)}.0" w:type="dxa"/>'
           f'<w:jc w:val="left"/>{bx}<w:tblLayout w:type="fixed"/><w:tblLook w:val="0400"/></w:tblPr>'
           f'<w:tblGrid>{grid}</w:tblGrid>']
    for tr, cells in cells_rows:
        out.append(f'<w:tr><w:trPr>{tr}</w:trPr>')
        for (extra, content), w in zip(cells, widths):
            m = mar if 'tcMar' not in extra else None
            mx = ''
            if m:
                mx = (f'<w:tcMar><w:top w:w="{m[0]}.0" w:type="dxa"/><w:left w:w="{m[1]}.0" w:type="dxa"/>'
                      f'<w:bottom w:w="{m[2]}.0" w:type="dxa"/><w:right w:w="{m[3]}.0" w:type="dxa"/></w:tcMar>')
            out.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{extra}{mx}</w:tcPr>{content}</w:tc>')
        out.append('</w:tr>')
    out.append('</w:tbl>')
    return ''.join(out)


def shd(fill):
    return f'<w:shd w:fill="{fill}" w:val="clear"/>'


def one_cell(fill, bordercolor, content, mar=(110, 150, 110, 150), split=False):
    tr = f'<w:cantSplit w:val="{0 if split else 1}"/><w:tblHeader w:val="0"/>'
    return table([(tr, [(shd(fill), content)])], [9700], bordercolor, mar=mar)


def spacer():
    return para(ppr(after=60), '')


# ---------------------------------------------------------------- belge


class Doc:

    def __init__(self):
        self.body = []
        self.images = []          # (rId, yol)
        self.headings = []        # (seviye, metin)
        self.nums = ['bullet']    # numId 1 = madde, sonrakiler numaralı listeler
        self.toc_index = None
        self.pages = {}
        self.section = ''

    def add(self, xml):
        self.body.append(xml)

    def new_list(self):
        self.nums.append('decimal')
        return len(self.nums)

    # --- başlık alanı
    def kicker(self, text):
        self.add(para(ppr(after=120, jc='center'), run(text, rpr(color='6e6e6e', sz=17))))

    def title(self, text):
        self.headings.append((1, text))
        self.add(para(ppr(style='Heading1', bdr=border(['bottom'], TEAL, 10), before=40, after=120, jc='center'),
                      run(text)))

    def subtitle(self, text):
        self.add(para(ppr(after=260, jc='center'), run(text, rpr(i=True, color='6e6e6e'))))

    def toc(self):
        self.add(para(ppr(bdr=border(['top', 'bottom'], 'dde3e9', 6), before=60, after=160, jc='center'),
                      run('İçindekiler', rpr(b=True, color=TEAL, sz=26))))
        self.toc_index = len(self.body)
        self.add('')  # sonradan doldurulur

    def toc_xml(self):
        out = []
        n = len(self.headings)
        for k, (lvl, text) in enumerate(self.headings):
            page = str(self.pages.get(k, '00'))
            if lvl == 1:
                props, left, after = rpr('cal', b=True, color='222222', sz=21), 0, 90
            else:
                props, left, after = rpr('cal', color=TEAL, sz=20), 300 if lvl == 2 else 620, 40
            begin = ''
            if k == 0:
                begin = ('<w:r><w:fldChar w:fldCharType="begin"/><w:instrText xml:space="preserve"> TOC \\h \\u \\z \\t '
                         '&quot;Heading 1,1,Heading 2,2,Heading 3,3,&quot;</w:instrText>'
                         '<w:fldChar w:fldCharType="separate"/></w:r>')
            end = '<w:r><w:fldChar w:fldCharType="end"/></w:r>' if k == n - 1 else ''
            pp = ppr(tabs='<w:tabs><w:tab w:val="right" w:leader="none" w:pos="9700"/></w:tabs>',
                     after=after, line=264, ind=ind(left, first=0), jc='left')
            r = (f'<w:r><w:rPr>{props}</w:rPr><w:t xml:space="preserve">{esc(text)}</w:t><w:tab/>'
                 f'<w:t xml:space="preserve">{page}</w:t></w:r>')
            out.append(para(pp, begin + r + end))
        return ''.join(out)

    # --- başlıklar ve metin
    def h2(self, text, pagebreak=False):
        self.section = text
        self.headings.append((2, text))
        self.add(para(ppr(style='Heading2', keep=True, pagebreak=pagebreak, bdr=border(['bottom'], 'dde3e9', 6),
                          before=260, after=120), run(text)))

    def h3(self, text):
        self.headings.append((3, text))
        self.add(para(ppr(style='Heading3', keep=True, before=200, after=80), run(text)))

    def p(self, text):
        self.add(para(ppr(after=150, line=264, jc='both'), inline(text)))

    def label(self, text):
        head, _, rest = text.partition(':')
        self.add(para(ppr(after=150, line=264, jc='both'), run(head + ':', rpr(b=True)) + inline(rest)))

    def bullet(self, text):
        jc = 'left' if self.section == 'Kaynakça' else 'both'
        self.add(para(ppr(num=1, after=60, line=260, ind=ind(420, hanging=240), jc=jc), inline(text)))

    def sure(self, text):
        self.add(para(ppr(after=140), run(text, rpr(i=True, color='6e6e6e', sz=18))))

    def term(self, term, text):
        self.add(para(ppr(after=90, line=264, ind=ind(200, first=0), jc='both'),
                      run(term, rpr(b=True, color=TEAL)) + inline('   ' + text)))

    def check(self, text):
        self.add(para(ppr(after=45, line=262, ind=ind(200, first=0)), run('☐  ', rpr(sz=20)) + inline(text, sz=20)))

    def kodbaslik(self, text):
        self.add(para(ppr(keep=True, before=180, after=60), run(text, rpr('tnr', b=True, sz=24))))

    def pagebreak(self):
        self.add('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

    def caption_table(self, text):
        self.add(para(ppr(before=40, after=180), run(text, rpr(i=True, color='6e6e6e', sz=18))))

    def figure(self, path, caption, width_in=6.0):
        full = os.path.join(ROOT, path)
        w, h = Image.open(full).size
        cx = int(width_in * 914400)
        cy = int(cx * h / w)
        max_cy = int(8.2 * 914400)
        if cy > max_cy:
            cx, cy = int(cx * max_cy / cy), max_cy
        rid = f'rId{100 + len(self.images)}'
        self.images.append((rid, full))
        n = len(self.images)
        name = f'image{n}{os.path.splitext(full)[1].lower()}'
        drawing = (
            f'<w:r><w:rPr/><w:drawing><wp:inline distB="0" distT="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent b="0" l="0" r="0" t="0"/>'
            f'<wp:docPr id="{n}" name="{name}"/><a:graphic><a:graphicData '
            f'uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr>'
            f'<pic:cNvPr id="0" name="{name}"/><pic:cNvPicPr preferRelativeResize="0"/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:srcRect b="0" l="0" r="0" t="0"/><a:stretch>'
            f'<a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/>'
            f'<a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"/><a:ln/></pic:spPr></pic:pic>'
            f'</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
        self.add(para(ppr(keep=True, before=100, after=40, jc='center'), drawing))
        self.add(para(ppr(after=170, jc='center'), run(caption, rpr(i=True, color='6e6e6e', sz=18))))

    # --- kutular
    def callout(self, kind, label, paragraphs):
        fill, bcol, lcol, default = BOXES[kind]
        parts = [para(ppr(keep=True, after=70), run(label or default, rpr(b=True, color=lcol, sz=19)))]
        for k, text in enumerate(paragraphs):
            last = k == len(paragraphs) - 1
            if text.startswith('- '):
                parts.append(para(ppr(after=None if last else 50, line=262, ind=ind(300, hanging=220), jc='both'),
                                  run('•  ', rpr(color=TEAL, sz=19)) + inline(text[2:], color='333333', sz=20)))
            else:
                parts.append(para(ppr(after=None if last else 70, line=262, jc='both'),
                                  inline(text, color='333333', sz=20)))
        self.add(one_cell(fill, bcol, ''.join(parts)))
        self.add(spacer())

    def code(self, lines):
        parts = [para(ppr(line=264), run(line, rpr('tnr', sz=24)) if line else '') for line in lines]
        self.add(one_cell('95dcf7', '', ''.join(parts), mar=(120, 180, 120, 140), split=len(lines) > 30))
        self.add(spacer())

    def yonerge(self, title, minutes, items):
        num = self.new_list()
        parts = [para(ppr(keep=True, after=60), run(title, rpr(b=True, color=TEAL, sz=20)) +
                      (run(f'   · {minutes}', rpr(color='6e6e6e', sz=18)) if minutes else ''))]
        for kind, text in items:
            if kind == 'duzenek':
                parts.append(para(ppr(keep=True, after=90), run('Düzenek: ', rpr(b=True, color='444444', sz=19)) +
                                  inline(text, color='444444', sz=19)))
            elif kind == 'adim':
                parts.append(para(ppr(num=num, after=55, line=262, ind=ind(380, hanging=280), jc='left'),
                                  inline(text)))
            elif kind == 'cikti':
                parts.append(para(ppr(before=90, after=40), run('Çıktı: ', rpr(b=True)) + inline(text)))
            elif kind == 'kabul':
                parts.append(para(ppr(before=60, after=40), run('Kabul ölçütleri', rpr(b=True))))
            elif kind == 'olcut':
                parts.append(para(ppr(after=30, line=260, ind=ind(200, first=0)),
                                  run('☐  ', rpr(sz=20)) + inline(text, sz=20)))
            else:
                parts.append(para(ppr(after=70, line=262, jc='both'), inline(text, color='333333', sz=20)))
        self.add(one_cell('f2f6fa', 'd3e0ea', ''.join(parts), split=True))
        self.add(spacer())

    def degerlendir(self, title, intro, questions, notes):
        parts = [para(ppr(keep=True, after=70), run(title, rpr(b=True, color=TEAL, sz=20)))]
        for text in intro:
            parts.append(para(ppr(after=80, line=262, jc='both'), inline(text, color='6e6e6e', sz=20)))
        for q in questions:
            parts.append(para(ppr(after=50, line=262, ind=ind(300, hanging=220), jc='both'),
                              run('➤  ', rpr(color=TEAL, sz=19)) + inline(q, color='333333', sz=20)))
        if notes:
            parts.append(para(ppr(before=80, line=262), run(notes, rpr(b=True, color='6e6e6e', sz=19))))
        self.add(one_cell('f2f4f7', 'd7dee6', ''.join(parts), split=True))
        self.add(spacer())

    def ilave(self, rows):
        out = []
        for kind, title, lines in rows:
            fill = 'eff6f8' if kind == 'kopru' else 'f6f7f9'
            parts = [para(ppr(after=70), run(title, rpr(b=True, color=TEAL, sz=20)))]
            for text in lines:
                if text.startswith('İpucu:'):
                    parts.append(para(ppr(before=40, jc='both'), run('İpucu: ', rpr(b=True, color='6e6e6e', sz=19)) +
                                      inline(text[6:].strip(), color='333333', sz=20)))
                elif text.startswith('- '):
                    parts.append(para(ppr(after=40, line=262, ind=ind(300, hanging=220), jc='both'),
                                      run('•  ', rpr(color=TEAL, sz=19)) + inline(text[2:], color='333333', sz=20)))
                else:
                    parts.append(para(ppr(after=60, line=262, jc='both'), inline(text, color='333333', sz=20)))
            out.append(('<w:cantSplit w:val="1"/><w:tblHeader w:val="0"/>', [(shd(fill), ''.join(parts))]))
        self.add(table(out, [9700], 'dde3e9'))
        self.add(spacer())

    def data_table(self, rows, widths, caption):
        if not widths:
            widths = [9700 // len(rows[0])] * len(rows[0])
            widths[-1] += 9700 - sum(widths)
        cells_rows = []
        head = rows[0]
        hc = '<w:vAlign w:val="center"/>'
        cells = []
        for text in head:
            cells.append((shd(TEAL) + _mar(60, 110) + hc,
                          para(ppr(keep=True), inline(text, color='ffffff', sz=19, b=True))))
        cells_rows.append(('<w:cantSplit w:val="0"/><w:tblHeader w:val="1"/>', cells))
        for row in rows[1:]:
            cells = []
            for text in row:
                cells.append((shd('ffffff') + _mar(55, 110) + hc,
                              ''.join(para(ppr(keep=True, line=258), inline(t, sz=20)) for t in text.split('<br>'))))
            cells_rows.append(('<w:cantSplit w:val="1"/><w:tblHeader w:val="0"/>', cells))
        self.add(table(cells_rows, widths, 'dde3e9', grid_inside=True))
        if caption:
            self.caption_table(caption)

    # --- paket
    def document_xml(self):
        body = list(self.body)
        if self.toc_index is not None:
            body[self.toc_index] = self.toc_xml()
        return DOC_HEAD + ''.join(body) + SECT + '</w:body></w:document>'

    def numbering_xml(self):
        src = open(os.path.join(BASE, 'word', 'numbering.xml'), encoding='utf-8').read()
        head = src[:src.index('<w:abstractNum ')]
        abstracts = {m.group(1): m.group(0) for m in
                     re.finditer(r'<w:abstractNum [^>]*w:abstractNumId="(\d+)"[^>]*>.*?</w:abstractNum>',
                                 src, flags=re.S)}
        out = [head]
        for k, kind in enumerate(self.nums, start=1):
            tpl = abstracts['3'] if kind == 'bullet' else abstracts['1']
            out.append(re.sub(r'w:abstractNumId="\d+"', f'w:abstractNumId="{k}"', tpl, count=1))
        for k in range(1, len(self.nums) + 1):
            out.append(f'<w:num w:numId="{k}"><w:abstractNumId w:val="{k}"/></w:num>')
        out.append('</w:numbering>')
        return ''.join(out)

    def save(self, path):
        rels = [
            ('rId1', 'theme', 'theme/theme1.xml'),
            ('rId2', 'settings', 'settings.xml'),
            ('rId3', 'fontTable', 'fontTable.xml'),
            ('rId4', 'numbering', 'numbering.xml'),
            ('rId5', 'styles', 'styles.xml'),
            ('rId6', 'footer', 'footer1.xml'),
        ]
        ns = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
        rel_xml = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
        for rid, kind, target in rels:
            rel_xml.append(f'<Relationship Id="{rid}" Type="{ns}{kind}" Target="{target}"/>')
        media = []
        for k, (rid, full) in enumerate(self.images, start=1):
            name = f'image{k}{os.path.splitext(full)[1].lower()}'
            media.append((name, full))
            rel_xml.append(f'<Relationship Id="{rid}" Type="{ns}image" Target="media/{name}"/>')
        rel_xml.append('</Relationships>')
        ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default ContentType="application/xml" Extension="xml"/>'
              '<Default ContentType="image/png" Extension="png"/>'
              '<Default ContentType="image/jpeg" Extension="jpg"/>'
              '<Default ContentType="application/vnd.openxmlformats-package.relationships+xml" Extension="rels"/>'
              '<Override ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml" '
              'PartName="/word/document.xml"/>'
              '<Override ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml" '
              'PartName="/word/styles.xml"/>'
              '<Override ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml" '
              'PartName="/word/settings.xml"/>'
              '<Override ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.fontTable+xml" '
              'PartName="/word/fontTable.xml"/>'
              '<Override ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml" '
              'PartName="/word/numbering.xml"/>'
              '<Override ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml" '
              'PartName="/word/footer1.xml"/>'
              '<Override ContentType="application/vnd.openxmlformats-officedocument.theme+xml" '
              'PartName="/word/theme/theme1.xml"/></Types>')
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('[Content_Types].xml', ct)
            z.write(os.path.join(BASE, '_rels', '.rels'), '_rels/.rels')
            z.writestr('word/document.xml', self.document_xml())
            z.writestr('word/_rels/document.xml.rels', ''.join(rel_xml))
            z.writestr('word/numbering.xml', self.numbering_xml())
            for part in ('styles.xml', 'settings.xml', 'fontTable.xml', 'footer1.xml'):
                z.write(os.path.join(BASE, 'word', part), 'word/' + part)
            z.write(os.path.join(BASE, 'word', 'theme', 'theme1.xml'), 'word/theme/theme1.xml')
            for name, full in media:
                z.write(full, 'word/media/' + name)


def _mar(tb, lr):
    return (f'<w:tcMar><w:top w:w="{tb}.0" w:type="dxa"/><w:left w:w="{lr}.0" w:type="dxa"/>'
            f'<w:bottom w:w="{tb}.0" w:type="dxa"/><w:right w:w="{lr}.0" w:type="dxa"/></w:tcMar>')


# ---------------------------------------------------------------- ayrıştırıcı


LABEL = re.compile(r'\b(Şekil|Tablo) #(\w+)')
LABEL_EK = re.compile(r"\b(Şekil|Tablo) #(\w+)(?:'(\w+))?")

# Sayının okunuşunun son sözcüğü: (son ünlü, ünlüyle mi bitiyor, sert ünsüzle mi bitiyor)
_BIRLER = {1: 'bir', 2: 'iki', 3: 'üç', 4: 'dört', 5: 'beş', 6: 'altı', 7: 'yedi', 8: 'sekiz', 9: 'dokuz'}
_ONLAR = {1: 'on', 2: 'yirmi', 3: 'otuz', 4: 'kırk', 5: 'elli'}


def turkce_ek(numara, ek):
    """'2.4' + 'den' -> 'ten' gibi: eki sayının okunuşuna göre ses uyumuna uydurur."""
    k = int(numara.split('.')[-1])
    soz = _BIRLER[k % 10] if k % 10 else _ONLAR[k // 10]
    unlu = [c for c in soz if c in 'aeıioöuü'][-1]
    unluyle = soz[-1] in 'aeıioöuü'
    sert = soz[-1] in 'fstkçşhp'
    e2 = 'e' if unlu in 'eiöü' else 'a'
    e4 = {'e': 'i', 'i': 'i', 'a': 'ı', 'ı': 'ı', 'o': 'u', 'u': 'u', 'ö': 'ü', 'ü': 'ü'}[unlu]
    d = 't' if sert else 'd'
    if ek.endswith('ki'):
        return d + e2 + 'ki'
    if ek[0] in 'dt' and ek.endswith('n'):
        return d + e2 + 'n'
    if ek[0] in 'dt' and len(ek) == 2:
        return d + e2
    if ek in ('e', 'a', 'ye', 'ya'):
        return ('y' if unluyle else '') + e2
    if ek in ('i', 'ı', 'u', 'ü', 'yi', 'yı', 'yu', 'yü'):
        return ('y' if unluyle else '') + e4
    if ek.endswith('n') and ek[-2] in 'iıuü':
        return ('n' if unluyle else '') + e4 + 'n'
    return ek


def number_labels(text):
    """'Şekil #ad' ve 'Tablo #ad' etiketlerini açıklama sırasına göre 'Şekil N.k' yapar.

    Etiketten sonra gelen ek ("Tablo #ad'den") sayının okunuşuna göre düzeltilir.
    """
    week = re.search(r'^@title (\d+)\. HAFTA', text, flags=re.M)
    week = week.group(1) if week else '0'
    numbers, count = {}, {'Şekil': 0, 'Tablo': 0}
    for line in text.split('\n'):
        if line.startswith(('@fig ', '@table ')):
            for kind, name in LABEL.findall(line):
                if (kind, name) not in numbers:
                    count[kind] += 1
                    numbers[(kind, name)] = f'{week}.{count[kind]}'

    def repl(m):
        key = (m.group(1), m.group(2))
        if key not in numbers:
            raise SystemExit(f'tanımsız etiket: {m.group(0)}')
        ek = f"'{turkce_ek(numbers[key], m.group(3))}" if m.group(3) else ''
        return f'{m.group(1)} {numbers[key]}{ek}'
    return LABEL_EK.sub(repl, text)


def parse(src):
    doc = Doc()
    lines = number_labels(open(src, encoding='utf-8').read()).split('\n')
    i = 0
    buf = []
    ilave_rows = []

    def flush():
        if buf:
            doc.p(' '.join(s.strip() for s in buf))
            buf.clear()

    def flush_ilave():
        if ilave_rows:
            doc.ilave(list(ilave_rows))
            ilave_rows.clear()

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if s.startswith('%'):
            i += 1
            continue
        if not s:
            flush()
            i += 1
            continue
        if not s.startswith(':::') and ilave_rows:
            flush_ilave()
        if s.startswith('::: '):
            flush()
            kind, _, rest = s[4:].partition(' ')
            block = []
            i += 1
            while i < len(lines) and lines[i].strip() != ':::':
                block.append(lines[i])
                i += 1
            i += 1
            if kind in ('ilave', 'kopru'):
                title = rest.replace(' | ', '   ')
                ilave_rows.append((kind, title, _paragraphs(block)))
                continue
            flush_ilave()
            if kind == 'kod':
                while block and not block[-1].strip():
                    block.pop()
                doc.code([b.rstrip() for b in block])
            elif kind == 'yonerge':
                title, _, minutes = rest.partition(' | ')
                doc.yonerge(title, minutes, _yonerge_items(block))
            elif kind == 'degerlendir':
                intro, qs, notes = [], [], ''
                for t in _paragraphs(block):
                    if t.startswith('> '):
                        qs.append(t[2:])
                    elif t.startswith('Notlar'):
                        notes = t
                    else:
                        intro.append(t)
                doc.degerlendir(rest, intro, qs, notes)
            elif kind in BOXES:
                doc.callout(kind, rest, _paragraphs(block))
            else:
                raise SystemExit(f'bilinmeyen kutu: {kind} (satır {i})')
            continue
        flush_ilave()
        if s.startswith('@'):
            flush()
            cmd, _, rest = s[1:].partition(' ')
            if cmd == 'table':
                caption, _, w = rest.partition(' | ')
                widths = [int(x) for x in w.split(',')] if w else None
                rows = []
                i += 1
                while lines[i].strip() != '@endtable':
                    t = lines[i].strip()
                    if t.startswith('|'):
                        rows.append([c.strip() for c in t.strip('|').split(' | ')])
                    i += 1
                i += 1
                doc.data_table(rows, widths, caption)
                continue
            if cmd == 'fig':
                parts = [x.strip() for x in rest.split(' | ')]
                doc.figure(parts[0], parts[1], float(parts[2]) if len(parts) > 2 else 6.0)
            elif cmd == 'term':
                term, _, text = rest.partition(' | ')
                doc.term(term, text)
            elif cmd in ('kicker', 'title', 'subtitle', 'sure', 'check', 'kodbaslik', 'label'):
                getattr(doc, cmd)(rest)
            elif cmd == 'toc':
                doc.toc()
            elif cmd == 'pagebreak':
                doc.pagebreak()
            else:
                raise SystemExit(f'bilinmeyen komut: @{cmd}')
            i += 1
            continue
        if s.startswith('##! '):
            flush()
            doc.h2(s[4:], pagebreak=True)
        elif s.startswith('### '):
            flush()
            doc.h3(s[4:])
        elif s.startswith('## '):
            flush()
            doc.h2(s[3:])
        elif s.startswith('- '):
            flush()
            doc.bullet(s[2:])
        else:
            buf.append(s)
        i += 1
    flush()
    flush_ilave()
    return doc


def _paragraphs(block):
    """Boş satırla ayrılmış paragraflar; '- ', '> ', 'İpucu:' satırları tek başına durur."""
    out, cur = [], []
    for raw in block:
        t = raw.strip()
        if not t:
            if cur:
                out.append(' '.join(cur))
                cur = []
            continue
        if t.startswith(('- ', '> ', 'İpucu:', 'Notlar')):
            if cur:
                out.append(' '.join(cur))
                cur = []
            out.append(t)
        else:
            cur.append(t)
    if cur:
        out.append(' '.join(cur))
    return out


def _yonerge_items(block):
    items = []
    lines = []
    for raw in block:
        t = raw.strip()
        if not t:
            continue
        if raw.startswith((' ', '\t')) and lines:
            lines[-1] += ' ' + t      # girintili satır öncekinin devamıdır
        else:
            lines.append(t)
    for t in lines:
        if t.startswith('Düzenek:'):
            items.append(('duzenek', t[8:].strip()))
        elif re.match(r'^\d+\. ', t):
            items.append(('adim', t.split(' ', 1)[1]))
        elif t.startswith('Çıktı:'):
            items.append(('cikti', t[6:].strip()))
        elif t.startswith('Kabul'):
            items.append(('kabul', ''))
        elif t.startswith('- [ ] '):
            items.append(('olcut', t[6:]))
        else:
            items.append(('metin', t))
    return items


# ---------------------------------------------------------------- sayfa numaraları


def norm(text):
    return re.sub(r'\s+', '', text).lower()


def find_pages(docx, doc):
    tmp = tempfile.mkdtemp()
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', tmp, docx],
                   check=True, capture_output=True)
    pdf = os.path.join(tmp, os.path.splitext(os.path.basename(docx))[0] + '.pdf')
    text = subprocess.run(['pdftotext', '-layout', pdf, '-'], check=True, capture_output=True,
                          text=True).stdout
    shutil.rmtree(tmp)
    pages = text.split('\f')
    # İçindekiler sayfaları: satırları "00" ile biten sayfalar
    toc_end = 0
    for k, pg in enumerate(pages):
        if sum(1 for ln in pg.split('\n') if re.search(r'\s00\s*$', ln)) >= 3:
            toc_end = k
    found = {}
    cur = toc_end + 1
    for k, (lvl, text) in enumerate(doc.headings):
        if lvl == 1:
            found[k] = 1
            continue
        key = norm(text)[:40]
        for p in range(cur, len(pages)):
            if key in norm(pages[p]):
                found[k] = p + 1
                cur = p
                break
    return found, len(pages) - 1


def build(src, out):
    doc = parse(src)
    doc.save(out)
    if doc.toc_index is not None:
        doc.pages, npages = find_pages(out, doc)
        missing = [doc.headings[k][1] for k in range(len(doc.headings)) if k not in doc.pages]
        doc.save(out)
        print(f'{out}: {npages} sayfa, {len(doc.images)} görsel'
              + (f'; sayfası bulunamayan başlıklar: {missing}' if missing else ''))


if __name__ == '__main__':
    build(os.path.join(ROOT, sys.argv[1]) if not os.path.isabs(sys.argv[1]) else sys.argv[1],
          os.path.join(ROOT, sys.argv[2]) if not os.path.isabs(sys.argv[2]) else sys.argv[2])
