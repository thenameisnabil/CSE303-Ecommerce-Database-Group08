import re, sys, os
W = sys.argv[1]  # path to unpacked/word
TNR = '<w:rFonts w:ascii="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman" w:hAnsi="Times New Roman"/>'
def rw(name, fn):
    p = os.path.join(W, name)
    s = open(p, encoding='utf-8').read()
    s2 = fn(s)
    open(p, 'w', encoding='utf-8', newline='').write(s2)
def common(s):
    s = re.sub(r'<w:rFonts\b[^>]*/>', TNR, s)
    s = re.sub(r'<w:sz w:val="\d+"/>', '<w:sz w:val="24"/>', s)
    s = re.sub(r'<w:szCs w:val="\d+"/>', '<w:szCs w:val="24"/>', s)
    s = re.sub(r'<w:color\b[^>]*/>', '<w:color w:val="000000"/>', s)
    s = re.sub(r'w:fill="2f5496"', 'w:fill="B4C6E7"', s, flags=re.I)
    s = re.sub(r'w:fill="548235"', 'w:fill="E2EFD9"', s, flags=re.I)
    return s
rw('document.xml', common)
rw('footer1.xml', common)
def styles(s):
    s = common(s)
    def bold(m):
        t = m.group(0)
        if '<w:b ' not in t and '<w:b/>' not in t:
            t = t.replace('<w:rPr>', '<w:rPr><w:b w:val="1"/><w:bCs w:val="1"/>', 1)
        return t
    s = re.sub(r'<w:style w:type="paragraph" w:styleId="Heading[123]">.*?</w:style>', bold, s, flags=re.S)
    return s
rw('styles.xml', styles)
rw('numbering.xml', lambda s: s.replace('w:ascii="Calibri" w:cs="Calibri" w:eastAsia="Calibri" w:hAnsi="Calibri"',
    'w:ascii="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman" w:hAnsi="Times New Roman"'))
for f in os.listdir(os.path.join(W, 'theme')):
    rw(os.path.join('theme', f), lambda s: re.sub(r'(<a:(?:latin) typeface=")[^"]*"', r'\1Times New Roman"', s))
print('done')
