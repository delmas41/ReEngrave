import json,sys,collections
TAG=sys.argv[1]
for PL in ("fs","bra"):
    sys.argv=['x',PL]; sys.path.insert(0,'.')
    import importlib,hisclef,sc5; importlib.reload(hisclef); importlib.reload(sc5)
    R=[r for r in sc5.load(f'run.{PL}.{TAG}.json') if r['lab']=='right' and 'r5_end' in r['f']]
    c=collections.Counter(); cs=collections.Counter()
    for r in R:
        e=r['f']['r5_end']; qh=sc5.qh(r); qi=r['f'].get('q_if_line')
        if qi is None:
            w=[w for w in r['f'].get('wit',[]) if w[3] in ('clear_inner','line_at_end_touch')]
            qi=(w[0][2]+1) if w and w[0][3]=='clear_inner' else (w[0][2] if w else None)
        his='touch' if qh==qi else ('through' if qh==qi-1 else 'other')
        c[(his,e['mine'],e['dw'])]+=1
        cs[(his,e['mine'])]+=1
    print(PL,len(R)); [print('  his %-8s stubs %-8s distance %-8s %d'%(k+(v,))) for k,v in sorted(c.items())]
    print('  stub rule alone vs his:', dict(cs))
