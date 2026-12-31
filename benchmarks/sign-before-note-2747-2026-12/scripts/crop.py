import json,pickle,re,sys,collections
import PIL.Image,PIL.ImageDraw
L=json.load(open('../probeEF/led/ledger.json'))['lost']
def pl(r): return 'bra' if r['plate']=='brahms' else 'lit'
def recname(r):
    k,p=pl(r),r['page']
    if k=='lit': return 'lit03' if p<=3 else ('lit45' if p==5 else None)
    return {1:None,4:'bra35',5:'bra35',14:'bra1314'}.get(p)
cache={}
def load(n):
    if n not in cache:
        cache.clear(); cache[n]=pickle.load(open(n+'.pkl','rb'))
    return cache[n]
def minib(r):
    f={'lit9':'l2743/arm/litolff.lit139','bra19':'l2743/arm/brahms.bra1419','bra1':'probeEF/arm/brahms.bra01'}
    return None
ARM={('lit',9):'../l2743/arm/litolff.lit139',('bra',19):'../l2743/arm/brahms.bra1419',('bra',1):'../l2743/arm/brahms.bra01'}
def data(r):
    n=recname(r)
    if n:
        o,v,a=load(n); return o,v
    k=(pl(r),r['page'])
    if k not in cache:
        cache.clear()
        m=json.load(open(ARM[k]+'.mini-record.json'))
        o=collections.defaultdict(list);v=collections.defaultdict(list)
        for x in m['observations']: o[x['subject']].append(x)
        for x in m['verdicts']: v[x['subject']].append(x)
        cache[k]=(o,v)
    return cache[k]
def bbox(o,s):
    for x in o.get(s,[]):
        if x['quantity']=='glyph_box': return x['detail']['bbox_page_px'],x['value'][0] if isinstance(x['value'],list) else x['value']
imgs={}
def img(k,p):
    if (k,p) not in imgs: imgs[(k,p)]=PIL.Image.open('%s%d.png'%(k,p)).convert('RGB')
    return imgs[(k,p)]
def draw(r,box,tag,sp,extra=()):
    o,v=data(r)
    x=(box[0]+box[2])/2;y=(box[1]+box[3])/2
    x0,y0,x1,y1=int(x-7*sp),int(y-6*sp),int(x+5*sp),int(y+6*sp)
    c=img(pl(r),r['page']).crop((x0,y0,x1,y1)); d=PIL.ImageDraw.Draw(c)
    d.rectangle([box[0]-x0-2,box[1]-y0-2,box[2]-x0+2,box[3]-y0+2],outline=(220,0,0),width=2)
    for e in extra: d.rectangle([e[0]-x0,e[1]-y0,e[2]-x0,e[3]-y0],outline=(0,0,220),width=1)
    return c.resize((int(c.width*300/c.width) if False else 360, int(c.height*360/c.width)))
