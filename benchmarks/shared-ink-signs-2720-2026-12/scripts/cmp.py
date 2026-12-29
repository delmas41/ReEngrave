import sys,json,gzip,collections
sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/l2720')
import sc; X=sys.argv[2] if len(sys.argv)>2 else 'lit.p3'
L=sc.L; arm=sys.argv[1]; b,a=[L+'arms/'+X+'.'+k for k in('base',arm)]
def K(r): return {(i['system'],i['staff'],i['cell'],i['kind'],i['sub']):(i['truth'],i['got'],i['verdict'],i['flag']) for i in r['items']}
rb,ra=sc.score(X,b+'.musicxml'),None; kb=K(rb); ra=sc.score(X,a+'.musicxml'); ka=K(ra)
for r in(rb,ra): print(collections.Counter((i['kind'],i['verdict']) for i in r['items'] if i['kind'] in('pitch','extra','value')))
for k in sorted(set(kb)|set(ka),key=str):
    if kb.get(k)!=ka.get(k): print(k,kb.get(k),'->',ka.get(k))
import difflib
A,B=[open(f+'.musicxml').read().split('\n') for f in(b,a)]; d=[l for l in difflib.unified_diff(A,B,lineterm='',n=0) if l[:1] in '+-' and l[:3] not in('+++','---')]; print('file lines changed',len(d)); print('\n'.join(d[:70]))
V=[{(v['subject'],v['quantity']):(v['outcome'],json.dumps(v['value'],sort_keys=True),v['reason']) for v in json.load(gzip.open(f+'.verd.json.gz'))} for f in(b,a)]
ig=lambda t:(t[0],'obs' if 'obs:' in t[1] else t[1],t[2])
n=[(k,V[0].get(k),V[1].get(k)) for k in set(V[0])|set(V[1]) if ig(V[0].get(k,('','','')))!=ig(V[1].get(k,('','','')))]; print('verdicts changed',len(n)); [print(' ',str(x)[:260]) for x in sorted(n,key=str)[:40]]
