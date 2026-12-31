"""EK: whose is the round ink? `claim_readout ink`'s own page canvas, read on (1) today's box and (2) the round-ink box of every far head the rule answers."""
import os,sys,json,pathlib; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEK')
from sc4 import R,fire,S
from tools.omr.staged import claim_readout as CR, cell_map as CM
RULE='F E + more boxes than heads: the nearest head'; tag,pub,pages=sys.argv[1],sys.argv[2],[int(x) for x in sys.argv[3].split(',')]
src=CR.resolve_source(S+'l2726/reads/saved/%s.rec.json'%tag); rows=CR.read_rows(src,pages); ed=CR.edition_info(rows); pdf=CR.LIB/ed['edition_path']; out=[]
for pg in pages:
    canvas,ver,pws,cells=CR.build_page(rows,pdf,pg,(pathlib.Path(S+(os.environ.get('EK_CM') or 'probeEF/cellmaps')) if pub=='Litolff' else CM.ROOT_DEFAULT),None,ledger=True); canvas.finish()
    for r in R:
        if r['pub']!=pub or r['pg']!=pg: continue
        a=fire(r,'V ink',RULE)
        if a is None: continue
        d=dict(s=r['s'],where=r['where'],his=r['his'],ours=r['ours'],now=a)
        for nm,b in(('box',r['box']),('round',r.get('y') or r['body']['e'])):
            x0,y0,x1,y1=(int(round(float(v))) for v in b); ink=canvas.ink[y0:y1,x0:x1]; fam=canvas.fam_eff[y0:y1,x0:x1]; n=int(ink.sum())
            d[nm]=dict(ink=n,none=int((ink&(fam==0)).sum()),**{k:int((ink&((fam&v)!=0)).sum()) for k,v in CR.FINE_BIT.items() if (ink&((fam&v)!=0)).any()})
        out.append(d)
    print(tag,pg,len(out),flush=True)
json.dump(out,open(S+'probeEK/claims.%s.json'%tag,'w'))
