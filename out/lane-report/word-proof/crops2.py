import sys, json
sys.path.insert(0, '.')
from PIL import Image, ImageDraw
from tools.omr.staged import lane_report as LR
from tools.omr.preprocessing import render_page
im = Image.fromarray(render_page(str(LR.LIB / LR.PLATES['litolff']['pdf']), 1, dpi=600).rgb).convert('RGB')
c = im.crop((600, 1000, 2000, 1250)); c.save('out/print/word-proof/L_wide_raw.png'); print(c.size)
for a in ('off','on'):
    s=json.load(open('out/lane-report/word-proof/work/litolff.%s.symbols.json'%a))
    print(a,[d for d in s['loose'] if d.get('kind')=='words' and d.get('page')==1][:5])
s=json.load(open('out/lane-report/word-proof/work/brahms.on.symbols.json'))
print([d for d in s['loose'] if d.get('rg')=='glyph/8/1/10/4/3'])
