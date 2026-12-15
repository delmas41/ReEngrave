"""crop.py out.png plate:page:sys:staff:cell[:x0f:x1f] [staves_below] [scale]  -- print-only crop: staff start (clef, key) + the bar."""
import sys,pickle
from PIL import Image, ImageDraw, ImageFont
S='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
out=sys.argv[1]; spec=sys.argv[2].split(':'); pl=spec[0]; k=tuple(map(int,spec[1:5]))
below=int(sys.argv[3]) if len(sys.argv)>3 else 0
above=int(sys.argv[4]) if len(sys.argv)>4 else 0
pad=float(sys.argv[5]) if len(sys.argv)>5 else 4
xr=float(sys.argv[6]) if len(sys.argv)>6 else 0.5
byc,other=pickle.load(open(S+pl+'.pkl','rb'))
img=Image.open(S+'%s_p%d.png'%(pl,k[0]))
def obs(sub,q):
    for o in other.get(sub,[]):
        if o['quantity']==q and o['_k']=='o': return o['value']
lines=obs('staff/%d/%d/%d'%k[:3],'staff_lines'); ext=obs('staff/%d/%d/%d'%k[:3],'staff_extent')
sp=(lines[-1]-lines[0])/4
lo=obs('staff/%d/%d/%d'%(k[0],k[1],k[2]+below),'staff_lines') or lines
hi=obs('staff/%d/%d/%d'%(k[0],k[1],k[2]-above),'staff_lines') or lines
cb=obs('cell/%d/%d/%d/%d'%k,'cell_box')
y0=int(hi[0]-pad*sp); y1=int(lo[-1]+pad*sp)
x0,x1=int(cb[0]-0.5*sp),int(cb[2]+xr*sp)
if len(spec)>5:
    w=cb[2]-cb[0]; x0,x1=int(cb[0]+float(spec[5])*w),int(cb[0]+float(spec[6])*w)
head=img.crop((int(ext[0]-1*sp),y0,int(ext[0]+9*sp),y1))
bar=img.crop((x0,y0,x1,y1))
gap=int(sp)
W=head.width+gap+bar.width; H=y1-y0
c=Image.new('RGB',(W,H),'white'); c.paste(head,(0,0)); c.paste(bar,(head.width+gap,0))
d=ImageDraw.Draw(c); d.line([(head.width+gap//2,0),(head.width+gap//2,H)],fill=(160,160,160),width=2)
f=max(1,int(700/H)) if H<700 else 1
if f>1: c=c.resize((W*f,H*f))
c.save(out); print(out,c.size)
