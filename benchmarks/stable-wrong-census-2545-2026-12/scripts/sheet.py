"""sheet.py out.png N=spec[,below,above] ... -- print-only crops stacked, numbered LARGE in a left margin (nothing of ours drawn)."""
import sys,subprocess,os
from PIL import Image, ImageDraw, ImageFont
S='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
out=sys.argv[1]; tiles=[]
for a in sys.argv[2:]:
    n,spec=a.split('=',1); parts=spec.split(',')
    tmp=S+'_t_%s.png'%n
    subprocess.run([sys.executable,S+'crop.py',tmp,parts[0]]+parts[1:],check=True,capture_output=True)
    tiles.append((n,Image.open(tmp)))
M=140; W=max(t.width for _,t in tiles)+M; H=sum(t.height+30 for _,t in tiles)
c=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(c)
try: f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',90)
except Exception: f=ImageFont.load_default()
y=0
for n,t in tiles:
    c.paste(t,(M,y)); d.text((10,y+t.height//2-50),n,fill='black',font=f); y+=t.height+30
    d.line([(0,y-15),(W,y-15)],fill=(200,200,200),width=3)
c.save(out); print(out,c.size)
