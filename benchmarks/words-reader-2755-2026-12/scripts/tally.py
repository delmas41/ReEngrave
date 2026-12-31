import json,collections
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
G=[('bra01',1),('bra35',4),('bra35',5),('bra78',8),('bra1314',14),('bra1819',19),('bra2425',25),('lit03',1),('lit03',2),('lit03',3),('lit45',5),('lit69',7),('lit69',8),('lit69',9)]
for a in('on-control','control-rules','unset-rules'):
    T={'bra':collections.Counter(),'lit':collections.Counter()}; L=[]
    for n,p in G:
        try: rows=json.load(open(P+'cmp.%s.p%d.%s.json'%(n,p,a)))['rows']
        except Exception as e: print('missing',n,p); continue
        for r in rows:
            k='mark' if r['kind'].startswith('mark') else 'notes'
            T[n[:3]][(k,r['move'])]+=1
            if r['move'] in('right->wrong','right->gone','unwritten->wrong','seen->wrong','right->seen'): L.append((n,p,r['move'],r['where'],r['kind'],r['sub'],r['off'],r['on']))
    print('=====',a); [print(k,{x:y for x,y in sorted(v.items()) if x[1]!='wrong->wrong'}) for k,v in T.items()]; [print('   ',*l) for l in L]
