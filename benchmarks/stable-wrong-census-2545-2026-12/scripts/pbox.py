import sys
from PIL import Image
S='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
out=sys.argv[1]; ims=[]
for a in sys.argv[2:]:
    pl,pg,x0,y0,x1,y1,m=a.split(':'); x0,y0,x1,y1,m=map(int,(x0,y0,x1,y1,m))
    im=Image.open(S+'%s_p%s.png'%(pl,pg)).crop((x0-m,y0-m,x1+m,y1+m)); ims.append(im)
W=sum(i.width for i in ims)+20*len(ims); H=max(i.height for i in ims)
c=Image.new('RGB',(W,H),'white'); x=0
for i in ims: c.paste(i,(x,0)); x+=i.width+20
c.save(out)
