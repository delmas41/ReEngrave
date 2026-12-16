"""ROADMAP 2.560 -- record-side tags that SIZE the causes the seeded print looks named (OURS; never a cause by itself).

    python3 causes.py EXTRACT.pkl CENSUS.json OUT_TAGS.json

Per census bar: GAP (the bar is short and its first live box stands more than 2 spaces past the bar's start: where an
opening rest stands -- with what is in that gap: nothing boxed / a refused rest box / another refused box / unboxed ink the
rest reader could not tell); BACK (short, the last live box ends more than 3 spaces before the bar's end); D (two voices
decided where one voice holds only boxes the bar does not own, or the bar adds up as one line); DUP (one head boxed twice,
the copies read different values); TWO (the voices abstain and the one line holds two full bars: two players);
BAR (a live box at a barline). Prints counts per group letter."""
import json,collections,pickle,sys
d=pickle.load(open(sys.argv[1],'rb'));K=d['kept']
C=json.load(open(sys.argv[2]))
def final(rows):
    sup={r.get('supersedes') for r in rows if r.get('supersedes')}
    return {r['subject']:r for r in rows if r['id'] not in sup}
dur=final([r for r in K.get('duration',[]) if r['_k']=='v'])
nn=final(K.get('notehead_is_not_a_notehead',[])); rr=final(K.get('rest_is_not_a_rest',[]))
hw={r['subject'] for r in K.get('notehead_is_a_whole_rest',[]) if r['value'] is True}
ev={r['subject']:r for r in K.get('event',[])}; vo=final(K.get('voices',[]))
box={r['subject']:r for r in K.get('glyph_box',[])}
sp={r['subject']:float(r['value']) for r in K.get('staff_spacing',[])}
unb=collections.defaultdict(list)
for r in K.get('unboxed_ink_is_a_rest',[]):
    p=r['subject'].split('/'); unb['cell/'+'/'.join(p[1:5])].append(r)
def gs(cell,g): return 'glyph/'+'/'.join(cell.split('/')[1:])+'/%d'%g
def live(s,kind):
    ref=(rr.get(s) if kind=='rest' else nn.get(s)) or {}
    if ref.get('outcome')=='decided' and ref.get('value') is True: return False
    dd=dur.get(s)
    if dd and dd['outcome']!='decided' and dd.get('reason') in('owned_by_another_staff','not_a_note_mark'): return False
    return True
def bx(s):
    b=box.get(s); return [float(v) for v in b['detail']['bbox_page_px']] if b else None
res=collections.Counter(); ex=collections.defaultdict(list)
for b in C['bars']:
    g=b.get('group')
    if not g: continue
    cell=b['cell']; tgt=b['target']; S=sp['staff/'+'/'.join(cell.split('/')[1:4])]
    cb=b['cell_box']
    evs=(ev.get(cell) or {'value':{'events':[]}})['value']['events']
    liveev=[]; refused_boxes=[]
    for e in evs:
        k='rest' if e['kind']=='rest' else 'note'
        L=[gs(cell,x) for x in e['glyphs'] if live(gs(cell,x),k)]
        R=[gs(cell,x) for x in e['glyphs'] if not live(gs(cell,x),k)]
        refused_boxes+=R
        if L: liveev.append((min(bx(s)[0] for s in L if bx(s)), e['kind'], L))
    liveev.sort()
    tags=[]
    # (1) a split or an abstain made by a box the bar does not own
    if g.startswith('D'):
        v=vo.get(cell); vs=(v['value'] or {}).get('voices') or []
        empty=[vg for vg in vs if not any(live(gs(cell,x),'note' if True else '') and dur.get(gs(cell,x),{}).get('outcome')=='decided' for x in vg)]
        one=sum((dur[L[0]]['value']['beats'] if dur.get(L[0],{}).get('outcome')=='decided' else 0) for _,kk,L in liveev)
        if empty: tags.append('D:a voice holds only boxes the bar does not own')
        if abs(float(one)-tgt)<1e-6: tags.append('D:as one line the bar adds up')
    # (2) gap at the front: first live event stands > 1.5 spaces past the bar's start
    if b.get('sums') or b.get('one_stream') is not None:
        sums=b.get('sums') or [b.get('one_stream')]
        short=[tgt-s for s in sums if s is not None and s<tgt-1e-6]
        if short and liveev:
            gap=(liveev[0][0]-cb[0])/S
            if gap>2.0:
                inside=[s for s in refused_boxes if bx(s) and bx(s)[0]<liveev[0][0]-0.3*S and bx(s)[0]>cb[0]+0.5*S]
                rest_in=[s for s in inside if (box[s]['value'][0] or '').startswith('rest')]
                u=[r for r in unb.get(cell,[]) if r['outcome']=='abstained']
                tags.append('GAP:front gap %s, short %s, %s'%('>2sp', sorted(set(short)), 'a refused rest box in it' if rest_in else ('another refused box in it' if inside else ('unboxed ink unsure' if u else 'nothing boxed'))))
                if rest_in: tags.append('GAPR:'+','.join(sorted({(rr.get(s) or {}).get('reason','?') for s in rest_in})))
    # (2b) gap at the back: the last live event ends > 3 spaces before the bar's end (where a closing rest would stand)
    if b.get('sums') or b.get('one_stream') is not None:
        sums=b.get('sums') or [b.get('one_stream')]
        short=[tgt-s for s in sums if s is not None and s<tgt-1e-6]
        if short and liveev and not any(t.startswith('GAP:') for t in tags):
            end=max(bx(s)[2] for s in liveev[-1][2] if bx(s))
            if (cb[2]-end)/S>3.0:
                tags.append('BACK:back gap >3sp, short %s'%sorted(set(short)))
    # (3) duplicate box: two live heads overlapping (same ink) with different values
    for _,kk,L in liveev:
        vals={}
        for s in L:
            dd=dur.get(s)
            if dd and dd['outcome']=='decided': vals[s]=float(dd['value']['beats'])
        for a in vals:
            for c_ in vals:
                if a<c_ and vals[a]!=vals[c_]:
                    A,B=bx(a),bx(c_)
                    ix=min(A[2],B[2])-max(A[0],B[0]); iy=min(A[3],B[3])-max(A[1],B[1])
                    if ix>0 and iy>0 and ix*iy>0.5*min((A[2]-A[0])*(A[3]-A[1]),(B[2]-B[0])*(B[3]-B[1])):
                        tags.append('DUP:one head boxed twice, the copies read %s and %s'%(vals[a],vals[c_]))
    # (4) two players each full
    if b.get('one_stream') is not None and abs(b['one_stream']-2*tgt)<1e-6: tags.append('TWO:one line holds two full bars')
    # (5) a live box at the barline
    if liveev and (liveev[0][0]-cb[0])<0.4*S and g[0] in 'BE': tags.append('BAR:a live box at the barline')
    if liveev and (cb[2]-max(bx(s)[2] for s in liveev[-1][2] if bx(s)))<0.2*S and g[0] in 'BE': tags.append('BAR:a live box at the closing barline')
    b['tags']=tags
    for t in set(x.split(',')[0] if x.startswith('GAP:') else x for x in tags): res[(g[0],t)]+=1
    for t in tags: ex[t].append(cell)
for k,n in sorted(res.items()): print('%4d'%n,k)
json.dump({b['cell']:b.get('tags') for b in C['bars'] if b.get('group')},open(sys.argv[3],'w'))
