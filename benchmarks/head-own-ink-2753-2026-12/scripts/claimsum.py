import json,glob,collections
S='/private/tmp/claude-501/s/856574397030/scratchpad/probeEK/'; c=collections.Counter(); 
for f in sorted(glob.glob(S+'claims.*.json')):
    for r in json.load(open(f)):
        lost=r['his']!=r['ours']; p='Brahms' if 'bra' in f else 'Litolff'; q=r['round']; oth={k:v for k,v in q.items() if k not in('ink','none','notehead','stem','ledger_line','staff_line') and v>.05*q['ink']}
        c[p,'lost' if lost else 'right','all']+=1; c[p,'lost' if lost else 'right','another mark holds over a twentieth: '+','.join(oth) if oth else 'notehead, stem, ledger line or nobody']+=1
        u=q['none']/q['ink']; c[p,'lost' if lost else 'right','over a tenth of it claimed by nobody']+=u>.1
        if lost: print(r['where'],r['his'],r['ours'],r['now'],'box',r['box'],'round',q)
for k,v in sorted(c.items()): print(*k,v)
