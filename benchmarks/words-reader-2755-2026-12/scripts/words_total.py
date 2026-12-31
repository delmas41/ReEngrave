"""Words and dynamics right / wrong / missing on each of Sean's answered pages, switch off against all 24 switches on (last night's files)"""
import sys,os,collections
from tools.omr.staged import bar_truth as B
A='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1230/'
T=collections.Counter()
for n,pg in [('bra01',1),('bra35',4),('bra35',5),('bra78',8),('bra1314',14),('bra1819',19),('bra2425',25),('lit03',1),('lit03',2),('lit03',3),('lit45',5),('lit69',7),('lit69',8),('lit69',9)]:
    pl='brahms' if n[:3]=='bra' else 'litolff-fullsize'
    un=A+'unset/%s.unset.musicxml'%n
    if not os.path.exists(un): un=A+'unset/%s.full.musicxml'%n
    row=[]
    for arm,f in(('off',un),('on',A+'allon/%s.on.musicxml'%n)):
        r=B.score_file(open(f).read(),pl,[pg]); its=r['items']
        for k in('mark:word','mark:dynamic'):
            c=collections.Counter(i['verdict'] for i in its if i['kind']==k and 'octavelower' not in str(i.get('sub'))+str(i.get('got'))); row.append((arm,k[5:],dict(c)))
            for v,m in c.items(): T[(pl,arm,k[5:],v)]+=m
        if n=='lit45' and arm=='on': print([ (i.get('where') or i.get('bar'),i['sub'],i['verdict']) for i in its if i['kind']=='mark:word' and i['verdict']!='right'])
    print(n,pg,row)
for k,v in sorted(T.items()): print(k,v)
