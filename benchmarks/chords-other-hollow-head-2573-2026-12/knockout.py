"""knock-out on the hollow chord heads the rescue wrote RIGHT: take away the boxes over that head (as if never boxed); candidate = the
detector's own sub-cut box the rescue read it from. Does the reader find it, at its truth place?"""
import sys,json,collections
sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/l2573'); sys.path.insert(0, __import__('os').path.dirname(__file__))
import dbg, micro as M, cand as CA
from tools.omr.staged import dyad_head_rescue as DHR
S='/private/tmp/claude-501/s/939606582134/scratchpad/l2573/'
D=json.load(open(S+'cand.json')); popl=json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/2571/pop.json')); pop={r['id']:r for r in popl}
res=collections.Counter()
for h in D['happy']:
    P=dbg.P[h['plate']]; subj=h['subj']; ck='cell/'+'/'.join(subj.split('/')[1:5]); pg=int(subj.split('/')[1])
    b=M.binary(h['plate'],pg); heads, seen, foreign, lines, span, sp = M.inputs(P, ck)
    det=P.by_subj[subj]['detail'].get('detector_box_canonical')
    cand=CA.canon_to_page(P,ck,det) if det else h['box']
    r=pop[h['id']]; ib=r['ink_box']; mx,my=(ib[0]+ib[2])/2,(ib[1]+ib[3])/2
    over=lambda q: q[0]<=mx<=q[2] and q[1]<=my<=q[3]
    h2=[q for q in heads if not over(q)]; s2=[q for q in seen if not over(q)]
    reads,ref=DHR.other_hollow_heads(b,cand,h2,s2,foreign,sp,lines,bar_span=span)
    hit=[x for x in reads if h['id'] in [y['id'] for y in M.classify(popl,h['plate'],ck,x['box'],sp)[1]]]
    other=[x for x in reads if x not in hit]
    res['found' if hit else 'missed']+=1; res['other_props']+=len(other)
    print(h['id'],h['where'],'FOUND' if hit else 'missed',[(x['how'],x['dy_sp']) for x in reads],[f['why'] for f in ref])
print(res)
