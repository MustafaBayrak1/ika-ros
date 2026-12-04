import re, sys
from xml.etree import ElementTree as ET
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
path=sys.argv[1]
d=open(path,encoding='utf-8').read()
body=d[d.index('<w:body>')+8:d.rindex('</w:body>')]
# split top-level elements by scanning depth
i=0; elems=[]
pat=re.compile(r'<(/?)(w:p|w:tbl|w:sectPr)\b[^>]*?(/?)>')
depth=0; start=None; tag=None
for m in pat.finditer(body):
    closing, name, selfclose = m.group(1), m.group(2), m.group(3)
    if selfclose: 
        if depth==0: elems.append((name, m.group(0)))
        continue
    if not closing:
        if depth==0: start=m.start(); tag=name
        if name==tag: depth+=1
    else:
        if name==tag:
            depth-=1
            if depth==0:
                elems.append((tag, body[start:m.end()]))
def txt(x): return ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>',x))
for k,(name,x) in enumerate(elems):
    if name=='w:p':
        ps=re.search(r'<w:pStyle w:val="([^"]+)"',x); num=re.search(r'<w:numId w:val="(\d+)"',x)
        ilvl=re.search(r'<w:ilvl w:val="(\d+)"',x)
        jc=re.search(r'<w:jc w:val="(\w+)"',x)
        shd=re.findall(r'w:fill="([0-9a-fA-F]{6})"',x)
        img='IMG' if 'r:embed' in x else ''
        bdr='BDR' if '<w:pBdr>' in x else ''
        print(f'{k:4d} P  {ps.group(1) if ps else "-":10s} num={num.group(1) if num else "-"}/{ilvl.group(1) if ilvl else "-"} jc={jc.group(1) if jc else "-"} {img}{bdr} shd={",".join(sorted(set(shd)))[:30]} | {txt(x)[:90]}')
    elif name=='w:tbl':
        rows=x.count('<w:tr '); rows+=x.count('<w:tr>')
        cols=len(re.findall(r'<w:gridCol ',x))
        shd=sorted(set(re.findall(r'w:fill="([0-9a-fA-F]{6})"',x)))
        print(f'{k:4d} T  rows={rows} cols={cols} shd={",".join(shd)[:40]} | {txt(x)[:90]}')
    else:
        print(f'{k:4d} {name}')
