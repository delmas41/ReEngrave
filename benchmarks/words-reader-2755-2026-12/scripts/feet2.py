"""Rule D dry run: a separate spot that begins at or under the feet of a word's letters is not the word's. On every READ direction_word claim of the answered pages, both arms."""
import pickle,sys,numpy as np
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
PG={'bra01':[1],'bra35':[4,5],'bra78':[8],'bra1314':[14],'bra1819':[19],'bra2425':[25],'lit03':[1,2,3],'lit45':[5],'lit69':[7,8,9]}
tot={}
for n,pgs in PG.items():
  for arm in ('.off',''):
    k=pickle.load(open(P+n+arm+'.slim.pkl','rb'))
    for pg in pgs:
        ps={}; marks=[]; sp=28
        for r in k['observations']:
            if r['subject'].split('/')[1]!=str(pg): continue
            d=r.get('detail') or {}
            if r['quantity']=='page_stroke' and d.get('bbox_page_px'): ps[d['ordinal']]=d['bbox_page_px']
            if r['quantity']=='note_mark' and d.get('bbox_page_px'): marks.append((r['value'],d['standing'],d.get('reason'),d['bbox_page_px']))
        nw=0
        for r in k['observations']:
            d=r.get('detail') or {}
            if r['subject'].split('/')[1]!=str(pg) or r['quantity']!='claimed_area' or d.get('source')!='direction_word' or not d.get('text'): continue
            bs=[(s,ps[s]) for s in (d.get('own_ink') or {}).get('page_strokes') or () if s in ps]
            if not bs: continue
            nw+=1; sp=d.get('space_page_px') or 28
            H=max(b[3]-b[1] for _,b in bs)
            # letters here may be cut in pieces by staff-line splitting: feet = the bottoms of the pieces weighted by width, 60th percentile
            full=[b for _,b in bs if b[3]-b[1]>=.5*H] or [b for _,b in bs]
            feet=float(np.median([b[3] for b in full]))
            for s,b in bs:
                w,h=b[2]-b[0],b[3]-b[1]
                if b[1]>=feet and max(w,h)<=.8*sp and min(w,h)>=.12*sp and max(w,h)<=2*min(w,h) and all(max(b[0]-q[2],q[0]-b[2],b[1]-q[3],q[1]-b[3],0)>=.75*max(w,h) for t,q in bs if t!=s and q[3]>feet and q[3]-q[1]>=.3*H) and all(max(b[0]-q[2],q[0]-b[2],b[1]-q[3],q[1]-b[3],0)>1 for t,q in bs if t!=s):
                    m=[(v,st,re) for v,st,re,q in marks if q[0]<b[2] and q[2]>b[0] and q[1]<b[3] and q[3]>b[1]]
                    print(arm or 'ON  ',n,pg,repr(d['text']),'feet',round(feet),'freed',[round(v) for v in b],'marks',m)
        tot[(arm or 'ON',n,pg)]=nw
print({a:sum(v for (x,_,_),v in tot.items() if x==a) for a in('.off','ON')})
