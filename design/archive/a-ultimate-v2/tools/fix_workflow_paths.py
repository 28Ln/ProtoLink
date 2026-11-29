from pathlib import Path

p = Path(r'C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate-v2\resources\workflow.yaml')
s = p.read_text(encoding='utf-8')
pairs = [
    ('"resources/', '"design/a-ultimate-v2/resources/'),
    ('"screenshots/', '"design/a-ultimate-v2/screenshots/'),
    ('"A-设计系统-v2.html"', '"design/a-ultimate-v2/A-设计系统-v2.html"'),
    ('"A-全页面-终极版.html"', '"design/a-ultimate-v2/A-全页面-终极版.html"'),
]
for old, new in pairs:
    n = s.count(old)
    s = s.replace(old, new)
    print(old, '->', n)
p.write_text(s, encoding='utf-8')
print('bytes', p.stat().st_size)
