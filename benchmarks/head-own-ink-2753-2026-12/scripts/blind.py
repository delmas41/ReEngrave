import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEK')
import pickle,glob,collections; from sc4 import fire,S
RULE='F E + more boxes than heads: the nearest head'; c=collections.Counter()
for f in sorted(glob.glob(S+'probeEK/blind.*.pkl')):
    for r in pickle.load(open(f,'rb')):
        a=fire(r,'V ink',RULE); b=r['base'][0]; k=r['pub'],r['pg']
        if r['edge']: 
            if a is not None: print('  edge',r['s'],r['pos'],a,r['cnt'])
            continue
        c[k+('answers' if a is not None else 'today stands',)]+=1
        if a is None: continue
        c[k+('same' if a==b else 'today refused' if b is None else 'MOVES',)]+=1
        if a!=b: print('  ',('L' if r['pub']=='Litolff' else 'B')+r['s'],'today',b,'now',a,'written',r['pos'],r['cnt'],r['nbox'],r['idx'],'NOT A NOTE' if r['notn'] else '')
for k,v in sorted(c.items()): print(*k,v)
