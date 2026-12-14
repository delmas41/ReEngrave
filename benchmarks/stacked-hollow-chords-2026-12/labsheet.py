import finder as F, union as U, tiles as T, random, pickle, sys
from PIL import Image, ImageDraw
def small(s,S=4,who='lit'):
    rgb=F.rgb_page(who,s['page']); sp=s['sp']; cx=(s['x0']+s['x1'])/2; cy=(s['y0']+s['y1'])/2
    x0,x1,y0,y1=int(cx-3*sp),int(cx+3*sp),int(cy-3.2*sp),int(cy+3.2*sp)
    t=Image.fromarray(rgb[max(0,y0):y1,max(0,x0):x1]).convert('RGB'); t=t.resize((t.width*S,t.height*S),Image.LANCZOS)
    d=ImageDraw.Draw(t); d.rectangle(((s['x0']-3-x0)*S,(s['y0']-3-y0)*S,(s['x1']+3-x0)*S,(s['y1']+3-y0)*S),outline=(0,170,0),width=1)
    return t
def make(sites, prefix, n_per=12, S=4, who='lit'):
    ts=[]
    for i,s in enumerate(sites):
        t=small(s,S,who); d=ImageDraw.Draw(t); d.rectangle((0,0,60,20),fill=(255,255,255)); d.text((3,3),'#%d'%i,fill=(255,0,0)); ts.append(t)
    outs=[]
    for k in range((len(ts)+n_per-1)//n_per):
        p='%s%d.png'%(prefix,k); T.sheet(ts[k*n_per:(k+1)*n_per],p,cols=4); outs.append(p)
    return outs
if __name__=='__main__':
    random.seed(int(sys.argv[1]))
    allsites=[]
    for p in (2,3,5,8,11,14): allsites+= U.v1_sites('lit',p)
    pick=random.sample(allsites,24)
    pickle.dump(pick,open('/private/tmp/claude-501/s/939606582134/scratchpad/w/label_pick3.pkl','wb'))
    print(make(pick,'/private/tmp/claude-501/s/939606582134/scratchpad/w/labC'))
