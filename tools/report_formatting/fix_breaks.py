import re, sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
# 1) empty paragraphs directly before a page-break paragraph spill onto a page of their own -> drop them
EMPTY = r'<w:p\b[^>]*>(?:<w:pPr>(?:(?!</w:pPr>).)*</w:pPr>)?(?:<w:r\b[^>]*>(?:<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?</w:r>|<w:r\b[^>]*/>)*</w:p>'
BRK = r'(<w:p\b[^>]*>(?:(?!</w:p>).)*?<w:br w:type="page"/>)'
n_before = len(s)
s, n = re.subn(r'(?:' + EMPTY + r')+(?=' + BRK + ')', '', s, flags=re.S)
print('empty runs removed before page breaks:', n, n_before - len(s), 'chars')
# 2) keep "Final B-Tree"/"Final B+ Tree"/"Trees after each split" with the figure that follows
for key in ['>Final B-Tree <', '>Final B+ Tree <', '>Trees after each split:<']:
    idx = 0
    while True:
        k = s.find(key, idx)
        if k < 0: break
        a = max(s.rfind('<w:p>', 0, k), s.rfind('<w:p ', 0, k))
        pp = s.find('<w:pPr>', a)
        if pp != -1 and pp < k and '<w:keepNext' not in s[pp:s.find('</w:pPr>', pp)]:
            s = s[:pp+7] + '<w:keepNext/>' + s[pp+7:]
            print('keepNext added:', key)
        idx = k + 20
open(p, 'w', encoding='utf-8', newline='').write(s)
