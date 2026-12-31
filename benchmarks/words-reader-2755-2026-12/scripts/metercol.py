"""Rule 1b: a word is never read inside a staff's five lines where the other staves of its system print a time signature. Every word read or filled on the gathered pages (ON records)."""
import pickle,glob,os
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
for f in sorted(glob.glob(P+'*.slim.pkl')):
    n=os.path.basename(f)[:-9]
    if n.endswith('.off'): continue
    k=pickle.load(open(f,'rb')); L={r['subject']:r['value'] for r in k['observations'] if r['quantity']=='staff_lines'}
    M={}
    for r in k['observations']:
        d=r['detail'] or {}
        if r['quantity']=='claimed_area' and d.get('owner')=='meter' and d.get('unit')=='area' and d.get('standing')=='READ': M.setdefault(tuple(r['subject'].split('/')[1:3]),[]).append((r['subject'],r['value']))
    tot=0; hit=[]
    for r in k['observations']:
        d=r['detail'] or {}
        if not(r['quantity']=='direction_word' or (r['quantity']=='letter_mold_fill' and d.get('kind')=='word')): continue
        b=d['bbox_page_px']; s=r['subject'].split('/')[1:3]; tot+=1; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
        on=[q for q,v in L.items() if q.split('/')[1:3]==s and v[0]<=cy<=v[-1]]
        col=[q for q,v in M.get(tuple(s),[]) if v[0]-10<=cx<=v[2]+10 and q not in on]
        if on and len(col)>=2: hit.append((r['value'],r['reader'],[round(v) for v in b],on[0],len(col)))
    print(n,'words',tot,'stopped',hit)
