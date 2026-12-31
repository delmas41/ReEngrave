"""DRY RUN of the ink rule (builds nothing): for every written note of his answered bars, is there a solid round FREE blob of a dot's size at the head's dot place? """
import json,pathlib,collections,math,pickle,ijson,fitz,numpy as np,cv2,shlex
from tools.omr.staged import bar_truth as BT
BT.EDITION_OF['litolff-fullsize']='imslp575951'; BT.PLATE_OF_EDITION['imslp575951']='litolff-fullsize'
A='/private/tmp/claude-501/s/856574397030/scratchpad'; N='/private/tmp/claude-501/s/939606582134/scratchpad'
SH='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records'
L='/Users/seanjohnson/Desktop/ReEngrave/library/editions'
PDF={'brahms':L+'/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf','litolff-fullsize':L+'/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf'}
REC={'brahms':{1:A+'/l2737/rec/bra01.unset.record.json',4:N+'/r2714b/rec/bra4.record.json',5:N+'/r2714b/rec/bra5.record.json',8:SH+'/brahms1-breitkopf-mvt1-whole-20261226-night.record.json',14:A+'/l2737/rec/bra1419.unset.record.json',19:A+'/l2737/rec/bra1419.unset.record.json',25:N+'/r2714b/rec/bra11925.record.json'},
 'litolff-fullsize':{1:A+'/l2737/rec/lit139.unset.record.json',3:A+'/l2737/rec/lit139.unset.record.json',9:A+'/l2737/rec/lit139.unset.record.json',2:N+'/r2714b/rec/lit12.record.json',5:SH+'/beethoven5-litolff-fullsize-mvt1-whole-20261226-night.record.json',7:N+'/r2714b/rec/lit789.record.json',8:N+'/r2714b/rec/lit789.record.json'}}
args=[l for l in open(A+'/probeEE_run.sh') if l.startswith('python3')][0].split()[3:]
FILES={}
for spec in args:
    pl,pages,f=spec.split(':',2)
    for p in pages.split(','): FILES[(pl,int(p))]=f
# 1. page boxes of the written heads
truth={(pl,pg):bars for pl in ('brahms','litolff-fullsize') for (p_,pg),bars in BT.load_truth(pl).items()}
BOX={}
bypath=collections.defaultdict(set)
for (pl,pg),f in FILES.items():
    if (pl,pg) in truth: bypath[(pl,REC[pl][pg])].add(pg)
for (pl,path),pgs in bypath.items():
    head=open(path,'rb').read(200); root='record.' if b'"record"' in head else ''
    pre=tuple('glyph/%d/'%p for p in pgs)
    with open(path,'rb') as fh:
        for x in ijson.items(fh,root+'observations.item',use_float=True):
            if x.get('quantity')=='glyph_box' and x['subject'].startswith(pre): BOX[(pl,x['subject'])]=(x['value'],x['detail'].get('bbox_page_px'))
    print('boxes',path[-50:],flush=True)
pickle.dump(BOX,open(A+'/probeEE_boxes.pkl','wb'))
# 2. per written note of each scored item
def dotted(q):
    if q is None: return False
    x=math.log2(q/1.5); return abs(x-round(x))<1e-3
rows=[]; pageink={}
HEADS=collections.defaultdict(list)
for (pl_,sub),(val,bb) in BOX.items():
    if 'notehead' in val[0] and bb: HEADS[(pl_,int(sub.split('/')[1]))].append(bb)
def page(pl,pg):
    if (pl,pg) not in pageink:
        d=fitz.open(PDF[pl]); pm=d[pg].get_pixmap(matrix=fitz.Matrix(600/72,600/72),colorspace=fitz.csGRAY)
        im=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width)
        ink=(im<128).astype(np.uint8)
        n,lab,st,cen=cv2.connectedComponentsWithStats(ink,8)
        pageink[(pl,pg)]=(lab,st,cen)
    return pageink[(pl,pg)]
for (pl,pg),f in sorted(FILES.items()):
    if (pl,pg) not in truth: continue
    xml=pathlib.Path(f).read_text(); w=BT.read_written(xml)
    res=BT.score_file(xml,pl,[pg],record=BT.sibling_record(f))
    lab,st,cen=page(pl,pg)
    seen=set()
    for it in res['items']:
        if it['kind']!='value' or it['got']=='': continue
        bar,_=BT.bar_at(w,pg,it['system'],it['staff'],it['cell'])
        if not bar: continue
        # the written event at this onset with this length
        key=None
        voices=bar['voices'] if isinstance(bar,dict) and 'voices' in bar else bar
        for v in voices:
            for t,e in zip(BT.onsets(v),v):
                if abs(t-it['t'])<1e-3 and not e['rest'] and e.get('rg'):
                    names=[BT.pname(p['step'],p['octave'],p['alter']) for p in e['pitches']]
                    if it['sub'].split(' ')[-1] in names or len(names)==1: key=e['rg']
        if key is None or (key,it['t']) in seen: continue
        seen.add((key,it['t']))
        b=BOX.get((pl,key))
        if not b or not b[1]: continue
        x0,y0,x1,y1=b[1]; h=y1-y0; wd=x1-x0; sp=h/1.05; cy=(y0+y1)/2
        # dot place: right of the head, head centre -1.0 .. +0.6 of a space
        found=[]
        X0,X1,Y0,Y1=int(x1+1),int(x1+0.9*wd),int(cy-0.7*sp),int(cy+0.45*sp)
        for i in set(lab[Y0:Y1,X0:X1].ravel())-{0}:
            sx,sy,sw,sh,area=st[i]
            if 0.3*sp<=sw<=0.65*sp and 0.3*sp<=sh<=0.65*sp and 0.7<=sw/sh<=1.45 and area>=0.65*sw*sh and X0<=cen[i][0]<=X1 and Y0<=cen[i][1]<=Y1 and not any(o0-2<=cen[i][0]<=o2+2 and abs((o1+o3)/2-cen[i][1])<3*sp for o0,o1,o2,o3 in HEADS[(pl,pg)] if abs(o0-x0)>4): found.append((int(sx),int(sy),int(sw),int(sh)))
        rows.append(dict(plate=pl,page=pg,where=it['where'],sub=it['sub'],td=dotted(float(it['truth'])),gd=dotted(float(it['got'])),rg=key,found=found))
json.dump(rows,open(A+'/probeEE_dry2.json','w'))
c=collections.Counter((r['plate'],r['td'],r['gd'],bool(r['found'])) for r in rows)
for k,v in sorted(c.items()): print('plate,truth_dotted,written_dotted,free_dot_found',k,v)
for r in rows:
    if not r['gd'] and r['found']: print('ADD',r['plate'][:3],r['page'],r['where'],r['sub'],'truth_dotted',r['td'],r['found'])
    if r['gd'] and not r['td']: print('WRITTEN-DOT-TRUTH-PLAIN',r['plate'][:3],r['page'],r['where'],r['sub'],'free dot',bool(r['found']))
