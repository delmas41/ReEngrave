# how often a printed word had part of its own ink erased by a detector box before the OCR saw it (truth pages, night 12-26)
import sys,json,collections
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3ef491a58882827b')
from order import load
from tools.omr import direction_text as DT
P={'bra':(1,4,5,14,19,25),'lit':(1,2,3,5,7,8,9)}
S='/private/tmp/claude-501/s/939606582134/scratchpad/'
lost=collections.defaultdict(list)
for k,v in json.load(open(S+'ledger-1228/causes.sc.json')).items():
    for r in v:
        if r['kind']=='word' and r['first_loss'] and r['his']!='none':
            lost[('lit' if 'lit' in k else 'bra',int(r['page']))].append((r['system'],r['staff'],r['cell'],r['his'],r['ours']))
cfg=DT.BandConfig(); T=collections.Counter(); out=[]
for pl,ps in P.items():
    for p in ps:
        d=load('%s.p%d'%(pl,p)); sp=[]; B=[]; W=[]
        for o in d['observations']:
            s=o['subject'].split('/')
            if len(s)<2 or s[1]!=str(p): continue
            if o['quantity']=='system_arc': sp.append(o['detail'].get('space_page_px'))
            if o['quantity']=='glyph_box' and o['detail'].get('bbox_page_px'): B.append((o['value'][0],o['detail'].get('category'),o['detail']['bbox_page_px'],o['reader']))
            if o['quantity']=='direction_word' and o['detail'].get('bbox_page_px'): W.append((o['subject'],o['detail']['bbox_page_px'],'read',o['value']))
        for o in d['abstentions']:
            s=o['subject'].split('/')
            if s[1:2]==[str(p)] and o['quantity']=='direction_word' and o['detail'].get('bbox_page_px'): W.append((o['subject'],o['detail']['bbox_page_px'],o['reason'],o['detail'].get('readings')))
        sp=sorted(x for x in sp if x); space=sp[len(sp)//2] if sp else 25.
        R=[]
        for sub,w,st,val in W:
            hit=[]
            for n,cat,b,rd in B:
                k=DT.letter_hiding_kind(cat,b[2]-b[0],space,cfg)
                if k in('span','dynamic'): continue
                ix=min(w[2],b[2])-max(w[0],b[0]); iy=min(w[3],b[3])-max(w[1],b[1])
                if ix>0 and iy>0 and ix*iy>=.3*(b[2]-b[0])*(b[3]-b[1]): hit.append(n)
            R.append((sub,st,val,hit)); T[(pl,'read' if st=='read' else st,bool(hit))]+=1
        for sy,sf,ce,his,ours in lost.get((pl,p),[]):
            c=[r for r in R if r[0].split('/')[2:5]==[str(sy),str(sf),str(ce)]]
            out.append((pl,p,sy,sf,ce,his,ours,[(r[1],r[2],r[3]) for r in c])); T[(pl,'LOST',('no line proposed' if not c else 'erased box on it' if any(r[3] for r in c) else 'no erased box'))]+=1
        del d
for k,v in sorted(T.items(),key=str): print(v,k)
for o in out: print(o)
