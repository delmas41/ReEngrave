import pickle, json, collections
by = pickle.load(open('by.pkl','rb'))
rows = json.load(open('rows.json'))
def get(g, q, t='o'):
    return [x for x in by.get(g, []) if x['quantity']==q and x['_t']==t]
out=[]
for r in rows:
    if not r['rg'] or r['nflag']!='plain' or r['red_bar']: continue
    if r['verdict']=='wrong' and r['cls'].startswith('scorer'): continue
    if r['verdict'] not in ('right','wrong'): continue
    g=r['rg']; f={}
    p=get(g,'notehead_staff_position'); 
    if p: f['resid']=abs(p[0]['detail'].get('residual',0)); f['pos']=p[0]['value']
    mg=get(g,'mark_group')
    if mg: d=mg[0]['detail']; f['head_how']=d.get('head_how'); f['mg_size']=d.get('size'); f['apart']=bool(d.get('apart')); f['identity']=d.get('identity')
    hi=get(g,'head_ink')
    if hi: d=hi[0]['detail']; f['stack_clipped']=d.get('stack_clipped'); f['foreign']=d.get('foreign_share'); f['hi_margin']=d.get('margin')
    sf=get(g,'stacked_head_fit')
    if sf:
        sc=sf[0]['detail'].get('scores',{}); 
        if sc and 'rounded' in str(p[0]['detail']):
            best=max(sc,key=lambda k:sc[k]); f['fit_best']=int(best); f['fit_disagree']=int(best)!=p[0]['detail']['rounded']
            f['fit_val']=sf[0]['value']
    f['n_strokes']=len(get(g,'glyph_strokes')[0]['value']) if get(g,'glyph_strokes') else None
    f['fhlp']=bool(get(g,'far_head_ledger_position'))
    f['fhlp_abs']=bool(get(g,'far_head_ledger_position','a'))
    f['recentre']=[x.get('reason') for x in get(g,'notehead_recentre','a')]+[x['value'] for x in get(g,'notehead_recentre')]
    f['conf']=get(g,'glyph_conf')[0]['value'] if get(g,'glyph_conf') else None
    f['cls']=get(g,'notehead_class')[0]['value'] if get(g,'notehead_class') else None
    out.append(dict(rg=g, verdict=r['verdict'], kind=r['cls'], where=r['where'], sub=r['sub'], got=r['got'], page=r['page'], **f))
json.dump(out, open('feat.json','w'))
W=[o for o in out if o['verdict']=='wrong']; R=[o for o in out if o['verdict']=='right']
print(len(W),len(R))
for o in W: print(o['kind'], o['where'], o['sub'], 'res%.2f'%o.get('resid',-1), o.get('head_how'), o.get('mg_size'), o.get('stack_clipped'), 'fit',o.get('fit_best'), o.get('fit_disagree'), 'str',o['n_strokes'], o['fhlp'], o['recentre'], '%.2f'%o['conf'])
