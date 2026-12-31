import json,collections,pathlib,gc,sys
import numpy as np, PIL.Image
from scipy import ndimage
from tools.omr.staged import claim_readout as CR, cell_map as CM, judged as J
W=pathlib.Path('/private/tmp/claude-501/s/856574397030/scratchpad/probeEF'); S='/private/tmp/claude-501/s/856574397030/scratchpad/l2726/reads/saved'
A='/private/tmp/claude-501/s/856574397030/scratchpad/l2743/arm'
cases=json.load(open(W/'cases.json'))
tag,pages,plate,arm,RECP=sys.argv[1],[int(x) for x in sys.argv[2].split(',')],sys.argv[3],sys.argv[4],sys.argv[5]
src=CR.resolve_source(RECP); rows=CR.read_rows(src,pages); ed=CR.edition_info(rows); pdf=CR.LIB/ed['edition_path']
sym=json.load(open(arm+'.symbols.json'))
written=[h for h in sym['hosts']+sym.get('unprinted',[]) if h.get('box') and h['kind']=='note']
if RECP.endswith('.json'): st=[o for o in J.iter_array(pathlib.Path(RECP),'observations') if o['quantity']=='note_stem']
else: st=[json.loads(l) for l in open(RECP+'/observations.jsonl') if '"note_stem"' in l]; st=[o for o in st if o['quantity']=='note_stem']
tr=json.load(open(W/('trace_%s.json'%tag))) if (W/('trace_%s.json'%tag)).exists() else {}
out=[]
for pg in pages:
    canvas,ver,pws,cells=CR.build_page(rows,pdf,pg,(W/'cellmaps' if plate!='brahms' else CM.ROOT_DEFAULT),None,ledger=True)
    canvas.finish(); sp=float(canvas.sp)
    un=canvas.ink&(canvas.fam_eff==0)
    # open out thin residue (line ends, specks) before labelling
    k=max(3,int(0.22*sp))
    op=ndimage.binary_opening(un,structure=np.ones((k,k)))
    lab,n=ndimage.label(op)
    objs=ndimage.find_objects(lab)
    wr=[h for h in written if h['page']==pg]
    seen=set()
    nst=0
    for o in st:
        if int(o['subject'].split('/')[1])!=pg: continue
        d=o['detail']; x=d['x']; b=d['stem_box']
        if not any((h['key'] in {w['rg'] for w in wr}) for h in d.get('heads',[])): continue
        nst+=1
        x0,x1=int(x-1.5*sp),int(x+1.5*sp); y0,y1=max(0,int(b[1]-0.7*sp)),int(b[3]+0.7*sp)
        ids=np.unique(lab[y0:y1,x0:x1]); 
        for i in ids:
            if not i or (i in seen): continue
            sl=objs[i-1]; h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
            if not(0.75*sp<=w<=2.2*sp and 0.6*sp<=h<=2.4*sp): continue
            # touches the stem column
            if not(sl[1].start-0.25*sp<=x<=sl[1].stop+0.25*sp): continue
            if ((lab[sl]==i).sum())<0.45*sp*sp: continue
            cy=(sl[0].start+sl[0].stop)/2; cx=(sl[1].start+sl[1].stop)/2
            if not(b[1]-0.7*sp<=cy<=b[3]+0.7*sp): continue
            cov=any(max(0,min(sl[1].stop,w_['box'][2])-max(sl[1].start,w_['box'][0]))*max(0,min(sl[0].stop,w_['box'][3])-max(sl[0].start,w_['box'][1]))>0.3*h*w for w_ in wr)
            if cov: continue
            seen.add(i)
            out.append(dict(plate=plate,page=pg,cx=cx,cy=cy,w=w/sp,h=h/sp,stem=o['value']))
    print('page',pg,'stems with a written head',nst,'unclaimed head-sized pieces on them',sum(1 for z in out if z['page']==pg),'sp',sp)
    # crops
    img=(~canvas.ink).astype(np.uint8)*255
    for j,z in enumerate([z for z in out if z['page']==pg]):
        cx,cy=z['cx'],z['cy']; r=int(4*sp)
        PIL.Image.fromarray(img[max(0,int(cy)-r):int(cy)+r,max(0,int(cx)-r):int(cx)+r]).resize((260,260)).save(W/('b_%s_%d_%02d.png'%(tag,pg,j)))
    del canvas,pws,cells,un,op,lab; gc.collect()
json.dump(out,open(W/('blob_%s.json'%tag),'w'))
# lost heads at these places
for i,v in tr.items():
    hit=[z for z in out if z['page']==v['page'] and abs(z['cx']-v['exy'][0])<1.2*v['sp'] and abs(z['cy']-v['exy'][1])<0.9*v['sp']]
    if hit: print('  lost head',i,v['where'],v['his'],'has an unclaimed piece on its stem')
