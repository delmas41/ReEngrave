"""EK: the smallest change alone. A far head the detector NAMED black whose round ink shows white inside is judged by the page's half-note height, nothing else changed."""
import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEK')
from var2 import *; from tools.omr.staged import head_extent as HE
R={(r['pub'],r['s']):r for f in sorted(__import__('glob').glob(S+'probeEK/v4.*.pkl')) for r in pickle.load(open(f,'rb'))}; c=collections.Counter()
for n in [k for k in SETS if k[0] in 'lb']:
    for pub,pg,D,gray,ctx,jobs,heads in setup(n):
        for h in jobs:
            r=R[pub,h['subject']]
            if r['his'] is None or not r['cap']: continue
            hol=r.get('hol') or 0
            if 'Black' not in h['cls'] or hol<=.06: continue
            w='lost' if r['his']!=r['ours'] else 'right'; H=ctx.hollow_height_sp; c[pub,w,'named black, white inside']+=1
            if not H: c[pub,w,'  page has no half-note height']+=1; continue
            q=HE.page_head_height; HE_old=HE._PAGE_HEAD_HEIGHT[0]; o=lambda g,b,sp,ex,sg,org,hd: org
            def alt(g,b,sp,ex,sg,org,hd):
                with HE.page_head_height(H): return ORIG_INK(g,b,sp,ex,sg)
            a,_=read(ctx,h,alt); b=r['base'][0]
            k='unchanged' if a['pos']==b else 'silent now' if a['pos'] is None else 'READ' if w=='lost' and a['pos']==r['his'] else 'refused before, right now' if a['pos']==r['his'] else 'CHANGED TO WRONG'
            c[pub,w,'  '+k]+=1
            if k!='unchanged': print(pub,r['where'],r['truth'],'his',r['his'],'ours',r['ours'],'count',b,'now',a['pos'],a['reason'][:60],h['subject'])
for k,v in sorted(c.items()): print(*k,v)
