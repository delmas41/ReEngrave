import json, sys, collections
exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/load.py').read())
plate=sys.argv[1]; pages=[int(x) for x in sys.argv[2].split(',')]; tfiles=sys.argv[3].split(',')
rec=load(plate)
obs=rec['observations']; vs=rec['verdicts']
gb={o['subject']:o for o in obs if o['quantity']=='glyph_box'}
cells={o['subject']:o['value'] for o in obs if o['quantity']=='cell_box'}
runs_by_page={}
for v in vs:
    if v['quantity']=='page_arc_binding':
        runs_by_page[int(v['subject'].split('/')[1])]=v['detail']['runs']   # last wins
parows={o['id']:o for o in obs if o['quantity']=='page_arc'}
tp={}
for v in vs:
    if v['quantity']=='tie_pair': tp[v['subject']]=v
ak={}
for v in vs:
    if v['quantity']=='arc_kind': ak[v['subject']]=v
syms=json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/base/%s.off.symbols.json'%plate))
hosts=syms['hosts']
def cellof(g): return '/'.join(g.split('/')[:5])
def host_at(p,s,st,c,pitch):
    pre='glyph/%d/%d/%d/%d/'%(p,s,st,c)
    return [h for h in hosts if h['rg'].startswith(pre) and h.get('pitch')==pitch.replace('b','-') and h['kind']=='note']
def runs_touching(p, gids):
    out=[]
    for r in runs_by_page.get(p,[]):
        keys=set()
        for k in ('start','stop'):
            if r.get(k): keys.add(str(r[k]))
        for side in ('left','right'):
            sd=r.get(side) or {}
            if sd.get('head'): keys.add(str(sd['head']))
        if keys & set(gids): out.append(r)
    return out
def runs_in_cell_edge(p,s,st,c):
    """page_arc rows whose bbox crosses the right edge of cell c of this staff."""
    cb=cells.get('cell/%d/%d/%d/%d'%(p,s,st,c))
    if not cb: return []
    x1=cb[2]; out=[]
    for r in runs_by_page.get(p,[]):
        row=parows.get(str(r.get('row')))
        if not row: continue
        bb=row['detail']['bbox_page_px']
        if bb[0] < x1 < bb[2] and bb[1] < cb[3] and bb[3] > cb[1]:
            out.append(r)
    return out
def short(r):
    row=parows.get(str(r.get('row')),{}).get('detail',{})
    L=r.get('left') or {}; R=r.get('right') or {}
    return dict(row=r.get('row'), st=r.get('status'), why=r.get('why'), kind=r.get('kind'), start=r.get('start'), stop=r.get('stop'),
                lh=L.get('head'), rh=R.get('head'), ldist=L.get('distance_spaces'), rdist=R.get('distance_spaces'), rel=r.get('relation'),
                xb=r.get('crosses_barline'), home=r.get('home'), bbox=row.get('bbox_page_px'), sag=row.get('sagitta_spaces'), wit=r.get('witnesses'), margin=r.get('margin_spaces') or (r.get('why_detail')))
for tf in tfiles:
    d=json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/now/%s.json'%tf))
    for it in d['items']:
        if it['kind']!='tie' or it['verdict']=='right': continue
        p,s,st,c=it['page'],it['system'],it['staff'],it['cell']
        pitch=it['sub'].split()[-1]
        hs=host_at(p,s,st,c,pitch)
        gids=[h['rg'] for h in hs]
        print('#', tf, it['verdict'], it['where'], it['sub'], 'host', [(h['rg'],h['type'],h['sub'].get('tie'),h['voice'],h['blue']) for h in hs])
        seen=set()
        for r in runs_touching(p,gids):
            seen.add(r.get('row')); print('   TOUCH', short(r))
        for r in runs_in_cell_edge(p,s,st,c):
            if r.get('row') in seen: continue
            print('   EDGE ', short(r))
        # old tie pairs in the cell and next
        for c2 in (c,c+1):
            pre='glyph/%d/%d/%d/%d/'%(p,s,st,c2)
            for g,v in tp.items():
                if g.startswith(pre):
                    a=ak.get(g)
                    print('   OLD', g, v['outcome'], v.get('reason'), json.dumps(v.get('value'))[:120], '| kind', a and (a['outcome'],a.get('value'),a.get('reason')))
