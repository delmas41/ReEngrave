"""ROADMAP 2.499 step 0: the census, BY INK (page strokes), of one ink decided as two kinds. Read-only over the 12-13 night slices.
Ink unit per kind: a head = its page head claim's page strokes (page_heads), else the page strokes its box holds >= MINPX;
a rest = the page strokes its box holds >= MINPX (dominant first); a claim = its own `page_strokes`; joined = the same page-stroke component.
"""
import ast,collections,json,sys
from load import load
MINPX=40
def D(x):
    if isinstance(x,str):
        try: return ast.literal_eval(x)
        except Exception: return x
    return x
def live(rs,q):
    ch=[r for r in rs if r['_t']=='v' and r['quantity']==q]
    if not ch: return None
    sup={r.get('supersedes') for r in ch}
    ch=[r for r in ch if r['id'] not in sup] or ch
    return ch[-1]
def census(slice_rel,page):
    by=load(slice_rel,[page])
    P='page/%d'%page
    strokes={}
    for r in by.get(P,[]):
        if r['quantity']=='page_stroke':
            d=D(r['detail']); strokes[d['ordinal']]=d
    comp={o:d.get('component') for o,d in strokes.items()}
    # claims
    claims=[]   # (kind, strokes set, subject, row)
    for subj,rs in by.items():
        if not subj.split('/')[0] in('page','staff','system','cell'): continue
        for r in rs:
            if r['quantity']!='claimed_area' or r['_t']!='o': continue
            d=D(r.get('detail')) or {}
            st=d.get('page_strokes')
            if st is None and isinstance(d.get('own_ink'),dict): st=d['own_ink'].get('page_strokes')
            st=D(st)
            if not st or not isinstance(st,list): continue
            claims.append((d.get('owner'),set(int(s) for s in st if isinstance(s,(int,float))),subj,r))
    head_claim={}
    for kind,st,subj,r in claims:
        if kind=='head':
            for m in D(D(r['detail']).get('members')) or []: head_claim[m]=st
    marks=[]   # kind, key, strokes{id:px}, box, status
    for k,rs in by.items():
        if not k.startswith('glyph/'): continue
        gb=[r for r in rs if r['quantity']=='glyph_box' and r['_t']=='o']
        if not gb: continue
        det=gb[0]['detail']; cat=det.get('category'); cls=gb[0]['value'][0]; box=det.get('bbox_page_px')
        gs=[r for r in rs if r['quantity']=='glyph_strokes']
        ink={}
        if gs:
            for e in D(gs[0]['detail']).get('page_ink') or []:
                if e[0]>=0 and e[1]>=MINPX: ink[int(e[0])]=e[1]
        if cat=='notehead':
            v=live(rs,'notehead_is_not_a_notehead')
            st='decided' if v and v['value'] is False else ('refused:'+str(v and v.get('reason')))
            hs=head_claim.get(k)
            if hs: ink={s:ink.get(s,0) for s in hs}
            marks.append(('head',k,ink,box,st,cls,v))
        elif cat=='rest':
            v=live(rs,'rest_is_not_a_rest')
            st='decided' if v and v['value'] is False else ('refused:'+str(v and v.get('reason')))
            marks.append(('rest',k,ink,box,st,cls,v))
        elif cat=='dynamic':
            marks.append(('dynamic',k,ink,box,'read',cls,None))
    return by,strokes,comp,claims,marks
def run(slice_rel,page,out):
    by,strokes,comp,claims,marks=census(slice_rel,page)
    rows=[]
    heads=[m for m in marks if m[0]=='head' and m[4]=='decided']
    # C1 heads refused because an earlier claim holds their ink
    for m in marks:
        if m[0]=='head' and m[4].startswith('refused:claimed_by'):
            d=m[6].get('detail') or {}
            own=(d.get('ink_owner') or {}).get('owner') or m[4].split(':')[-1]
            rows.append(dict(census='C1_head_refused_by_claim',pair='%s>head'%own,key=m[1],box=m[3],cls=m[5],margin=(d.get('ink_owner') or {}).get('margin')))
    # C2 decided rest whose ink is joined to a decided head's ink (same component), or shares a stroke
    hcomp=collections.defaultdict(list)
    for h in heads:
        for s in h[2]:
            if comp.get(s) is not None: hcomp[comp[s]].append(h[1])
    for m in marks:
        if m[0]=='rest' and m[4]=='decided' and m[2]:
            dom=max(m[2],key=m[2].get); c=comp.get(dom)
            if c is not None and hcomp.get(c):
                rows.append(dict(census='C2_rest_joined_to_head',pair='rest~head',key=m[1],box=m[3],cls=m[5],heads=sorted(set(hcomp[c])),margin=((m[6].get('detail') or {}).get('stroke_into_head') or {}).get('margin')))
    # C3 decided head whose ink shares strokes with a claim of another kind (the later reader took claimed ink)
    for kind,st,subj,r in claims:
        if kind in ('head',None): continue
        for h in heads:
            sh=set(h[2])&st
            px=sum(h[2].get(s,0) for s in sh)
            if sh and px>=MINPX:
                rows.append(dict(census='C3_head_on_claimed_ink',pair='%s/head'%kind,key=h[1],box=h[3],cls=h[5],px=px,claim=subj))
    # C5 dynamic letter box whose ink shares strokes with a decided head (both read)
    for m in marks:
        if m[0]=='dynamic' and m[2]:
            for h in heads:
                sh=set(h[2])&set(m[2]); px=sum(min(h[2].get(s,0) or m[2][s],m[2][s]) for s in sh)
                if sh and px>=MINPX: rows.append(dict(census='C5_dynamic_on_decided_head',pair='dynamic/head',key=m[1],head=h[1],box=m[3],cls=m[5],px=px))
    # C4 decided head inside a read meter's column on a staff with no meter claim there
    mcol=[]
    for subj,rs in by.items():
        if subj.startswith('glyph/'):
            for r in rs:
                if r['_t']=='v' and r['quantity']=='notehead_is_not_a_notehead' and r.get('reason')=='on_a_read_meter':
                    b=[x for x in rs if x['quantity']=='glyph_box'][0]['detail']['bbox_page_px']; s=subj.split('/')
                    mcol.append((int(s[2]),b[0],b[2]))
    for kind,st,subj,r in claims:
        if kind=='meter':
            v=r['value']; 
    marea=[(subj,r['value']) for kind,st,subj,r in claims if kind=='meter']
    for h in heads:
        s=h[1].split('/'); sysi=int(s[2]); x0,x1=h[3][0],h[3][2]
        on=[c for c in mcol if c[0]==sysi and min(x1,c[2])-max(x0,c[1])>0.5*(x1-x0)]
        if on:
            rows.append(dict(census='C4_head_in_read_meter_column',pair='meter/head',key=h[1],box=h[3],cls=h[5]))
    json.dump(rows,open(out,'w'),indent=0,default=str)
    c=collections.Counter((r['census'],r['pair']) for r in rows)
    print(slice_rel,page,dict(c))
    return rows
if __name__=='__main__':
    run(sys.argv[1],int(sys.argv[2]),sys.argv[3])
