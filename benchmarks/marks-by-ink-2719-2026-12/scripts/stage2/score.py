import sys,json,subprocess,pathlib,collections
D=pathlib.Path('/private/tmp/claude-501/s/939606582134/scratchpad/l2719'); BT=str(D.parent/'night-1226-litolff/bt.py'); A,O=D/'arms',D/'truth'; O.mkdir(exist_ok=True)
from tools.omr.staged import lane_report as L
PL={'lit':'litolff-fullsize','bra':'brahms'}; T={'lit':24.,'bra':32.}
B=sys.argv[2] if len(sys.argv)>2 else 'base'; N=sys.argv[3] if len(sys.argv)>3 else 'on'
tot=collections.defaultdict(collections.Counter)
for a in sys.argv[1].split(','):
    pl,p=a.split(':'); b=A/('%s.p%s.%s.musicxml'%(pl,p,B)); x=A/('%s.p%s.%s.musicxml'%(pl,p,N)); sy=lambda q:str(q).replace('.musicxml','.symbols.json')
    j=O/('cmp.%s.p%s.%s.json'%(pl,p,N))
    r=subprocess.run(['python3',BT,'compare','--plate',PL[pl],'--page',p,str(b),str(x),'--off-symbols',sy(b),'--on-symbols',sy(x),'--json',str(j)],capture_output=True,text=True)
    try: c=json.loads(j.read_text())
    except Exception: print(a,'compare failed',r.stderr[-300:]); continue
    rows=[w for w in c.get('rows') or [] if w.get('move') not in(None,'same','wrong->wrong')]
    k=collections.Counter((w['kind'],w['move']) for w in rows); 
    for (kk,m),n in k.items(): tot[pl][(kk,m)]+=n
    sb,sa=json.loads(open(sy(b)).read()),json.loads(open(sy(x)).read())
    print('%s red %s>%s blue %s>%s nnw %s>%s | '%(a,sb['red_bars'],sa['red_bars'],sb['blue_marks'],sa['blue_marks'],sb['notes_not_written'],sa['notes_not_written'])+', '.join('%s %s %d'%(kk,m,n) for (kk,m),n in sorted(k.items())))
    for w in rows:
        if w['move'].split('->')[1] in('wrong','gone') or w['move'].startswith('right'): print('   !!',w['move'],w['where'],w['kind'],w['sub'],'| Sean',w['truth'],'|',w['off'],'->',w['on'],w.get('on_flag'))
    d=L.diff_arms(sb,sa,T[pl]); cn={k:{s:n for s,n in v.items() if n} for k,v in sorted(d['counts'].items())}
    print('   FILE',{k:v for k,v in cn.items() if v}); json.dump(d['changes'],open(O/('diff.%s.p%s.%s.json'%(pl,p,N)),'w'),default=str)
    nb=json.load(open(sy(x).replace('symbols','nm')))
    print('   BAL',{k:(v if k=='note_mark_balance' else (v or {}).get('balanced',(v or {}).get('balances'))) for k,v in nb['bal'].items()})
for pl,c in tot.items(): print(pl,dict((' '.join(k),v) for k,v in sorted(c.items())))
