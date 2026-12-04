import re
def split_body(d):
    body=d[d.index('<w:body>')+8:d.rindex('</w:body>')]
    pat=re.compile(r'<(/?)(w:p|w:tbl|w:sectPr)\b[^>]*?(/?)>')
    depth=0; start=None; tag=None; elems=[]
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
                if depth==0: elems.append((tag, body[start:m.end()]))
    return elems
def clean(x):
    x=re.sub(r' w:rsid\w*="[^"]*"','',x)
    x=re.sub(r' w14:paraId="[^"]*"','',x)
    x=re.sub(r'<w:commentRangeStart w:id="\d+"/>|<w:commentRangeEnd w:id="\d+"/>','',x)
    x=re.sub(r'<w:r><w:rPr>(?:(?!</w:r>).)*?<w:commentReference w:id="\d+"/></w:r>','',x,flags=re.S)
    x=re.sub(r'<w:r><w:commentReference w:id="\d+"/></w:r>','',x)
    return x
