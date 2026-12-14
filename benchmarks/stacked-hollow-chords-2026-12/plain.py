import sys, finder as F, viz
from PIL import Image, ImageDraw
def plain(who,p,cx,cy,r=60,S=5,label=''):
    rgb=F.rgb_page(who,p); t=Image.fromarray(rgb[int(cy-r):int(cy+r),int(cx-r):int(cx+r)]).convert('RGB').resize((2*r*S,2*r*S),Image.LANCZOS)
    ImageDraw.Draw(t).text((4,4),label,fill=(200,0,0)); return t
if __name__=='__main__':
    who=sys.argv[1]; items=[a.split(',') for a in sys.argv[3:]]
    ts=[plain(who,int(i[0]),float(i[1]),float(i[2]),label=i[3]) for i in items]
    viz.sheet(ts,sys.argv[2],cols=3)
