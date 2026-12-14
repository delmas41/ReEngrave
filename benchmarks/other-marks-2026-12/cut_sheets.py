import sys,json,random,pathlib
sys.path.insert(0,'.')
from PIL import Image,ImageDraw
from tools.omr.staged import bar_truth as BT
from tools.omr.staged.lane_report import PLATES,LIB
from tools.omr.preprocessing import render_page
S=pathlib.Path('/private/tmp/claude-501/s/939606582134/scratchpad/')
OUT=S/'r2513/sheets'
def boxes(plate):
    tr=BT.load_truth(plate); d={}
    for (pl,pg),bars in tr.items():
        for b in bars:
            p=b['place']; d[(pg,p['system'],p['staff'],p['cell'])]=(b['place']['cell_box_page_px'],b.get('marks'),b.get('events'))
    return d
def cut(plate,items,tag,W=380,pad_v=3.0):
    bx=boxes(plate); u=PLATES[plate]['unit']; cache={}; tiles=[]
    for n,it in enumerate(items,1):
        k=(it['page'],it['system'],it['staff'],it['cell']); box,marks,ev=bx[k]
        if it['page'] not in cache:
            cache.clear(); cache[it['page']]=Image.fromarray(render_page(str(LIB/PLATES[plate]['pdf']),it['page'],dpi=600).rgb).convert('RGB')
        im=cache[it['page']]
        x0,y0,x1,y1=box; py=int(pad_v*u)
        c=im.crop((max(0,int(x0-u)),max(0,int(y0-py)),int(x1+u),int(y1+py))).copy()
        ImageDraw.Draw(c).rectangle([int(u)-1,py-1,int(u)+int(x1-x0),py+int(y1-y0)],outline=(255,140,0),width=2)
        c=c.resize((W,int(W*c.height/c.width)))
        lab=Image.new('RGB',(W,34),(255,255,255)); ImageDraw.Draw(lab).text((4,2),"%d %s|T:%s|W:%s|%s"%(n,it['where'],it['truth'],it['got'] or '-',it['seen']),fill=(0,0,0)); ImageDraw.Draw(lab).text((4,18),"marks: %s"%marks,fill=(0,0,0))
        t=Image.new('RGB',(W,c.height+34),(255,255,255)); t.paste(lab,(0,0)); t.paste(c,(0,34)); tiles.append(t)
    for s in range(0,len(tiles),6):
        grp=tiles[s:s+6]; cols=3; rows=[grp[i:i+cols] for i in range(0,len(grp),cols)]
        h=sum(max(t.height for t in r)+6 for r in rows); sh=Image.new('RGB',(cols*(W+6),h),(200,200,200)); y=0
        for r in rows:
            for j,t in enumerate(r): sh.paste(t,(j*(W+6),y))
            y+=max(t.height for t in r)+6
        sh.save(OUT/('%s_%02d.png'%(tag,s//6+1)))
    print(tag,len(tiles),'tiles')
if __name__=='__main__':
    plate=sys.argv[1]; itemsf=sys.argv[2]; seed=int(sys.argv[3]); n=int(sys.argv[4])
    it=[i for i in json.load(open(itemsf)) if i.get('loss')=="other mark's own"]
    rng=random.Random(seed); sel=rng.sample(it,min(n,len(it))); sel.sort(key=lambda i:(i['page'],i['system'],i['staff'],i['cell']))
    json.dump(sel,open(OUT/('%s_sel.json'%plate),'w'),default=str)
    cut(plate,sel,plate)
