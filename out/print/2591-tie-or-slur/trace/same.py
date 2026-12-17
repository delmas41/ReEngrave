exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2591/load.py').read())
plate=sys.argv[1]
rows=[x for x in json.load(open('%s/micro_%s.json'%(S,plate))) if 'same step' in x['case']]
rec=load(plate,'off'); obs=rec['observations']; vs=rec['verdicts']
pv=collections.defaultdict(list)
for v in vs:
    if v['quantity'] in ('pitch','notehead_is_not_a_notehead','glyph_owner','notehead_staff_position'): pv[v['subject']].append((v['quantity'],v['outcome'],str(v.get('value'))[:40],(v.get('detail') or {}).get('reason') or (v.get('detail') or {}).get('why')))
syms=json.load(open('%s/base/%s.off.symbols.json'%(S,plate))); hb=collections.defaultdict(list)
for h in syms['hosts']: hb[h['rg']].append((h['kind'],h.get('pitch'),h.get('measure'),h.get('onset'),h.get('type')))
for x in rows:
    print(x['where'],x['sub'],x['verdict'],x['grp'],'got',x.get('lost_got'))
    for a in x['arcs']:
        if a['other_head']:
            oh=a['other_head']; print('   arc',a['row'],a['status'],a['kind'] or a['why'],'other',oh,'pos',a['other_pos'],'R',a['Rpos'],'written',hb.get(oh)); 
            for q in pv.get(oh,[]): print('       ',q)
