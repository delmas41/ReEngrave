exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/trace3.py').read().split("rows=[]")[0])
for tf in tfiles:
    d=json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/base/%s.json'%tf))
    for it in d['items']:
        if it['kind']!='slur' or it['verdict']=='right': continue
        p,s,st,c=it['page'],it['system'],it['staff'],it['cell']
        bar=it['where'].split('bar ')[1].split()[0]
        t=it['t']; pt=part_of.get((p,s,st))
        hs=[h for h in hosts if h['kind']=='note' and h['part']==pt and h['measure']==bar and abs(float(eval(h['onset']) if '/' in h['onset'] else h['onset'])-t)<1e-6]
        gids=set(h['rg'] for h in hs)
        labs=[]
        for r in runs_by_page.get(p,[]):
            if (keys_side(r,'left')|({r['start']} if r.get('start') else set())) & gids:
                labs.append((label(r,gids), r.get('crosses_barline')))
        print(tf[-9:], it['verdict'][:5], it['where'], it['sub'][:40], '| got', it['got'][:45], '| start written', bool(hs), '|', labs)
