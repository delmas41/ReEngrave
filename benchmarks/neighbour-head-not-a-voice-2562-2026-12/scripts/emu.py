import pickle,json,collections,sys
d=pickle.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/2560/litolff_night.pkl','rb'));K=d['kept']
C=json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/2560/litolff_census.json'))
def final(rows):
    sup={r.get('supersedes') for r in rows if r.get('supersedes')}
    return {r['subject']:r for r in rows if r['id'] not in sup}
dur=final([r for r in K['duration'] if r['_k']=='v'])
own=final([r for r in K['glyph_owner'] if r['_k']=='v'])
nn=final(K['notehead_is_not_a_notehead']); rr=final(K['rest_is_not_a_rest'])
sd=final(K['stem_direction']); ev={r['subject']:r for r in K['event']}; vo=final(K['voices'])
box={r['subject']:r for r in K['glyph_box']}
sp={r['subject']:float(r['value']) for r in K['staff_spacing']}
def gs(cell,g): return 'glyph/'+'/'.join(cell.split('/')[1:])+'/%d'%g
def left(s):
    for q in (rr,nn):
        r=q.get(s)
        if r and r['outcome']=='decided' and r['value'] is True: return True
    return False
def px(s):
    b=box.get(s); 
    if not b: return None
    bb=b['detail']['bbox_page_px']; return (float(bb[0])+float(bb[2]))/2
def other_owned(cell,g):
    staff='staff/'+'/'.join(cell.split('/')[1:4]); o=own.get(gs(cell,g))
    return bool(o and o['outcome']=='decided' and o['value']!=staff)
def sumb(cell,evs):
    t=0.0
    for e in evs:
        if e.get('ub') is not None: t+=float(e['ub']); continue
        gl=[g for g in sorted(e['glyphs']) if not left(gs(cell,g))]
        if not gl: continue
        r=dur.get(gs(cell,gl[0]))
        if not r or r['outcome']!='decided' or not isinstance(r['value'],dict) or r['value'].get('beats') is None: return None
        t+=float(r['value']['beats'])
    return t
def emulate(cell,drop):
    e=ev.get(cell)
    if not e: return None
    S=sp['staff/'+'/'.join(cell.split('/')[1:4])]
    raw=[]
    for x in e['value']['events']:
        gl=[g for g in x['glyphs'] if g not in drop]
        if not gl: continue
        raw.append({**x,'glyphs':gl})
    def shim(seq):
        out=[]
        for x in seq:
            gl=x['glyphs']; direction=None
            if x.get('voice'): direction=x['voice']
            elif x['kind']=='chord':
                v=collections.Counter()
                for g in gl:
                    r=sd.get(gs(cell,g))
                    if r and r['outcome']=='decided': v[r['value']]+=1
                if v: direction=v.most_common(1)[0][0]
            out.append(dict(kind=x['kind'],dir=direction,glyphs=gl,x=sum(px(gs(cell,g)) or 0 for g in gl)/len(gl),ub=x.get('ub'),ev=x))
        return out
    def expand(un):
        o=[]
        for x in raw:
            if un and x.get('unison'):
                for vv in ('up','down'): o.append({**x,'voice':vv,'ub':x['unison'].get(vv)})
            else: o.append(x)
        return o
    def split(evs):
        up=[x for x in evs if x['kind']=='chord' and x['dir']=='up']; dn=[x for x in evs if x['kind']=='chord' and x['dir']=='down']
        rs=[x for x in evs if x['kind']=='rest']; un=[x for x in evs if x['kind']=='chord' and x['dir'] not in('up','down')]
        if not up or not dn: return [evs]
        return [sorted(up+un+rs,key=lambda x:x['x']),sorted(dn+rs,key=lambda x:x['x'])]
    evs=shim(expand(True))
    if any(x.get('unison') for x in raw):
        two=split(evs); sm=[sumb(cell,s) for s in two] if len(two)==2 else []
        if not(len(sm)==2 and None not in sm and abs(sm[0]-sm[1])<=1e-6): evs=shim(expand(False))
    up=[x for x in evs if x['kind']=='chord' and x['dir']=='up']; dn=[x for x in evs if x['kind']=='chord' and x['dir']=='down']
    if not up or not dn: return ('one_voice',[sumb(cell,evs)],[sorted(g for x in evs for g in x['glyphs'])])
    tol=S*0.1
    over=any(abs(a['x']-b['x'])<=tol for a in up for b in dn)
    if over:
        st=split(evs); return ('two_voices_same_beat',[sumb(cell,s) for s in st],[sorted(g for x in s for g in x['glyphs']) for s in st])
    return ('no_overlap',[sumb(cell,evs)],None)
