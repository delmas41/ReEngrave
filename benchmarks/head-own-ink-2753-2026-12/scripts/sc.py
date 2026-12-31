"""EK: score var.*.pkl. A note's place under a variant = the variant's count where it reads one, else what is written today.
'fires' = heads whose count today does NOT start from their own ink."""
import pickle,glob,collections,sys; S='/private/tmp/claude-501/s/856574397030/scratchpad/'
R=[r for f in sorted(glob.glob(S+'probeEK/var.*.pkl')) for r in pickle.load(open(f,'rb'))]
def src(r):
    if not r['cap']: return 'reader never asked'
    i=r['cap']['ink'] or {}; return 'own ink' if i.get('ok') else 'back to the box (%s)'%str(i.get('why')).split(':')[0].replace(' ','_')
c=collections.Counter()
for r in R: c[r['pub'],src(r),'lost' if r['his']!=r['ours'] else 'right']+=1
print('SITUATION'); [print('  ',*k,v) for k,v in sorted(c.items())]
V=[k for k in ('A no fallback','C round ink','E round ink split','F split only where today falls back','G all from round ink')+tuple(sorted({k for r in R for k in r if k.startswith('V ')})) if any(k in r for r in R)]
for v in V:
    t=collections.Counter(); br=[]; rd=[]
    for r in R:
        if v not in r: t[r['pub'],'not asked']+=1; continue
        a,b=r[v][0],r['base'][0]; lost=r['his']!=r['ours']
        if lost: t[r['pub'],'lost']+=1
        else: t[r['pub'],'right']+=1
        if a is None:
            if b is not None: t[r['pub'],'count goes silent, '+('lost' if lost else 'right')]+=1
            continue
        if a==b: continue
        if lost: t[r['pub'],'READ' if a==r['his'] else 'moved, still wrong']+=1; rd.append((r['where'],r['truth'],r['ours'],a,'his',r['his']))
        elif a==r['his']: t[r['pub'],'right: refused before, now counted']+=1
        else: t[r['pub'],'BROKEN']+=1; br.append((r['pub'][:3],r['where'],r['truth'],r['his'],a,src(r),r['split'][1],r['s'],str(r[v][1])[:60]))
    print('\n==',v); [print('  ',*k,n) for k,n in sorted(t.items())]; [print('    lost',*x) for x in rd]
    if '-v' in sys.argv: [print('    BROKE',*x) for x in br]
