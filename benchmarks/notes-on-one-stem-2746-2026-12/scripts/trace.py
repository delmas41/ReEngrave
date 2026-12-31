import json,collections,pathlib,re,sys,os,gc
import numpy as np
from tools.omr.staged import claim_readout as CR, cell_map as CM, judged as J
W=pathlib.Path('/private/tmp/claude-501/s/856574397030/scratchpad/probeEF'); S='/private/tmp/claude-501/s/856574397030/scratchpad/l2726/reads/saved'
A='/private/tmp/claude-501/s/856574397030/scratchpad/l2743/arm'
cases=json.load(open(W/'cases.json'))
exec(open(W/'common.py').read())
tag=sys.argv[1]; pages=[int(x) for x in sys.argv[2].split(',')]; plate=sys.argv[3]; armstem=sys.argv[4]
RECP={'bra01':'/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/claim-readout-slices-bra01.unset'}.get(tag,S+'/%s.rec.json'%tag)
src=CR.resolve_source(RECP)
rows=CR.read_rows(src,pages); ed=CR.edition_info(rows); pdf=CR.LIB/ed['edition_path']
sym=json.load(open(armstem+'.symbols.json')); mini=json.load(open(armstem+'.mini-record.json'))
hosts=collections.defaultdict(list)
for h in sym['hosts']:
    if h.get('rg','').startswith('glyph/'):
        p=h['rg'].split('/'); hosts[tuple(map(int,p[1:5]))].append(h)
boxes=collections.defaultdict(list)
for o in mini['observations']:
    if o['quantity']=='glyph_box':
        p=o['subject'].split('/'); boxes[tuple(map(int,p[1:5]))].append(o)
verd=collections.defaultdict(list)
for v in mini['verdicts']:
    verd[v['subject']].append(v)
stems=collections.defaultdict(list)
def _it():
    if RECP.endswith('.json'): yield from J.iter_array(pathlib.Path(RECP),'observations')
    else:
        for l in open(RECP+'/observations.jsonl'):
            if '"note_stem"' in l: yield json.loads(l)
for o in _it():
    if o['quantity']=='note_stem' and int(o['subject'].split('/')[1]) in pages: stems[int(o['subject'].split('/')[1])].append(o['detail'])
kinds=CR.FINE_BIT
out={}
for pg in pages:
    mine=[(i,x) for i,x in enumerate(cases) if x['row']['plate']==plate and x['row']['page']==pg and x['cat']=='head']
    if not mine: continue
    canvas,ver,pws,cells=CR.build_page(rows,pdf,pg,(W/"cellmaps" if plate!="brahms" else CM.ROOT_DEFAULT),None,ledger=True)
    canvas.finish()
    import PIL.Image, PIL.ImageDraw
    binimg=pws.page.binary
    img=(~binimg.astype(bool)).astype(np.uint8)*255 if binimg.dtype==bool or binimg.max()<=1 else binimg
    if img.mean()<128: img=255-img
    for i,x in mine:
        r=x['row']; key=(pg,r['system'],r['staff'],r['cell'])
        got=locate(x,hosts[key],boxes[key],canvas)
        if got is None: print('NOLOC',i,r['where']); continue
        ex,ey,sp,mateb=got
        rect=[ex-0.75*sp,ey-0.45*sp,ex+0.75*sp,ey+0.45*sp]
        def owners(rc):
            x0,y0,x1,y1=[int(round(v)) for v in rc]
            ink=canvas.ink[y0:y1,x0:x1]; fam=canvas.fam_eff[y0:y1,x0:x1]
            res=collections.Counter()
            for k,b in kinds.items():
                n=int((ink&((fam&b)!=0)).sum())
                if n: res[k]=n
            res['none']=int((ink&(fam==0)).sum()); res['ink']=int(ink.sum())
            return dict(res)
        near=[]
        for o in boxes[key]:
            bb=o['detail']['bbox_page_px']; cx,cy=(bb[0]+bb[2])/2,(bb[1]+bb[3])/2
            if abs(cy-ey)<0.8*sp and abs(cx-ex)<2.6*sp:
                vs=[(v['quantity'],str(v.get('value'))[:30],v.get('reason')) for v in verd.get(o['subject'],[])]
                near.append((o['subject'],o['value'][0],round(o['score'] or 0,2),round((cx-ex)/sp,2),round((cy-ey)/sp,2),round((bb[2]-bb[0])/sp,2),round((bb[3]-bb[1])/sp,2),vs))
        ns=[]
        for d in stems[pg]:
            b=d['stem_box']
            if abs(d['x']-ex)<2.2*sp and b[1]-sp<=ey<=b[3]+sp:
                ns.append(dict(x=d['x'],box=b,free=d.get('free'),heads=[(h['key'],h['side'],h.get('by')) for h in d.get('heads',[])],held=d.get('held_by_earlier'),boxes=d.get('boxes'),through=d.get('through')))
        out[i]=dict(where=r['where'],plate=plate,page=pg,sys=r['system'],staff=r['staff'],cell=r['cell'],his=r['his'],loss=r['loss'],stage=r['stage'],reason=str(r['reason']),mates=x['mates'],
                    exy=[ex,ey],sp=sp,owners=owners(rect),near=near,stems=ns)
        # crop
        x0,y0,x1,y1=int(ex-7*sp),int(ey-7*sp),int(ex+7*sp),int(ey+7*sp)
        x0,y0=max(0,x0),max(0,y0)
        c=PIL.Image.fromarray(img[y0:y1,x0:x1]).convert('RGB'); d=PIL.ImageDraw.Draw(c)
        for m in mateb: d.rectangle([m[0]-x0,m[1]-y0,m[2]-x0,m[3]-y0],outline=(0,160,0))
        d.ellipse([ex-x0-3,ey-y0-3,ex-x0+3,ey-y0+3],outline=(220,0,0))
        d.rectangle([rect[0]-x0,rect[1]-y0,rect[2]-x0,rect[3]-y0],outline=(220,0,0))
        c.resize((c.width*3//2,c.height*3//2)).save(W/('crop_%02d.png'%i))
    del canvas,pws,cells; gc.collect()
json.dump(out,open(W/('trace_%s.json'%tag),'w'),default=str)
print('done',tag,len(out))
